from transformers import (
    AutoTokenizer,
    AutoModelForTokenClassification,
    pipeline,
)

from app.models.entity import Entity


class BertBaseNer:

    MODEL_NAME = "dslim/bert-base-NER"

    def __init__(self, device=0):
        self.tokenizer = AutoTokenizer.from_pretrained(self.MODEL_NAME)
        self.model = AutoModelForTokenClassification.from_pretrained(self.MODEL_NAME)
        self.pipeline = pipeline(
            task="token-classification",
            model=self.model,
            tokenizer=self.tokenizer,
            aggregation_strategy="simple",
            device=device,
            stride=64,
        )

    def extract(self, text: str) -> list[Entity]:
        results = self.pipeline(text)
        return [
            Entity(
                text=result["word"],
                label=result["entity_group"],
                start=result["start"],
                end=result["end"],
                score=float(result["score"]),
            )
            for result in results
        ]
