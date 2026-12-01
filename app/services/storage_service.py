from pathlib import Path
from typing import Optional

BASE_DIR = Path(__file__).resolve().parent.parent.parent
STORAGE_DIR = BASE_DIR / "temp_storage"

PROCESSED_FILES: dict[str, dict] = {}


def register_processed_file(
    file_id: str, path: str, filename: str, extension: str
) -> None:
    PROCESSED_FILES[file_id] = {
        "path": path,
        "filename": filename,
        "extension": extension,
    }


def get_processed_file(file_id: str) -> Optional[dict]:
    file_info = PROCESSED_FILES.get(file_id)
    if file_info:
        return file_info

    matches = list(STORAGE_DIR.glob(f"{file_id}_out.*"))
    if matches:
        target_path = matches[0]
        ext = target_path.suffix.lower()
        return {
            "path": str(target_path),
            "filename": f"anonymized_document{ext}",
            "extension": ext,
        }
    return None
