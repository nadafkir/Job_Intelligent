# import json 
# import os
# from dotenv import load_dotenv

# # Charger le .env
# load_dotenv()

# DATA_PATH = os.getenv("DATA_PATH")

# INDEED_FILE = os.path.join(DATA_PATH, "Indeed_extraction.json")
# REKRUTE_FILE = os.path.join(DATA_PATH, "rekrute_extraction.json")
# OUTPUT_FILE = os.path.join(DATA_PATH, "jobs_uniformised.json")


# def load_json(file_path):
#     if not os.path.exists(file_path):
#         return []
#     with open(file_path, "r", encoding="utf-8") as f:
#         return json.load(f)


# def concat_rekrute_lists(missions, qualifications, avantages):
#     parts = []

#     if missions:
#         parts.append("MISSIONS :\n- " + "\n- ".join(missions))
#     if qualifications:
#         parts.append("QUALIFICATIONS :\n- " + "\n- ".join(qualifications))
#     if avantages:
#         parts.append("AVANTAGES :\n- " + "\n- ".join(avantages))

#     return "\n\n".join(parts) if parts else None


# def transform_indeed(job):
#     # Correction ici : utiliser la clé correcte "job_description"
#     description = job.get("job_description") or ""

#     return {
#         "job_id": job.get("job_id"),
#         "link": job.get("link"),
#         "source": "Indeed",
#         "title": job.get("title"),
#         "company": job.get("company"),
#         "region": "Maroc",
#         "location": job.get("location"),
#         "work_mode": None,
#         "experience": None,
#         "formation": None,
#         "contract_type": None,
#         "publication_date": None,
#         "job_description": description,
#         "missions_qualification": None
#     }


# def transform_rekrute(job):
#     return {
#         "job_id": job.get("post_id"),
#         "link": job.get("url"),
#         "source": "Rekrute",
#         "title": job.get("title"),
#         "company": (job.get("entreprise") or "")[:20],
#         "region": job.get("region"),
#         "location": job.get("adresse_siege"),
#         "work_mode": job.get("work_mode"),
#         "experience": job.get("experience"),
#         "formation": job.get("education"),
#         "contract_type": job.get("contract_type"),
#         "publication_date": job.get("date_publication"),
#         "job_description": job.get("poste_description"),
#         "missions_qualification": concat_rekrute_lists(
#             job.get("missions"),
#             job.get("qualifications"),
#             job.get("avantages")
#         )
#     }


# def run_transformation():
#     indeed_jobs = load_json(INDEED_FILE)
#     rekrute_jobs = load_json(REKRUTE_FILE)

#     transformed_jobs = []

#     for job in indeed_jobs:
#         transformed_jobs.append(transform_indeed(job))

#     for job in rekrute_jobs:
#         transformed_jobs.append(transform_rekrute(job))

#     with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
#         json.dump(transformed_jobs, f, ensure_ascii=False, indent=4)

#     print(f"✅ Transformation terminée : {len(transformed_jobs)} offres sauvegardées")
#     print(f"📂 Fichier généré : {OUTPUT_FILE}")


if __name__ == "__main__":
        print("T4")
#     run_transformation()
