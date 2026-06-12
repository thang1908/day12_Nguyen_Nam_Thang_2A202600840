# Day 12 Lab - Mission Answers

## Part 1: Localhost vs Production

### Exercise 1.1: Anti-patterns found
Trong `01-localhost-vs-production/develop/app.py`, các anti-pattern chính là:

1. Hardcode `OPENAI_API_KEY` trong source code:
   ```python
   OPENAI_API_KEY = "sk-hardcoded-fake-key-never-do-this"
   ```
2. Hardcode `DATABASE_URL` kèm username/password:
   ```python
   DATABASE_URL = "postgresql://admin:password123@localhost:5432/mydb"
   ```
3. Không có config management, các giá trị như `DEBUG=True`, `MAX_TOKENS=500` nằm trực tiếp trong code.
4. Log bằng `print()` thay vì structured logging.
5. Log cả secret ra terminal:
   ```python
   print(f"[DEBUG] Using key: {OPENAI_API_KEY}")
   ```
6. Không có `/health`, nên cloud platform không biết service còn sống hay không.
7. Bind server vào `localhost`, không nhận traffic từ ngoài container.
8. Hardcode port `8000`, không đọc từ biến môi trường `PORT`.
9. Bật `reload=True`, phù hợp local development nhưng không nên dùng production.
10. Không có graceful shutdown/lifespan để xử lý khi platform gửi `SIGTERM`.

### Exercise 1.3: Comparison table

| Feature | Develop | Production | Why Important? |
|---------|---------|------------|----------------|
| Config | Hardcoded trong `app.py` | Đọc từ env qua `config.py` | Một image có thể chạy ở local/staging/production mà không sửa code. |
| Secrets | API key, DB password nằm trong code | Secret lấy từ env vars | Tránh lộ secret khi push GitHub hoặc log. |
| Host | `localhost` | `0.0.0.0` | Container cần listen trên mọi interface để nhận traffic bên ngoài. |
| Port | Cố định `8000` | `PORT` từ environment | Railway/Render inject port động. |
| Debug | `reload=True`, `DEBUG=True` | `DEBUG` từ env | Production không nên bật reload/debug. |
| Logging | `print()` | JSON structured logging | Dễ query trong log platform/monitoring. |
| Health check | Không có | `GET /health` | Platform restart container nếu health check fail. |
| Readiness check | Không có | `GET /ready` | Load balancer chỉ route traffic khi app sẵn sàng. |
| Shutdown | Không xử lý | Lifespan + graceful shutdown | Giảm rủi ro mất request khi deploy/restart. |
| Validation | Tự đọc JSON/string đơn giản | Có kiểm tra input và HTTP error rõ ràng | API trả lỗi đúng chuẩn, dễ debug. |

### Exercise 1 Result From Code

Bản production trong `01-localhost-vs-production/production` có các điểm production-ready:

- `config.py` dùng `dataclass Settings` và `os.getenv`.
- `OPENAI_API_KEY` optional, thiếu thì warning và dùng mock LLM.
- `AGENT_API_KEY` bắt buộc nếu `ENVIRONMENT=production`.
- `app.py` có `/health`, `/ready`, `/metrics`.
- Logging dùng JSON format.
- Có `lifespan()` để quản lý startup/shutdown.
- Uvicorn dùng host/port từ config.

Expected `/health` response shape:

```json
{
  "status": "ok",
  "uptime_seconds": 1.2,
  "version": "1.0.0",
  "environment": "development",
  "timestamp": "..."
}
```

Expected `/ready` response:

```json
{"ready": true}
```

## Part 2: Docker

### Exercise 2.1: Dockerfile questions

Theo `02-docker/develop/Dockerfile`:

1. Base image là `python:3.11`.
2. Working directory là `/app`.
3. `COPY requirements.txt` được đặt trước copy source code để tận dụng Docker layer cache. Khi chỉ sửa code, Docker không cần cài lại dependencies.
4. `CMD` là command mặc định khi container chạy và có thể override bằng `docker run ... <command>`. `ENTRYPOINT` định nghĩa executable chính của container, thường dùng khi container luôn chạy một binary/script cố định.
5. `EXPOSE 8000` chỉ là metadata/documentation cho port container, không tự publish port ra host. Muốn publish phải dùng `-p 8000:8000`.
6. Bản develop copy `utils/mock_llm.py` vào image để app có mock LLM và không cần OpenAI API key.

### Exercise 2.3: Image size comparison

Kết luận từ Dockerfile:

