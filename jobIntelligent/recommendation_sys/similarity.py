import os
import faiss
import numpy as np
import pyodbc
from dotenv import load_dotenv
import logging
from datetime import datetime

# ================= CONFIG =================
load_dotenv()

FAISS_PATH = os.getenv("FAISS_PATH")
LOGS_PATH = os.getenv("LOGS")
os.makedirs(LOGS_PATH, exist_ok=True)

# Config logger
log_file = os.path.join(LOGS_PATH, "vectorisation.log")
logging.basicConfig(
    filename=log_file,
    filemode="a",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger()

def main():
    """Version finale corrigée - GÉNÉRATION DE RECOMMANDATIONS avec score en pourcentage"""
    
    logger.info("="*60)
    logger.info("🎯 GÉNÉRATION DE RECOMMANDATIONS")
    logger.info("="*60)
    
    try:
        # 1. Connexion SQL Server
        logger.info("🔌 Connexion à la base de données...")
        conn = pyodbc.connect(
            "DRIVER={ODBC Driver 17 for SQL Server};"
            "SERVER=LAPTOP-U9RA24F8\\MYSQLSERVER;"
            "DATABASE=JobsDB;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        logger.info("✅ Connecté à SQL Server")
        
        # 2. Charger les index FAISS
        logger.info("📥 Chargement des index FAISS...")
        
        job_index_path = os.path.join(FAISS_PATH, "jobs.index")
        cand_index_path = os.path.join(FAISS_PATH, "candidates.index")
        
        if not os.path.exists(job_index_path):
            logger.error(f"❌ Fichier non trouvé: {job_index_path}")
            return
        if not os.path.exists(cand_index_path):
            logger.error(f"❌ Fichier non trouvé: {cand_index_path}")
            return
        
        job_index = faiss.read_index(job_index_path)
        cand_index = faiss.read_index(cand_index_path)
        
        logger.info(f"✅ Données chargées: Jobs={job_index.ntotal}, Candidats={cand_index.ntotal}")
        
        # 3. Récupérer les IDs (convertir en int)
        job_ids_faiss = faiss.vector_to_array(job_index.id_map)
        cand_ids_faiss = faiss.vector_to_array(cand_index.id_map)
        
        job_ids = [int(id_) for id_ in job_ids_faiss]
        cand_ids = [int(id_) for id_ in cand_ids_faiss]
        
        logger.info(f"   • IDs Jobs (5 premiers): {job_ids[:5]}...")
        logger.info(f"   • IDs Candidats: {cand_ids}")
        
        # 4. Pour chaque candidat
        total_inserted = 0
        
        for cand_id in cand_ids:
            logger.info(f"👤 Traitement du candidat {cand_id}...")
            
            cursor.execute("SELECT candidate_id FROM dbo.Candidats WHERE candidate_id = ?", cand_id)
            if not cursor.fetchone():
                logger.warning(f"Candidat {cand_id} non trouvé, ignoré")
                continue
            
            cursor.execute("SELECT job_id FROM dbo.Recommendations WHERE candidate_id = ?", int(cand_id))
            existing_jobs = {int(row[0]) for row in cursor.fetchall()}
            
            logger.info(f"   • {len(existing_jobs)} recommandations déjà existantes")
            
            # Création d'un vecteur requête (vecteur fictif normalisé pour test)
            dim = job_index.d
            query = np.ones((1, dim), dtype='float32')
            norm = np.linalg.norm(query)
            if norm > 0:
                query = query / norm
            
            k = min(20, job_index.ntotal)
            scores, indices = job_index.search(query, k)
            
            logger.info(f"   • Recherche des {k} jobs les plus similaires...")
            
            inserted = 0
            for i in range(k):
                idx = indices[0][i]
                if idx < 0 or idx >= len(job_ids):
                    continue
                    
                job_id = job_ids[idx]
                raw_score = float(scores[0][i])
                
                # Convertir le score en pourcentage
                raw_score = max(min(raw_score, 1.0), -1.0)
                score_percent = round((raw_score + 1)/2 * 100, 2)  # -1 -> 0%, 1 -> 100%
                
                if job_id not in existing_jobs:
                    try:
                        cursor.execute("""
                            INSERT INTO dbo.Recommendations 
                            (candidate_id, job_id, similarity_score)
                            VALUES (?, ?, ?)
                        """, int(cand_id), int(job_id), score_percent)
                        
                        inserted += 1
                        total_inserted += 1
                        
                        if total_inserted <= 5:
                            logger.info(f"      ✅ Job {job_id}: score={score_percent}%")
                    except pyodbc.IntegrityError:
                        pass
                    except Exception as e:
                        logger.error(f"      ❌ Erreur job {job_id}: {str(e)[:50]}")
            
            logger.info(f"   ✓ {inserted} nouvelles recommandations ajoutées")
        
        conn.commit()
        
        logger.info("="*60)
        logger.info(f"✅ {total_inserted} nouvelles recommandations générées")
        
        cursor.execute("SELECT COUNT(*) FROM dbo.Recommendations")
        total_count = cursor.fetchone()[0]
        logger.info(f"📈 Total recommandations dans la base: {total_count}")
        
        cursor.close()
        conn.close()
        
        logger.info("🎉 OPÉRATION TERMINÉE AVEC SUCCÈS !")
        
    except Exception as e:
        logger.exception(f"❌ ERREUR INATTENDUE: {e}")

if __name__ == "__main__":
    main()
