# LifeLink AI

Intelligent Blood Donation & Care Coordination Platform for Thalassemia patients across India.

## Stack
- **Backend**: FastAPI + PostgreSQL + Redis
- **AI**: AWS Bedrock (Claude 3.5 Sonnet)
- **Notifications**: AWS SNS (SMS) + SES (Email)
- **Infrastructure**: ECS Fargate + RDS + ElastiCache + S3 + CloudFront

## Quick Start (Local)
```bash
cd infra && docker-compose up -d   # start postgres + redis
cd backend && pip install -r requirements.txt
cp .env.example .env               # fill in values
uvicorn main:app --reload          # start API
cd frontend && npm install && npm run dev
python scripts/seed_data.py        # seed demo data
```

## Hackathon Day
```bash
python scripts/ingest_csv.py --file data.csv --type donors
python scripts/ingest_json.py --file data.json
bash infra/aws/deploy.sh
```

## API Docs
`http://localhost:8000/docs`