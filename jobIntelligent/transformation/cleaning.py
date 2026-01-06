# import json
# import re
# import os
# import logging
# from datetime import datetime
# from pathlib import Path
# from dotenv import load_dotenv

# # Charger les variables d'environnement
# load_dotenv()
# DATA_PATH = os.getenv('DATA_PATH')
# PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# LOGS_PATH = os.path.join(PROJECT_ROOT, "logs")

# # Créer le dossier logs s'il n'existe pas
# os.makedirs(LOGS_PATH, exist_ok=True)

# # Liste des mots-clés IT pour détection
# IT_KEYWORDS = [
#     # Langages & Frameworks
#     "python", "javascript", "java", "sql", "typescript", "c#", "go", "rust",
#     "php", "ruby", "r", "scala", "kotlin", "swift",
    
#     # Web & Frontend
#     "react", "vue", "angular", "nextjs", "nuxt", "svelte",
#     "html", "css", "sass", "tailwind", "bootstrap",
#     "node", "express", "django", "flask", "spring", "laravel", "rails",
#     "fastapi", "graphql", "rest",
    
#     # Bases de données
#     "postgresql", "mysql", "mongodb", "redis", "cassandra", "elasticsearch",
#     "oracle", "sqlite", "dynamodb", "neo4j", "firebase",
#     "bigquery", "redshift", "snowflake", "hive",
    
#     # Cloud & DevOps
#     "aws", "azure", "gcp", "docker", "kubernetes", "k8s",
#     "terraform", "ansible", "jenkins", "gitlab", "github",
#     "ci", "cd", "devops", "sre",
    
#     # Data & AI/ML
#     "pandas", "numpy", "sklearn", "tensorflow", "pytorch",
#     "keras", "xgboost", "spark", "hadoop", "kafka",
#     "airflow", "mlflow", "kubeflow",
    
#     # ML Spécifique
#     "nlp", "cv", "computer_vision",
#     "bert", "gpt", "transformer", "llm", "rag", "openai",
#     "huggingface", "langchain", "llamaindex",
    
#     # Data Engineering
#     "etl", "elt", "warehouse", "datalake", "lakehouse",
#     "pyspark", "databricks", "presto", "trino", "flink",
#     "dbt", "looker", "tableau", "powerbi",
    
#     # Méthodologies
#     "agile", "scrum", "kanban", "tdd", "bdd",
#     "microservices", "serverless", "api",
    
#     # Outils généraux
#     "git", "linux", "bash", "vscode", "jupyter",
#     "docker", "postman", "figma", "jira", "confluence",
    
#     # Concepts
#     "oop", "functional", "design_patterns",
#     "testing", "security", "performance",
#     "monitoring", "logging", "observability",
    
#     # Big Data
#     "hdfs", "yarn", "mapreduce", "zeppelin",
#     "hbase", "cassandra", "zookeeper",
    
#     # Data Science
#     "statistics", "probability", "regression", "classification",
#     "clustering", "ensemble", "neural", "cnn", "rnn", "lstm",
#     "gan", "transfer_learning",
    
#     # Business Intelligence
#     "bi", "dashboard", "kpi", "metrics", "reporting",
#     "storytelling", "visualization",
    
#     # MLOps
#     "model", "deployment", "serving", "inference",
#     "pipeline", "orchestration", "monitoring",
    
#     # Vector & Embeddings
#     "vector", "embedding", "similarity", "faiss",
#     "pinecone", "weaviate", "qdrant",
    
#     # IoT & Edge
#     "iot", "edge", "raspberry", "arduino",
    
#     # Blockchain
#     "blockchain", "smart_contract", "web3",
    
#     # Mobile
#     "reactnative", "flutter", "android", "ios",
    
#     # Sécurité
#     "cybersecurity", "encryption", "oauth", "jwt",
    
#     # Conteneurs & Orchestration
#     "container", "pod", "service", "ingress",
#     "helm", "argo", "istio",
    
#     # Monitoring
#     "prometheus", "grafana", "elk", "splunk",
    
#     # Testing
#     "unittest", "pytest", "selenium", "cypress",
    
#     # Version Control
#     "git", "svn", "mercurial",
    
#     # IDE & Editors
#     "vscode", "pycharm", "intellij", "vim", "emacs",
    
#     # Documentation
#     "swagger", "openapi", "markdown",
    
#     # Collaboration
#     "slack", "teams", "zoom", "miro", "notion"
# ]

# # Liste des mots-clés de rôles pour détection dans job_description
# ROLE_KEYWORDS = [
#     # Data & Analytics (100% sans accents)
#     "data", "analytics", "analyste", "analysis", 
#     "business", "bi", "intelligence", "reporting",
    
