import requests
from bs4 import BeautifulSoup
import time
import json
from datetime import datetime
import logging
import re
# ---------------------- ENV ----------------------
import os
from dotenv import load_dotenv

# # Charger le .env
# load_dotenv()
# DATA_PATH = os.getenv("DATA_PATH", ".")
# LOGS_PATH = os.getenv("LOGS", ".")

# os.makedirs(DATA_PATH, exist_ok=True)

# # Chemin du fichier log
# log_file = os.path.join(LOGS_PATH, "rekrute_scraper.log")

# # ---------------------- Logging ----------------------
# logger = logging.getLogger("rekrute_scraper")
# logger.setLevel(logging.INFO)

# # 1️⃣ Console Handler
# console_handler = logging.StreamHandler()
# console_handler.setLevel(logging.INFO)
# console_format = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
# console_handler.setFormatter(console_format)

# # 2️⃣ File Handler
# file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
# file_handler.setLevel(logging.INFO)
# file_format = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
# file_handler.setFormatter(file_format)

# # Ajouter les handlers au logger
# logger.addHandler(console_handler)
# logger.addHandler(file_handler)

# logger.info("⚡ Logging initialisé, les logs seront écrits dans le fichier et affichés à l'écran")

# # ---------------------- Config ----------------------
# BASE_URL = "https://www.rekrute.com"
# HEADERS = {"User-Agent": "Mozilla/5.0"}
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

# # ---------------------- Extraction des liens ----------------------
# def extract_job_links(keyword):
#     jobs = []
#     page = 1
#     while True:
#         url = f"{BASE_URL}/offres.html?st=d&keywordNew=1&jobLocation=RK&keyword={keyword.replace(' ', '+')}&p={page}"
#         logger.info(f"📄 Page {page} → {url}")

#         r = requests.get(url, headers=HEADERS, timeout=15)
#         if r.status_code != 200:
#             logger.warning(f"Erreur HTTP {r.status_code}")
#             break

#         soup = BeautifulSoup(r.text, "html.parser")
#         page_jobs = []

#         for li in soup.find_all("li", class_="post-id"):
#             title_tag = li.find("a", class_="titreJob")
#             if not title_tag:
#                 continue
#             page_jobs.append({
#                 "post_id": li.get("id"),
#                 "title": title_tag.get_text(strip=True),
#                 "url": BASE_URL + title_tag["href"]
#             })

#         if not page_jobs:
#             break

#         jobs.extend(page_jobs)
#         page += 1
#         time.sleep(1)

#     logger.info(f"✅ {len(jobs)} offres trouvées pour '{keyword}'")
#     return jobs

# # ---------------------- Nettoyage du texte ----------------------
# def clean_text(text):
#     """Nettoie et normalise le texte"""
#     if not text:
#         return ""
#     # Supprime les espaces multiples, retours à la ligne, etc.
#     text = re.sub(r'\s+', ' ', text)
#     text = text.strip()
#     return text

# # ---------------------- Extraction structurée des sections ----------------------
# def extract_structured_sections(soup):
#     """
#     Extrait les sections importantes basées sur la structure HTML spécifique de Rekrute
#     """
#     sections = {
#         "entreprise": "",
#         "poste_description": "",
#         "missions": [],
#         "profil_recherche": {"qualifications": [], "avantages": []},
#         "adresse": "",
#         "soft_skills": []
#     }
    
#     # 1. EXTRACTION DE LA SECTION ENTREPRISE
#     entreprise_bloc = soup.find("div", id="recruiterDescription")
#     if entreprise_bloc:
#         # Retire le titre h2
#         h2 = entreprise_bloc.find("h2")
#         if h2:
#             h2.extract()
#         sections["entreprise"] = clean_text(entreprise_bloc.get_text())
    
#     # 2. EXTRACTION DE LA SECTION POSTE
#     poste_bloc = None
#     for bloc in soup.find_all("div", class_="col-md-12 blc"):
#         h2 = bloc.find("h2")
#         if h2 and "Poste" in h2.get_text():
#             poste_bloc = bloc
#             break
    
#     if poste_bloc:
#         # Extrait la description générale
#         description_parts = []
#         current = poste_bloc.h2.next_sibling if poste_bloc.h2 else None
#         while current and not (hasattr(current, 'name') and current.name in ['h2', 'h3', 'strong']):
#             if hasattr(current, 'get_text'):
#                 text = clean_text(current.get_text())
#                 if text:
#                     description_parts.append(text)
#             current = current.next_sibling
        
#         sections["poste_description"] = " ".join(description_parts)
        
#         # Extrait les missions (ul après un strong "Missions")
#         for strong in poste_bloc.find_all("strong"):
#             if "Missions" in strong.get_text():
#                 ul_mission = strong.find_next("ul")
#                 if ul_mission:
#                     for li in ul_mission.find_all("li"):
#                         mission_text = clean_text(li.get_text())
#                         if mission_text:
#                             sections["missions"].append(mission_text)
    
