import io
import re
from urllib.parse import urlparse

from PIL import Image

FORMATS = {"JPEG": ("jpg", "image/jpeg"), "PNG": ("png", "image/png"), "WEBP": ("webp", "image/webp")}


def is_url(value):
    parts = urlparse(value)
    return parts.scheme in ("http", "https") and "." in parts.netloc and " " not in value


def is_email(value):
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value))


def clean_doi(value):
    """Accept a bare DOI or a doi.org link; return the bare DOI, or None if invalid."""
    doi = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", value.strip(), flags=re.I)
    return doi if re.fullmatch(r"10\.\d{4,9}/\S+", doi) else None


def check_image(data):
    """Return (extension, mime type), judged from the file's content, not its name."""
    if len(data) > 2 * 1024 * 1024:
        raise ValueError("The image must be 2 MB or smaller.")
    try:
        image = Image.open(io.BytesIO(data))
        image.verify()
        return FORMATS[image.format]
    except Exception:
        raise ValueError("Upload a valid JPG, PNG or WEBP image.")