#     # Data Science & AI
#     "science", "scientifique", "machine", "learning", "machine learning",
#     "ml", "ai", "artificielle", "intelligence", "deep learning",
#     "mining", "exploration", "statistics", "statistique",
    
#     # Engineering & Development
#     "engineer", "engineering", "ingenieur", "ingenierie",
#     "developer", "developpeur", "development", "developpement",
#     "software", "logiciel", "web", "frontend", "backend",
#     "fullstack", "full", "stack", "programmer", "programmeur",
    
#     # Cloud & DevOps
#     "cloud", "devops", "sre", "operations", "operationnel",

#     # Automatisation
#     "automation", "automatisation", "robotique",
    
#     # Spécialités
#     "backend", "frontend", "fullstack", "mobile", "web",
#     "embedded", "system", "systeme", "network", "reseau",
#     "security", "securite", "cyber", "database", "base",
#     "testing", "test", "qa", "quality", "qualite",
#     "architecture", "architecte", "design", "ux", "ui"
# ]

# # Configuration du logger
# def setup_logger():
#     """Configure et retourne un logger avec un fichier fixe"""
#     # Fichier log fixe
#     log_file = os.path.join(LOGS_PATH, "cleaning.log")
    
#     # Créer le logger
#     logger = logging.getLogger("job_cleaning")
#     logger.setLevel(logging.INFO)
    
#     # Éviter les handlers multiples
#     if logger.hasHandlers():
#         logger.handlers.clear()
    
#     # Handler pour fichier (mode append)
#     file_handler = logging.FileHandler(log_file, mode='a', encoding='utf-8')
#     file_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
#     file_handler.setFormatter(file_formatter)
    
#     # Handler pour console
#     console_handler = logging.StreamHandler()
#     console_formatter = logging.Formatter('%(message)s')
#     console_handler.setFormatter(console_formatter)
    
#     # Ajouter les handlers
#     logger.addHandler(file_handler)
#     logger.addHandler(console_handler)
    
#     return logger, log_file

# # Créer le logger
# logger, log_file = setup_logger()

# # Chemins des fichiers
# INPUT_FILE = os.path.join(DATA_PATH, "jobs_uniformised.json")
# OUTPUT_FILE = os.path.join(DATA_PATH, "jobs_uniformised.json")

# def add_separator():
#     """Ajoute un séparateur dans le log"""
#     separator = "\n" + "=" * 80 + "\n"
#     # Écrire directement dans le fichier pour le séparateur
#     with open(log_file, 'a', encoding='utf-8') as f:
#         f.write(separator)

# def log_session_header():
#     """Ajoute un en-tête pour la session"""
#     timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#     header = f"\n📅 SESSION DU {timestamp}\n"
#     logger.info(header)

# def clean_text(text):
#     """Nettoie le texte: lowercase, supprime caractères spéciaux, normalise"""
#     if not text:
#         return ""
    
#     # Convertir en lowercase
#     text = text.lower()
    
#     # Supprimer les accents (simplifié)
#     text = text.replace('é', 'e').replace('è', 'e').replace('ê', 'e')
#     text = text.replace('à', 'a').replace('â', 'a')
#     text = text.replace('î', 'i').replace('ï', 'i')
#     text = text.replace('ô', 'o').replace('ö', 'o')
#     text = text.replace('ù', 'u').replace('û', 'u').replace('ü', 'u')
#     text = text.replace('ç', 'c')
    
#     # Supprimer les caractères spéciaux mais garder certains caractères utiles
#     # Garder: lettres, chiffres, espaces, tirets, underscores, @ (pour emails)
#     text = re.sub(r'[^a-zA-Z0-9\s\-_@#+./]', ' ', text)
    
#     # Remplacer les multiples espaces par un seul
#     text = re.sub(r'\s+', ' ', text)
    
#     return text.strip()

# def detect_it_keywords(text):
#     """Détecte les mots-clés IT dans un texte"""
#     if not text:
#         return []
    
#     detected = []
#     text_lower = text.lower()
    
#     for keyword in IT_KEYWORDS:
#         # Échapper les caractères spéciaux dans le mot-clé pour la regex
#         escaped_keyword = re.escape(keyword.lower())
#         # Rechercher le mot-clé comme mot complet (avec limites de mot)
#         pattern = r'\b' + escaped_keyword + r'\b'
#         if re.search(pattern, text_lower):
#             detected.append(keyword)
    
#     return list(set(detected))  # Supprimer les doublons

