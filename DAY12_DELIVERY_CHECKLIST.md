# Delivery Report - Day 12 Lab Submission

> **Student Name:** Nguyễn Nam Thắng
> **Student ID:** 2A202600840  
> **Date:** 2026-06-12  
> **Repository URL:** https://github.com/thang1908/day12_Nguyen_Nam_Thang_2A202600840.git
> **Public Deploy URL:** agent-production-c184.up.railway.app 

---

## Submission Summary

This repository contains the Day 12 production deployment lab for an AI Agent. The final project is implemented in `06-lab-complete/` and includes production-oriented concerns such as Docker, environment-based configuration, authentication, rate limiting, cost protection, health checks, readiness checks, graceful shutdown, structured logging, and Railway deployment configuration.

Main deliverables:

- `MISSION_ANSWERS.md`: answers for all lab missions.
- `DEPLOYMENT.md`: deployment instructions, environment variables, public URL placeholder, and curl test commands.
- `06-lab-complete/`: final production-ready source code.
- `screenshots/`: folder for deployment and API test screenshots.

---

## 1. Mission Answers - 40 Points

Status: **Completed, pending final deploy links/screenshots**

File:

```text
MISSION_ANSWERS.md
```

Included sections:

- Part 1: Localhost vs Production
- Part 2: Docker
- Part 3: Cloud Deployment
- Part 4: API Security
- Part 5: Scaling & Reliability
- Final project summary

Items still requiring final manual values:

- Docker image size comparison after running `docker images`
- Railway public URL
- Screenshot paths after screenshots are captured

---

## 2. Full Source Code - Lab 06 Complete - 60 Points

Status: **Completed**

Final project folder:

```text
06-lab-complete/
```

Current structure:

```text
06-lab-complete/
├── app/
│   ├── main.py              # Main FastAPI application
│   ├── config.py            # Environment-based configuration
│   ├── auth.py              # API key authentication
│   ├── rate_limiter.py      # Sliding-window rate limiting
│   └── cost_guard.py        # Monthly cost protection
├── utils/
│   ├── __init__.py
│   └── mock_llm.py          # Mock LLM
├── Dockerfile               # Multi-stage production Dockerfile
├── docker-compose.yml       # Local stack: agent + redis
├── requirements.txt         # Python dependencies
├── .env.example             # Environment template
├── .dockerignore            # Docker ignore rules
├── railway.toml             # Railway deployment config
├── render.yaml              # Render deployment config
├── README.md                # Setup instructions
└── check_production_ready.py
```

Requirement status:

| Requirement | Status | Evidence |
|-------------|--------|----------|
| Code runs without errors | Done | Docker Compose app tested locally |
| Multi-stage Dockerfile | Done | `06-lab-complete/Dockerfile` |
| Image target under 500 MB | Pending measurement | Fill result in `MISSION_ANSWERS.md` |
| API key authentication | Done | `06-lab-complete/app/auth.py` |
| Rate limiting 10 req/min | Done | `RATE_LIMIT_PER_MINUTE=10` |
| Cost guard $10/month | Done | `MONTHLY_BUDGET_USD=10.0` |
| Health check | Done | `GET /health` |
| Readiness check | Done | `GET /ready` |
| Graceful shutdown | Done | FastAPI lifespan + SIGTERM handler |
| Stateless API design | Done for request flow | No required conversation state stored in one instance |
| Redis stack available | Done locally | `docker-compose.yml` includes Redis |
| No hardcoded secrets | Done | Secrets loaded from environment variables |

Production readiness check result:

```text
Result: 20/20 checks passed (100%)
```

Command used:

```bash
cd 06-lab-complete
python3 check_production_ready.py
```

---

## 3. Service Domain Link

Status: **Pending final Railway URL**

File:

```text
DEPLOYMENT.md
```

Public URL:

```text
TODO: paste Railway public URL here
```

Railway project URL:

```text
TODO: paste Railway project dashboard URL here
```

GitHub repository URL:

```text
TODO: paste GitHub repository URL here
```

Platform:

```text
Railway
```

Service name:

```text
agent
```

Health check path:

```text
/health
```

Railway start command:

```bash
sh -c 'uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 2'
```

Important note:

Do not manually set `PORT=8000` on Railway. Railway provides `PORT` automatically.

---

## 4. Railway Environment Variables

Set these in Railway service variables:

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

Recommended Railway commands:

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

---

## 5. Deployment Test Commands

Replace these values before submission:

```bash
PUBLIC_URL="TODO_PUBLIC_URL"
API_KEY="YOUR_SECRET_KEY"
```

Health check:

```bash
curl "$PUBLIC_URL/health"
```

Expected result:

```json
{"status":"ok"}
```

Readiness check:

```bash
curl "$PUBLIC_URL/ready"
```

Expected result:

```json
{"ready":true}
```

Authentication required:

```bash
curl -X POST "$PUBLIC_URL/ask" \
  -H "Content-Type: application/json" \
  -d '{"question":"Hello"}'
```

Expected result:

```text
401 Unauthorized
```

Authenticated API test:

```bash
curl -X POST "$PUBLIC_URL/ask" \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"question":"What is deployment?"}'
```

Expected result:

```text
200 OK
```

Metrics test:

```bash
curl "$PUBLIC_URL/metrics" \
  -H "X-API-Key: $API_KEY"
```

Expected result:

```text
200 OK
```

Rate limit test:

```bash
for i in {1..15}; do
  curl -X POST "$PUBLIC_URL/ask" \
    -H "X-API-Key: $API_KEY" \
    -H "Content-Type: application/json" \
    -d "{\"question\":\"rate limit test $i\"}"
  echo
done
```

Expected result:

```text
Eventually returns 429 Too Many Requests
```

---

## 6. Screenshots

Create these screenshots before final submission:

```text
screenshots/railway-dashboard.png
screenshots/service-running.png
screenshots/health-check.png
screenshots/api-test.png
```

Screenshot checklist:

- [ ] Railway dashboard showing deployed service
- [ ] Service deployment status is running/healthy
- [ ] `/health` curl or browser result
- [ ] Authenticated `/ask` API test result

---

## 7. Pre-Submission Checklist

- [ ] Student name and ID filled at top of this file
- [ ] Repository is public or instructor has access
- [x] `MISSION_ANSWERS.md` created
- [x] `DEPLOYMENT.md` created
- [ ] `DEPLOYMENT.md` has final working public URL
- [x] Source code is in `06-lab-complete/app/`
- [x] `README.md` has setup instructions
- [x] No `.env` or `.env.local` should be committed
- [x] No hardcoded secrets in code
- [ ] Public URL is accessible and working
- [ ] Screenshots included in `screenshots/`
- [ ] GitHub repository URL filled
- [ ] Railway URL filled

---

## 8. Final Submission Link

Submit this GitHub repository URL:

```text
TODO: paste GitHub repository URL here
```

---

## 9. Notes Before Submitting

- Replace every `TODO` in this file, `MISSION_ANSWERS.md`, and `DEPLOYMENT.md`.
- Do not commit `.env.local`.
- Use a real secret value for `AGENT_API_KEY` on Railway, but do not write that value into the repo.
- Test the public Railway URL from a browser or another terminal before submitting.
- After deployment, paste the final curl outputs into `DEPLOYMENT.md` or attach screenshots in `screenshots/`.

