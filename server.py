"""Local web server for the document verification DApp.

Serves the frontend and, optionally, runs the two report generators.
Run: python server.py   then open http://localhost:5000
"""

import base64
import os
import subprocess
import sys
from pathlib import Path

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"

HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "5000"))
DEBUG = os.environ.get("FLASK_DEBUG") == "1"

# Inline scripts and eval are needed by Web3.js and the page's click handlers.
CONTENT_SECURITY_POLICY = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.jsdelivr.net https:; "
    "style-src 'self' 'unsafe-inline'; "
    "connect-src 'self' http://localhost:* https: wss: ws:; "
    "img-src 'self' data: https:; "
    "font-src 'self' data:; "
    "object-src 'none'; "
    "base-uri 'self';"
)

app = Flask(__name__, static_folder=None)
CORS(app)


@app.after_request
def add_security_headers(response):
    response.headers["Content-Security-Policy"] = CONTENT_SECURITY_POLICY
    return response


@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/<path:path>")
def serve_static(path):
    return send_from_directory(FRONTEND_DIR, path)


@app.route("/health")
def health():
    return jsonify({"status": "ok", "message": "Server is running"})


def error(message, status=500):
    return jsonify({"success": False, "error": message}), status


def run_generator(folder, script, prefix, timeout, label):
    """Run a report script and return the newest file it wrote, as base64 JSON."""
    directory = BASE_DIR / folder
    script_path = directory / script
    if not script_path.is_file():
        return error(f"{folder}/{script} is not included in this copy of the project.", 501)

    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=directory,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return error("Script execution timed out (administrator privileges may be required).")

    if result.returncode != 0:
        return error(f"Script execution failed: {result.stderr}")

    reports = list(directory.glob(f"{prefix}*.txt"))
    if not reports:
        return error(f"{label} file was not created.")

    latest = max(reports, key=lambda path: path.stat().st_mtime)
    return jsonify({
        "success": True,
        "filename": latest.name,
        "content": base64.b64encode(latest.read_bytes()).decode("ascii"),
        "encoding": "base64",
        "message": f"{label} generated successfully",
    })


@app.route("/api/generate-log", methods=["POST"])
def generate_log():
    return run_generator("Log_file_generator", "system_logger.py", "log_file_", 30, "Log file")


@app.route("/api/generate-malware-report", methods=["POST"])
def generate_malware_report():
    return run_generator(
        "Malware_file_generator", "malware_report.py", "malware_data_", 60, "Malware report"
    )


if __name__ == "__main__":
    print(f"Document verification server: http://localhost:{PORT} (press CTRL+C to stop)")
    app.run(host=HOST, port=PORT, debug=DEBUG)
