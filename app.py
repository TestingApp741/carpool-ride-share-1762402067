from flask import Flask, jsonify, send_from_directory, request
from pathlib import Path
import os
import sys
import argparse
import socket
import logging

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

@app.route("/")
def serve_smoke_test():
    """
    Serve the smoke-test HTML file to verify UI rendering without static folder dependencies.
    """
    base_dir = Path(__file__).resolve().parent
    filename = "test_index.html"
    file_path = base_dir / filename
    if not file_path.is_file():
        logging.error(f"Smoke test file '{filename}' not found in {base_dir}")
        return "Smoke test file not found.", 404
    return send_from_directory(base_dir, filename)


@app.route("/api/health")
def health_check():
    """
    Health check endpoint for automated monitoring.
    Returns JSON status.
    """
    return jsonify({"status": "ok"}), 200


def find_free_port():
    """
    Find a free port on localhost by binding to port 0.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


def parse_cli_args():
    """
    Parse command line arguments for host and port.
    """
    parser = argparse.ArgumentParser(description="Run the Carpool Flask server.")
    parser.add_argument(
        "--host",
        type=str,
        default="0.0.0.0",
        help="Host IP to listen on (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        help="Port number to listen on (overrides env vars and random port)"
    )
    args, unknown = parser.parse_known_args()
    return args.host, args.port


if __name__ == "__main__":
    host, port = parse_cli_args()

    # Determine port precedence:
    # CLI arg > PREVIEW_SERVER_PORT env var > PORT env var > random free port
    if port is None:
        port_env = os.getenv("PREVIEW_SERVER_PORT") or os.getenv("PORT")
        if port_env:
            try:
                port = int(port_env)
            except ValueError:
                logging.warning(f"Invalid port value in environment: {port_env}. Falling back to random port.")
                port = None
        if port is None:
            port = find_free_port()

    logging.info(f"Starting Flask server on {host}:{port} (debug=False)")
    # Run with debug=False to avoid multiprocessing semaphore leaks
    app.run(host=host, port=port, debug=False)