import os
import re
import unicodedata
import numpy as np
import pandas as pd
import pyodbc
import faiss
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv
import logging

# ================== CONFIG ==================
load_dotenv()

FAISS_PATH = os.getenv("FAISS_PATH")
os.makedirs(FAISS_PATH, exist_ok=True)

LOGS_PATH = os.getenv("LOGS")
os.makedirs(LOGS_PATH, exist_ok=True)

MODEL_NAME = "all-MiniLM-L6-v2"

# ================== LOGGER ==================
log_file = os.path.join(LOGS_PATH, "vectorisation.log")
logging.basicConfig(
    filename=log_file,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger()

# ================== UTILITAIRES ==================
def normalize_text(text):
    if pd.isna(text):
        return ""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("utf-8")
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip().lower()
    return text

def fetch_df(query, conn):
    try:
        return pd.read_sql(query, conn)
    except Exception as e:
        logger.error(f"Erreur SQL: {e}")
        return pd.DataFrame()

def create_embeddings(texts, model):
    return model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

def build_faiss_index(embeddings, ids):
    dim = embeddings.shape[1]
    index = faiss.IndexIDMap(faiss.IndexFlatIP(dim))
    index.add_with_ids(
        embeddings.astype("float32"),
        ids.astype("int64")
    )
    return index

# ================== JOBS ==================
def vectorize_jobs(conn, model):
    # <-- CORRIGÉ: supprimer la colonne inexistante
    query = """
        SELECT id, title, formation, contract_type, experience
        FROM Jobs
        WHERE vect = 0
    """
    df = fetch_df(query, conn)

    if df.empty:
        logger.info("Aucun job à vectoriser.")
        print("ℹ️ Aucun job à vectoriser.")
        return None

    df["text"] = (
        df["title"].apply(normalize_text) + " " +
        df["formation"].apply(normalize_text) + " " +
        df["contract_type"].fillna("").apply(normalize_text) + " " +
        df["experience"].fillna("").apply(normalize_text)
    )

    embeddings = create_embeddings(df["text"].tolist(), model)
    ids = df["id"].to_numpy(dtype=np.int64)

    index = build_faiss_index(embeddings, ids)
    faiss.write_index(index, os.path.join(FAISS_PATH, "jobs.index"))

    cursor = conn.cursor()
    for job_id in ids:
        try:
            cursor.execute("UPDATE Jobs SET vect = 1 WHERE id = ?", int(job_id))
        except Exception as e:
            logger.error(f"Erreur update job_id={job_id}: {e}")
    conn.commit()
    cursor.close()

    logger.info(f"{len(ids)} jobs vectorisés et indexés FAISS.")
    print(f"✅ {len(ids)} jobs vectorisés et indexés FAISS.")

# ================== CANDIDATS ==================
def vectorize_candidates(conn, model):
    query = """
        SELECT candidate_id, profil, skills, education, contract_type, experience
        FROM Candidats
        WHERE vect = 0
    """
    df = fetch_df(query, conn)

    if df.empty:
        logger.info("Aucun candidat à vectoriser.")
        print("ℹ️ Aucun candidat à vectoriser.")
        return None

    df["text"] = (
        df["profil"].apply(normalize_text) + " " +
        df["skills"].apply(normalize_text) + " " +
        df["education"].apply(normalize_text) + " " +
        df["contract_type"].fillna("").apply(normalize_text) + " " +
        df["experience"].fillna("").apply(normalize_text)
    )

    embeddings = create_embeddings(df["text"].tolist(), model)
    ids = df["candidate_id"].to_numpy(dtype=np.int64)

    index = build_faiss_index(embeddings, ids)
    faiss.write_index(index, os.path.join(FAISS_PATH, "candidates.index"))

    cursor = conn.cursor()
    for cand_id in ids:
        try:
            cursor.execute(
                "UPDATE Candidats SET vect = 1 WHERE candidate_id = ?", int(cand_id)
            )
        except Exception as e:
            logger.error(f"Erreur update candidate_id={cand_id}: {e}")
    conn.commit()
    cursor.close()

    logger.info(f"{len(ids)} candidats vectorisés et indexés FAISS.")
    print(f"✅ {len(ids)} candidats vectorisés et indexés FAISS.")

# ================== MAIN ==================
def main():
    try:
        conn = pyodbc.connect(
            "DRIVER={ODBC Driver 17 for SQL Server};"
            "SERVER=LAPTOP-U9RA24F8\\MYSQLSERVER;"
            "DATABASE=JobsDB;"
            "Trusted_Connection=yes;"
        )

        print("🚀 Chargement du modèle...")
        model = SentenceTransformer(MODEL_NAME)

        print("🔹 Vectorisation des jobs...")
        vectorize_jobs(conn, model)

        print("🔹 Vectorisation des candidats...")
        vectorize_candidates(conn, model)

        conn.close()
        print("🎯 Vectorisation terminée avec succès.")
        logger.info("Vectorisation terminée avec succès.")

    except Exception as e:
        logger.error(f"Erreur inattendue: {e}")
        import traceback
        traceback.print_exc()

# ================== EXEC ==================
if __name__ == "__main__":
    main()
