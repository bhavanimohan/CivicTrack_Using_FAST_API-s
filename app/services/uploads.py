"""Photo upload helpers."""
import shutil
import uuid
from pathlib import Path

from ..templating import BASE_DIR

UPLOAD_DIR = BASE_DIR / "static" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
MAX_BYTES = 5 * 1024 * 1024  # 5 MB


def has_file(photo) -> bool:
    return photo is not None and bool(photo.filename)


def check_photo(photo, required: bool):
    """Return an error message, or None if the photo is fine."""
    if not has_file(photo):
        return "Please upload a photo of the issue." if required else None
    if photo.content_type not in ALLOWED_TYPES:
        return "Upload a JPG, PNG or WEBP image."
    photo.file.seek(0, 2)
    size = photo.file.tell()
    photo.file.seek(0)
    if size > MAX_BYTES:
        return "Photo must be smaller than 5 MB."
    return None


def save_photo(photo) -> str:
    """Save the file with a random name and return that name."""
    name = uuid.uuid4().hex + ALLOWED_TYPES[photo.content_type]
    with open(UPLOAD_DIR / name, "wb") as out:
        shutil.copyfileobj(photo.file, out)
    return name


def delete_photo(name) -> None:
    if name:
        Path(UPLOAD_DIR / name).unlink(missing_ok=True)
