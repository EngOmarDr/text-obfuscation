from transformers import (
    AutoTokenizer,
    AutoModelForTokenClassification,
    pipeline,
)

from app.models.entity import Entity

class ArabicNer:

    MODEL_NAME = "OmarMaqousi/ner-arabic-model"

    def __init__(self):
        self.tokenizer = AutoTokenizer.from_pretrained(self.MODEL_NAME)
        self.model = AutoModelForTokenClassification.from_pretrained(self.MODEL_NAME)
        self.pipeline = pipeline(
            task="token-classification",
            model=self.model,
            tokenizer=self.tokenizer,
            aggregation_strategy="simple",
            stride=50
        )

    def extract(self, text: str) -> list[Entity]:
        results = self.pipeline(inputs=text)
        return [
            Entity(
                text=text[result["start"] : result["end"]],
                label=result["entity_group"],
                start=result["start"],
                end=result["end"],
                score=result["score"],
            )
            for result in results
        ]
