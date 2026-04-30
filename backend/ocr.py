import io

try:
    from PIL import Image
    import pytesseract
except ImportError:  # pragma: no cover
    Image = None
    pytesseract = None


def extract_text_from_image(file_bytes: bytes) -> str:
    if Image is None or pytesseract is None:
        raise RuntimeError(
            "OCR 功能依赖 Pillow 和 pytesseract。请安装 requirements 并确认 Tesseract 已配置。"
        )

    image = Image.open(io.BytesIO(file_bytes))
    text = pytesseract.image_to_string(image, lang="chi_sim+eng")
    return text.strip()
