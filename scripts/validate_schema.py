"""
Validate that incoming hackathon data matches LifeLink models.
Usage: python scripts/validate_schema.py --file data.csv --type donors
"""
import sys, os, argparse
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

import pandas as pd

REQUIRED_COLUMNS = {
    "donors":   ["name", "blood_group", "city"],
    "patients": ["name", "blood_group", "city", "cycle_days"],
    "requests": ["blood_group", "hospital_name", "urgency"],
}

BLOOD_GROUPS = {"A+","A-","B+","B-","AB+","AB-","O+","O-"}


def validate(filepath: str, record_type: str):
    df = pd.read_csv(filepath) if filepath.endswith(".csv") else pd.read_json(filepath)
    print(f"\n{'='*50}")
    print(f"Validating {len(df)} {record_type} records")
    print(f"Columns found: {list(df.columns)}")

    required = REQUIRED_COLUMNS.get(record_type, [])
    missing  = [c for c in required if c not in df.columns]

    # fuzzy match common column name variants
    col_aliases = {
        "name":       ["full_name", "donor_name", "patient_name"],
        "blood_group":["blood_type", "bloodgroup", "bg"],
        "city":       ["location", "district"],
        "cycle_days": ["transfusion_cycle", "cycle"],
    }

    still_missing = []
    for col in missing:
        found = any(alias in df.columns for alias in col_aliases.get(col, []))
        if not found:
            still_missing.append(col)

    if still_missing:
        print(f"❌ Missing required columns: {still_missing}")
    else:
        print(f"✅ All required columns present (with aliases)")

    # validate blood groups
    if "blood_group" in df.columns or "blood_type" in df.columns:
        bg_col = "blood_group" if "blood_group" in df.columns else "blood_type"
        invalid = df[~df[bg_col].str.upper().str.strip().isin(BLOOD_GROUPS)][bg_col].unique()
        if len(invalid):
            print(f"⚠️  Invalid blood groups found: {invalid[:5]} — will default to O+")

    print(f"\nSample (first 3 rows):")
    print(df.head(3).to_string())
    print(f"\nNull counts:\n{df.isnull().sum().to_string()}")
    print(f"\n{'='*50}")
    print("Validation complete. Run ingest_csv.py to load.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    parser.add_argument("--type", required=True, choices=["donors","patients","requests"])
    args = parser.parse_args()
    validate(args.file, args.type)