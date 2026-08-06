"""Read-only dashboard over the bot's run artifacts.

    python -m dashboard.app        ->  http://127.0.0.1:5002
"""
import json
import os

from flask import Flask, abort, jsonify, render_template, send_from_directory

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repo root
RUNS_DIR = os.path.join(ROOT, "runs")

app = Flask(__name__)


def _run_ids():
    if not os.path.isdir(RUNS_DIR):
        return []
    ids = [d for d in os.listdir(RUNS_DIR)
           if os.path.isdir(os.path.join(RUNS_DIR, d)) and d[:1].isdigit()]
    return sorted(ids, reverse=True)


def _load_json(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_run(run_id):
    run_dir = os.path.join(RUNS_DIR, run_id)
    if not os.path.isdir(run_dir):
        abort(404)
    summary = _load_json(os.path.join(run_dir, "summary.json")) or {}
    results = _load_json(os.path.join(run_dir, "results.json")) or []

    events = []
    events_path = os.path.join(run_dir, "events.jsonl")
    if os.path.exists(events_path):
        with open(events_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        events.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass

    log_text = None
    log_path = os.path.join(run_dir, "bot.log")
    if os.path.exists(log_path):
        with open(log_path, encoding="utf-8", errors="replace") as f:
            log_text = f.read()

    shots_dir = os.path.join(run_dir, "screenshots")
    screenshots = sorted(os.listdir(shots_dir)) if os.path.isdir(shots_dir) else []

    return {"run_id": run_id, "summary": summary, "results": results,
            "events": events, "log_text": log_text, "screenshots": screenshots}


@app.route("/")
def index():
    runs = [{"run_id": rid,
             "summary": _load_json(os.path.join(RUNS_DIR, rid, "summary.json")) or {}}
            for rid in _run_ids()]
    return render_template("index.html", runs=runs)


@app.route("/run/<run_id>")
def run_detail(run_id):
    return render_template("run_detail.html", **load_run(run_id))


@app.route("/run/<run_id>/screenshot/<name>")
def screenshot(run_id, name):
    return send_from_directory(os.path.join(RUNS_DIR, run_id, "screenshots"), name)


@app.route("/api/runs")
def api_runs():
    return jsonify(_run_ids())


@app.route("/api/run/<run_id>")
def api_run(run_id):
    return jsonify(load_run(run_id))


if __name__ == "__main__":
    app.run(port=5002, debug=False)