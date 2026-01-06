from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from airflow.utils.timezone import days_ago
import os
from dotenv import load_dotenv
import subprocess

# Charger les variables .env
load_dotenv(dotenv_path="C:\\Users\\AFKIR\\OneDrive\\Bureau\\veille_scientifique\\jobIntelligent\\.env")
EXTRACTION_PATH = os.getenv("EXTRACTION_PATH")
TRANSFORM_PATH = os.getenv("TRANSFORM_PATH")
LOAD_PATH = os.getenv("LOAD_PATH")
LOGS_PATH = os.getenv("LOGS")

default_args = {
    'owner': 'Nada',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1
}

dag = DAG(
    'job_etl_pipeline',
    default_args=default_args,
    description='Pipeline ETL pour les jobs',
    schedule_interval='@daily',
    start_date=days_ago(1),
    catchup=False,
    tags=['ETL', 'Jobs']
)

def run_script(script_path, log_file):
    with open(log_file, "a") as log:
        result = subprocess.run(
            ["python", script_path],
            stdout=log,
            stderr=log,
            shell=True
        )
    if result.returncode != 0:
        raise Exception(f"Le script {script_path} a échoué. Voir {log_file} pour détails.")

# Définition des tâches
t1 = PythonOperator(task_id="extraction_rekrute", python_callable=lambda: run_script(os.path.join(EXTRACTION_PATH, "extraction_reKrute.py"), os.path.join(LOGS_PATH, "extraction_reKrute.log")), dag=dag)
t2 = PythonOperator(task_id="extraction_indeed", python_callable=lambda: run_script(os.path.join(EXTRACTION_PATH, "extraction_Indeed.py"), os.path.join(LOGS_PATH, "extraction_Indeed.log")), dag=dag)
t3 = PythonOperator(task_id="extraction_indeed_2", python_callable=lambda: run_script(os.path.join(EXTRACTION_PATH, "extraction_Indeed_2.py"), os.path.join(LOGS_PATH, "extraction_Indeed_2.log")), dag=dag)
t4 = PythonOperator(task_id="uniformiser", python_callable=lambda: run_script(os.path.join(TRANSFORM_PATH, "uniformiser.py"), os.path.join(LOGS_PATH, "uniformiser.log")), dag=dag)
t5 = PythonOperator(task_id="cleaning", python_callable=lambda: run_script(os.path.join(TRANSFORM_PATH, "cleaning.py"), os.path.join(LOGS_PATH, "cleaning.log")), dag=dag)
t6 = PythonOperator(task_id="load_data", python_callable=lambda: run_script(os.path.join(LOAD_PATH, "loading.py"), os.path.join(LOGS_PATH, "loading.log")), dag=dag)

# Orchestration
[t1, t2] >> t3 >> t4 >> t5 >> t6