#     # 3. EXTRACTION DU PROFIL RECHERCHE
#     profil_bloc = None
#     for bloc in soup.find_all("div", class_="col-md-12 blc"):
#         h2 = bloc.find("h2")
#         if h2 and "Profil recherché" in h2.get_text():
#             profil_bloc = bloc
#             break
    
#     if profil_bloc:
#         # Extrait les qualifications
#         qualifications_found = False
#         for strong in profil_bloc.find_all("strong"):
#             strong_text = strong.get_text().lower()
#             if "qualifications" in strong_text:
#                 qualifications_found = True
#                 ul_qualif = strong.find_next("ul")
#                 if ul_qualif:
#                     for li in ul_qualif.find_all("li"):
#                         qualif_text = clean_text(li.get_text())
#                         if qualif_text:
#                             sections["profil_recherche"]["qualifications"].append(qualif_text)
        
#         # Si pas trouvé par strong, prendre le premier ul
#         if not qualifications_found:
#             first_ul = profil_bloc.find("ul")
#             if first_ul:
#                 for li in first_ul.find_all("li"):
#                     qualif_text = clean_text(li.get_text())
#                     if qualif_text:
#                         sections["profil_recherche"]["qualifications"].append(qualif_text)
        
#         # Extrait les avantages
#         for strong in profil_bloc.find_all("strong"):
#             strong_text = strong.get_text().lower()
#             if "what we offer" in strong_text or "avantages" in strong_text or "nous offrons" in strong_text:
#                 ul_avantages = strong.find_next("ul")
#                 if ul_avantages:
#                     for li in ul_avantages.find_all("li"):
#                         avantage_text = clean_text(li.get_text())
#                         if avantage_text:
#                             sections["profil_recherche"]["avantages"].append(avantage_text)
    
#     # 4. EXTRACTION DE L'ADRESSE
#     adresse_bloc = soup.find("span", id="address")
#     if adresse_bloc:
#         sections["adresse"] = clean_text(adresse_bloc.get_text())
    
#     # 6. EXTRACTION DES SOFT SKILLS (dans la première section)
#     first_skills_bloc = soup.find("div", class_="col-md-12 blc", style="margin-bottom: 20px;")
#     if first_skills_bloc:
#         spans = first_skills_bloc.find_all("span", class_="tagSkills")
#         for span in spans:
#             skill = clean_text(span.get_text())
#             if skill:
#                 sections["soft_skills"].append(skill)
    
#     return sections

# # ---------------------- Extraction des compétences techniques ----------------------
# def extract_technical_skills(soup):
#     """
#     Extrait spécifiquement les compétences techniques mentionnées
#     """
#     skills_keywords = [
#         "python", "java", "sql", "r", "machine learning", "deep learning",
#         "statistics", "big data", "spark", "hadoop", "tensorflow", "pytorch",
#         "scikit-learn", "power bi", "tableau", "aws", "azure", "docker", "kubernetes",
#         "scala", "nosql", "mongodb", "postgresql", "mysql", "excel", "vba",
#         "c++", "c#", "javascript", "node.js", "react", "angular", "vue",
#         "git", "linux", "unix", "bash", "rest api", "api", "mlops", "apache"
#     ]
    
#     found_skills = set()
#     all_text = soup.get_text().lower()
    
#     for skill in skills_keywords:
#         if re.search(r'\b' + re.escape(skill) + r'\b', all_text):
#             found_skills.add(skill.capitalize())
    
#     return list(found_skills)

# # ---------------------- Extraction améliorée des détails ----------------------
# def extract_job_details(job):
#     logger.info(f"📑 Extraction → {job['title']}")
#     r = requests.get(job["url"], headers=HEADERS, timeout=15)
#     if r.status_code != 200:
#         logger.warning(f"Impossible d'accéder à {job['url']}")
#         return None

#     soup = BeautifulSoup(r.text, "html.parser")
    
#     # Infos principales
#     experience = region = education = contract_type = work_mode = None
#     for ul in soup.find_all("ul", class_="featureInfo"):
#         for li in ul.find_all("li"):
#             title = (li.get("title") or "").lower()
#             text = li.get_text(" ", strip=True)
#             if "expérience" in title:
#                 experience = text
#             elif "région" in title:
#                 region = text
#             elif "niveau d'étude" in title:
#                 education = text
#             elif "type de contrat" in title:
#                 contract_type = text
#             elif "télétravail" in title:
#                 work_mode = text

#     address_tag = soup.find("span", id="address")
#     address = address_tag.get_text(strip=True) if address_tag else None

#     # 🔥 EXTRACTION DES SECTIONS STRUCTURÉES
#     sections = extract_structured_sections(soup)
    
#     # 🔥 EXTRACTION DES COMPÉTENCES TECHNIQUES
#     technical_skills = extract_technical_skills(soup)
    
#     # Récupération de la date de publication
#     published_date = None
#     for span in soup.find_all("span", class_="newjob"):
#         text = span.get_text()
#         if "Publiée il y a" in text:
#             published_date = text.split("Publiée il y a")[1].split("sur")[0].strip()
    
