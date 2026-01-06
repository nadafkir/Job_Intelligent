import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains

from urllib.parse import quote_plus
from dotenv import load_dotenv
from datetime import datetime

import time
import random
import json
import os
import logging

# # =====================================================
# # ENV + LOGGING
# # =====================================================
# load_dotenv()

# DATA_PATH = os.getenv("DATA_PATH")
# LOGS_PATH = os.getenv("LOGS_PATH", os.path.join(os.path.dirname(DATA_PATH), "logs"))

# # Créer les dossiers s'ils n'existent pas
# os.makedirs(DATA_PATH, exist_ok=True)
# os.makedirs(LOGS_PATH, exist_ok=True)

# # Configuration du logging
# log_file = os.path.join(LOGS_PATH, "indeed_scraping.log")

# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s | %(levelname)s | %(message)s",
#     handlers=[
#         logging.FileHandler(log_file, encoding="utf-8", mode='a'),
#         logging.StreamHandler()
#     ]
# )

# logger = logging.getLogger(__name__)

# # =====================================================
# # CONFIG CHROME (ANTI-BOT)
# # =====================================================
# chrome_options = uc.ChromeOptions()
# chrome_options.add_argument("--disable-blink-features=AutomationControlled")
# chrome_options.add_argument("--window-size=1920,1080")
# chrome_options.add_argument("--lang=fr-FR")
# chrome_options.add_argument("--no-sandbox")
# chrome_options.add_argument("--disable-gpu")

# driver = uc.Chrome(options=chrome_options)
# wait = WebDriverWait(driver, 15)
# actions = ActionChains(driver)

# # =====================================================
# # KEYWORDS (LISTE UNIQUE)
# # =====================================================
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

# # =====================================================
# # SCRAPER INDEED
# # =====================================================
# def scrape(keyword, days=7, max_pages=2):
#     jobs = []
#     keyword_encoded = quote_plus(keyword)

#     for page in range(max_pages):
#         start = page * 10
#         url = f"https://ma.indeed.com/jobs?q={keyword_encoded}&fromage={days}&start={start}"

#         logger.info(f"Scraping : {url}")
#         driver.get(url)

#         time.sleep(random.uniform(2, 4))
#         actions.move_by_offset(
#             random.randint(5, 30),
#             random.randint(5, 30)
#         ).perform()

#         try:
#             wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "a[data-jk]")))
#         except:
#             logger.warning("Page protégée ou aucun résultat.")
#             continue

#         offers = driver.find_elements(By.CSS_SELECTOR, "a[data-jk]")

#         for offer in offers:
#             job_id = offer.get_attribute("data-jk")
#             if not job_id:
#                 continue

#             # TITLE
#             try:
#                 title = offer.find_element(By.CSS_SELECTOR, 'span[id^="jobTitle-"]').text.strip()
#             except:
#                 title = None

#             # PARENT
#             try:
#                 parent = offer.find_element(
#                     By.XPATH, "./ancestor::div[contains(@class,'job_seen_beacon')]"
#                 )
#             except:
#                 parent = None

#             # COMPANY
#             try:
#                 company = parent.find_element(
#                     By.CSS_SELECTOR, '[data-testid="company-name"]'
#                 ).text.strip()
#             except:
#                 company = None

#             # LOCATION
#             try:
#                 location = parent.find_element(
#                     By.CSS_SELECTOR, '[data-testid="text-location"]'
#                 ).text.strip()
#             except:
#                 location = None

#             jobs.append({
#                 "job_id": job_id,
#                 "title": title,
#                 "company": company,
#                 "location": location,
#                 "link": f"https://ma.indeed.com/viewjob?jk={job_id}",
#                 "source": "indeed",
#                 "scraped_at": datetime.now().isoformat()
#             })

#     return jobs

# # =====================================================
# # SAVE RESULTS
# # =====================================================
# def save_results(results):
#     timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#     final_file = os.path.join(DATA_PATH, f"indeed_extraction_middle.json")

#     with open(final_file, "w", encoding="utf-8") as f:
#         json.dump(results, f, indent=4, ensure_ascii=False)

#     logger.info(f"Fichier sauvegardé : {final_file}")

# # =====================================================
# # MAIN PIPELINE
# # =====================================================
# def run_extraction():
#     # Ajouter un header au log
#     logger.info("=" * 70)
#     logger.info(f"📅 EXTRACTION INDEED - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
#     logger.info("=" * 70)
    
#     all_results = []
#     seen_ids = set()

#     for keyword in KEYWORDS:
#         logger.info(f"Mot-clé : {keyword}")

#         try:
#             jobs = scrape(keyword)

#             for job in jobs:
#                 if job["job_id"] not in seen_ids:
#                     all_results.append(job)
#                     seen_ids.add(job["job_id"])

#             logger.info(f"{len(jobs)} offres récupérées")

#         except Exception as e:
#             logger.error(f"Erreur pour '{keyword}' : {e}")

#         time.sleep(3)

#     save_results(all_results)
    
#     # Statistiques finales
#     logger.info("=" * 70)
#     logger.info("📊 STATISTIQUES DE L'EXTRACTION")
#     logger.info(f"   • Offres uniques récupérées : {len(all_results)}")
#     logger.info(f"   • Fichier de sortie : {os.path.join(DATA_PATH, 'indeed_extraction_middle.json')}")
#     logger.info(f"   • Fichier log : {log_file}")
#     logger.info("=" * 70)
    
#     logger.info("Extraction terminée avec succès")

# # =====================================================
# # EXECUTION
# # =====================================================
if __name__ == "__main__":
     print("T2")
#     try:
#         run_extraction()
#     except Exception as e:
#         logger.error(f"Erreur critique : {e}")
#     finally:
#         driver.quit()