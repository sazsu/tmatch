import io

from PIL import Image
from PIL.Image import Resampling

_MAX_SIZE = 1024
_JPEG_QUALITY = 85


def _compress(image_bytes: bytes) -> tuple[bytes, str]:
    img: Image.Image = Image.open(io.BytesIO(image_bytes))
    img = img.convert("RGB")
    img.thumbnail((_MAX_SIZE, _MAX_SIZE), Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=_JPEG_QUALITY, optimize=True)
    return buf.getvalue(), "jpg"
