import os
import unicodedata
from dotenv import load_dotenv
import pandas as pd
import pyodbc
import re

# ---------------- Fonctions utilitaires ----------------
def normalize_text(text):
    """
    Normalise un texte :
    - Supprime les accents
    - Met en minuscules
    - Supprime les caractères spéciaux
    - Remplace les espaces multiples par un seul
    """
    if pd.isna(text):
        return ""
    # Supprimer accents
    text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('utf-8')
    # Supprimer caractères spéciaux sauf alphanum et espaces
    text = re.sub(r'[^A-Za-z0-9\s]', '', text)
    # Normaliser espaces
    text = re.sub(r'\s+', ' ', text).strip()
    # Minuscules
    text = text.lower()
    return text

# ---------------- Charger Excel et .env ----------------
load_dotenv()
candidats_path = os.getenv("CANDIDAT")
file_path = os.path.join(candidats_path, "candidats.xlsx")
df = pd.read_excel(file_path)

# Normaliser les colonnes importantes
df['full_name_norm'] = df['full_name'].apply(normalize_text)
df['profil_norm'] = df['profil'].apply(normalize_text)

# Connexion SQL Server
conn = pyodbc.connect(
     'DRIVER={ODBC Driver 17 for SQL Server};'
     'SERVER=LAPTOP-U9RA24F8\\MYSQLSERVER;'
     'DATABASE=JobsDB;'
     'Trusted_Connection=yes;'
)
cursor = conn.cursor()

# ---------------- Insérer les données ----------------
for index, row in df.iterrows():
    # Vérifier doublon : même full_name et profil
    cursor.execute("""
        SELECT COUNT(*) FROM Candidats
        WHERE LOWER(REPLACE(full_name, '  ', ' ')) = ?
        AND LOWER(REPLACE(profil, '  ', ' ')) = ?
    """, row['full_name_norm'], row['profil_norm'])
    count = cursor.fetchone()[0]
    
    if count == 0:
        # Insérer si pas de doublon
        cursor.execute("""
            INSERT INTO Candidats (candidate_id, full_name, education, contract_type, profil, skills, experience, vect)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        row['candidate_id'],
        row['full_name'],
        row['education'],
        row['contract_type'],
        row['profil'],
        row['skills'],
        row.get('experience', ""),  # si la colonne experience est absente, mettre vide
        row['vect']
        )
    else:
        print(f"Candidat '{row['full_name']}' déjà existant. Ignoré.")

# Valider et fermer la connexion
conn.commit()
cursor.close()
conn.close()

print("Insertion terminée !")
