"""Image preprocessing helpers for manga OCR."""

from PIL import Image, ImageEnhance, ImageFilter


def preprocess_image(image: Image.Image) -> Image.Image:
    """Return an enlarged, sharpened grayscale copy of an image."""
    if image.width == 0 or image.height == 0:
        raise ValueError("Image must have non-zero dimensions.")

    processed = image.convert("L")
    if max(processed.size) < 1800:
        processed = processed.resize(
            (processed.width * 2, processed.height * 2),
            Image.Resampling.LANCZOS,
        )
    processed = ImageEnhance.Contrast(processed).enhance(1.5)
    return processed.filter(ImageFilter.SHARPEN)
