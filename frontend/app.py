"""Simple Flask frontend for the Document Intelligence Platform."""
from __future__ import annotations

import os
from typing import Any

import requests
from flask import Flask, Response, jsonify, render_template, request

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000").rstrip("/")

app = Flask(__name__)


def _backend_url(path: str) -> str:
    """Build a backend URL from an API path."""
    return f"{BACKEND_URL}{path}"


def _json_response(response: requests.Response) -> Response:
    """Return backend JSON and status code to the browser."""
    try:
        payload: Any = response.json()
    except ValueError:
        payload = {"detail": response.text or "Backend returned a non-JSON response"}
    return jsonify(payload), response.status_code


@app.get("/")
def index() -> str:
    """Render the frontend UI."""
    return render_template("index.html", backend_url=BACKEND_URL)


@app.get("/api/documents")
def documents() -> Response:
    """Proxy document list requests to FastAPI."""
    try:
        response = requests.get(_backend_url("/api/documents"), timeout=30)
        return _json_response(response)
    except requests.RequestException as exc:
        return jsonify({"detail": f"Backend is not reachable: {exc}"}), 502


@app.post("/api/upload")
def upload() -> Response:
    """Proxy PDF upload requests to FastAPI."""
    uploaded = request.files.get("file")
    if uploaded is None:
        return jsonify({"detail": "No PDF selected"}), 400
    try:
        files = {"file": (uploaded.filename, uploaded.stream, uploaded.mimetype or "application/pdf")}
        response = requests.post(_backend_url("/api/upload"), files=files, timeout=300)
        return _json_response(response)
    except requests.RequestException as exc:
        return jsonify({"detail": f"Backend is not reachable: {exc}"}), 502


@app.post("/api/ask")
def ask() -> Response:
    """Proxy question answering requests to FastAPI."""
    try:
        response = requests.post(_backend_url("/api/ask"), json=request.get_json(force=True), timeout=180)
        return _json_response(response)
    except requests.RequestException as exc:
        return jsonify({"detail": f"Backend is not reachable: {exc}"}), 502


@app.get("/api/summary/<doc_id>")
def summary(doc_id: str) -> Response:
    """Proxy summary requests to FastAPI."""
    try:
        response = requests.get(_backend_url(f"/api/summary/{doc_id}"), timeout=180)
        return _json_response(response)
    except requests.RequestException as exc:
        return jsonify({"detail": f"Backend is not reachable: {exc}"}), 502


@app.delete("/api/summary/<doc_id>/cache")
def delete_summary_cache(doc_id: str) -> Response:
    """Proxy summary cache deletion requests to FastAPI."""
    try:
        response = requests.delete(_backend_url(f"/api/summary/{doc_id}/cache"), timeout=60)
        return _json_response(response)
    except requests.RequestException as exc:
        return jsonify({"detail": f"Backend is not reachable: {exc}"}), 502


@app.get("/api/dashboard/<doc_id>")
def dashboard(doc_id: str) -> Response:
    """Proxy dashboard extraction requests to FastAPI."""
    try:
        response = requests.get(_backend_url(f"/api/dashboard/{doc_id}"), timeout=240)
        return _json_response(response)
    except requests.RequestException as exc:
        return jsonify({"detail": f"Backend is not reachable: {exc}"}), 502


@app.get("/api/quality")
def quality() -> Response:
    """Return latest RAGAS results if available."""
    result_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "evaluation", "results_latest.json")
    if not os.path.exists(result_path):
        return jsonify({"scores": None})
    try:
        with open(result_path, encoding="utf-8") as handle:
            return jsonify(__import__("json").load(handle))
    except OSError as exc:
        return jsonify({"detail": str(exc)}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
