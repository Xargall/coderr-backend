from pathlib import Path

from rest_framework import serializers

SIGNATURES = {
    ".jpg": b"\xff\xd8\xff",
    ".jpeg": b"\xff\xd8\xff",
    ".png": b"\x89PNG\r\n\x1a\n",
    ".gif": b"GIF8",
    ".webp": b"RIFF",
}


def validate_image(file):
    """Ensure extension and file signature belong to an allowed image."""
    suffix = Path(file.name).suffix.lower()
    header = file.read(12)
    file.seek(0)
    signature = SIGNATURES.get(suffix)
    valid = signature is not None and header.startswith(signature)
    if suffix == ".webp":
        valid = valid and header[8:] == b"WEBP"
    if not valid:
        raise serializers.ValidationError("Only image files are allowed.")
