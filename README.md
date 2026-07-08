# Temporal_Multi_Agent_Orchestrator

# Multi-Agent Temporal Orchestrator

Production-ready orchestrator that runs multi-agent AI workflows durably using [Temporal](https://temporal.io). The workflow splits tasks into a **plan** (Planner), executes steps inside an **isolated sandbox** (Executor), and validates outputs (Reviewer).

## Highlights

- Durable Temporal workflows with retries, timeouts, and heartbeats
- Untrusted execution in hardened containers (`--network none`, read-only rootfs, dropped capabilities, CPU/memory limits)
- **gVisor** support via Docker `runsc` runtime on Linux; hardened Docker fallback on macOS
- FastAPI REST API with Server-Sent Events (SSE) for live run updates
- Langfuse-style structured JSON traces (file-backed; pluggable backend)
- Docker Compose for local full-stack development

## Architecture

```mermaid
flowchart LR
  Client -->|POST /runs| API[FastAPI]
  API -->|Start Workflow| Temporal[(Temporal Server)]
  Temporal --> Worker[Worker]
  Worker --> Planner[Planner Activity]
  Worker --> Executor[Executor Activity]
  Executor --> Sandbox[gVisor / Docker Sandbox]
  Worker --> Reviewer[Reviewer Activity]
  API --> Traces[Trace Store JSON]
  Worker --> Traces
```

## Quick start (local)

### Option A — Full stack with Docker Compose

```bash
cd multi-agent-temporal
cp .env.example .env
docker compose up --build
```

This starts Postgres, Temporal, API (`:8000`), and worker.

### Option B — API + worker on host, Temporal in Docker

```bash
cd multi-agent-temporal
chmod +x scripts/run_local.sh scripts/demo.sh
./scripts/run_local.sh
```

In another terminal:

```bash
./scripts/demo.sh
```

## API

| Endpoint | Description |
|----------|-------------|
| `POST /runs` | Start a workflow. Body: `{"task": "Summarize documents"}` |
| `GET /runs/{run_id}` | Workflow status from traces |
| `GET /runs/{run_id}/stream` | SSE stream of trace events |

### Example

```bash
TOKEN=$(JWT_SECRET=dev-secret-change-in-production python3 - <<'PY'
import os, jwt
print(jwt.encode({"sub":"test"}, os.environ["JWT_SECRET"], algorithm="HS256"))
PY
)

curl -X POST http://localhost:8000/runs \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"task":"Summarize documents"}'

curl -N -H "Authorization: Bearer $TOKEN" http://localhost:8000/runs/<run_id>/stream
```

## Tracing

Traces are emitted as structured JSON spans to `./traces/<workflow_id>.ndjson`. Each span includes:

- `trace_id`, `workflow_id`, `activity_name`, `start_time`, `end_time`, `duration`
- `status`, `retry_count`, `input`, `output`, `error`

Set `TRACE_BACKEND=langfuse` to route spans through the Langfuse writer stub (extend for production).

## Sandbox isolation model

Untrusted agent steps run in `ContainerSandboxRunner` with strict constraints:

| Control | Setting |
|---------|---------|
| Network | `--network none` (no host network) |
| Filesystem | `--read-only` root + tmpfs at `/tmp` |
| User | Non-root (`1000:1000` by default) |
| Resources | `--memory`, `--cpus`, `--pids-limit 64` |
| Privileges | `--cap-drop ALL`, `no-new-privileges` |

### gVisor vs Docker

| Runtime | When | How |
|---------|------|-----|
| **gVisor** (`runsc`) | Linux with gVisor installed | `SANDBOX_RUNTIME=gvisor` |
| **Docker** (hardened) | macOS / dev / fallback | `SANDBOX_RUNTIME=docker` (default) |

On macOS, gVisor is not available natively; the hardened Docker sandbox provides container isolation with network disabled. On Linux production, install [gVisor](https://gvisor.dev/docs/user_guide/install/) and set `SANDBOX_RUNTIME=gvisor`.

## Retry and timeout strategy

| Activity | `start_to_close` | Heartbeat | Max retries |
|----------|------------------|-----------|-------------|
| Planner | 30s | — | 3 |
| Executor | 120s | 30s | 3 |
| Reviewer | 30s | — | 2 |

Temporal handles workflow durability and automatic resume after worker restarts. Sandbox timeouts return a `timeout` status without crashing the worker.

## Multi-tenant production hardening

- **Secrets**: Store `JWT_SECRET` in Vault / AWS Secrets Manager; never commit `.env`
- **Auth**: Enforce JWT on all endpoints; add RBAC and per-tenant API keys
- **Isolation**: Use gVisor or Firecracker on Linux; per-tenant resource quotas
- **Tracing**: Replace file store with Langfuse or OpenTelemetry collector
- **Network**: API gateway with rate limiting; workers in private subnets
- **Sandbox**: Pin images by digest; scan images; reject arbitrary `image` from tenants
- **Temporal**: Namespace per tenant; mTLS between workers and Temporal Cloud

## Development

```bash
pip install -r requirements.txt
ruff check .
black --check .
pytest -q
```

## Project layout

```
api/          FastAPI server
worker/       Temporal worker
workflow/     Workflow definitions
activities/   Planner, Executor, Reviewer
sandbox/      gVisor + Docker sandbox runners
tracing/      Langfuse-style trace storage
config/       Settings
tests/        Unit tests
docker/       Container images
scripts/      Local dev helpers
```
