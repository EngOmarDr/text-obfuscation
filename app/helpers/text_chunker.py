from typing import Callable

from app.models.entity import Entity


def chunk_text_with_offsets(
    text: str,
    max_chars: int = 1000,
    overlap_chars: int = 50,
) -> list[tuple[str, int]]:
    if not text:
        return []
    if len(text) <= max_chars:
        return [(text, 0)]

    chunks: list[tuple[str, int]] = []
    text_len = len(text)
    start = 0

    while start < text_len:
        end = min(text_len, start + max_chars)

        if end < text_len:
            split_pos = end
            min_bound = start + (max_chars // 2)
            while split_pos > min_bound and not text[split_pos - 1].isspace():
                split_pos -= 1
            if split_pos > min_bound:
                end = split_pos

        chunk = text[start:end]
        if chunk.strip():
            chunks.append((chunk, start))

        if end >= text_len:
            break

        next_start = max(start + 1, end - overlap_chars)
        while next_start < end and not text[next_start - 1].isspace():
            next_start += 1
        if next_start >= end:
            next_start = max(start + 1, end - overlap_chars)

        start = next_start

    return chunks


def deduplicate_entities(entities: list[Entity]) -> list[Entity]:
    if not entities:
        return []

    sorted_entities = sorted(
        entities,
        key=lambda e: (e.start, -(e.end - e.start), -e.score),
    )

    deduped: list[Entity] = []
    for entity in sorted_entities:
        if not deduped:
            deduped.append(entity)
            continue

        prev = deduped[-1]
        overlaps = entity.start < prev.end and entity.end > prev.start
        if overlaps:
            if entity.score > prev.score:
                deduped[-1] = entity
        else:
            deduped.append(entity)

    return deduped


def run_chunked_extraction(
    text: str,
    extractor: Callable[[str], list[Entity]],
    max_chars: int = 1000,
    overlap_chars: int = 150,
) -> list[Entity]:
    chunks = chunk_text_with_offsets(
        text, max_chars=max_chars, overlap_chars=overlap_chars
    )
    if len(chunks) == 1 and chunks[0][1] == 0:
        return extractor(chunks[0][0])

    all_entities: list[Entity] = []
    for chunk_text, offset in chunks:
        chunk_entities = extractor(chunk_text)
        for ent in chunk_entities:
            all_entities.append(
                Entity(
                    text=ent.text,
                    label=ent.label,
                    start=ent.start + offset,
                    end=ent.end + offset,
                    score=ent.score,
                )
            )

    return deduplicate_entities(all_entities)
