import pandas as pd
import os

# -----------------------------
# Load datasets
# -----------------------------

symptoms_df = pd.read_csv("dataset/dataset.csv")
description_df = pd.read_csv("dataset/symptom_Description.csv")
precaution_df = pd.read_csv("dataset/symptom_precaution.csv")

# -----------------------------
# Rename columns for consistency
# -----------------------------

description_df.columns = ["Disease", "Description"]
precaution_df.columns = [
    "Disease",
    "Precaution_1",
    "Precaution_2",
    "Precaution_3",
    "Precaution_4"
]

# -----------------------------
# Merge description and precautions
# -----------------------------

merged_df = symptoms_df.merge(description_df, on="Disease", how="left")
merged_df = merged_df.merge(precaution_df, on="Disease", how="left")

# -----------------------------
# Create knowledge folder
# -----------------------------

os.makedirs("knowledge", exist_ok=True)

# -----------------------------
# Create one document per disease
# -----------------------------

created = set()

for _, row in merged_df.iterrows():

    disease = row["Disease"]

    # Avoid duplicate disease files
    if disease in created:
        continue

    created.add(disease)

    symptoms = []

    for i in range(1, 18):

        col = f"Symptom_{i}"

        if col in row:

            value = row[col]

            if pd.notna(value):

                symptoms.append(value.replace("_", " "))

    description = ""

    if pd.notna(row["Description"]):

        description = row["Description"]

    precautions = []

    for i in range(1, 5):

        col = f"Precaution_{i}"

        if pd.notna(row[col]):

            precautions.append(row[col])

    document = f"""
Disease:
{disease}

Description:
{description}

Symptoms:
{", ".join(symptoms)}

Precautions:
"""

    for p in precautions:

        document += f"- {p}\n"

    filename = disease.replace(" ", "_").replace("/", "_")

    with open(f"knowledge/{filename}.txt", "w", encoding="utf-8") as f:

        f.write(document)

print("--------------------------------")
print("Knowledge Base Created Successfully!")
print(f"Total Diseases: {len(created)}")
print("--------------------------------")