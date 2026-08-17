# Racing Intelligence Platform

A real-time telemetry pipeline built from scratch to learn data engineering by doing. Ingests simulated [Assetto Corsa Competizione](https://www.assettocorsacompetizione.com/) telemetry, streams it through Redis, stores it in a TimescaleDB hypertable, runs real-time analytics, and exposes it via a REST API and live Grafana dashboard.

Self-directed project — no course or tutorial scaffolding. Built to learn Python, SQL, and data engineering fundamentals hands-on, one phase at a time.

## Status

**Actively in progress.** Core pipeline (ingestion → analytics → storage → API → dashboard) is complete and containerized. See [Roadmap](#roadmap) below for what's built and what's next.

## Architecture

```mermaid
flowchart LR
    P[Producer<br/>mock telemetry generator] -->|publish| R[(Redis<br/>pub/sub)]
    R -->|subscribe| C[Consumer<br/>rolling avg,<br/>harsh-braking detection]
    C -->|insert| DB[(TimescaleDB<br/>hypertable)]
    DB --> API[FastAPI<br/>REST endpoints]
    DB --> G[Grafana<br/>live dashboard]
    API --> Client[API clients]
```

**Flow:** A producer script simulates ACC telemetry ticks (speed, RPM, gear, tyre/brake temps) and publishes them to a Redis channel. A consumer subscribes, runs real-time analytics (rolling speed average, rule-based harsh-braking detection), and writes validated results into a TimescaleDB hypertable. FastAPI serves aggregated queries on top (current state, history, stats, best lap, consistency score). Grafana connects directly to the database for live-updating visualizations.

## Tech Stack

- **Language:** Python 3.11
- **Messaging:** Redis (pub/sub)
- **Database:** PostgreSQL 16 + TimescaleDB
- **API:** FastAPI + Uvicorn
- **Visualization:** Grafana
- **Containerization:** Docker + Docker Compose

## Running It

The entire stack — database, Redis, and API — is containerized and self-initializing.

```bash
git clone https://github.com/Saqibhat/racing-intelligence-platform.git
cd racing-intelligence-platform
docker compose up --build
```

This automatically:
- Builds the API image and installs dependencies
- Starts TimescaleDB and Redis
- Creates the full schema (`sessions`, `laps`, `telemetry`) and converts `telemetry` into a TimescaleDB hypertable — no manual SQL required
- Starts the FastAPI server on `http://localhost:8000`

Once running, explore the interactive API docs at `http://localhost:8000/docs`.

To generate telemetry data, run the producer and consumer locally against the containerized services (or run them inside additional containers):

```bash
python src/redis_producer.py
python src/redis_consumer.py
```

## API Endpoints

| Endpoint | Description |
|---|---|
| `GET /current` | Latest telemetry reading |
| `GET /history?limit=N` | Most recent N telemetry rows |
| `GET /stats?session_id=` | Aggregate stats (avg speed, max RPM, tick count), optionally scoped to a session |
| `GET /best_lap?session_id=` | Fastest completed lap for a session |
| `GET /consistency?session_id=` | Standard deviation of lap times for a session |

## Key Engineering Decisions

- **Redis pub/sub over direct writes** — decouples data generation from storage, mirroring how a real telemetry pipeline would separate ingestion from processing.
- **TimescaleDB hypertable** — `telemetry` is partitioned by time (`recorded_at`) for efficient time-range queries as the table grows; required restructuring the primary key to a composite `(telemetry_id, recorded_at)` key to satisfy TimescaleDB's partitioning constraints.
- **Docker Compose healthcheck** — the API container was originally starting before Postgres finished its multi-stage first-boot initialization, causing connection failures. Fixed with a `pg_isready` healthcheck so Compose waits for genuine readiness, not just container start.
- **Automatic schema initialization** — `sql/init_schema.sql` runs automatically on first container startup via Postgres's `docker-entrypoint-initdb.d` convention, so the entire schema and hypertable setup is reproducible with zero manual steps on any machine.

## Roadmap

- [x] Mock telemetry generator
- [x] Redis pub/sub decoupling (producer/consumer)
- [x] Real-time analytics (rolling average, harsh-braking detection)
- [x] TimescaleDB hypertable conversion
- [x] FastAPI REST layer
- [x] Live Grafana dashboard
- [x] Docker Compose containerization with automatic schema init
- [ ] Sector-level analytics and lap comparison
- [ ] Cloud deployment
- [ ] Integration with real ACC Shared Memory telemetry (currently mock data)

*Machine learning was scoped out to keep the project focused on the core data engineering pipeline.*
