"""
Send a test trace to Grafana Alloy (which forwards it to Langfuse).

Install deps:
    pip install opentelemetry-sdk opentelemetry-exporter-otlp-proto-grpc

Run:
    python test/send_test_trace.py
"""

import time
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource

# ── Configure resource (shows up as service name in Langfuse) ────────────────
resource = Resource.create({"service.name": "my-test-app"})

# ── Set up exporter → Alloy ──────────────────────────────────────────────────
otlp_exporter = OTLPSpanExporter(
    endpoint="http://localhost:4317",
    insecure=True,  # no TLS for local Alloy
)

provider = TracerProvider(resource=resource)
provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))  # also print locally
trace.set_tracer_provider(provider)

tracer = trace.get_tracer("test-tracer")

# ── Send a test trace ────────────────────────────────────────────────────────
print("Sending test trace to Alloy (localhost:4317)...")

with tracer.start_as_current_span("llm-request") as span:
    span.set_attribute("llm.model", "gpt-4o")
    span.set_attribute("llm.prompt_tokens", 120)
    span.set_attribute("llm.completion_tokens", 80)
    span.set_attribute("langfuse.user_id", "test-user-1")
    span.set_attribute("langfuse.session_id", "test-session-abc")
    time.sleep(0.1)  # simulate some work

    with tracer.start_as_current_span("tool-call") as child:
        child.set_attribute("tool.name", "search")
        child.set_attribute("tool.input", "What is Grafana Alloy?")
        time.sleep(0.05)

# Force flush so BatchSpanProcessor sends before script exits
provider.force_flush()
print("Done! Check Langfuse dashboard for the trace.")
