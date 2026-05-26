# SOL Harvest

Decentralized compute-sharing platform powered by Solana. Users submit compute tasks, providers earn SOL by contributing their idle hardware.

## Architecture

```
+-----------+       +-------------+       +----------+
|  Frontend | <---> |    Nginx    | <---> | Coordinator |
|  (Next.js)|       | (Reverse    |       | (FastAPI)   |
+-----------+       |  Proxy)     |       +----------+
                    +-------------+            |
                                               v
                    +----------+         +-----------+
                    |  Redis   |         | PostgreSQL |
                    | (Cache/  |         | (Database) |
                    |  PubSub) |         +-----------+
                    +----------+
                         ^
                         |
                    +-----------+
                    |   Agent   | <-- Provider nodes
                    | (Python)  |
                    +-----------+
```

### Components

- **Coordinator** (`coordinator/`): FastAPI backend handling auth, task orchestration, payments, and WebSocket communication
- **Frontend** (`frontend/`): Next.js application with Shadcn UI for the user dashboard
- **Agent** (`agent/`): Python agent running on provider machines, executing tasks in Docker containers
- **Nginx** (`nginx/`): Reverse proxy routing traffic to coordinator and frontend

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Make

### Development

```bash
# Start all services in development mode
make start

# View logs
make logs

# Run database migrations
make migrate

# Seed admin user
make seed

# Run tests
make test

# Stop all services
make stop

# Remove all containers and volumes
make clean
```

### Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

Key variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://harvest:harvest_secret@db:5432/harvest` |
| `REDIS_URL` | Redis connection string | `redis://redis:6379/0` |
| `JWT_SECRET` | Secret key for JWT tokens | `dev-secret-change-me` |
| `SOLANA_RPC_URL` | Solana RPC endpoint | `https://api.devnet.solana.com` |
| `PLATFORM_FEE_PERCENT` | Platform fee on payments | `5.0` |
| `TASK_PRICE_PER_HOUR_SOL` | Default task price per hour | `0.1` |

## API Reference

Base URL: `http://localhost:8000/api/v1`

### Health Check

```
GET /api/v1/health
```

### Authentication

```
POST /api/v1/auth/register
POST /api/v1/auth/login
POST /api/v1/auth/refresh
```

### Nodes

```
GET    /api/v1/nodes
POST   /api/v1/nodes/register
GET    /api/v1/nodes/:id
DELETE /api/v1/nodes/:id
```

### Tasks

```
GET    /api/v1/tasks
POST   /api/v1/tasks
GET    /api/v1/tasks/:id
DELETE /api/v1/tasks/:id
```

### WebSocket

```
WS /ws/node/:node_id    - Node heartbeat and task assignment
WS /ws/task/:task_id    - Real-time task output streaming
```

## Deployment

```bash
# Production deployment
./scripts/deploy.sh

# Database backup
./scripts/backup.sh
```

## Project Structure

```
harvest/
├── coordinator/          # FastAPI backend
│   ├── app/
│   │   ├── api/         # REST API routes
│   │   ├── models/      # SQLAlchemy models
│   │   ├── websocket/   # WebSocket handlers
│   │   ├── config.py    # Settings
│   │   ├── database.py  # DB engine/session
│   │   └── main.py      # App entry point
│   ├── alembic/         # Database migrations
│   ├── tests/           # pytest tests
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/            # Next.js frontend
├── agent/               # Provider node agent
├── nginx/               # Reverse proxy
├── scripts/             # Deployment utilities
├── docker-compose.yml   # Production config
├── docker-compose.dev.yml  # Development overrides
├── Makefile             # Dev commands
└── .env.example         # Environment template
```

## License

MIT
