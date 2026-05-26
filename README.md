# SOL Harvest

**Decentralized Compute-Sharing Platform Powered by Solana**

[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue.svg)](https://python.org)
[![Next.js 14](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg)](https://fastapi.tiangolo.com)
[![Solana](https://img.shields.io/badge/Solana-Devnet-9945FF.svg)](https://solana.com)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg)](https://docker.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Overview

SOL Harvest is a decentralized compute-sharing platform where idle hardware meets on-demand workloads.

- **Providers** install a lightweight agent on their machines, share CPU/GPU power, and earn SOL (Solana cryptocurrency) for every task they complete.
- **Consumers** rent compute power for AI inference, rendering, batch processing, and custom containerized tasks -- paying only for what they use.

The platform handles matching, payment escrow, task isolation, and reputation scoring so both sides can transact with confidence.

---

## How It Works

1. **Provider installs the agent** on their machine (bare metal or VM).
2. **Agent detects hardware** (CPU cores, RAM, GPU model/VRAM, disk) and runs an optional benchmark.
3. **Agent connects to the coordinator** via WebSocket with automatic reconnect and JWT-based authentication.
4. **Consumer creates a task** specifying a Docker image, command, resource requirements, and timeout.
5. **Coordinator matches the task** to the best available node based on reliability score, available resources, and price.
6. **Estimated cost is held in escrow** from the consumer's wallet balance before dispatch.
7. **Task is dispatched** to the provider node over the WebSocket connection.
8. **Agent runs the task** in an isolated Docker container (`network=none`, read-only filesystem, all capabilities dropped, resource limits enforced).
9. **On completion**, the result is sent back to the coordinator. Actual cost is calculated based on real execution time. The provider receives payment minus a 5% platform fee.
10. **Heartbeat system** monitors node health continuously. Nodes that miss heartbeats are marked offline and tasks are rescheduled.

---

## Architecture

```
                         +-------------------+
                         |     Frontend      |
                         |   (Next.js 14)    |
                         +--------+----------+
                                  |
                                  v
                         +-------------------+
                         |      Nginx        |
                         | (Reverse Proxy /  |
                         |  SSL Termination) |
                         +--------+----------+
                                  |
                    +-------------+-------------+
                    |                           |
                    v                           v
         +-------------------+       +-------------------+
         |   Coordinator     |       |   WebSocket /ws   |
         |    (FastAPI)      |       |   (same process)  |
         +--------+----------+       +--------+----------+
                  |                            |
         +--------+--------+                  |
         |                 |                  |
         v                 v                  v
+----------------+  +------------+   +-------------------+
|  PostgreSQL 16 |  |  Redis 7   |   |   Provider Agent  |
|  (persistent   |  | (cache,    |   |    (Python)       |
|   storage)     |  |  pub/sub,  |   |                   |
+----------------+  |  sessions) |   | Runs tasks in     |
                    +------------+   | Docker containers |
                                     +-------------------+
```

**Data Flow:**
- REST API calls: `Frontend -> Nginx -> Coordinator -> PostgreSQL`
- Real-time updates: `Agent <-> WebSocket <-> Coordinator <-> Redis (pub/sub)`
- Task execution: `Coordinator dispatches -> Agent -> Docker container -> Result back`

---

## Features

- **JWT Authentication** with access/refresh token rotation
- **Real-time WebSocket Communication** with auto-reconnect and heartbeat monitoring
- **Docker-based Task Isolation** with full security hardening (no network, read-only fs, dropped capabilities)
- **Solana Payment Integration** with escrow holds, on-chain verification, and automatic payouts
- **Intelligent Task Scheduling** with node matching by reliability score, available resources, and price
- **Prometheus Metrics** and structured JSON logging for observability
- **Rate Limiting** on all API endpoints (slowapi)
- **Node Reputation/Reliability Scoring** based on task success rates and uptime
- **Concurrency Limits** per node to prevent overloading
- **Admin Panel** for platform management (users, nodes, system stats)

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend API | Python 3.11, FastAPI, SQLAlchemy 2.0 (async), Pydantic |
| Frontend | Next.js 14 (App Router), React 18, Tailwind CSS, Shadcn UI |
| Agent | Python 3.11, Docker SDK, WebSocket client |
| Database | PostgreSQL 16 with Alembic migrations |
| Cache/PubSub | Redis 7 |
| Payments | Solana Web3.js / solders |
| Proxy | Nginx with WebSocket support |
| Orchestration | Docker Compose |
| Testing | pytest (async), Jest |

---

## Quick Start

### Prerequisites

- Docker and Docker Compose v2
- Git

### Steps

```bash
# Clone the repository
git clone https://github.com/harshaJeeter/solharvest.git
cd solharvest/harvest

# Create environment file
cp .env.example .env

# Generate a secure JWT secret and add it to .env
echo "JWT_SECRET=$(openssl rand -hex 32)" >> .env

# Start all services
docker compose up -d

# Run database migrations
docker compose exec coordinator alembic upgrade head

# Seed the admin user
docker compose exec coordinator python /app/scripts/seed_admin.py

# Visit the frontend
# http://localhost:3000
```

The platform will be available at:
- **Frontend:** http://localhost:3000
- **API:** http://localhost:8000/api/v1
- **API Docs (Swagger):** http://localhost:8000/docs

---

## Development Setup

For local development without Docker (services like PostgreSQL and Redis still need to run separately or via `docker compose up db redis -d`):

### Backend (Coordinator)

```bash
cd harvest/coordinator
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Set environment variables or use .env in harvest/
export DATABASE_URL="postgresql+asyncpg://harvest:harvest_secret@localhost:5432/harvest"
export REDIS_URL="redis://localhost:6379/0"
export JWT_SECRET="$(openssl rand -hex 32)"

# Run migrations
alembic upgrade head

# Start the server with hot-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd harvest/frontend
pnpm install
pnpm dev
# Runs on http://localhost:3000
```

### Agent

```bash
cd harvest/agent
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run the agent (requires a valid JWT token and Docker access)
python agent.py --token <YOUR_JWT_TOKEN> --coordinator ws://localhost:8000/ws
```

---

## Environment Variables

All configuration is done via the `.env` file in the `harvest/` directory.

| Variable | Description | Default |
|----------|-------------|---------|
| `APP_NAME` | Application name | `SOL Harvest` |
| `DEBUG` | Enable debug mode | `false` |
| `API_PREFIX` | API route prefix | `/api/v1` |
| `DATABASE_URL` | PostgreSQL async connection string | `postgresql+asyncpg://harvest:harvest_secret@db:5432/harvest` |
| `REDIS_URL` | Redis connection string | `redis://redis:6379/0` |
| `JWT_SECRET` | **Required.** Secret key for JWT signing | _(empty - must set)_ |
| `JWT_ALGORITHM` | JWT signing algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token TTL | `30` |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token TTL | `7` |
| `SOLANA_RPC_URL` | Solana JSON-RPC endpoint | `https://api.devnet.solana.com` |
| `PLATFORM_WALLET_SECRET` | Platform wallet private key for payouts | _(empty)_ |
| `PLATFORM_FEE_PERCENT` | Fee taken from provider earnings | `5.0` |
| `MIN_PAYOUT_SOL` | Minimum payout threshold | `0.01` |
| `ESCROW_ACCOUNT_SEED` | Seed phrase for escrow PDA | `sol-harvest-escrow` |
| `MAX_TASK_DURATION_MINUTES` | Maximum allowed task timeout | `480` |
| `MAX_TASK_MEMORY_MB` | Maximum memory per task container | `8192` |
| `MAX_TASK_CPU_CORES` | Maximum CPU cores per task | `8` |
| `TASK_PRICE_PER_HOUR_SOL` | Base price per compute-hour | `0.1` |
| `HEARTBEAT_TIMEOUT_SECONDS` | Seconds before a node is considered stale | `60` |
| `MAX_MISSED_HEARTBEATS` | Missed heartbeats before marking offline | `3` |
| `RATE_LIMIT_PER_MINUTE` | Global rate limit per IP | `60` |
| `CORS_ORIGINS` | Allowed CORS origins (JSON array) | `["http://localhost:3000","http://localhost:8000"]` |

---

## API Reference

Base URL: `http://localhost:8000/api/v1`

### Authentication

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/auth/register` | No | Register a new user account |
| POST | `/auth/login` | No | Login and receive access/refresh tokens |
| POST | `/auth/refresh` | No | Refresh an expired access token |
| GET | `/auth/me` | Yes | Get current user profile |
| PUT | `/auth/me` | Yes | Update current user profile |

### Nodes

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/nodes` | Yes | List current user's registered nodes |
| POST | `/nodes/register` | Yes | Register a new compute node |
| GET | `/nodes/available` | Yes | List available compute nodes for task matching |
| GET | `/nodes/:id` | Yes | Get detailed info for a specific node |
| DELETE | `/nodes/:id` | Yes | Remove/deregister a node |

### Tasks

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/tasks/create` | Yes | Create a new compute task |
| GET | `/tasks` | Yes | List tasks (paginated, filterable) |
| GET | `/tasks/:id` | Yes | Get task details including output |
| POST | `/tasks/:id/cancel` | Yes | Cancel a running or queued task |

### Payments

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/payments/wallet/balance` | Yes | Get wallet balance |
| POST | `/payments/wallet/deposit` | Yes | Record a verified SOL deposit |
| POST | `/payments/wallet/withdraw` | Yes | Withdraw SOL to external wallet |
| GET | `/payments/transactions` | Yes | List transaction history |

### Admin

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/admin/nodes` | Admin | List all nodes across all users |
| GET | `/admin/users` | Admin | List all registered users |

### Platform

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/stats` | No | Public platform statistics |
| GET | `/health` | No | Health check endpoint |

---

## WebSocket Protocol

### Connection

Agents connect to `ws://<host>/ws/node/<node_id>`. Authentication is performed via the first message after connection (not URL parameters).

### Messages from Agent to Coordinator

| Type | Description | Data Fields |
|------|-------------|-------------|
| `node_register` | Register node with hardware info | `hardware`, `version`, `name` |
| `heartbeat` | Periodic health signal | `cpu_percent`, `ram_percent`, `disk_percent`, `active_tasks` |
| `task_complete` | Report task completion | `task_id`, `output`, `error_log`, `exit_code` |
| `task_log` | Stream task log output | `task_id`, `line`, `stream` |
| `benchmark_result` | Report benchmark scores | `cpu_score`, `gpu_score`, `io_score` |
| `node_shutdown` | Graceful disconnect | `reason` |
| `pong` | Response to server ping | `{}` |

### Messages from Coordinator to Agent

| Type | Description | Data Fields |
|------|-------------|-------------|
| `run_task` | Dispatch a task for execution | `task_id`, `docker_image`, `command`, `resources`, `timeout` |
| `cancel_task` | Cancel a running task | `task_id`, `reason` |
| `update_config` | Push configuration updates | `config` |
| `ping` | Liveness check | `{}` |
| `error` | Error notification | `message` |

### Message Format

```json
{
  "type": "heartbeat",
  "data": {
    "cpu_percent": 45.2,
    "ram_percent": 62.1,
    "disk_percent": 38.0,
    "active_tasks": 1
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

---

## Project Structure

```
harvest/
├── coordinator/              # FastAPI backend service
│   ├── app/
│   │   ├── api/
│   │   │   ├── admin.py     # Admin endpoints
│   │   │   ├── auth.py      # Authentication endpoints
│   │   │   ├── deps.py      # Dependency injection (auth, DB)
│   │   │   ├── nodes.py     # Node management endpoints
│   │   │   ├── payments.py  # Payment/wallet endpoints
│   │   │   ├── router.py    # Main router (health, stats)
│   │   │   └── tasks.py     # Task CRUD endpoints
│   │   ├── models/
│   │   │   ├── node.py      # Node SQLAlchemy model
│   │   │   ├── rating.py    # Node rating model
│   │   │   ├── task.py      # Task model
│   │   │   ├── transaction.py # Payment transaction model
│   │   │   └── user.py      # User model
│   │   ├── schemas/         # Pydantic request/response schemas
│   │   ├── services/        # Business logic layer
│   │   │   ├── auth_service.py
│   │   │   ├── health_service.py
│   │   │   ├── node_service.py
│   │   │   ├── payment_service.py
│   │   │   ├── rating_service.py
│   │   │   └── task_service.py
│   │   ├── utils/
│   │   │   ├── crypto.py    # Solana transaction helpers
│   │   │   ├── logging_setup.py
│   │   │   └── rate_limit.py
│   │   ├── websocket/
│   │   │   ├── auth_ws.py   # WebSocket auth handling
│   │   │   ├── handlers.py  # Message dispatch and handlers
│   │   │   ├── manager.py   # Connection manager
│   │   │   └── types.py     # Message type definitions
│   │   ├── workers/
│   │   │   ├── heartbeat_checker.py  # Stale node detection
│   │   │   ├── payout_worker.py      # Automatic provider payouts
│   │   │   └── task_worker.py        # Task scheduling loop
│   │   ├── config.py        # Pydantic settings
│   │   ├── database.py      # Async SQLAlchemy engine/session
│   │   └── main.py          # FastAPI app entry point
│   ├── alembic/              # Database migrations
│   ├── tests/                # pytest test suite
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                 # Next.js 14 web application
│   ├── app/                  # App Router pages
│   │   ├── admin/            # Admin panel
│   │   ├── dashboard/        # User dashboard (nodes, tasks, billing)
│   │   ├── login/
│   │   ├── register/
│   │   └── layout.tsx
│   ├── components/
│   │   ├── dashboard/        # Dashboard widgets
│   │   ├── layout/           # Header, sidebar, footer
│   │   ├── nodes/            # Node management UI
│   │   ├── payments/         # Wallet and transactions UI
│   │   ├── tasks/            # Task creation and listing
│   │   └── ui/              # Shadcn UI primitives
│   ├── lib/
│   │   ├── api-client.ts     # API client with auth
│   │   ├── auth.ts           # Token management
│   │   ├── solana-wallet.ts  # Solana wallet integration
│   │   ├── utils.ts          # Shared utilities
│   │   └── websocket.ts      # WebSocket hook
│   ├── Dockerfile
│   └── package.json
├── agent/                    # Provider node agent
│   ├── agent.py              # Main entry point
│   ├── benchmark.py          # Hardware benchmarking
│   ├── config.py             # Agent configuration
│   ├── hardware.py           # Hardware detection
│   ├── monitor.py            # System metrics collection
│   ├── task_runner.py        # Docker task execution
│   ├── utils.py              # Logging and helpers
│   ├── websocket_client.py   # WebSocket client with reconnect
│   └── Dockerfile
├── nginx/                    # Reverse proxy
│   ├── nginx.conf
│   └── Dockerfile
├── scripts/
│   ├── seed_admin.py         # Create initial admin user
│   └── deploy.sh             # Production deployment
├── docker-compose.yml        # Production configuration
├── docker-compose.dev.yml    # Development overrides
├── Makefile                  # Development shortcuts
└── .env.example              # Environment variable template
```

---

## Security

SOL Harvest implements multiple layers of security:

- **Password Hashing:** All passwords are hashed with bcrypt before storage
- **JWT Tokens with Expiry:** Short-lived access tokens (30 min) with longer refresh tokens (7 days)
- **Rate Limiting:** All endpoints are rate-limited via slowapi to prevent abuse
- **Docker Task Isolation:**
  - `network_mode: none` -- no network access from task containers
  - Read-only root filesystem
  - All Linux capabilities dropped (`cap_drop: ALL`)
  - `no-new-privileges` security option
  - CPU and memory resource limits enforced
- **Escrow Balance Checks:** Tasks cannot be created without sufficient balance, preventing negative balances
- **Startup Guard:** The coordinator rejects the default JWT secret (`dev-secret-change-me`) in production mode
- **WebSocket Authentication:** Auth is performed via the first message payload, not URL query parameters (prevents token leakage in logs)
- **Concurrency Limits:** Each node has a maximum concurrent task limit to prevent resource flooding
- **Transaction Replay Protection:** Deposit signatures are deduplicated to prevent double-crediting

---

## Deployment

### Production with Docker Compose

```bash
cd harvest

# Set production environment variables
cp .env.example .env
# Edit .env with production values:
#   - Strong JWT_SECRET (openssl rand -hex 32)
#   - Production DATABASE_URL
#   - Solana mainnet RPC URL
#   - Platform wallet keys
#   - Set DEBUG=false

# Build and start
docker compose up -d --build

# Run migrations
docker compose exec coordinator alembic upgrade head

# Seed admin account
docker compose exec coordinator python /app/scripts/seed_admin.py
```

### Production Checklist

- [ ] Generate strong `JWT_SECRET` (min 32 bytes)
- [ ] Set `DEBUG=false`
- [ ] Configure production PostgreSQL with backups
- [ ] Set up Redis with persistence (AOF/RDB)
- [ ] Configure Nginx with SSL certificates (Let's Encrypt)
- [ ] Set Solana RPC to mainnet-beta endpoint
- [ ] Configure `PLATFORM_WALLET_SECRET` for payouts
- [ ] Set up monitoring (Prometheus + Grafana)
- [ ] Configure log aggregation
- [ ] Set appropriate `CORS_ORIGINS` for your domain
- [ ] Enable PostgreSQL connection pooling (PgBouncer)
- [ ] Set resource limits in Docker Compose for each service

### Deployment Script

```bash
./harvest/scripts/deploy.sh
```

---

## Testing

### Run All Tests

```bash
cd harvest

# Via Docker Compose (recommended)
docker compose exec coordinator python -m pytest tests/ -v

# Or via Make
make test
```

### Run Specific Test Modules

```bash
# Auth tests
docker compose exec coordinator python -m pytest tests/test_auth.py -v

# Node tests
docker compose exec coordinator python -m pytest tests/test_nodes.py -v

# Task tests
docker compose exec coordinator python -m pytest tests/test_tasks.py -v

# WebSocket tests
docker compose exec coordinator python -m pytest tests/test_websocket.py -v
```

### Local Development Testing

```bash
cd harvest/coordinator
pip install -r requirements.txt
python -m pytest tests/ -v --tb=short
```

---

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Make your changes
4. Run the test suite and ensure all tests pass
5. Commit with a descriptive message (`git commit -m "feat: add your feature"`)
6. Push to your branch (`git push origin feature/your-feature`)
7. Open a Pull Request

### Commit Convention

Use [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` new features
- `fix:` bug fixes
- `docs:` documentation changes
- `refactor:` code refactoring
- `test:` adding or updating tests
- `chore:` maintenance tasks

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
