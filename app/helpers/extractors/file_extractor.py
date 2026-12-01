from pathlib import Path

from app.helpers.extractors.txt_extractor import extract_txt, write_txt
from app.helpers.extractors.docx_extractor import extract_docx, write_docx
from app.helpers.extractors.pdf_extractor import extract_pdf, write_pdf

SUPPORTED_EXTENSIONS = {
    ".txt",
    ".docx",
    ".pdf",
}


def extract_text(file_path: str) -> str:
    extension = Path(file_path).suffix.lower()

    if extension == ".txt":
        return extract_txt(file_path)
    if extension == ".docx":
        return extract_docx(file_path)
    if extension == ".pdf":
        return extract_pdf(file_path)

    raise ValueError(f"Unsupported file type: {extension}")


def reconstruct_document(
    input_path: str,
    output_path: str,
    anonymized_text: str,
    replacements: dict[str, str] | None = None,
) -> str:
    extension = Path(input_path).suffix.lower()

    if extension == ".txt":
        return write_txt(anonymized_text, output_path)
    if extension == ".docx":
        return write_docx(
            input_path, output_path, anonymized_text, replacements=replacements
        )
    if extension == ".pdf":
        return write_pdf(
            input_path, output_path, anonymized_text, replacements=replacements
        )

    raise ValueError(f"Unsupported file type for reconstruction: {extension}")
