import os
import pandas as pd
import chromadb
from sentence_transformers import SentenceTransformer

print("=" * 60)
print("Building Medical Knowledge Base...")
print("=" * 60)

# ---------------------------------------------------
# Load CSV files
# ---------------------------------------------------

symptoms_df = pd.read_csv("dataset/dataset.csv")
description_df = pd.read_csv("dataset/symptom_Description.csv")
precaution_df = pd.read_csv("dataset/symptom_precaution.csv")

print(f"Symptoms Dataset     : {len(symptoms_df)} rows")
print(f"Description Dataset  : {len(description_df)} rows")
print(f"Precaution Dataset   : {len(precaution_df)} rows")

# ---------------------------------------------------
# Rename columns
# ---------------------------------------------------

description_df.columns = ["Disease", "Description"]

precaution_df.columns = [
    "Disease",
    "Precaution_1",
    "Precaution_2",
    "Precaution_3",
    "Precaution_4"
]

# ---------------------------------------------------
# Remove duplicate diseases
# ---------------------------------------------------

symptoms_df = symptoms_df.drop_duplicates(subset="Disease")

# ---------------------------------------------------
# Merge datasets
# ---------------------------------------------------

merged_df = symptoms_df.merge(description_df, on="Disease", how="left")
merged_df = merged_df.merge(precaution_df, on="Disease", how="left")

print(f"\nTotal Diseases: {len(merged_df)}")

# ---------------------------------------------------
# Load Embedding Model
# ---------------------------------------------------

print("\nLoading Embedding Model...")

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

print("Embedding Model Loaded!")

# ---------------------------------------------------
# Create ChromaDB
# ---------------------------------------------------

client = chromadb.PersistentClient(path="chroma_db")

collection_name = "medical_knowledge"

# Delete existing collection if present
try:
    client.delete_collection(collection_name)
except:
    pass

collection = client.create_collection(collection_name)

print("Created Chroma Collection")

# ---------------------------------------------------
# Create one document per disease
# ---------------------------------------------------

for index, row in merged_df.iterrows():

    disease = row["Disease"]

    symptoms = []

    for i in range(1, 18):

        col = f"Symptom_{i}"

        if col in row and pd.notna(row[col]):

            symptoms.append(
                str(row[col]).replace("_", " ")
            )

    description = ""

    if pd.notna(row["Description"]):
        description = row["Description"]

    precautions = []

    for i in range(1, 5):

        col = f"Precaution_{i}"

        if col in row and pd.notna(row[col]):

            precautions.append(str(row[col]))

    document = f"""
Disease:
{disease}

Description:
{description}

Symptoms:
{", ".join(symptoms)}

Precautions:
{chr(10).join("- " + p for p in precautions)}
"""

    embedding = embedding_model.encode(document).tolist()

    collection.add(
        ids=[str(index)],
        documents=[document],
        embeddings=[embedding],
        metadatas=[
            {
                "disease": disease
            }
        ]
    )

    print(f"Stored -> {disease}")

print("\n" + "=" * 60)
print("Knowledge Base Created Successfully!")
print("=" * 60)
print(f"Documents Stored : {collection.count()}")