- Develop image: dùng `python:3.11` full image, nên lớn hơn rõ rệt.
- Production image: dùng `python:3.11-slim` và multi-stage build, mục tiêu nhỏ hơn `500 MB`.
- Difference: production nhỏ hơn vì runtime stage không giữ build context/toolchain đầy đủ.

Command để lấy số chính xác:

```bash
docker build -f 02-docker/develop/Dockerfile -t agent-develop .
docker build -f 02-docker/production/Dockerfile -t agent-production .
docker images | grep agent
```

Kết quả cần điền sau khi chạy Docker:

```text
Develop: TODO: output from `docker images agent-develop`
Production: TODO: output from `docker images agent-production`
Difference: TODO: calculate after both sizes are known
```

Ghi chú: trong phiên làm việc này Docker API bị từ chối quyền truy cập, nên phần số MB thật cần chạy lại trên máy có Docker permission.

### Exercise 2.4: Docker Compose architecture

Theo `02-docker/production/docker-compose.yml`, stack gồm:

| Service | Vai trò |
|---------|--------|
| `agent` | FastAPI AI agent, chạy code production |
| `redis` | Cache/session/rate limiting storage |
| `qdrant` | Vector database cho RAG |
| `nginx` | Reverse proxy và load balancer |

Luồng traffic:

```text
Client
  -> Nginx port 80/443
  -> agent:8000
  -> Redis / Qdrant qua Docker internal network
```

Nginx trong `02-docker/production/nginx/nginx.conf`:

- Dùng upstream `agent_backend`.
- Proxy toàn bộ request vào agent.
- Thêm security headers.
- Có rate limiting `10r/s` theo IP.
- Route `/health` riêng và tắt access log cho health check.

Expected local tests:

```bash
curl http://localhost/health
```

Expected:

```json
{"status":"ok"}
```

```bash
curl -X POST http://localhost/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"Explain microservices"}'
```

Expected: response JSON có field `answer`.

## Part 3: Cloud Deployment

### Exercise 3.1: Railway deployment

Theo `03-cloud-deployment/railway/app.py`, Railway demo có:

- `GET /`
- `GET /health`
- `POST /ask`

Railway-ready behavior:

- App đọc port từ env:
  ```python
  port = int(os.getenv("PORT", 8000))
  ```
- Server bind `0.0.0.0`.
- `/health` trả status, uptime, platform, timestamp.

Railway URL:

```text
https://agent-production-c184.up.railway.app
```

Screenshot:

```text
TODO: screenshots/railway-dashboard.png
```

Expected health test:

```bash
curl https://agent-production-c184.up.railway.app/health
```

Expected response shape:

```json
{
  "status": "ok",
  "uptime_seconds": 1.0,
  "platform": "Railway",
  "timestamp": "..."
}
```

Expected POST test:

```bash
curl -X POST https://agent-production-c184.up.railway.app/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"Railway deployment là gì?"}'
```

Expected response shape:

```json
{
  "question": "Railway deployment là gì?",
  "answer": "...",
  "platform": "Railway"
}
```

### Exercise 3.2: Railway vs Render config

| Item | Railway | Render |
|------|---------|--------|
| Config file | `03-cloud-deployment/railway/railway.toml` | `03-cloud-deployment/render/render.yaml` |
| Build mode | `builder = "NIXPACKS"` | `runtime: python`, `buildCommand` |
| Start command | `uvicorn app:app --host 0.0.0.0 --port $PORT` | `uvicorn app:app --host 0.0.0.0 --port $PORT` |
| Health check | `healthcheckPath = "/health"` | `healthCheckPath: /health` |
| Env vars | Set bằng Railway Dashboard/CLI | Set trong Render dashboard hoặc YAML |
| Auto deploy | Railway project/service deploy | `autoDeploy: true` khi push GitHub |
| Extra services | Tạo service/addon riêng | `render.yaml` khai báo cả web service và Redis |

Nhận xét:

- Railway đơn giản hơn cho MVP/demo, ít YAML hơn.
- Render Blueprint mô tả infrastructure rõ hơn trong `render.yaml`.
- Cả hai đều cần app đọc `$PORT` từ environment.

## Part 4: API Security

### Exercise 4.1: API Key authentication

Trong `04-api-gateway/develop/app.py`:

- API key đọc từ env:
  ```python
  API_KEY = os.getenv("AGENT_API_KEY", "demo-key-change-in-production")
  ```
- Header cần gửi:
  ```text
  X-API-Key: <key>
  ```
