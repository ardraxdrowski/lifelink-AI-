import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from datetime import date, timedelta, datetime
import random
from database import SessionLocal, Base, engine
from models.user import User
from models.donor import Donor
from models.patient import Patient
from models.blood_request import BloodRequest
from core.security import hash_password
from core.roles import UserRole, DonorStatus, VerificationLevel, RequestStatus, RequestUrgency, DonationType

db = SessionLocal()
Base.metadata.create_all(bind=engine)

print("Seeding LifeLink AI...")

admin = User(email="admin@lifelink.ai", phone="+919800000000",
             password_hash=hash_password("Admin@1234"), role=UserRole.ADMIN)
coord = User(email="coordinator@kozhikode.lifelink.ai", phone="+919800000001",
             password_hash=hash_password("Coord@1234"), role=UserRole.COORDINATOR)
db.add_all([admin, coord]); db.commit()

DONORS = [
    ("Ardra T J","F","A+","Kozhikode","Kerala",11.25,75.77),
    ("Rahul Menon","M","O+","Kozhikode","Kerala",11.26,75.78),
    ("Sneha Krishnan","F","B+","Kozhikode","Kerala",11.27,75.79),
    ("Arun Kumar","M","O-","Thrissur","Kerala",10.53,76.22),
    ("Priya Nair","F","AB+","Kochi","Kerala",9.94,76.27),
    ("Mohammed Rizwan","M","B-","Kozhikode","Kerala",11.24,75.76),
    ("Divya Pillai","F","A-","Thrissur","Kerala",10.52,76.21),
    ("Sanjay Iyer","M","O+","Bangalore","Karnataka",12.98,77.59),
    ("Meera Sharma","F","AB-","Chennai","Tamil Nadu",13.09,80.28),
    ("Vishnu Das","M","A+","Kochi","Kerala",9.92,76.26),
]

for i, (name, gender, bg, city, state, lat, lng) in enumerate(DONORS):
    u = User(email=f"donor{i+1}@lifelink.ai", phone=f"+9198000{i+10:04d}",
             password_hash=hash_password("Donor@1234"), role=UserRole.DONOR)
    db.add(u); db.flush()
    d = Donor(user_id=u.id, full_name=name, gender=gender,
              date_of_birth=date(1990+i%10, (i%12)+1, 15), city=city, state=state,
              latitude=lat+random.uniform(-0.05,0.05), longitude=lng+random.uniform(-0.05,0.05),
              blood_group=bg, donation_types=["whole_blood","platelets"],
              donation_count=random.randint(0,15),
              last_whole_blood_date=date.today()-timedelta(days=random.randint(91,200)) if random.random()>0.3 else None,
              response_rate=round(random.uniform(0.6,1.0),2),
              is_available=random.choice([True,True,True,False]),
              status=DonorStatus.ACTIVE, questionnaire_completed=True,
              verification_level=random.choice(list(VerificationLevel)),
              streak=random.randint(0,8), lifepoints=random.randint(0,500),
              badges=[], referral_code=f"LIFE{i+1:04d}")
    db.add(d)

db.commit(); print(f"✓ 10 donors created")

PATIENTS = [
    ("Ayesha Begum","B+","Kozhikode",21,5),
    ("Rajan Kumar","A+","Thrissur",28,10),
    ("Lakshmi Devi","O+","Kochi",14,3),
    ("Arjun Pillai","AB+","Kozhikode",21,8),
    ("Fatima Zahra","B-","Kozhikode",28,12),
]

patients = []
for i, (name, bg, city, cycle, days_since) in enumerate(PATIENTS):
    u = User(email=f"patient{i+1}@lifelink.ai", phone=f"+9197000{i+10:04d}",
             password_hash=hash_password("Patient@1234"), role=UserRole.PATIENT)
    db.add(u); db.flush()
    p = Patient(user_id=u.id, full_name=name, date_of_birth=date(2000-i*3,(i%12)+1,15),
                city=city, state="Kerala", blood_group=bg,
                transfusion_cycle_days=cycle,
                last_transfusion_date=date.today()-timedelta(days=days_since),
                hospital_name="Kozhikode Medical College", coordinator_id=coord.id)
    db.add(p); patients.append(p)

db.commit(); print(f"✓ 5 patients created")

for i, patient in enumerate(patients[:3]):
    req = BloodRequest(patient_id=patient.id, created_by=coord.id,
                       blood_group=patient.blood_group, donation_type=DonationType.WHOLE_BLOOD,
                       units_needed=1,
                       urgency=[RequestUrgency.CRITICAL,RequestUrgency.HIGH,RequestUrgency.MEDIUM][i],
                       status=[RequestStatus.OPEN,RequestStatus.MATCHING,RequestStatus.CONFIRMED][i],
                       hospital_name="Kozhikode Medical College", hospital_city="Kozhikode",
                       hospital_lat=11.2588, hospital_lng=75.7804,
                       needed_by=datetime.utcnow()+timedelta(days=random.randint(1,7)))
    db.add(req)

db.commit()
print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
print("  Seed complete!")
print("  admin@lifelink.ai           / Admin@1234")
print("  coordinator@kozhikode...    / Coord@1234")
print("  donor1@lifelink.ai          / Donor@1234")
print("  patient1@lifelink.ai        / Patient@1234")
print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
db.close()