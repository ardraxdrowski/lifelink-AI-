"""
Flexible CSV ingester for hackathon day data.
Usage:
  python scripts/ingest_csv.py --file donors.csv --type donors
  python scripts/ingest_csv.py --file patients.csv --type patients
  python scripts/ingest_csv.py --file requests.csv --type requests
"""
import sys, os, argparse
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

import pandas as pd
from datetime import datetime
from database import SessionLocal, Base, engine
from models.user import User
from models.donor import Donor
from models.patient import Patient
from models.blood_request import BloodRequest
from core.security import hash_password
from core.roles import UserRole, DonorStatus, VerificationLevel, DonationType, RequestUrgency, RequestStatus

db = SessionLocal()
Base.metadata.create_all(bind=engine)

BLOOD_GROUPS = {"A+","A-","B+","B-","AB+","AB-","O+","O-"}


def clean_bg(val):
    if not val: return "O+"
    v = str(val).strip().upper().replace(" ", "")
    return v if v in BLOOD_GROUPS else "O+"


def ingest_donors(df: pd.DataFrame):
    print(f"Ingesting {len(df)} donors...")
    count = 0
    for _, row in df.iterrows():
        try:
            email = str(row.get("email", f"donor_{count}@imported.lifelink.ai")).strip()
            if db.query(User).filter(User.email == email).first():
                continue
            u = User(email=email, phone=str(row.get("phone", "")),
                     password_hash=hash_password("LifeLink@2025"), role=UserRole.DONOR)
            db.add(u); db.flush()
            d = Donor(
                user_id=u.id,
                full_name=str(row.get("name", row.get("full_name", "Donor"))),
                gender=str(row.get("gender", "M")).upper()[:1],
                date_of_birth=pd.to_datetime(row.get("dob", row.get("date_of_birth", "1990-01-01"))).date(),
                city=str(row.get("city", "Unknown")),
                state=str(row.get("state", "Unknown")),
                blood_group=clean_bg(row.get("blood_group", row.get("blood_type", "O+"))),
                latitude=float(row["latitude"])  if "latitude"  in row and pd.notna(row["latitude"])  else None,
                longitude=float(row["longitude"]) if "longitude" in row and pd.notna(row["longitude"]) else None,
                status=DonorStatus.ACTIVE,
                questionnaire_completed=True,
                verification_level=VerificationLevel.SELF_DECLARED,
                is_available=True,
                donation_types=["whole_blood"],
            )
            db.add(d); count += 1
        except Exception as e:
            print(f"  Skip row {_}: {e}")
    db.commit()
    print(f"✓ {count} donors ingested")


def ingest_patients(df: pd.DataFrame):
    print(f"Ingesting {len(df)} patients...")
    coord = db.query(User).filter(User.role == UserRole.COORDINATOR).first()
    count = 0
    for _, row in df.iterrows():
        try:
            email = str(row.get("email", f"patient_{count}@imported.lifelink.ai")).strip()
            if db.query(User).filter(User.email == email).first():
                continue
            u = User(email=email, phone=str(row.get("phone", "")),
                     password_hash=hash_password("LifeLink@2025"), role=UserRole.PATIENT)
            db.add(u); db.flush()
            from models.patient import Patient as P
            p = P(
                user_id=u.id,
                full_name=str(row.get("name", row.get("full_name", "Patient"))),
                date_of_birth=pd.to_datetime(row.get("dob", "2000-01-01")).date(),
                city=str(row.get("city", "Unknown")),
                state=str(row.get("state", "Unknown")),
                blood_group=clean_bg(row.get("blood_group", "O+")),
                transfusion_cycle_days=int(row.get("cycle_days", 21)),
                last_transfusion_date=pd.to_datetime(row.get("last_transfusion")).date()
                    if pd.notna(row.get("last_transfusion", None)) else None,
                hospital_name=str(row.get("hospital", "")),
                coordinator_id=coord.id if coord else None,
            )
            db.add(p); count += 1
        except Exception as e:
            print(f"  Skip row {_}: {e}")
    db.commit()
    print(f"✓ {count} patients ingested")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    parser.add_argument("--type", required=True, choices=["donors","patients","requests"])
    args = parser.parse_args()

    df = pd.read_csv(args.file)
    print(f"Loaded {len(df)} rows from {args.file}")
    print(f"Columns: {list(df.columns)}")

    if args.type   == "donors":   ingest_donors(df)
    elif args.type == "patients": ingest_patients(df)
    else: print("requests ingestion: adapt ingest_patients() pattern for your schema")

    db.close()


if __name__ == "__main__":
    main()