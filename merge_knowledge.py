"""
Merges all files in knowledge/*.txt into a single dataset file.

Each knowledge/<Disease>.txt file looks like:

    Disease:
    <name>

    Description:
    <text>

    Symptoms:
    <comma separated>

    Precautions:
    - <p1>
    - <p2>
    ...

This script parses every file and writes two combined outputs:

  1. knowledge_merged.json  -> structured list, one entry per disease
  2. knowledge_merged.txt   -> all documents concatenated into one plain-text file

Run from the project root:
    python merge_knowledge.py
"""

import os
import re
import json

KNOWLEDGE_DIR = "knowledge"
JSON_OUTPUT = "knowledge_merged.json"
TXT_OUTPUT = "knowledge_merged.txt"


def parse_knowledge_file(text):
    """Parse a single knowledge txt file into a dict."""

    def section(name, stop_names):
        # Grab everything after "Name:" up to the next known section header
        stop_pattern = "|".join(stop_names)
        pattern = rf"{name}:\s*(.*?)(?=(?:{stop_pattern}):|\Z)"
        match = re.search(pattern, text, re.DOTALL)
        return match.group(1).strip() if match else ""

    sections = ["Disease", "Description", "Symptoms", "Precautions"]

    disease = section("Disease", sections)
    description = section("Description", sections)
    symptoms_raw = section("Symptoms", sections)
    precautions_raw = section("Precautions", sections)

    symptoms = [s.strip() for s in symptoms_raw.split(",") if s.strip()]

    precautions = [
        line.strip("- ").strip()
        for line in precautions_raw.splitlines()
        if line.strip().startswith("-")
    ]

    return {
        "disease": disease,
        "description": description,
        "symptoms": symptoms,
        "precautions": precautions,
    }


def main():
    if not os.path.isdir(KNOWLEDGE_DIR):
        print(f"Folder not found: {KNOWLEDGE_DIR}")
        return

    entries = []
    combined_text_parts = []

    filenames = sorted(f for f in os.listdir(KNOWLEDGE_DIR) if f.endswith(".txt"))

    for filename in filenames:
        path = os.path.join(KNOWLEDGE_DIR, filename)

        with open(path, "r", encoding="utf-8") as f:
            raw = f.read()

        entry = parse_knowledge_file(raw)
        entries.append(entry)
        combined_text_parts.append(raw.strip())

    # Write structured JSON
    with open(JSON_OUTPUT, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)

    # Write plain combined text (all documents separated by a divider)
    divider = "\n\n" + ("=" * 60) + "\n\n"

    with open(TXT_OUTPUT, "w", encoding="utf-8") as f:
        f.write(divider.join(combined_text_parts))

    print(f"Merged {len(entries)} knowledge files.")
    print(f"-> {JSON_OUTPUT}")
    print(f"-> {TXT_OUTPUT}")


if __name__ == "__main__":
    main()