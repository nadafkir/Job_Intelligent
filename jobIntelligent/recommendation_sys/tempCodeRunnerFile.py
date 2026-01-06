import os
import faiss
import numpy as np
import pyodbc
from dotenv import load_dotenv

# ================= CONFIG =================
load_dotenv()

def main():
    """Version finale corrigée - GÉNÉRATION DE RECOMMANDATIONS"""
    
    print("="*60)
    print("🎯 GÉNÉRATION DE RECOMMANDATIONS")
    print("="*60)
    
    try:
        # 1. Connexion SQL Server
        print("🔌 Connexion à la base de données...")
        conn = pyodbc.connect(
            "DRIVER={ODBC Driver 17 for SQL Server};"
            "SERVER=LAPTOP-U9RA24F8\\MYSQLSERVER;"
            "DATABASE=JobsDB;"
            "Trusted_Connection=yes;"
        )
        cursor = conn.cursor()
        print("✅ Connecté à SQL Server")
        
        # 2. Charger les index FAISS
        print("\n📥 Chargement des index FAISS...")
        faiss_path = os.getenv("FAISS_PATH")
        
        job_index_path = os.path.join(faiss_path, "jobs.index")
        cand_index_path = os.path.join(faiss_path, "candidates.index")
        
        # Vérifier l'existence des fichiers
        if not os.path.exists(job_index_path):
            print(f"❌ Fichier non trouvé: {job_index_path}")
            return
        if not os.path.exists(cand_index_path):
            print(f"❌ Fichier non trouvé: {cand_index_path}")
            return
        
        job_index = faiss.read_index(job_index_path)
        cand_index = faiss.read_index(cand_index_path)
        
        print(f"✅ Données chargées:")
        print(f"   • Jobs: {job_index.ntotal}")
        print(f"   • Candidats: {cand_index.ntotal}")
        
        # 3. Récupérer les IDs (convertir en int Python)
        print("\n🔢 Extraction des IDs...")
        
        # Récupérer les IDs depuis FAISS
        job_ids_faiss = faiss.vector_to_array(job_index.id_map)
        cand_ids_faiss = faiss.vector_to_array(cand_index.id_map)
        
        # Convertir en liste d'int Python
        job_ids = [int(id_) for id_ in job_ids_faiss]
        cand_ids = [int(id_) for id_ in cand_ids_faiss]
        
        print(f"   • IDs Jobs (5 premiers): {job_ids[:5]}...")
        print(f"   • IDs Candidats: {cand_ids}")
        
        # 4. Pour chaque candidat
        total_inserted = 0
        
        for cand_id in cand_ids:
            print(f"\n👤 Traitement du candidat {cand_id}...")
            
            # Vérifier si le candidat existe dans la base
            cursor.execute("SELECT candidate_id FROM dbo.Candidats WHERE candidate_id = ?", cand_id)
            if not cursor.fetchone():
                print(f"   ⚠️  Candidat {cand_id} non trouvé dans la base, ignoré")
                continue
            
            # Récupérer les paires existantes pour ce candidat
            # IMPORTANT: Convertir cand_id en int Python
            cursor.execute("SELECT job_id FROM dbo.Recommendations WHERE candidate_id = ?", int(cand_id))
            existing_jobs = {int(row[0]) for row in cursor.fetchall()}
            
            print(f"   • {len(existing_jobs)} recommandations déjà existantes")
            
            # Créer un vecteur requête (simple vecteur normalisé)
            dim = job_index.d
            query = np.ones((1, dim), dtype='float32')
            # Normaliser le vecteur
            norm = np.linalg.norm(query)
            if norm > 0:
                query = query / norm
            
            # Rechercher les jobs similaires
            k = min(20, job_index.ntotal)  # Top 20 maximum
            scores, indices = job_index.search(query, k)
            
            print(f"   • Recherche des {k} jobs les plus similaires...")
            
            # Insérer les nouvelles recommandations
            inserted = 0
            for i in range(k):
                idx = indices[0][i]
                if idx < 0 or idx >= len(job_ids):  # Index invalide
                    continue
                    
                job_id = job_ids[idx]
                score = float(scores[0][i]) * 100  # Convertir en pourcentage
                score = round(score, 3)   
                
                # Vérifier si cette recommandation existe déjà
                if job_id not in existing_jobs:
                    try:
                        cursor.execute("""
                            INSERT INTO dbo.Recommendations 
                            (candidate_id, job_id, similarity_score)
                            VALUES (?, ?, ?)
                        """, int(cand_id), int(job_id), score)
                        
                        inserted += 1
                        total_inserted += 1
                        
                        # Afficher les 5 premières insertions
                        if total_inserted <= 5:
                            print(f"      ✅ Job {job_id}: score={score:.4f}")
                            
                    except pyodbc.IntegrityError as e:
                        # Erreur de clé primaire (déjà existant)
                        pass
                    except Exception as e:
                        print(f"      ❌ Erreur job {job_id}: {str(e)[:50]}")
            
            print(f"   ✓ {inserted} nouvelles recommandations ajoutées")
        
        # 5. Commit et affichage des résultats
        conn.commit()
        
        print("\n" + "="*60)
        print("📊 RÉSULTATS FINAUX")
        print("="*60)
        print(f"✅ {total_inserted} nouvelles recommandations générées")
        
        # Compter le total dans la table
        cursor.execute("SELECT COUNT(*) FROM dbo.Recommendations")
        total_count = cursor.fetchone()[0]
        print(f"📈 Total recommandations dans la base: {total_count}")
        
        # Fermer les connexions
        cursor.close()
        conn.close()
        
        print("\n🎉 OPÉRATION TERMINÉE AVEC SUCCÈS !")
        
    except FileNotFoundError as e:
        print(f"\n❌ ERREUR: Fichier non trouvé - {e}")
    except pyodbc.Error as e:
        print(f"\n❌ ERREUR SQL: {e}")
    except Exception as e:
        print(f"\n❌ ERREUR INATTENDUE: {e}")
        import traceback
        traceback.print_exc()

# ================= EXÉCUTION =================
if __name__ == "__main__":
    main()