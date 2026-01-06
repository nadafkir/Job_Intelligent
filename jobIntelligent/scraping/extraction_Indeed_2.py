# import undetected_chromedriver as uc
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from dotenv import load_dotenv
# import json
# import time
# import random
# import os

# # ================= CONFIG =================
# load_dotenv()
# DATA_PATH = os.getenv("DATA_PATH", "./data")
# os.makedirs(DATA_PATH, exist_ok=True)

# INPUT_FILE = os.path.join(DATA_PATH, "Indeed_extraction_middle.json")
# OUTPUT_FILE = os.path.join(DATA_PATH, "Indeed_extraction.json")
# CHECKPOINT_FILE = os.path.join(DATA_PATH, "checkpoint.txt")

# # ================= FONCTIONS =================
# def charger_donnees():
#     with open(INPUT_FILE, "r", encoding="utf-8") as f:
#         return json.load(f)

# def sauvegarder_donnees(data):
#     temp_file = OUTPUT_FILE + ".tmp"
#     with open(temp_file, "w", encoding="utf-8") as f:
#         json.dump(data, f, ensure_ascii=False, indent=4)
    
#     if os.path.exists(OUTPUT_FILE):
#         os.remove(OUTPUT_FILE)
#     os.rename(temp_file, OUTPUT_FILE)
#     print(f"✅ Données sauvegardées: {OUTPUT_FILE}")

# def sauvegarder_checkpoint(index):
#     with open(CHECKPOINT_FILE, "w", encoding="utf-8") as f:
#         f.write(str(index))

# def charger_checkpoint():
#     if os.path.exists(CHECKPOINT_FILE):
#         with open(CHECKPOINT_FILE, "r", encoding="utf-8") as f:
#             return int(f.read().strip())
#     return 0

# def extraire_description(driver, wait, link):
#     try:
#         driver.get(link)
#         time.sleep(random.uniform(2, 4))
        
#         # Essayer plusieurs sélecteurs
#         try:
#             element = wait.until(EC.presence_of_element_located((By.ID, "jobDescriptionText")))
#             return element.text.strip()
#         except:
#             pass
        
#         try:
#             element = driver.find_element(By.CLASS_NAME, "jobsearch-JobComponent-description")
#             return element.text.strip()
#         except:
#             pass
        
#         return None
#     except Exception:
#         return None

# # ================= MAIN =================
# def main():
#     print("🚀 Enrichissement des descriptions Indeed")
    
#     # Vérifier le fichier source
#     if not os.path.exists(INPUT_FILE):
#         print(f"❌ Fichier non trouvé: {INPUT_FILE}")
#         return
    
#     # Charger données
#     jobs = charger_donnees()
#     print(f"📊 {len(jobs)} offres à traiter")
    
#     # Checkpoint
#     debut = charger_checkpoint()
#     if debut > 0:
#         print(f"🔄 Reprise à partir de l'offre {debut+1}")
    
#     # Initialiser navigateur
#     chrome_options = uc.ChromeOptions()
#     chrome_options.add_argument("--disable-blink-features=AutomationControlled")
#     chrome_options.add_argument("--window-size=1920,1080")
    
#     driver = uc.Chrome(options=chrome_options)
#     wait = WebDriverWait(driver, 10)
    
#     try:
#         for i in range(debut, len(jobs)):
#             job = jobs[i]
            
#             # Vérifier si déjà traité
#             if job.get("job_description"):
#                 continue
            
#             print(f"\n[{i+1}/{len(jobs)}] {job.get('title', 'N/A')[:50]}...")
            
#             # Extraire description
#             description = extraire_description(driver, wait, job["link"])
#             job["job_description"] = description if description else None
            
#             # Sauvegarde toutes les 5 offres
#             if (i + 1) % 5 == 0:
#                 sauvegarder_donnees(jobs)
#                 sauvegarder_checkpoint(i + 1)
#                 print(f"💾 Sauvegardé ({i+1}/{len(jobs)})")
            
#             # Pause
#             if i < len(jobs) - 1:
#                 time.sleep(random.uniform(3, 6))
    
#     except KeyboardInterrupt:
#         print("\n⏹️  Interruption - Sauvegarde...")
    
#     except Exception as e:
#         print(f"❌ Erreur: {e}")
    
#     finally:
#         # Sauvegarde finale
#         sauvegarder_donnees(jobs)
        
#         # Nettoyer checkpoint
#         if os.path.exists(CHECKPOINT_FILE):
#             os.remove(CHECKPOINT_FILE)
        
#         # Fermer navigateur
#         driver.quit()
        
#         print(f"\n🎯 Terminé ! Fichier: {OUTPUT_FILE}")

# # ================= EXÉCUTION =================
if __name__ == "__main__":
        print("T3")
#     main()