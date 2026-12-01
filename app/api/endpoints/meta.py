from fastapi import APIRouter
from app.helpers.extractors.file_extractor import SUPPORTED_EXTENSIONS

router = APIRouter(tags=["Metadata"])


@router.get("/meta")
def get_metadata():
    return {
        "models": [
            {
                "id": "bert",
                "name": "BERT Base NER",
                "huggingface": "dslim/bert-base-NER",
                "description": "Pre-trained NER optimized for English (PER, ORG, LOC, MISC)",
                "default_categories": ["PER", "ORG", "LOC", "MISC"],
            },
            {
                "id": "gliner",
                "name": "GLiNER Multi v2.1",
                "huggingface": "urchade/gliner_multi-v2.1",
                "description": "Multilingual Zero-shot NER — customizable entity categories",
                "default_categories": [
                    "person",
                    "organization",
                    "location",
                    "date",
                ],
            },
            {
                "id": "arabic",
                "name": "Arabic NER",
                "huggingface": "OmarMaqousi/ner-arabic-model",
                "description": "Specialized NER model for Arabic text",
                "default_categories": ["PER", "ORG", "LOC"],
            },
        ],
        "styles": [
            {"id": "stars", "label": "Asterisks (*****)", "example": "*****"},
            {
                "id": "redacted",
                "label": "Redacted Tag ([REDACTED])",
                "example": "[REDACTED]",
            },
            {"id": "fake", "label": "Fake Data (Faker)", "example": "John Doe / Cairo"},
            {"id": "entity_type", "label": "Entity Tag ([PER])", "example": "[PER]"},
        ],
        "supported_extensions": list(SUPPORTED_EXTENSIONS),
    }
