# Grafana Alloy → Langfuse (Local Setup)

Routes OpenTelemetry traces/metrics/logs from your app to Langfuse via Grafana Alloy.

```
Your App
  │  (OTLP gRPC :4317 or HTTP :4318)
  ▼
Grafana Alloy  (localhost)
  │  (OTLP HTTP + Basic Auth)
  ▼
Langfuse  (cloud or self-hosted)
```

---

## Prerequisites

- Docker + Docker Compose
- A Langfuse account — [cloud.langfuse.com](https://cloud.langfuse.com) (free tier works)

---

## 1. Configure credentials

```bash
cp .env.example .env
```

Edit `.env` and fill in your Langfuse API keys (Settings → API Keys in Langfuse):

```env
LANGFUSE_HOST=https://cloud.langfuse.com
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
```

---

## 2. Start Alloy

```bash
docker compose up -d
```

Verify it's running:

```bash
docker compose logs -f alloy
```

You should see Alloy start up with no errors. The Alloy UI is available at [http://localhost:12345](http://localhost:12345).

---

## 3. Send a test trace

Install Python deps (one-time):

```bash
pip install opentelemetry-sdk opentelemetry-exporter-otlp-proto-grpc
```

Send a test trace:

```bash
python test/send_test_trace.py
```

Then open your [Langfuse dashboard](https://cloud.langfuse.com) → **Traces** — the `llm-request` trace should appear within a few seconds.

---

## Sending from your own app

Point your OpenTelemetry SDK at Alloy — no auth needed on the app side (Alloy handles auth to Langfuse):

| Protocol   | Endpoint                  |
|------------|---------------------------|
| gRPC       | `http://localhost:4317`   |
| HTTP/proto | `http://localhost:4318`   |

**Python example:**
```python
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

exporter = OTLPSpanExporter(endpoint="http://localhost:4317", insecure=True)
```

**Node.js example:**
```js
import { OTLPTraceExporter } from "@opentelemetry/exporter-trace-otlp-grpc";

const exporter = new OTLPTraceExporter({ url: "http://localhost:4317" });
```

---

## File structure

```
.
├── docker-compose.yml       # Alloy service
├── .env.example             # Credential template
├── alloy/
│   └── config.alloy         # Alloy pipeline config
└── test/
    └── send_test_trace.py   # Quick smoke test
```

---

## Alloy UI

Visit [http://localhost:12345](http://localhost:12345) to see the live pipeline graph, component status, and debug info.

---

## Stopping

```bash
docker compose down
```

---

## Troubleshooting

**Traces not appearing in Langfuse**
- Check Alloy logs: `docker compose logs -f alloy`
- Verify your `.env` keys are correct (public key starts with `pk-lf-`, secret with `sk-lf-`)
- If using EU region Langfuse, set `LANGFUSE_HOST=https://eu.cloud.langfuse.com`

**Connection refused on port 4317/4318**
- Make sure the container is running: `docker compose ps`
- Check that ports aren't blocked by another process: `lsof -i :4317`

**Self-hosted Langfuse**
- Change `LANGFUSE_HOST` to `http://host.docker.internal:3000` (so Docker can reach your host machine)
