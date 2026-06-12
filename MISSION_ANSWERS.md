# Day 12 Lab - Mission Answers

## Part 1: Localhost vs Production

### Exercise 1.1: Anti-patterns found
1. Hardcoded `OPENAI_API_KEY` and `DATABASE_URL` in code. If the repo is pushed to GitHub, secrets are exposed.
2. No environment-based configuration. Values like `DEBUG`, `MAX_TOKENS`, host, and port are fixed in source code.
3. Debug logging uses `print()` and logs sensitive data, including the API key.
4. No `/health` endpoint, so a cloud platform cannot detect whether the app is alive.
5. The server binds to `localhost`, which only works on the developer machine and not inside a public container.
6. The port is hardcoded to `8000`, while platforms like Railway inject the port via the `PORT` environment variable.
7. `reload=True` is enabled, which is useful for local development but not safe for production.
8. No graceful shutdown handler, so in-flight requests may be interrupted when the platform stops the container.

### Exercise 1.3: Comparison table
| Feature | Basic | Advanced | Why Important? |
|---------|-------|----------|----------------|
| Config | Hardcoded values | Environment variables | Allows the same image to run in local, staging, and production. |
| Secrets | Secrets in source code | Secrets read from env vars | Prevents leaking credentials in Git or logs. |
| Host binding | `localhost` | `0.0.0.0` | Containers must listen on all interfaces to receive external traffic. |
| Port | Fixed `8000` | `PORT` from env | Cloud platforms provide dynamic ports. |
| Health check | Missing | `/health` endpoint | Platform can restart unhealthy containers. |
| Readiness | Missing | `/ready` endpoint | Load balancer can route only to ready instances. |
| Logging | `print()` | Structured JSON logging | Easier to search, parse, and alert from logs. |
| Shutdown | No handling | SIGTERM/lifespan handling | Lets the app finish work before stopping. |
| Debug mode | Always enabled | Controlled by `DEBUG` | Avoids development behavior in production. |

## Part 2: Docker

### Exercise 2.1: Dockerfile questions
1. Base image: `python:3.11` in the basic Dockerfile.
2. Working directory: `/app`.
3. `COPY requirements.txt` is placed before copying app code so Docker can reuse the dependency install layer when only source code changes.
4. `CMD` provides the default command for the container and can be overridden at runtime. `ENTRYPOINT` defines the main executable and is harder to override.

### Exercise 2.3: Image size comparison
- Develop: TODO: fill after running `docker images agent-develop`
- Production: TODO: fill after running `docker images agent-production`
- Difference: TODO: calculate after both image sizes are known

Notes:
- The production image is smaller because it uses `python:3.11-slim`.
- It uses a multi-stage build: the builder stage installs/builds dependencies, while the runtime stage copies only the installed packages and app code.
- The runtime stage also runs as a non-root user, which is safer for production.

### Exercise 2.4: Docker Compose architecture
Services:
- `agent`: FastAPI production agent.
- `redis`: shared storage/cache service for production-style architecture.

Communication:
- The agent reads `REDIS_URL` from environment variables.
- Docker Compose creates an internal network so services can reach each other by service name, for example `redis://redis:6379/0`.

## Part 3: Cloud Deployment

### Exercise 3.1: Railway deployment
- URL: TODO: paste Railway public URL here
- Screenshot: TODO: add screenshot path, for example `screenshots/railway-dashboard.png`

Steps used:
1. Linked or initialized the Railway project.
2. Created a Railway service for the agent.
3. Set production environment variables in Railway.
4. Deployed with `railway up`.
5. Generated a public domain with `railway domain`.

### Exercise 3.2: Railway vs Render config
| Item | Railway | Render |
|------|---------|--------|
| Config file | `railway.toml` | `render.yaml` |
| Build | Dockerfile or Railway builder | Blueprint from YAML |
| Runtime port | Uses Railway-provided `PORT` env var | Uses service/env config |
| Health check | `healthcheckPath = "/health"` | Health check path in service config |
| Variables | Set in Railway dashboard or CLI | Set in Render dashboard/Blueprint |

