"""
JSON ingester for structured hackathon datasets.
Usage: python scripts/ingest_json.py --file data.json
"""
import sys, os, argparse, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from database import SessionLocal, Base, engine

db = SessionLocal()
Base.metadata.create_all(bind=engine)


def ingest(filepath: str):
    with open(filepath) as f:
        data = json.load(f)

    print(f"JSON keys found: {list(data.keys()) if isinstance(data, dict) else 'list'}")

    # handle both {"donors": [...]} and flat list formats
    if isinstance(data, dict):
        if "donors" in data:
            _bulk_import("donors", data["donors"])
        if "patients" in data:
            _bulk_import("patients", data["patients"])
        if "requests" in data:
            _bulk_import("requests", data["requests"])
    elif isinstance(data, list):
        print("Flat list detected. Attempting auto-detect...")
        if data and "blood_group" in data[0] and "transfusion_cycle_days" in data[0]:
            _bulk_import("patients", data)
        elif data and "blood_group" in data[0]:
            _bulk_import("donors", data)


def _bulk_import(record_type: str, records: list):
    import pandas as pd
    df = pd.DataFrame(records)
    print(f"  → {len(df)} {record_type} records")

    from scripts.ingest_csv import ingest_donors, ingest_patients
    if record_type == "donors":   ingest_donors(df)
    if record_type == "patients": ingest_patients(df)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    args = parser.parse_args()
    ingest(args.file)
    db.close()