
import os
import subprocess
import tempfile
from pathlib import Path
from flask import Flask, request, Response, jsonify
from werkzeug.exceptions import RequestEntityTooLarge

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = int(
    os.environ.get("MAX_TIF_BYTES", str(80 * 1024 * 1024))
)
TOKEN = os.environ.get("CONVERTER_TOKEN", "")

@app.get("/health")
def health():
    return jsonify(status="ok")

@app.post("/convert")
def convert():
    if not TOKEN or request.headers.get("X-Converter-Token") != TOKEN:
        return jsonify(error="unauthorized"), 401

    if request.content_type not in (
        "image/tiff", "image/tif", "application/octet-stream"
    ):
        return jsonify(error="expected TIFF binary"), 415

    try:
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "source.tif"
            dst = Path(td) / "preview.png"
            src.write_bytes(request.get_data())

            if not src.stat().st_size:
                return jsonify(error="empty file"), 400

            cmd = [
                "vipsthumbnail",
                str(src) + "[page=0]",
                "--size", "1400x1400",
                "--output", str(dst)
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120
            )

            if result.returncode != 0 or not dst.is_file():
                app.logger.error(
                    "libvips failed: %s", result.stderr[-1500:]
                )
                return jsonify(error="conversion failed"), 422

            png = dst.read_bytes()
            if not png:
                return jsonify(error="empty preview"), 422

            return Response(
                png,
                mimetype="image/png",
                headers={"Cache-Control": "no-store"}
            )

    except subprocess.TimeoutExpired:
        return jsonify(error="conversion timeout"), 504
    except Exception:
        app.logger.exception("Conversion error")
        return jsonify(error="internal conversion error"), 500

@app.errorhandler(RequestEntityTooLarge)
def too_large(_):
    return jsonify(error="file too large"), 413
