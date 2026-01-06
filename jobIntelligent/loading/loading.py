import pyodbc
import json
import os
from datetime import datetime
from dotenv import load_dotenv

# ----------------- Configuration -----------------
load_dotenv()

DATA_PATH = os.getenv('DATA_PATH')
LOGS_PATH = os.getenv("LOGS")

data_file = os.path.join(DATA_PATH, "jobs_uniformised.json")

os.makedirs(LOGS_PATH, exist_ok=True)
log_file_path = os.path.join(LOGS_PATH, "loading.log")

# ----------------- Logging -----------------
def log(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_file_path, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")
    print(message)

# ----------------- Fonction principale -----------------
def main():

    # Charger le JSON
    try:
        with open(data_file, "r", encoding="utf-8") as f:
            jobs_list = json.load(f)
        log(f"Fichier JSON chargé avec succès ({len(jobs_list)} jobs trouvés).")
    except Exception as e:
        log(f"Erreur lors du chargement du JSON : {e}")
        return

    # Connexion SQL Server
    try:
        conn = pyodbc.connect(
            'DRIVER={ODBC Driver 17 for SQL Server};'
            'SERVER=LAPTOP-U9RA24F8\\MYSQLSERVER;'
            'DATABASE=JobsDB;'
            'Trusted_Connection=yes;'
        )
        cursor = conn.cursor()
        log("Connexion à SQL Server réussie.")
    except Exception as e:
        log(f"Erreur de connexion à SQL Server : {e}")
        return

    inserted_count = 0
    skipped_count = 0

    # ----------------- Insertion des jobs -----------------
    for job in jobs_list:
        try:
            job_id = job.get("job_id")
            source = job.get("source")

            # 🔎 Vérifier doublon (job_id + source)
            cursor.execute(
                "SELECT id FROM Jobs WHERE job_id = ? AND source = ?",
                job_id, source
            )
            existing = cursor.fetchone()

            if existing:
                skipped_count += 1
                log(f"Job déjà existant → ignoré (job_id={job_id}, source={source})")
                continue

            # Insérer dans Jobs
            cursor.execute("""
                INSERT INTO Jobs (
                    job_id, link, source, title, company, region, location,
                    work_mode, experience, formation, contract_type,
                    publication_date, job_description, missions_qualification
                )
                OUTPUT INSERTED.id
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            job_id,
            job.get("link"),
            source,
            job.get("title_clean"),
            job.get("company"),
            job.get("region"),
            job.get("location"),
            job.get("work_mode"),
            job.get("experience"),
            job.get("formation"),
            job.get("contract_type"),
            job.get("publication_date"),
            job.get("job_description"),
            job.get("missions_qualification")
            )

            job_fk = cursor.fetchone()[0]

            # Insérer rôles
            for role in job.get("detected_roles", []):
                cursor.execute(
                    "INSERT INTO JobRoles (job_fk, role) VALUES (?, ?)",
                    job_fk, role
                )

            # Insérer skills
            for skill in job.get("detected_skills", []):
                cursor.execute(
                    "INSERT INTO JobSkills (job_fk, skill) VALUES (?, ?)",
                    job_fk, skill
                )

            inserted_count += 1
            log(f"Job inséré : {job.get('title_clean')} (id={job_fk})")

        except Exception as e:
            log(f"Erreur insertion job {job.get('title_clean')} : {e}")

    conn.commit()
    cursor.close()
    conn.close()

    log(f"ETL terminé | Insérés: {inserted_count} | Ignorés: {skipped_count}")

# ----------------- Exécution -----------------
if __name__ == "__main__":
    main()
