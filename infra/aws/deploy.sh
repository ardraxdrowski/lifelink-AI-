#!/usr/bin/env bash
set -euo pipefail

source ./aws_outputs.env 2>/dev/null || true

APP_NAME="lifelink-ai"
AWS_REGION="${AWS_REGION:-ap-south-1}"
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
ECR_URI="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${APP_NAME}-backend"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  LifeLink AI — Deploying to AWS"
echo "  Account: ${AWS_ACCOUNT_ID} | Region: ${AWS_REGION}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

echo "▸ [1/5] Building Docker image..."
docker build -t ${APP_NAME}-backend -f infra/Dockerfile.backend .

echo "▸ [2/5] Pushing to ECR..."
aws ecr get-login-password --region ${AWS_REGION} | docker login --username AWS --password-stdin ${ECR_URI}
docker tag  ${APP_NAME}-backend:latest ${ECR_URI}:latest
docker push ${ECR_URI}:latest

echo "▸ [3/5] Updating ECS service..."
aws ecs update-service \
    --cluster  ${APP_NAME}-cluster \
    --service  ${APP_NAME}-service \
    --force-new-deployment \
    --region   ${AWS_REGION} > /dev/null

echo "▸ [4/5] Syncing frontend to S3..."
cd frontend && npm run build
aws s3 sync dist/ s3://${S3_BUCKET:-${APP_NAME}-frontend}/ --delete
aws cloudfront create-invalidation --distribution-id ${CF_DIST_ID:-none} --paths "/*" 2>/dev/null || true
cd ..

echo "▸ [5/5] Waiting for ECS to stabilize..."
aws ecs wait services-stable \
    --cluster ${APP_NAME}-cluster \
    --services ${APP_NAME}-service \
    --region ${AWS_REGION}

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Deploy complete!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"