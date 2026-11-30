
import os
from pathlib import Path

from flask import Flask, render_template, request, send_from_directory, jsonify, redirect, url_for
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Application configuration
UPLOAD_FOLDER = Path(os.getenv("UPLOAD_FOLDER", "/tmp/documents"))
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)


@app.route("/")
def index():
    documents = sorted(
        file.name for file in UPLOAD_FOLDER.iterdir() if file.is_file()
    )

    return render_template(
        "index.html",
        documents=documents,
        app_version=APP_VERSION
    )


@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("file")

    if not file or file.filename == "":
        return "No file selected", 400

    filename = secure_filename(file.filename)

    if not filename:
        return "Invalid filename", 400

    file.save(UPLOAD_FOLDER / filename)

    return redirect(url_for("index"))


@app.route("/download/<filename>")
def download(filename):
    safe_name = secure_filename(filename)

    if not safe_name:
        return "Invalid filename", 400

    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        safe_name,
        as_attachment=True
    )


@app.route("/delete/<filename>", methods=["POST"])
def delete(filename):
    # Sanitize the filename to prevent path traversal attacks
    safe_name = secure_filename(filename)

    # Reject invalid filenames
    if not safe_name:
        return "Invalid filename", 400

    # Construct the path to the document
    file_path = UPLOAD_FOLDER / safe_name

    # Check whether the document exists
    if not file_path.is_file():
        return "Document not found", 404

    # Delete the document from the upload directory
    file_path.unlink()

    # Redirect back to the document list
    return redirect(url_for("index"))



@app.route("/health")
def health():
    return jsonify(status="healthy"), 200


@app.route("/version")
def version():
    return jsonify(version=APP_VERSION), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
