from enum import Enum
from typing import Optional

from app.helpers.fake_generator import generate_fake_value
from app.models.entity import Entity


class ReplacementStyle(str, Enum):
    STARS = "stars"
    REDACTED = "redacted"
    FAKE = "fake"
    ENTITY_TYPE = "entity_type"


def obfuscate_text(
    text: str,
    entities: list[Entity],
    style: ReplacementStyle = ReplacementStyle.STARS,
    allowed_labels: Optional[list[str]] = None,
    unique_per_occurrence: bool = False,
) -> tuple[str, dict[str, str], list[dict]]:
    if not entities:
        return text, {}, []

    if allowed_labels is not None:
        allowed_set = {
            label.strip().upper() for label in allowed_labels if label.strip()
        }
        target_entities = [
            entity for entity in entities if entity.label.upper() in allowed_set
        ]
    else:
        target_entities = list(entities)

    if not target_entities:
        return text, {}, []

    sorted_entities = sorted(
        target_entities,
        key=lambda entity: entity.start,
        reverse=True,
    )

    obfuscated_text = text
    fake_mapping: dict[str, str] = {}
    replacements: dict[str, str] = {}
    detailed_replacements: list[dict] = []

    for entity in sorted_entities:
        if style == ReplacementStyle.STARS:
            replacement = "*****"

        elif style == ReplacementStyle.REDACTED:
            replacement = "[REDACTED]"

        elif style == ReplacementStyle.ENTITY_TYPE:
            replacement = f"[{entity.label}]"

        elif style == ReplacementStyle.FAKE:
            if unique_per_occurrence:
                replacement = generate_fake_value(
                    entity.label, original_word=entity.text
                )
            else:
                if entity.text not in fake_mapping:
                    fake_mapping[entity.text] = generate_fake_value(
                        entity.label, original_word=entity.text
                    )
                replacement = fake_mapping[entity.text]

        else:
            raise ValueError(f"Unsupported replacement style: {style}")

        replacements[entity.text] = replacement
        detailed_replacements.append(
            {
                "text": entity.text,
                "label": entity.label,
                "start": entity.start,
                "end": entity.end,
                "score": round(float(entity.score), 4),
                "replacement": replacement,
            }
        )

        obfuscated_text = (
            obfuscated_text[: entity.start]
            + replacement
            + obfuscated_text[entity.end :]
        )

    detailed_replacements.sort(key=lambda x: x["start"])

    return obfuscated_text, replacements, detailed_replacements
