import os
import uuid

from fastapi import UploadFile

from app.config import settings

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def save_product_image(file: UploadFile) -> str:
    """Saves an uploaded image to disk and returns its public URL path."""
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Invalid image type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}")

    os.makedirs(settings.upload_dir, exist_ok=True)

    # Random filename so uploads never overwrite each other.
    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(settings.upload_dir, filename)

    with open(filepath, "wb") as f:
        f.write(file.file.read())

    # This matches the StaticFiles mount ("/uploads") in main.py.
    return f"/{filepath}"