#     # Récupération du secteur
#     secteur = None
#     h2italic = soup.find("h2", class_="h2italic")
#     if h2italic:
#         secteur = clean_text(h2italic.get_text())

#     return {
#         **job,
#         "experience": clean_text(experience) if experience else None,
#         "region": clean_text(region) if region else None,
#         "education": clean_text(education) if education else None,
#         "contract_type": clean_text(contract_type) if contract_type else None,
#         "work_mode": clean_text(work_mode) if work_mode else None,
#         "address": clean_text(address) if address else None,
#         "secteur": secteur,
#         "date_publication": published_date,
#         # Sections structurées
#         "entreprise": sections["entreprise"],
#         "poste_description": sections["poste_description"],
#         "missions": sections["missions"],
#         "profil_recherche": sections["profil_recherche"],
#         "adresse_siege": sections["adresse"],
#         "soft_skills": sections["soft_skills"],
#         "technical_skills": technical_skills,
#         "scraped_at": datetime.now().isoformat()
#     }

# def run_scraper():
#     results = []
#     seen = set()
#     checkpoint_file = os.path.join(DATA_PATH, "rekrute_extraction_checkpoint.json")

#     # 🔹 Charger le checkpoint s'il existe
#     try:
#         with open(checkpoint_file, "r", encoding="utf-8") as f:
#             results = json.load(f)
#             seen = {job["post_id"] for job in results}
#             logger.info(f"⚡ Chargé {len(results)} offres depuis le checkpoint")
#     except FileNotFoundError:
#         logger.info("⚡ Aucun checkpoint trouvé, démarrage depuis zéro")

#     for kw in KEYWORDS:
#         jobs = extract_job_links(kw)
#         for job in jobs:
#             if job["post_id"] in seen:
#                 continue

#             try:
#                 details = extract_job_details(job)
#                 if details:
#                     results.append(details)
#                     seen.add(job["post_id"])

#                     # 🔹 Sauvegarde immédiate après chaque extraction
#                     with open(checkpoint_file, "w", encoding="utf-8") as f:
#                         json.dump(results, f, ensure_ascii=False, indent=2)

#                     # 🔹 Logs
#                     logger.info(f"✅ Offre extraite: {details['title']} (Checkpoint sauvegardé)")
#                     logger.info(f"   Missions: {len(details['missions'])} items")
#                     logger.info(f"   Qualifications: {len(details['profil_recherche']['qualifications'])} items")
#                     logger.info(f"   Compétences tech: {len(details['technical_skills'])} items")

#                 time.sleep(0.5)
#             except Exception as e:
#                 logger.error(f"❌ Erreur lors de l'extraction de {job['title']}: {e}")
#                 continue

#     # 🔹 Nom final du fichier
#     timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#     final_file = os.path.join(DATA_PATH, f"rekrute_extraction.json")
#     with open(final_file, "w", encoding="utf-8") as f:
#         json.dump(results, f, ensure_ascii=False, indent=2)

#     logger.info(f"\n🎉 EXTRACTION TERMINÉE : {len(results)} offres sauvegardées dans {final_file}")

#     # 🔹 Supprimer le checkpoint si extraction complète réussie
#     if os.path.exists(checkpoint_file):
#         os.remove(checkpoint_file)
#         logger.info(f"⚡ Checkpoint final supprimé : {checkpoint_file}")

# # ---------------------- Fonction de test unitaire ----------------------
# def test_extraction_on_example():
#     """
#     Fonction pour tester l'extraction sur l'exemple HTML fourni
#     """
#     # Créer un BeautifulSoup à partir de l'exemple HTML
#     with open("exemple_rekrute.html", "w", encoding="utf-8") as f:
#         f.write(exemple_html)  # Vous devriez avoir l'HTML dans une variable
    
#     soup = BeautifulSoup(exemple_html, "html.parser")
    
#     # Tester l'extraction des sections
#     sections = extract_structured_sections(soup)
    
#     print("📋 TEST D'EXTRACTION:")
#     print(f"1. Entreprise: {sections['entreprise'][:100]}...")
#     print(f"2. Description poste: {sections['poste_description'][:100]}...")
#     print(f"3. Nombre de missions: {len(sections['missions'])}")
#     if sections['missions']:
#         print(f"   - {sections['missions'][0]}")
#     print(f"4. Nombre de qualifications: {len(sections['profil_recherche']['qualifications'])}")
#     if sections['profil_recherche']['qualifications']:
#         print(f"   - {sections['profil_recherche']['qualifications'][0]}")
#     print(f"5. Nombre d'avantages: {len(sections['profil_recherche']['avantages'])}")
#     if sections['profil_recherche']['avantages']:
#         print(f"   - {sections['profil_recherche']['avantages'][0]}")
#     print(f"7. Soft skills: {sections['soft_skills']}")

# ---------------------- MAIN ----------------------
if __name__ == "__main__":
    # Pour tester avec l'exemple HTML fourni
    # test_extraction_on_example()
    
    # Pour lancer le scraper complet
    # run_scraper()
    print("T1")