# Deployment Information

## Public URL
https://agent-production-c184.up.railway.app

## Platform
Railway

## Project
- Railway project URL: https://railway.com/project/7880b1c2-b013-460d-b94e-325337d119a5
- GitHub repository URL: https://github.com/thang1908/day12_Nguyen_Nam_Thang_2A202600840

## Service
- Service name: `agent`
- Runtime: Dockerfile
- Health check path: `/health`
- Start command:

```bash
sh -c 'uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 2'
```

## Environment Variables Set
Set these in Railway service variables, not in Git:

```env
ENVIRONMENT=production
DEBUG=false
AGENT_API_KEY=YOUR_SECRET_KEY
JWT_SECRET=YOUR_JWT_SECRET
ALLOWED_ORIGINS=*
RATE_LIMIT_PER_MINUTE=10
MONTHLY_BUDGET_USD=10.0
LLM_MODEL=gpt-4o-mini
```

Optional:

```env
OPENAI_API_KEY=YOUR_OPENAI_KEY
```

Do not set `PORT` manually on Railway. Railway provides it automatically.

## Deploy Commands

```bash
cd 06-lab-complete
railway link -p 7880b1c2-b013-460d-b94e-325337d119a5
railway add --service agent
railway variables set ENVIRONMENT=production -s agent
railway variables set DEBUG=false -s agent
railway variables set AGENT_API_KEY=YOUR_SECRET_KEY -s agent
railway variables set JWT_SECRET=YOUR_JWT_SECRET -s agent
railway variables set ALLOWED_ORIGINS='*' -s agent
railway variables set RATE_LIMIT_PER_MINUTE=10 -s agent
railway variables set MONTHLY_BUDGET_USD=10.0 -s agent
railway up -s agent
railway domain -s agent
```

## Test Commands

Replace `YOUR_SECRET_KEY` with the real Railway `AGENT_API_KEY` before testing.

### Health Check
```bash
curl https://agent-production-c184.up.railway.app/health
```

Expected:
```json
{"status":"ok"}
```

### Readiness Check
```bash
curl https://agent-production-c184.up.railway.app/ready
```

Expected:
```json
{"ready":true}
```

### Authentication Required
```bash
curl -X POST https://agent-production-c184.up.railway.app/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"Hello"}'
```

Expected: `401 Unauthorized`

### API Test With Authentication
```bash
curl -X POST https://agent-production-c184.up.railway.app/ask \
  -H "X-API-Key: YOUR_SECRET_KEY" \
  -H "Content-Type: application/json" \
  -d '{"question":"What is deployment?"}'
```

Expected: `200 OK` with an answer.

### Metrics With Authentication
```bash
curl https://agent-production-c184.up.railway.app/metrics \
  -H "X-API-Key: YOUR_SECRET_KEY"
```

Expected: `200 OK` with uptime, request count, error count, and budget metrics.

### Rate Limit Test
```bash
for i in {1..25}; do
  curl -X POST https://agent-production-c184.up.railway.app/ask \
    -H "X-API-Key: YOUR_SECRET_KEY" \
    -H "Content-Type: application/json" \
    -d "{\"question\":\"rate limit test $i\"}"
  echo
done
```

Expected: eventually returns `429 Too Many Requests`.

## Screenshots
- TODO: `screenshots/railway-dashboard.png`
- TODO: `screenshots/service-running.png`
- TODO: `screenshots/health-check.png`
- TODO: `screenshots/api-test.png`

## Pre-Submission Notes
- `.env.local` is local only and must not be committed.
- Secrets are stored in Railway variables.
- Public URL must be tested before submission.
- Add screenshot files before submitting.