# def detect_role_keywords(text):
#     """Détecte les mots-clés de rôles dans un texte"""
#     if not text:
#         return []
    
#     detected = []
#     text_lower = text.lower()
    
#     for keyword in ROLE_KEYWORDS:
#         # Pour les mots-clés multi-mots
#         if re.search(r'\b' + re.escape(keyword.lower()) + r'\b', text_lower):
#             detected.append(keyword)
    
#     return list(set(detected))

# def process_job(job):
#     """Traite une offre d'emploi"""
#     # lowercase pour tous les champs texte
#     for field in ['title', 'company', 'location', 'region', 'job_description', 'missions_qualification']:
#         if job.get(field):
#             job[field] = str(job[field]).lower()
    
#     # Détections uniquement pour Indeed
#     if job.get('source') == "Indeed":
#         loc = job.get('location', '').lower()
#         desc = job.get('job_description', '').lower()
        
#         # work_mode
#         if 'remote' in loc or 'à distance' in loc or 'remote' in desc or 'à distance' in desc:
#             job['work_mode'] = 'remote'
#         elif 'hybrid' in loc or 'hybride' in loc or 'hybrid' in desc or 'hybride' in desc:
#             job['work_mode'] = 'hybrid'
#         elif 'on-site' in loc or 'présentiel' in loc or 'on-site' in desc or 'présentiel' in desc:
#             job['work_mode'] = 'on-site'
#         else:
#             job['work_mode'] = None
        
#         # contract_type
#         desc = job.get('job_description', '').lower()
#         if 'stage' in desc or 'stagiaire' in desc:
#             job['contract_type'] = 'INTERN'
#         elif 'cdi' in desc:
#             job['contract_type'] = 'CDI'
#         elif 'cdd' in desc:
#             job['contract_type'] = 'CDD'
#         elif 'alternance' in desc:
#             job['contract_type'] = 'ALTERNANCE'
#         elif 'freelance' in desc:
#             job['contract_type'] = 'FREELANCE'
#         elif 'interim' in desc or 'intérim' in desc:
#             job['contract_type'] = 'INTERIM'
#         else:
#             job['contract_type'] = None
#     else:
#         job['work_mode'] = None
#         job['contract_type'] = None
    
#     # publication_date
#     if job.get('publication_date') and job.get('source') in ["Indeed", "Rekrute"]:
#         nums = re.findall(r'\d+', str(job['publication_date']))
#         job['publication_date'] = ''.join(nums) if nums else None
    
#     # missions_qualification - nettoyer et détecter les compétences IT
#     if job.get('job_description'):
#         # Nettoyer job_description
#         job['job_description'] = clean_text(job['job_description'])
        
#         # Détecter les rôles dans job_description
#         job['detected_roles'] = detect_role_keywords(job['job_description'])
        
#         # Extraire missions_qualification
#         desc = job['job_description'].replace('\n', ' ')
#         parts = [p for p in desc.split(' ') if 10 <= len(p) <= 148]
#         job['missions_qualification'] = ' '.join(parts) if parts else None
        
#         # Nettoyer missions_qualification
#         if job['missions_qualification']:
#             job['missions_qualification'] = clean_text(job['missions_qualification'])
            
#             # Détecter les compétences IT dans missions_qualification
#             job['detected_skills'] = detect_it_keywords(job['missions_qualification'])
#         else:
#             job['detected_skills'] = []
#     else:
#         job['detected_roles'] = []
#         job['detected_skills'] = []
    
#     # Nettoyer aussi le titre pour la recherche
#     if job.get('title'):
#         job['title'] = clean_text(job['title'])
    
#     # Normaliser espaces
#     for key in job:
#         if isinstance(job[key], str):
#             job[key] = re.sub(r'\s+', ' ', job[key]).strip()
    
#     return job

# def log_statistics(jobs, processed_jobs):
#     """Log les statistiques détaillées"""
#     # Header des statistiques
#     logger.info("\n📊 STATISTIQUES DU TRAITEMENT")
#     logger.info("-" * 50)
    
#     # Informations générales
#     initial_count = len(jobs)
#     filtered_jobs = processed_jobs
#     filtered_count = len(filtered_jobs)
    
#     logger.info(f"📈 INFORMATIONS GÉNÉRALES:")
#     logger.info(f"   • Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
#     logger.info(f"   • Offres initiales: {initial_count}")
#     logger.info(f"   • Offres après filtrage: {filtered_count}")
#     logger.info(f"   • Offres supprimées: {initial_count - filtered_count}")
    
