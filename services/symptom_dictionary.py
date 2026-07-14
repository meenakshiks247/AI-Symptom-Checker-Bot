import os
import pandas as pd

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DATASET_PATH = os.path.join(_BASE_DIR, "dataset", "dataset.csv")

df = pd.read_csv(dataset.csv)

SYMPTOM_SET = set()

symptom_columns = [
    col for col in df.columns
    if col.startswith("Symptom_")
]

for col in symptom_columns:
    for symptom in df[col].dropna():
        symptom = symptom.strip().lower()
        symptom = symptom.replace("_", " ")
        SYMPTOM_SET.add(symptom)

SYMPTOM_SET = sorted(SYMPTOM_SET)

print(f"Loaded {len(SYMPTOM_SET)} symptoms.")