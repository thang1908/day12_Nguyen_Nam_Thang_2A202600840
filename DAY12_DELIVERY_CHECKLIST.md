# Day 12 Delivery Report

> **Student Name:** Nguyễn Nam Thắng  
> **Student ID:** 2A202600840  
> **Date:** 2026-06-12  
> **GitHub Repository:** https://github.com/thang1908/day12_Nguyen_Nam_Thang_2A202600840  
> **Public Deploy URL:** https://agent-production-c184.up.railway.app  

---

## Submission Structure

Bài nộp được chia thành 3 phần:

1. **Phần 1 - Mission Answers:** chạy và quan sát các lab `01` đến `05`, sau đó ghi kết quả vào `MISSION_ANSWERS.md`.
2. **Phần 2 - Final Source Code:** hoàn thiện project production-ready ở `06-lab-complete/`.
3. **Phần 3 - Deployment Result:** sau khi Lab 06 chạy thành công và deploy lên Railway, điền public URL, test commands, screenshots vào `DEPLOYMENT.md`.

---

## Part 1 - Run Labs 01 To 05 And Record Results

Status: **Prepared**

Answer file:

```text
MISSION_ANSWERS.md
```

Mục tiêu phần này là chạy từng lab nhỏ để lấy kết quả, sau đó ghi câu trả lời, output, nhận xét vào `MISSION_ANSWERS.md`.

### Lab 01 - Localhost Vs Production

Folder:

```text
01-localhost-vs-production/
```

Việc cần làm:

- Chạy bản `develop`.
- Đọc code và tìm anti-patterns.
- Chạy bản `production`.
- So sánh basic vs production.
- Ghi kết quả vào `MISSION_ANSWERS.md`.

Các mục cần ghi:

- Anti-patterns tìm được trong bản local/develop.
- Bảng so sánh config, secret, logging, health check, shutdown, port.
- Kết quả test `/ask`, `/health`, `/ready` nếu có.

Lệnh tham khảo:

```bash
cd 01-localhost-vs-production/develop
pip install -r requirements.txt
python app.py
```

```bash
cd ../production
cp .env.example .env
pip install -r requirements.txt
python app.py
```

### Lab 02 - Docker

Folder:

```text
02-docker/
```

Việc cần làm:

- Build image develop.
- Build image production.
- So sánh image size.
- Đọc Dockerfile để trả lời câu hỏi về base image, working directory, Docker layer cache, CMD vs ENTRYPOINT.
- Ghi kết quả vào `MISSION_ANSWERS.md`.

Lệnh tham khảo từ root repo:

```bash
docker build -f 02-docker/develop/Dockerfile -t agent-develop .
docker build -f 02-docker/production/Dockerfile -t agent-production .
docker images | grep agent
```

Các mục cần ghi:

```text
Develop image size: TODO
Production image size: TODO
Difference: TODO
```

### Lab 03 - Cloud Deployment

Folder:

```text
03-cloud-deployment/
```

Việc cần làm:

- Chạy/deploy bản Railway demo.
- Test public endpoint nếu deploy riêng phần này.
- So sánh `railway.toml` và `render.yaml`.
- Ghi kết quả vào `MISSION_ANSWERS.md`.

POST endpoint của Railway demo:

```bash
curl -X POST https://agent-production-c184.up.railway.app/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"Railway deployment là gì?"}'
```

Các mục cần ghi:

- Railway demo URL nếu có.
- Output của `/health`.
- Output của `/ask`.
- Nhận xét khác nhau giữa Railway và Render.

### Lab 04 - API Security

Folder:

```text
04-api-gateway/
```

Việc cần làm:

- Test request không có API key hoặc token.
- Test request có API key hoặc token hợp lệ.
- Quan sát lỗi `401`.
- Test rate limit để thấy lỗi `429`.
- Đọc cost guard và ghi cách hoạt động.

Các mục cần ghi:

- Output khi thiếu auth.
- Output khi auth đúng.
- Output khi hit rate limit.
- Giải thích API key/JWT/rate limit/cost guard.

### Lab 05 - Scaling And Reliability

Folder:

```text
05-scaling-reliability/
```

Việc cần làm:

- Test `/health`.
- Test `/ready`.
- Quan sát graceful shutdown.
- Chạy scale nhiều instance nếu lab có Docker Compose/Nginx.
- Ghi nhận xét về stateless design và load balancing.

Các mục cần ghi:

- Output health/readiness.
- Ghi chú graceful shutdown.
- Ghi chú scale/load balancing.
- Ghi chú vì sao state nên để Redis/database thay vì memory.

### Part 1 Checklist

- [x] `MISSION_ANSWERS.md` đã được tạo
- [x] Lab 01 results filled from code analysis
- [ ] Lab 02 image sizes filled after Docker build
- [x] Lab 03 Railway/Render notes filled from code analysis
- [x] Lab 04 security test outputs filled from code analysis
- [x] Lab 05 scaling/reliability notes filled from code analysis

---

## Part 2 - Lab 06 Complete Source Code

Status: **Completed**

Final project folder:

```text
06-lab-complete/
```

Đây là phần source code chính để chấm 60 điểm. Project đã được tách module theo cấu trúc chuẩn:

