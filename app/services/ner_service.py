from functools import lru_cache
from typing import Optional

from app.helpers.text_chunker import run_chunked_extraction
from app.models.entity import Entity
from app.ner_models.arabic_ner import ArabicNer
from app.ner_models.bert_base_ner import BertBaseNer
from app.ner_models.gliner_multi import GlinerMulti


@lru_cache(maxsize=1)
def get_bert_model() -> BertBaseNer:
    return BertBaseNer()


@lru_cache(maxsize=1)
def get_gliner_model() -> GlinerMulti:
    return GlinerMulti()


@lru_cache(maxsize=1)
def get_arabic_model() -> ArabicNer:
    return ArabicNer()


def run_ner_model(
    model_name: str,
    text: str,
    gliner_labels: Optional[list[str]] = None,
) -> list[Entity]:
    model_name = (model_name or "bert").lower().strip()

    match model_name:
        case "bert":
            model = get_bert_model()
            return run_chunked_extraction(text, model.extract)
        case "arabic":
            model = get_arabic_model()
            return run_chunked_extraction(text, model.extract)
        case "gliner":
            model = get_gliner_model()
            return run_chunked_extraction(
                text,
                lambda chunk: model.extract(chunk, labels=gliner_labels),
            )
        case _:
            raise ValueError(
                f"Unsupported model name: '{model_name}'. Choose from: bert, gliner, arabic"
            )
