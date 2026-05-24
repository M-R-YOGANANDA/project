import os
from uuid import uuid4

from flask import current_app
from werkzeug.utils import secure_filename


def ensure_storage_root():
    root = current_app.config["QP_STORAGE_PATH"]
    os.makedirs(root, exist_ok=True)
    return root


def save_question_paper(file, internal_id):
    if not file or not file.filename:
        raise ValueError("PDF file is required")
    if not file.filename.lower().endswith(".pdf") or file.mimetype not in {"application/pdf", "application/x-pdf"}:
        raise ValueError("Only PDF files are accepted")
    root = ensure_storage_root()
    safe_name = secure_filename(file.filename)
    folder = os.path.join(root, str(internal_id))
    os.makedirs(folder, exist_ok=True)
    filename = f"{uuid4().hex}_{safe_name}"
    path = os.path.join(folder, filename)
    file.save(path)
    return path, os.path.getsize(path) // 1024


def delete_file(path):
    if path and os.path.exists(path):
        os.remove(path)
