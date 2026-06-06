"""
Run DB migrations.
Usage: python scripts/migrate.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from database import Base, engine
from models import user, donor, patient, blood_request, match, donation_history  # noqa

print("Running migrations...")
Base.metadata.create_all(bind=engine)
print("✓ All tables created/updated")