#     # Répartition par source
#     logger.info(f"\n📍 RÉPARTITION PAR SOURCE:")
#     sources = {}
#     for job in filtered_jobs:
#         source = job.get('source', 'Inconnu')
#         sources[source] = sources.get(source, 0) + 1
    
#     for source, count in sources.items():
#         percentage = (count / filtered_count) * 100
#         logger.info(f"   • {source:10}: {count:4} ({percentage:5.1f}%)")
    
#     # Statistiques pour Indeed
#     indeed_jobs = [j for j in filtered_jobs if j.get('source') == "Indeed"]
#     if indeed_jobs:
#         logger.info(f"\n📌 STATISTIQUES INDEED ({len(indeed_jobs)} offres):")
        
#         # Work_mode
#         logger.info("📍 Work_mode:")
#         wm_stats = {'remote': 0, 'hybrid': 0, 'on-site': 0, 'null': 0}
#         for job in indeed_jobs:
#             wm = job.get('work_mode', 'null')
#             wm_stats[wm if wm in wm_stats else 'null'] += 1
        
#         for mode in ['remote', 'hybrid', 'on-site', 'null']:
#             count = wm_stats[mode]
#             pct = (count / len(indeed_jobs)) * 100
#             logger.info(f"   • {mode:10}: {count:4} ({pct:5.1f}%)")
        
#         # Contract_type
#         logger.info("\n📝 Contract_type:")
#         ct_stats = {}
#         for job in indeed_jobs:
#             ct = job.get('contract_type')
#             ct_label = ct if ct else 'null'
#             ct_stats[ct_label] = ct_stats.get(ct_label, 0) + 1
        
#         for ct in sorted(ct_stats.keys()):
#             count = ct_stats[ct]
#             pct = (count / len(indeed_jobs)) * 100
#             logger.info(f"   • {ct:12}: {count:4} ({pct:5.1f}%)")
    
#     # Statistiques pour toutes les offres
#     logger.info(f"\n📋 STATISTIQUES TOUTES SOURCES ({filtered_count} offres):")
#     logger.info("📍 Champs remplis:")
    
#     # Compter les champs remplis
#     fields_to_check = ['work_mode', 'contract_type', 'missions_qualification', 
#                        'publication_date', 'detected_skills', 'detected_roles']
    
#     for field in fields_to_check:
#         count = 0
#         for job in filtered_jobs:
#             if field in ['detected_skills', 'detected_roles']:
#                 # Pour les listes, vérifier qu'elles ne sont pas vides
#                 if job.get(field) and isinstance(job[field], list) and len(job[field]) > 0:
#                     count += 1
#             else:
#                 # Pour les autres champs, vérifier simplement s'ils existent
#                 if job.get(field):
#                     count += 1
        
#         pct = (count / filtered_count) * 100 if filtered_count > 0 else 0
#         field_name = field.replace('_', ' ').title()
#         logger.info(f"   • {field_name:20}: {count:4} ({pct:5.1f}%)")
    
#     # Top compétences détectées
#     logger.info(f"\n🏆 TOP 10 COMPÉTENCES DÉTECTÉES:")
#     skill_counts = {}
#     for job in filtered_jobs:
#         skills = job.get('detected_skills', [])
#         for skill in skills:
#             skill_counts[skill] = skill_counts.get(skill, 0) + 1
    
#     # Afficher les 10 compétences les plus fréquentes
#     top_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:10]
#     for skill, count in top_skills:
#         pct = (count / filtered_count) * 100 if filtered_count > 0 else 0
#         logger.info(f"   • {skill:20}: {count:4} ({pct:5.1f}%)")
    
#     # Top rôles détectés
#     logger.info(f"\n🎯 TOP 10 RÔLES DÉTECTÉS:")
#     role_counts = {}
#     for job in filtered_jobs:
#         roles = job.get('detected_roles', [])
#         for role in roles:
#             role_counts[role] = role_counts.get(role, 0) + 1
    
#     # Afficher les 10 rôles les plus fréquents
#     top_roles = sorted(role_counts.items(), key=lambda x: x[1], reverse=True)[:10]
#     for role, count in top_roles:
#         pct = (count / filtered_count) * 100 if filtered_count > 0 else 0
#         logger.info(f"   • {role:30}: {count:4} ({pct:5.1f}%)")
    
#     # Exemple d'offre traitée
#     if filtered_jobs:
#         sample = filtered_jobs[0]
#         logger.info(f"\n🔍 EXEMPLE D'OFFRE TRAITÉE:")
#         logger.info(f"   • ID: {sample.get('job_id', 'N/A')}")
#         logger.info(f"   • Source: {sample.get('source', 'N/A')}")
#         logger.info(f"   • Titre: {sample.get('title', 'N/A')}")
#         logger.info(f"   • Work_mode: {sample.get('work_mode', 'N/A')}")
#         logger.info(f"   • Contract_type: {sample.get('contract_type', 'N/A')}")
#         logger.info(f"   • Publication_date: {sample.get('publication_date', 'N/A')}")
        
