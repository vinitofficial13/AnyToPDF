import io
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from flask import Flask, request, send_file, send_from_directory
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import stringWidth

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024  # 25 MB upload limit

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".tiff", ".tif", ".webp", ".ico"}

# Handled by LibreOffice (Word, Excel, PowerPoint, OpenDocument, RTF, HTML)
OFFICE_EXTS = {
    ".doc", ".docx", ".odt", ".rtf",
    ".xls", ".xlsx", ".ods",
    ".ppt", ".pptx", ".odp",
    ".html", ".htm",
}


class ConversionError(Exception):
    pass


# ---------- Images ----------
def image_to_pdf(data: bytes) -> bytes:
    try:
        image = Image.open(io.BytesIO(data))
        image.load()
    except Exception:
        raise ConversionError("This image could not be read.")

    # Put transparent images on a white background (otherwise they turn black)
    if image.mode in ("RGBA", "LA") or (image.mode == "P" and "transparency" in image.info):
        image = image.convert("RGBA")
        background = Image.new("RGB", image.size, "white")
        background.paste(image, mask=image.split()[3])
        image = background
    elif image.mode != "RGB":
        image = image.convert("RGB")

    buffer = io.BytesIO()
    image.save(buffer, "PDF", resolution=100.0)
    return buffer.getvalue()


# ---------- Plain text / code ----------
def looks_like_text(data: bytes) -> bool:
    return b"\x00" not in data[:8000]


def text_to_pdf(data: bytes) -> bytes:
    text = data.decode("utf-8", errors="replace").replace("\t", "    ")

    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    page_w, page_h = A4
    margin, font, size, leading = 50, "Courier", 10, 13

    pdf.setFont(font, size)
    chars_per_line = int((page_w - 2 * margin) // stringWidth("M", font, size))
    y = page_h - margin

    for raw in text.splitlines() or [""]:
        # Built-in PDF fonts only support Latin-1 characters
        line = raw.encode("latin-1", "replace").decode("latin-1")
        chunks = [line[i:i + chars_per_line] for i in range(0, len(line), chars_per_line)] or [""]
        for chunk in chunks:
            if y < margin:
                pdf.showPage()
                pdf.setFont(font, size)
                y = page_h - margin
            pdf.drawString(margin, y, chunk)
            y -= leading

    pdf.save()
    return buffer.getvalue()


# ---------- Word / Excel / PowerPoint etc. ----------
def find_soffice():
    path = shutil.which("soffice") or shutil.which("libreoffice")
    if path:
        return path
    for p in (
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
    ):
        if os.path.exists(p):
            return p
    return None


def office_to_pdf(data: bytes, ext: str) -> bytes:
    soffice = find_soffice()
    if not soffice:
        raise ConversionError(
            "Converting this file type needs LibreOffice. "
            "Install it from libreoffice.org and try again."
        )

    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / f"input{ext}"
        src.write_bytes(data)
        profile = (Path(tmp) / "profile").as_uri()

        try:
            subprocess.run(
                [
                    soffice,
                    f"-env:UserInstallation={profile}",
                    "--headless",
                    "--convert-to", "pdf",
                    "--outdir", tmp,
                    str(src),
                ],
                check=True,
                capture_output=True,
                timeout=120,
            )
        except subprocess.TimeoutExpired:
            raise ConversionError("Conversion took too long.")
        except subprocess.CalledProcessError:
            raise ConversionError("LibreOffice could not convert this file.")

        out = Path(tmp) / "input.pdf"
        if not out.exists():
            raise ConversionError("LibreOffice could not convert this file.")
        return out.read_bytes()


# ---------- Main dispatcher ----------
def convert_to_pdf(data: bytes, filename: str) -> bytes:
    ext = os.path.splitext(filename)[1].lower()

    if ext == ".pdf":
        return data
    if ext in IMAGE_EXTS:
        return image_to_pdf(data)
    if ext in OFFICE_EXTS:
        return office_to_pdf(data, ext)

    # Unknown extension: try image, then plain text
    try:
        Image.open(io.BytesIO(data)).verify()
        return image_to_pdf(data)
    except Exception:
        pass

    if looks_like_text(data):
        return text_to_pdf(data)

    raise ConversionError(
        f"Sorry, {ext or 'this'} files can't be converted to PDF "
        "(audio, video, archives and programs aren't supported)."
    )


# ---------- Routes ----------
@app.route("/")
def index():
    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), "index.html")


@app.route("/convert", methods=["POST"])
def convert():
    file = request.files.get("file")
    if not file or not file.filename:
        return "No file uploaded.", 400

    # Use only the submitted filename, not any client-supplied directory path.
    original_name = Path(file.filename).name
    try:
        pdf_bytes = convert_to_pdf(file.read(), original_name)
    except ConversionError as e:
        return str(e), 400
    except Exception:
        app.logger.exception("Unexpected error while converting an uploaded file")
        return "Something went wrong while converting this file.", 500

    pdf_name = Path(original_name).stem + ".pdf"
    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=pdf_name,
    )


@app.errorhandler(413)
def file_too_large(_error):
    return "File is too large. The maximum upload size is 25 MB.", 413


if __name__ == "__main__":
    # Debug mode is intentionally disabled by default.
    app.run(debug=False, port=8000)
