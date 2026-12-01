import shutil
import uuid
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Body, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.helpers.extractors.file_extractor import (
    SUPPORTED_EXTENSIONS,
    extract_text,
    reconstruct_document,
)
from app.helpers.obfuscate_text import ReplacementStyle, obfuscate_text
from app.services.ner_service import run_ner_model
from app.services.storage_service import (
    STORAGE_DIR,
    get_processed_file,
    register_processed_file,
)

router = APIRouter(tags=["Obfuscation"])


def _parse_list_param(values: Optional[list[str]]) -> Optional[list[str]]:
    if values is None:
        return None
    parsed: list[str] = []
    for item in values:
        for part in item.split(","):
            cleaned = part.strip()
            if cleaned:
                parsed.append(cleaned)
    return parsed


@router.post("/obfuscate/text")
def obfuscate_text_endpoint(
    text: str = Body(...),
    model: str = Body("bert"),
    style: ReplacementStyle = Body(ReplacementStyle.STARS),
    categories: Optional[list[str]] = Body(None),
    gliner_labels: Optional[list[str]] = Body(None),
):
    if not text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")

    parsed_categories = _parse_list_param(categories)
    parsed_gliner_labels = _parse_list_param(gliner_labels)

    try:
        entities = run_ner_model(model, text, parsed_gliner_labels)
        obfuscated, replacements, detailed_replacements = obfuscate_text(
            text=text,
            entities=entities,
            style=style,
            allowed_labels=parsed_categories,
        )

        return {
            "original_text": text,
            "obfuscated_text": obfuscated,
            "entities": detailed_replacements,
            "replacements": replacements,
            "model": model,
            "style": style.value,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Processing error: {exc}") from exc


@router.post("/obfuscate/file")
async def obfuscate_file_endpoint(
    file: UploadFile = File(...),
    model: str = Form("bert"),
    style: ReplacementStyle = Form(ReplacementStyle.STARS),
    categories: Optional[list[str]] = Form(None),
    gliner_labels: Optional[list[str]] = Form(None),
):
    extension = Path(file.filename).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format '{extension}'. Allowed: {', '.join(SUPPORTED_EXTENSIONS)}",
        )

    file_id = str(uuid.uuid4())
    safe_filename = Path(file.filename).name
    input_path = STORAGE_DIR / f"{file_id}_in{extension}"
    output_path = STORAGE_DIR / f"{file_id}_out{extension}"

    try:
        input_path.parent.mkdir(parents=True, exist_ok=True)
        with open(input_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        raw_text = extract_text(str(input_path))
        if not raw_text.strip():
            raise HTTPException(
                status_code=400,
                detail="Uploaded document contains no extractable text.",
            )

        parsed_categories = _parse_list_param(categories)
        parsed_gliner_labels = _parse_list_param(gliner_labels)

        entities = run_ner_model(model, raw_text, parsed_gliner_labels)

        anonymized_text, replacements, detailed_replacements = obfuscate_text(
            text=raw_text,
            entities=entities,
            style=style,
            allowed_labels=parsed_categories,
        )

        reconstruct_document(
            input_path=str(input_path),
            output_path=str(output_path),
            anonymized_text=anonymized_text,
            replacements=replacements,
        )

        download_filename = f"anonymized_{safe_filename}"
        register_processed_file(
            file_id=file_id,
            path=str(output_path),
            filename=download_filename,
            extension=extension,
        )

        return {
            "file_id": file_id,
            "filename": safe_filename,
            "download_filename": download_filename,
            "file_extension": extension,
            "original_text": raw_text,
            "obfuscated_text": anonymized_text,
            "entities": detailed_replacements,
            "replacements": replacements,
            "download_url": f"/api/download/{file_id}",
            "model": model,
            "style": style.value,
        }

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"File processing failed: {exc}"
        ) from exc


@router.get("/download/{file_id}")
def download_file_endpoint(file_id: str):
    file_info = get_processed_file(file_id)
    if not file_info:
        raise HTTPException(status_code=404, detail="File not found or expired.")

    file_path = Path(file_info["path"])
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File on disk not found.")

    ext = file_info["extension"]
    media_types = {
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".txt": "text/plain; charset=utf-8",
        ".pdf": "application/pdf",
    }
    media_type = media_types.get(ext, "application/octet-stream")

    return FileResponse(
        path=str(file_path),
        filename=file_info["filename"],
        media_type=media_type,
    )
