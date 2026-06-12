# My Production AI Agent

Production-ready FastAPI chatbot with JWT authentication, Redis-backed chat history, rate limiting, budget guard, and OpenAI calls through LangChain.

The local stack uses Docker images for all infrastructure:

- `postgres:16-alpine` for the `users` table and login/register flow
- `redis:7-alpine` for chat history, rate limiting, and budget tracking
- `nginx:1.27-alpine` as the public reverse proxy/load balancer

## Configure

Copy `.env.example` to `.env.local` and set real secrets:

```bash
JWT_SECRET=change-this-long-random-secret
SEED_ADMIN_USERNAME=student
SEED_ADMIN_PASSWORD=demo123456
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-4o-mini
OPENAI_TEMPERATURE=0.2
```

`OPENAI_API_KEY` is required for `/chat` and `/ready`. On startup, the app creates a PostgreSQL `users` table and seeds `SEED_ADMIN_USERNAME` if it does not exist.

## Run

```bash
docker compose up --build --scale agent=3
```

## Call The API

Get a JWT:

```bash
curl -X POST http://localhost:8080/auth/token \
  -H "Content-Type: application/json" \
  -d '{"username":"student","password":"demo123456"}'
```

Register a new user:

```bash
curl -X POST http://localhost:8080/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"alice-password"}'
```

Use the token with the chatbot:

```bash
TOKEN="<access_token>"

curl -X POST http://localhost:8080/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message":"Xin chào, bạn là ai?"}'
```

Check usage:

```bash
curl http://localhost:8080/usage \
  -H "Authorization: Bearer $TOKEN"
```
