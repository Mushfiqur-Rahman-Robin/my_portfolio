# backend/api/utils.py

from io import BytesIO
from pathlib import Path, PurePosixPath

import pypdf
from bs4 import BeautifulSoup
from django.core.files.base import ContentFile
from PIL import Image, UnidentifiedImageError


def extract_pdf_text(pdf_path):
    """Extracts text from a PDF file at the given path."""
    try:
        reader = pypdf.PdfReader(pdf_path)
        return "\n".join(page.extract_text() for page in reader.pages if page.extract_text())
    except Exception as e:
        print(f"Error reading PDF {pdf_path}: {e}")
        return ""


def clean_html(html_content):
    """Strips HTML tags and returns clean text."""
    soup = BeautifulSoup(html_content, "html.parser")
    # Remove script and style elements
    for script_or_style in soup(["script", "style"]):
        script_or_style.decompose()
    # Get text
    text = soup.get_text()
    # Break into lines and remove leading/trailing space on each
    lines = (line.strip() for line in text.splitlines())
    # Break multi-headlines into a line each
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    # Drop blank lines
    return "\n".join(chunk for chunk in chunks if chunk)


def resize_to_fit(image: Image.Image, max_dimension: int) -> Image.Image:
    """Returns a copy of `image` downscaled proportionally so its longest side
    is at most `max_dimension` pixels. Images already within the limit are
    returned unchanged."""
    width, height = image.size
    longest = max(width, height)
    if longest <= max_dimension:
        return image
    scale = max_dimension / longest
    new_size = (max(1, round(width * scale)), max(1, round(height * scale)))
    return image.resize(new_size, Image.LANCZOS)


def convert_image_to_webp(uploaded_file, quality=85, max_dimension=None):
    """Converts an uploaded image file to WebP and returns a new ContentFile.

    When `max_dimension` is set, images whose longest side exceeds it are
    downscaled proportionally before encoding (uploads only; stored files are
    never touched from this path)."""
    original_name = getattr(uploaded_file, "name", "image")
    output_name = f"{Path(original_name).stem or 'image'}.webp"

    try:
        uploaded_file.seek(0)
        with Image.open(uploaded_file) as image:
            has_alpha = image.mode in ("RGBA", "LA") or (image.mode == "P" and "transparency" in image.info)
            image = image.convert("RGBA" if has_alpha else "RGB")
            if max_dimension:
                image = resize_to_fit(image, max_dimension)

            output = BytesIO()
            image.save(output, format="WEBP", quality=quality)

        return ContentFile(output.getvalue(), name=output_name)
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValueError("Invalid image uploaded; unable to convert to WebP") from exc


def generate_image_thumbnail_bytes(source_file, max_dimension=640, quality=80):
    """Reads an image from `source_file` (a storage-backed FieldFile or an
    uploaded file) and returns WebP bytes for a downscaled thumbnail whose
    longest side is at most `max_dimension` pixels."""
    source_file.seek(0)
    with Image.open(source_file) as image:
        has_alpha = image.mode in ("RGBA", "LA") or (image.mode == "P" and "transparency" in image.info)
        image = image.convert("RGBA" if has_alpha else "RGB")
        image = resize_to_fit(image, max_dimension)

        output = BytesIO()
        image.save(output, format="WEBP", quality=quality)
        return output.getvalue()


def thumbnail_name_for(image_name: str, suffix: str = "-thumb") -> str:
    """Maps a stored image path to its thumbnail path, e.g.
    'projects/banners/electrowoman.webp' -> 'projects/banners/thumbs/electrowoman-thumb.webp'."""
    path = PurePosixPath(image_name)
    return str(path.parent / "thumbs" / f"{path.stem}{suffix}.webp")
