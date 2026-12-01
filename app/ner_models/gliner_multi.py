from gliner import GLiNER

from app.models.entity import Entity


class GlinerMulti:

    MODEL_NAME = "urchade/gliner_multi-v2.1"

    def __init__(self):
        self.model = GLiNER.from_pretrained(self.MODEL_NAME)

    def extract(self, text: str, labels: list[str] | None = None) -> list[Entity]:
        if labels is not None and len(labels) == 0:
            return []
        active_labels = (
            labels if labels is not None else ["person", "organization", "location"]
        )
        results = self.model.predict_entities(
            text,
            active_labels,
        )
        return [
            Entity(
                text=result["text"],
                label=result["label"],
                start=result["start"],
                end=result["end"],
                score=float(result["score"]),
            )
            for result in results
        ]
