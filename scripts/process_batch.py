import sys
import os
import pandas as pd
import re

def natural_sort_key(s):
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]


# Add root directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.logic import extract_entities

# OCR .txt directory
directory = os.path.join(os.path.dirname(__file__), "..", "OCR_images")

data_list = []

files = sorted([f for f in os.listdir(directory) if f.endswith(".txt")], key=natural_sort_key)

print(" Found files:", files)

for file in files:
    text = None
    file_path = os.path.join(directory, file)
    for enc in ["utf-8", "utf-16", "latin1"]:
        try:
            with open(file_path, "r", encoding=enc) as f:
                text = f.read().lower()
            print(f" {file} decoded successfully with {enc}")
            break
        except UnicodeDecodeError:
            continue

    if text is None:
        print(f" Could not decode {file}")
        continue

    results = extract_entities(text)
    print(f" {file} results: {results}")

    data_list.append({
        "filename": file,
        "category": results["category"],
        "medicines": ", ".join(results["medicines"]) if results["medicines"] else "None",
        "dosages": ", ".join(results["dosages"]) if results["dosages"] else "None",
        "instructions": ", ".join(results["instructions"]) if results["instructions"] else "None",
        "precautions": ", ".join(results["precautions"]) if results["precautions"] else "None"
    })

if not data_list:
    print(" No files processed. Check your path and content.")
else:
    df = pd.DataFrame(data_list, columns=["filename", "category", "medicines", "dosages", "instructions", "precautions"])
    output_path = os.path.join(os.path.dirname(__file__), "..", "classification_results.csv")
    df.to_csv(output_path, index=False, encoding="utf-8", sep=",")

    print(f" All files processed and saved to: {output_path}")