#         # Afficher les compétences détectées
#         skills = sample.get('detected_skills', [])
#         if skills:
#             logger.info(f"   • Compétences détectées ({len(skills)}): {', '.join(skills[:5])}")
#             if len(skills) > 5:
#                 logger.info(f"      ... et {len(skills) - 5} autres")
        
#         # Afficher les rôles détectés
#         roles = sample.get('detected_roles', [])
#         if roles:
#             logger.info(f"   • Rôles détectés ({len(roles)}): {', '.join(roles)}")

# def main():
#     """Fonction principale"""
#     # Ajouter un séparateur et l'en-tête de session
#     add_separator()
#     log_session_header()
    
#     logger.info("🚀 DÉMARRAGE DU TRAITEMENT DES OFFRES")
#     logger.info(f"📁 Dossier des données: {DATA_PATH}")
#     logger.info(f"📁 Dossier des logs: {LOGS_PATH}")
#     logger.info(f"📄 Fichier d'entrée: {INPUT_FILE}")
#     logger.info(f"💾 Fichier de sortie: {OUTPUT_FILE}")
#     logger.info(f"📝 Fichier log: {log_file}")
    
#     # Info sur les listes de mots-clés
#     logger.info(f"\n🔍 CONFIGURATION DÉTECTION:")
#     logger.info(f"   • Mots-clés IT: {len(IT_KEYWORDS)} termes")
#     logger.info(f"   • Mots-clés rôles: {len(ROLE_KEYWORDS)} termes")
    
#     try:
#         # Charger les données
#         logger.info(f"\n📖 Chargement des données depuis {INPUT_FILE}...")
#         with open(INPUT_FILE, 'r', encoding='utf-8') as f:
#             jobs = json.load(f)
        
#         initial_count = len(jobs)
#         logger.info(f"✅ {initial_count} offres chargées")
        
#         # Filtrer les offres
#         logger.info(f"\n⚙️  FILTRAGE DES OFFRES...")
#         filtered_jobs = [j for j in jobs if j.get('title') and j.get('job_description')]
#         filtered_count = len(filtered_jobs)
        
#         logger.info(f"   • Avant filtrage: {initial_count} offres")
#         logger.info(f"   • Après filtrage: {filtered_count} offres")
#         logger.info(f"   • Offres supprimées: {initial_count - filtered_count}")
        
#         # Traiter les offres
#         logger.info(f"\n⚙️  TRAITEMENT DES OFFRES...")
#         processed_jobs = []
#         for i, job in enumerate(filtered_jobs, 1):
#             processed_job = process_job(job)
#             processed_jobs.append(processed_job)
            
#             # Log de progression
#             if i % 50 == 0 or i == filtered_count:
#                 logger.info(f"   • Traité {i}/{filtered_count} offres...")
        
#         logger.info(f"✅ {len(processed_jobs)} offres traitées")
        
#         # Sauvegarder les résultats
#         logger.info(f"\n💾 Sauvegarde des résultats dans {OUTPUT_FILE}...")
#         with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
#             json.dump(processed_jobs, f, ensure_ascii=False, indent=2)
        
#         logger.info(f"✅ Fichier sauvegardé avec succès")
        
#         # Log des statistiques
#         log_statistics(jobs, processed_jobs)
        
#         # Résumé final
#         logger.info(f"\n🎉 TRAITEMENT TERMINÉ AVEC SUCCÈS!")
#         logger.info(f"📁 Fichiers générés:")
#         logger.info(f"   • {OUTPUT_FILE}")
#         logger.info(f"   • Log ajouté à: {log_file}")
        
#         # Afficher l'emplacement du log
#         print(f"\n📝 Logs ajoutés dans: {log_file}")
        
#     except FileNotFoundError:
#         logger.error(f"❌ Fichier non trouvé: {INPUT_FILE}")
#         logger.error("Vérifiez que le fichier existe et que DATA_PATH est correct")
#     except json.JSONDecodeError as e:
#         logger.error(f"❌ Erreur de décodage JSON: {e}")
#         logger.error("Le fichier JSON est peut-être corrompu")
#     except Exception as e:
#         logger.error(f"❌ Erreur inattendue: {e}")
#         import traceback
#         logger.error(traceback.format_exc())

if __name__ == "__main__":
    print("T5")
#     main()