## Part 4: API Security

### Exercise 4.1: API key authentication
The final app checks the `X-API-Key` header in `app/auth.py`.

Behavior:
- Missing key returns `401`.
- Wrong key returns `401`.
- Correct key allows the request.

Key rotation:
1. Generate a new secret value.
2. Update `AGENT_API_KEY` in Railway/Render variables.
3. Redeploy or restart the service.
4. Update trusted clients to use the new key.

Example tests:
```bash
# Missing key: expected 401
curl -X POST https://TODO-your-domain/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"Hello"}'

# Correct key: expected 200
curl -X POST https://TODO-your-domain/ask \
  -H "X-API-Key: YOUR_KEY" \
  -H "Content-Type: application/json" \
  -d '{"question":"Hello"}'
```

### Exercise 4.2: JWT authentication
JWT flow:
1. User logs in with credentials.
2. Server validates the user.
3. Server signs a token using `JWT_SECRET`.
4. Client sends `Authorization: Bearer <token>` on later requests.
5. Server verifies signature and expiry before allowing access.

The final Lab 06 app uses API key authentication for the deployed `/ask` endpoint because it is simpler and enough for this production agent exercise. The config still keeps `JWT_SECRET` as a production secret.

### Exercise 4.3: Rate limiting
Algorithm used: sliding window.

How it works:
1. Each API key has a deque of request timestamps.
2. On every request, timestamps older than 60 seconds are removed.
3. If the remaining count is greater than or equal to `RATE_LIMIT_PER_MINUTE`, the app returns `429`.
4. Otherwise, the current timestamp is recorded and the request continues.

Current implementation file: `06-lab-complete/app/rate_limiter.py`.

### Exercise 4.4: Cost guard implementation
The app estimates cost from input/output token counts and records monthly spend in `06-lab-complete/app/cost_guard.py`.

Approach:
- Estimate input tokens from question length.
- Estimate output tokens from answer length.
- Convert token counts to USD using simple per-1K-token prices.
- Compare accumulated monthly spend against `MONTHLY_BUDGET_USD`.
- Return `503` if the budget is exhausted.

For a real multi-instance production system, the same logic should store usage in Redis or a database so all replicas share the same budget state.

## Part 5: Scaling & Reliability

### Exercise 5.1: Health checks
Implemented endpoints:
- `GET /health`: liveness probe, returns process status, version, environment, uptime, and checks.
- `GET /ready`: readiness probe, returns `{"ready": true}` when the app has completed startup.

### Exercise 5.2: Graceful shutdown
The app uses FastAPI lifespan and a SIGTERM handler.

Why it matters:
- Cloud platforms send SIGTERM during redeploys or restarts.
- The app should stop accepting new traffic and let in-flight work finish.
- This avoids dropped requests and inconsistent state.

### Exercise 5.3: Stateless design
The API does not keep conversation state in local memory for correctness. Request-specific state is passed in the request and response.

Current simple in-memory items:
- Request counters for simple metrics.
- Rate limit windows.
- Cost tracking.

Production note:
- These can move to Redis for true stateless horizontal scaling across multiple replicas.

### Exercise 5.4: Load balancing
Local scaling command:
```bash
docker compose up --build --scale agent=3
```

Expected behavior:
- Docker Compose starts multiple `agent` replicas.
- A load balancer such as Nginx can distribute traffic across replicas.
- If one replica fails, traffic can continue to healthy replicas.

### Exercise 5.5: Test stateless
Expected test:
1. Start multiple replicas.
2. Send requests to the public endpoint.
3. Stop one replica.
4. Send another request.
5. The request should still work because no required user session is stored only in one instance.

## Final Project Summary

The final `06-lab-complete` project includes:
- FastAPI production app.
- Environment-based configuration.
- API key authentication.
- Rate limiting.
- Cost guard.
- Health and readiness probes.
- Structured JSON logging.
- Graceful shutdown.
- Multi-stage Dockerfile.
- Docker Compose stack.
- Railway and Render deployment config.
