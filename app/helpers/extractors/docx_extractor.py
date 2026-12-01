from pathlib import Path
from docx import Document


def extract_docx(file_path: str) -> str:
    document = Document(file_path)
    paragraphs = []

    # Extract body paragraphs
    for paragraph in document.paragraphs:
        paragraphs.append(paragraph.text)

    # Extract tables text
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    if paragraph.text.strip():
                        paragraphs.append(paragraph.text)

    # Extract headers & footers text
    for section in document.sections:
        for paragraph in section.header.paragraphs:
            if paragraph.text.strip():
                paragraphs.append(paragraph.text)
        for paragraph in section.footer.paragraphs:
            if paragraph.text.strip():
                paragraphs.append(paragraph.text)

    return "\n".join(paragraphs)


def _replace_in_paragraph_runs(paragraph, original: str, replacement: str):
    """
    Replaces occurrences of `original` inside paragraph runs while preserving
    character formatting (bold, italic, font size, color, font name, etc.).
    """
    if not original or original not in paragraph.text:
        return

    # Phase 1: Direct in-run replacement (covers 95%+ of cases)
    found_in_single_run = False
    for run in paragraph.runs:
        if original in run.text:
            run.text = run.text.replace(original, replacement)
            found_in_single_run = True

    if found_in_single_run:
        return

    # Phase 2: If the text was split across multiple consecutive runs by Word XML
    # Find start and end indices in the concatenated paragraph text
    full_text = paragraph.text
    search_start = 0
    match_index = full_text.find(original, search_start)
    while match_index != -1:
        match_end = match_index + len(original)
        current_pos = 0

        for run in paragraph.runs:
            run_len = len(run.text)
            run_start = current_pos
            run_end = current_pos + run_len

            # Check if this run intersects with the match range
            if run_end > match_index and run_start < match_end:
                # Overlapping slice inside this run
                overlap_start = max(0, match_index - run_start)
                overlap_end = min(run_len, match_end - run_start)

                if run_start <= match_index:
                    # First run of the match: insert replacement
                    run.text = run.text[:overlap_start] + replacement + run.text[overlap_end:]
                else:
                    # Subsequent run: remove the matched slice
                    run.text = run.text[:overlap_start] + run.text[overlap_end:]

            current_pos += run_len

        # Advance past the newly inserted replacement to avoid infinite loops
        search_start = match_index + len(replacement)
        full_text = paragraph.text
        match_index = full_text.find(original, search_start)


def write_docx(
    input_path: str,
    output_path: str,
    anonymized_text: str = "",
    replacements: dict[str, str] | None = None,
) -> str:
    """
    Replaces sensitive terms directly within the docx runs, tables, headers,
    and footers, strictly preserving formatting (bold, italics, font size, alignment, styles).
    """
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    document = Document(input_path)

    if replacements:
        # Sort replacements by length descending to replace longer phrases first
        sorted_replacements = sorted(
            replacements.items(),
            key=lambda x: len(x[0]),
            reverse=True,
        )

        # 1. Process main document paragraphs
        for paragraph in document.paragraphs:
            for orig, repl in sorted_replacements:
                if orig:
                    _replace_in_paragraph_runs(paragraph, orig, repl)

        # 2. Process all tables
        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        for orig, repl in sorted_replacements:
                            if orig:
                                _replace_in_paragraph_runs(paragraph, orig, repl)

        # 3. Process headers & footers in all sections
        for section in document.sections:
            for p in section.header.paragraphs:
                for orig, repl in sorted_replacements:
                    if orig:
                        _replace_in_paragraph_runs(p, orig, repl)
            for p in section.footer.paragraphs:
                for orig, repl in sorted_replacements:
                    if orig:
                        _replace_in_paragraph_runs(p, orig, repl)

    else:
        # Fallback if no specific replacements mapping provided
        paragraphs = anonymized_text.split("\n")
        for index, paragraph in enumerate(document.paragraphs):
            if index < len(paragraphs):
                # If runs exist, preserve the first run's style
                if paragraph.runs:
                    paragraph.runs[0].text = paragraphs[index]
                    for r in paragraph.runs[1:]:
                        r.text = ""
                else:
                    paragraph.text = paragraphs[index]

    document.save(output_path)
    return output_path