```text
06-lab-complete/
├── app/
│   ├── main.py              # Main FastAPI application
│   ├── config.py            # Configuration from environment variables
│   ├── auth.py              # API key authentication
│   ├── rate_limiter.py      # Rate limiting
│   └── cost_guard.py        # Cost protection
├── utils/
│   ├── __init__.py
│   └── mock_llm.py          # Mock LLM
├── Dockerfile               # Multi-stage Docker build
├── docker-compose.yml       # Local stack
├── requirements.txt         # Dependencies
├── .env.example             # Environment template
├── .dockerignore            # Docker ignore
├── railway.toml             # Railway config
├── render.yaml              # Render config
├── README.md                # Setup instructions
└── check_production_ready.py
```

### Lab 06 Features

| Requirement | Status | File / Endpoint |
|-------------|--------|-----------------|
| FastAPI app | Done | `app/main.py` |
| Environment config | Done | `app/config.py` |
| API key authentication | Done | `app/auth.py` |
| Rate limiting | Done | `app/rate_limiter.py` |
| Cost guard | Done | `app/cost_guard.py` |
| Mock LLM | Done | `utils/mock_llm.py` |
| Health check | Done | `GET /health` |
| Readiness check | Done | `GET /ready` |
| Metrics | Done | `GET /metrics` |
| Dockerfile multi-stage | Done | `Dockerfile` |
| Railway config | Done | `railway.toml` |
| Render config | Done | `render.yaml` |

### Lab 06 Local Test

Run:

```bash
cd 06-lab-complete
docker compose up --build
```

Health check:

```bash
curl http://localhost:8000/health
```

Readiness:

```bash
curl http://localhost:8000/ready
```

Ask endpoint:

```bash
curl -X POST http://localhost:8000/ask \
  -H "X-API-Key: dev-key-change-me-in-production" \
  -H "Content-Type: application/json" \
  -d '{"question":"Deployment là gì?"}'
```

Production readiness check:

```bash
cd 06-lab-complete
python3 check_production_ready.py
```

Latest result:

```text
Result: 20/20 checks passed (100%)
```

### Part 2 Checklist

- [x] Source code exists in `06-lab-complete/`
- [x] `app/main.py` is the main app
- [x] `app/config.py` handles environment config
- [x] `app/auth.py` handles authentication
- [x] `app/rate_limiter.py` handles rate limiting
- [x] `app/cost_guard.py` handles cost protection
- [x] `utils/mock_llm.py` exists
- [x] Dockerfile exists
- [x] docker-compose.yml exists
- [x] railway.toml exists
- [x] render.yaml exists
- [x] check script passes 20/20

---

## Part 3 - Deployment Result After Lab 06 Succeeds

Status: **Waiting for final Railway URL**

Deployment file:

```text
DEPLOYMENT.md
```

Phần này chỉ điền sau khi Lab 06 deploy thành công lên Railway.

### Railway Project

Railway project dashboard:

```text
TODO: paste Railway project link
```

Public service URL:

```text
https://agent-production-c184.up.railway.app
```

GitHub repository:

```text
https://github.com/thang1908/day12_Nguyen_Nam_Thang_2A202600840
```

### Railway Deploy Commands

Run from `06-lab-complete/`:

```bash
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

Do not manually set `PORT=8000` on Railway. Railway injects `PORT` automatically.

### Required Deployment Tests

Set:

```bash
PUBLIC_URL="https://agent-production-c184.up.railway.app"
API_KEY="YOUR_SECRET_KEY"
```

Health:

```bash
curl "$PUBLIC_URL/health"
```

Ready:

```bash
curl "$PUBLIC_URL/ready"
```

Auth should fail:

```bash
curl -X POST "$PUBLIC_URL/ask" \
  -H "Content-Type: application/json" \
  -d '{"question":"Hello"}'
```

Expected:

```text
401 Unauthorized
```

Auth should pass:

```bash
curl -X POST "$PUBLIC_URL/ask" \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"question":"Deployment là gì?"}'
```

Expected:

```text
200 OK
```

Rate limit:

```bash
for i in {1..15}; do
  curl -X POST "$PUBLIC_URL/ask" \
    -H "X-API-Key: $API_KEY" \
    -H "Content-Type: application/json" \
    -d "{\"question\":\"rate limit test $i\"}"
  echo
done
```

Expected:

```text
Eventually returns 429 Too Many Requests
```

### Screenshots To Add

Put screenshots in:

```text
screenshots/
```

Required screenshots:

- [ ] `screenshots/railway-dashboard.png`
- [ ] `screenshots/service-running.png`
- [ ] `screenshots/health-check.png`
- [ ] `screenshots/api-test.png`

### Part 3 Checklist

- [ ] Railway deploy succeeds
- [x] Public URL created
- [ ] `/health` works
- [ ] `/ready` works
- [ ] `/ask` without API key returns `401`
- [ ] `/ask` with API key returns `200`
- [ ] Rate limit returns `429`
- [ ] Screenshots added
- [ ] `DEPLOYMENT.md` updated with final links
- [x] `MISSION_ANSWERS.md` updated with deploy URL

---

## Final Pre-Submission Checklist

- [x] Student name and ID filled
- [x] GitHub repository exists
- [x] Lab 06 source code is included as normal files, not a submodule
- [x] `MISSION_ANSWERS.md` exists
- [x] `DEPLOYMENT.md` exists
- [x] `06-lab-complete/check_production_ready.py` passes 20/20
- [x] Lab 01-05 code-analysis results filled into `MISSION_ANSWERS.md`
- [x] Railway public URL filled
- [ ] Screenshots added
- [x] Final commit pushed to GitHub

---

## Final Submission

Submit this repository:

```text
https://github.com/thang1908/day12_Nguyen_Nam_Thang_2A202600840
```