- Endpoint public:
  ```text
  GET /
  GET /health
  ```
- Endpoint protected:
  ```text
  POST /ask
  ```

Expected tests:

Không có key:

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"hello"}'
```

Expected:

```json
{
  "detail": "Missing API key. Include header: X-API-Key: <your-key>"
}
```

Sai key:

```bash
curl -X POST http://localhost:8000/ask \
  -H "X-API-Key: wrong-key" \
  -H "Content-Type: application/json" \
  -d '{"question":"hello"}'
```

Expected:

```json
{"detail":"Invalid API key."}
```

Đúng key:

```bash
AGENT_API_KEY=my-secret-key python app.py

curl -X POST http://localhost:8000/ask \
  -H "X-API-Key: my-secret-key" \
  -H "Content-Type: application/json" \
  -d '{"question":"hello"}'
```

Expected response shape:

```json
{
  "question": "hello",
  "answer": "..."
}
```

### Exercise 4.2: JWT authentication

Trong `04-api-gateway/production/auth.py`:

- JWT dùng `HS256`.
- Secret đọc từ env `JWT_SECRET`.
- Token hết hạn sau `60` phút.
- Demo users:
  - `student / demo123`, role `user`
  - `teacher / teach456`, role `admin`

Lấy token:

```bash
curl -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/json" \
  -d '{"username":"student","password":"demo123"}'
```

Expected response shape:

```json
{
  "access_token": "...",
  "token_type": "bearer",
  "expires_in_minutes": 60,
  "hint": "Include in header: Authorization: Bearer ..."
}
```

Dùng token gọi API:

```bash
TOKEN="<token_from_login>"

curl -X POST http://localhost:8000/ask \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question":"what is docker?"}'
```

Expected response shape:

```json
{
  "question": "what is docker?",
  "answer": "...",
  "usage": {
    "requests_remaining": 9,
    "budget_remaining_usd": 0.000123
  }
}
```

Không có token:

```json
{
  "detail": "Authentication required. Include: Authorization: Bearer <token>"
}
```

### Exercise 4.3: Rate limiting

Trong `04-api-gateway/production/rate_limiter.py`:

- Algorithm: Sliding Window Counter.
- User limit: `10 req/min`.
- Admin limit: `100 req/min`.
- Data structure: `dict[str, deque]`, mỗi user có một deque timestamps.
- Khi vượt limit, app raise `HTTPException(429)`.

Expected rate-limit test:

```bash
TOKEN="<student_token>"

for i in $(seq 1 20); do
  curl -s -X POST http://localhost:8000/ask \
    -H "Authorization: Bearer $TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"question":"what is docker?"}'
  echo
done
```

Expected behavior:

- Requests `1-10`: pass.
- Request `11+`: bị chặn `429 Too Many Requests`.

Expected 429 response shape:

```json
{
  "detail": {
    "error": "Rate limit exceeded",
    "limit": 10,
    "window_seconds": 60,
    "retry_after_seconds": 60
  }
}
```

### Exercise 4.4: Cost guard implementation

Trong `04-api-gateway/production/cost_guard.py`:

- Mục tiêu: tránh bill LLM tăng ngoài kiểm soát.
- Mỗi user có daily budget mặc định `$1/day`.
- Global budget mặc định `$10/day`.
- Token price:
  - Input: `$0.00015 / 1K tokens`
  - Output: `$0.0006 / 1K tokens`
- Usage lưu in-memory bằng `UsageRecord`.
- `check_budget(user_id)` chạy trước khi gọi LLM.
- `record_usage(user_id, input_tokens, output_tokens)` ghi nhận usage sau khi gọi LLM.

Luồng bảo vệ trong `04-api-gateway/production/app.py`:

```text
Request
  -> JWT verify
  -> Role-based rate limit
  -> Cost budget check
  -> Mock LLM
  -> Record usage
  -> Response
