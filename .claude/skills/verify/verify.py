"""Run each Power BI script from start to end with synthetic data."""
import contextlib
import io
import json
import os
import sys
import tempfile
import threading
from concurrent.futures import ProcessPoolExecutor
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RAG = "LLMOps RAG pipeline for domain-specific Q&A."
SLIP = "machine learning"
CANNED = "Boil the water [d1]."


def run(name, dataset):
    """Execute a script as Power BI does. Return its globals and its output."""
    import matplotlib
    matplotlib.use("Agg")
    scope = {"dataset": dataset, "__name__": "__main__"}
    out = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp):
        with contextlib.redirect_stdout(out):
            code = (ROOT / name).read_text(encoding="utf-8")
            exec(compile(code, name, "exec"), scope)
    return scope, out.getvalue()


def rag_data(question="How do I kill germs in water?"):
    import pandas as pd
    return pd.DataFrame({
        "doc_id": ["d1", "d2"],
        "title": ["Water", "Rocks"],
        "text": ["Boil water to kill germs.", "Granite is an igneous rock."],
        "question": [question] * 2,
    })


def slip_model_completes():
    import numpy as np
    import pandas as pd
    rng = np.random.default_rng(0)
    n = 200
    days = rng.integers(100, 900, n).astype(float)
    cpi = rng.uniform(0.7, 1.2, n)
    actual = days * (2 - cpi)
    actual[:20] = np.nan  # projects in progress
    _, out = run(SLIP, pd.DataFrame({
        "Project_ID": range(n),
        "Project_Name": [f"Project {i}" for i in range(n)],
        "Location": "Site A",
        "Baseline_Duration (days)": days,
        "Baseline_Cost (£)": days * 1e4,
        "Planned_Duration (days)": days,
        "Planned_Cost (£)": days * 1e4,
        "Cost_Performance_Index (CPI)": cpi,
        "Schedule_Performance_Index (SPI)": cpi,
        "Project_Complexity": rng.integers(1, 5, n),
        "Actual_Duration (days)": actual,
    }))
    assert "Top 10 At-Risk Projects" in out, "no at-risk table in the output"


def rag_without_key_returns_snippets():
    os.environ.pop("OPENAI_API_KEY", None)
    scope, _ = run(RAG, rag_data())
    row = scope["result_df"].iloc[0]
    assert "Boil water" in row["answer"], row["answer"]
    assert row["sources"].startswith("d1"), row["sources"]


def rag_without_question_gives_instruction():
    scope, _ = run(RAG, rag_data(question=None))
    assert "No question provided" in scope["result_df"].iloc[0]["answer"]


def rag_with_key_returns_llm_answer():
    class Api(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers.get("Content-Length", 0)))
            body = json.dumps({
                "id": "x", "object": "chat.completion", "created": 0, "model": "x",
                "choices": [{"index": 0, "finish_reason": "stop",
                             "message": {"role": "assistant", "content": CANNED}}],
            }).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Api)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1"
    os.environ["OPENAI_API_KEY"] = "not-a-real-key"
    os.environ["OPENAI_BASE_URL"] = f"http://127.0.0.1:{server.server_port}/v1"
    try:
        scope, _ = run(RAG, rag_data())
    finally:
        server.shutdown()
    answer = scope["result_df"].iloc[0]["answer"]
    assert answer == CANNED, " ".join(answer.split())[:160]


CHECKS = [slip_model_completes, rag_without_key_returns_snippets,
          rag_without_question_gives_instruction, rag_with_key_returns_llm_answer]


def attempt(check):
    try:
        check()
        return None
    except Exception as error:
        return f"{type(error).__name__}: {error}"


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=2, max_tasks_per_child=1) as pool:
        errors = list(pool.map(attempt, CHECKS))
    for check, error in zip(CHECKS, errors):
        print(f"{'FAIL' if error else 'PASS'} {check.__name__}" + (f"\n     {error}" if error else ""))
    sys.exit(any(errors))
