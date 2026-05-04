import re
import sqlite3
import os

# Setup DB path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '..', 'ehr_database.db')

#  Insert new medicines into DB (only once)
def insert_missing_medicines():
    new_medicines = [
        "digoxin", "allegra", "avil", "becosules", "b-complex vitamins", 
        "folvite", "folic acid", "dazit"
    ]

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    for med in new_medicines:
        cursor.execute("SELECT 1 FROM drugs WHERE name = ?", (med.lower(),))
        if cursor.fetchone() is None:
            cursor.execute("INSERT INTO drugs (name) VALUES (?)", (med.lower(),))

    conn.commit()
    conn.close()

#  Load all drug names
def load_drug_names():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM drugs")
    drug_names = [row[0] for row in cursor.fetchall()]
    conn.close()
    return drug_names

#  Generic medicine prefix/suffix patterns
drug_prefixes = [
    "amox", "cef", "cipro", "clinda", "dolo", "erythro", "azith", "levo", "metro", "doxy", 
    "flu", "acyclo", "valacy", "lamiv", "tenof", "acetaz", "bupro", "carba", "ceti", 
    "clona", "clotri", "dexa", "diclo", "domperi", "fina", "gaba", "glime", "hydroxy", 
    "keto", "labe", "lactu", "lorat", "metho", "nitro", "ondan", "panto", "pheny", 
    "predni", "prochlo", "rifam", "rosu", "salbu", "sertra", "spir", "tamsu", "terbi", 
    "topi", "trama", "trazo", "vera", "cetri", 
    "b-complex", "foli"  # newly added
]

drug_suffixes = [
    "cillin", "mycin", "oxacin", "pril", "sartan", "olol", "dipine", "prazole", "statin", 
    "profen", "caine", "azole", "vir", "formin", "gliptin", "phen", "mide", "son", "tine", 
    "pam", "cin", "done", "cam", "fine", "mate", "dol", "zine", 
    "coxib", "pheniramine", "glitazone", "fenadine", "loratadine"  # newly added
]

def extract_entities(text):
    insert_missing_medicines()
    drug_names = load_drug_names()

    # Build regex patterns
    escaped_drug_names = [re.escape(d.lower()) for d in drug_names]
    exact = r'\b(?:' + '|'.join(escaped_drug_names) + r')\b'
    prefix = r'\b(?:' + '|'.join(drug_prefixes) + r')\w{2,}\b'
    suffix = r'\b\w{2,}(?:' + '|'.join(drug_suffixes) + r')\b'

    medicine_pattern = f"(?:{exact}|{prefix}|{suffix})"

    #  Fixed dosage regex
    dosage_pattern = r'\b\d+(?:-\d+)?\s*(?:mg|ml|g|gram|grams|tablet|tablets|capsule|capsules|drops|tabs)\b'
    instructions_pattern = r'\b(?:take|use|administer|apply)[^\n\.]*'
    precaution_pattern = r'\b(?:avoid|do not|monitor|consult|complete|report|warn|caution|be careful)[^\n\.]*'

    # Extract
    medicines = list(set(re.findall(medicine_pattern, text, re.IGNORECASE)))
    dosages = list(set(re.findall(dosage_pattern, text, re.IGNORECASE)))
    instructions = list(set(re.findall(instructions_pattern, text, re.IGNORECASE)))
    precautions = list(set(re.findall(precaution_pattern, text, re.IGNORECASE)))

    category = "Prescription" if medicines or dosages or instructions else "Other"

    return {
        "category": category,
        "medicines": medicines,
        "dosages": dosages,
        "instructions": instructions,
        "precautions": precautions
    }