```

Khi user vượt budget:

```json
{
  "detail": {
    "error": "Daily budget exceeded",
    "used_usd": 1.0,
    "budget_usd": 1.0,
    "resets_at": "midnight UTC"
  }
}
```

Production note:

- Code hiện tại dùng in-memory demo.
- Nếu scale nhiều instance, usage/budget nên lưu vào Redis hoặc database.

## Part 5: Scaling & Reliability

### Exercise 5.1: Health checks

Trong `05-scaling-reliability/develop/app.py`:

- `GET /health`: liveness probe.
- `GET /ready`: readiness probe.
- `POST /ask`: chỉ xử lý nếu `_is_ready=True`.

`/health` kiểm tra:

- uptime
- version
- environment
- timestamp
- memory status nếu có `psutil`

Expected `/health` response shape:

```json
{
  "status": "ok",
  "uptime_seconds": 76.4,
  "version": "1.0.0",
  "environment": "development",
  "timestamp": "...",
  "checks": {
    "memory": {
      "status": "ok",
      "used_percent": 76.5
    }
  }
}
```

Expected `/ready` response:

```json
{
  "ready": true,
  "in_flight_requests": 0
}
```

### Exercise 5.2: Graceful shutdown

Trong `05-scaling-reliability/develop/app.py`:

- `lifespan()` set `_is_ready=True` sau startup.
- Khi shutdown, `_is_ready=False`.
- Middleware `track_requests` tăng/giảm `_in_flight_requests`.
- Shutdown chờ request đang xử lý hoàn thành tối đa `30` giây.
- `handle_sigterm()` log signal, uvicorn tự trigger graceful shutdown.

Flow:

```text
Platform sends SIGTERM
  -> app logs signal
  -> readiness becomes false
  -> load balancer stops routing new traffic
  -> app waits for in-flight requests
  -> shutdown complete
```

Ý nghĩa:

- Request đang chạy không bị cắt giữa chừng.
- Deploy/restart an toàn hơn.
- Load balancer biết khi nào ngừng gửi traffic mới.

### Exercise 5.3: Stateless design

Trong `05-scaling-reliability/production/app.py`:

- Session không lưu trong memory của một instance duy nhất.
- App ưu tiên dùng Redis:
  ```python
  REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
  _redis = redis.from_url(REDIS_URL, decode_responses=True)
  ```
- Nếu Redis available: `USE_REDIS=True`.
- Nếu Redis không available: fallback in-memory và log cảnh báo không scalable.

Các function chính:

- `save_session(session_id, data, ttl_seconds=3600)`
- `load_session(session_id)`
- `append_to_history(session_id, role, content)`

Vì sao cần Redis:

```text
Request 1 -> Instance A -> lưu history vào Redis
Request 2 -> Instance B -> đọc lại history từ Redis
```

Nếu lưu memory local, request 2 vào instance khác sẽ mất session.

### Exercise 5.4: Load balancing

Trong `05-scaling-reliability/production/docker-compose.yml`:

- `agent`: FastAPI app, có thể scale nhiều replicas.
- `redis`: storage dùng chung.
- `nginx`: load balancer port `8080:80`.

Trong `nginx.conf`:

- Upstream:
  ```nginx
  upstream agent_cluster {
      server agent:8000;
      keepalive 16;
  }
  ```
- Docker Compose DNS `agent` round-robin tới các replicas.
- Header `X-Served-By` giúp quan sát upstream instance.
- `proxy_next_upstream` retry khi error/timeout/503.

Command:

```bash
cd 05-scaling-reliability/production
docker compose up --scale agent=3
```

Architecture:

```text
Client
  -> Nginx localhost:8080
  -> Agent replica 1 / 2 / 3
  -> Redis
```

### Exercise 5.5: Test stateless

Script: `05-scaling-reliability/production/test_stateless.py`.

Test scenario:

1. Tạo session mới bằng request đầu tiên.
2. Gửi 5 câu hỏi liên tiếp với cùng `session_id`.
3. Quan sát field `served_by` để biết request được xử lý bởi instance nào.
4. Gọi `/chat/{session_id}/history`.
5. Kiểm tra history vẫn đủ dù request có thể vào nhiều instance khác nhau.

Expected result:

```text
Total requests: 5
Instances used: {...}
Session history preserved across all instances via Redis
```

Expected response shape từ `/chat`:

```json
{
  "session_id": "...",
  "question": "What is Docker?",
  "answer": "...",
  "turn": 1,
  "served_by": "instance-xxxxxx",
  "storage": "redis"
}
```

Expected history response:

```json
{
  "session_id": "...",
  "messages": [
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
  ],
  "count": 10
}
```

## Final Project Summary

Final implementation nằm trong `06-lab-complete/`.

Đã hoàn thành:

- FastAPI production app.
- Environment-based config.
- API key authentication.
- Rate limiting.
- Monthly cost guard.
- Mock LLM.
- Health and readiness probes.
- Metrics endpoint.
- Structured JSON logging.
- Graceful shutdown.
- Multi-stage Dockerfile.
- Docker Compose stack.
- Railway and Render deployment config.

Production readiness checker:

```text
Result: 20/20 checks passed (100%)
```
