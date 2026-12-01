from pathlib import Path
import re

import pymupdf

NON_LATIN_REGEX = re.compile(r"[^\x00-\xFF]")
UNICODE_FONT_CANDIDATES = (
    Path("C:/Windows/Fonts/arial.ttf"),
    Path("C:/Windows/Fonts/tahoma.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
)


def _get_unicode_fontfile() -> str | None:
    for candidate in UNICODE_FONT_CANDIDATES:
        if candidate.exists():
            return str(candidate)
    return None


def extract_pdf(file_path: str) -> str:
    with pymupdf.open(file_path) as document:
        return "\n".join(page.get_text() for page in document)


def _get_replacement_style(
    spans: list[dict],
    rect: pymupdf.Rect,
) -> tuple[str, float, tuple[float, float, float], float]:
    spans = [
        span
        for span in spans
        if pymupdf.Rect(span["bbox"]).intersects(rect)
    ]
    span = max(
        spans,
        key=lambda item: pymupdf.Rect(item["bbox"]).intersect(rect).get_area(),
        default=None,
    )

    if span is None:
        return "helv", 11.0, (0.0, 0.0, 0.0), rect.y1 - 2

    flags = span["flags"]
    is_bold = bool(flags & pymupdf.TEXT_FONT_BOLD)
    is_italic = bool(flags & pymupdf.TEXT_FONT_ITALIC)
    original_font = span["font"].lower()

    if "courier" in original_font or "mono" in original_font:
        family = "co"
    elif any(name in original_font for name in ("times", "serif", "roman")):
        family = "ti"
    else:
        family = "he"

    fontname = {
        "co": {False: "cour", True: "cobo"},
        "ti": {False: "tiro", True: "tibo"},
        "he": {False: "helv", True: "hebo"},
    }[family][is_bold]
    if is_italic:
        fontname = {"co": "coit", "ti": "tiit", "he": "heit"}[family]
        if is_bold:
            fontname = {"co": "cobi", "ti": "tibi", "he": "hebi"}[family]

    color = span["color"]
    text_color = (
        ((color >> 16) & 0xFF) / 255,
        ((color >> 8) & 0xFF) / 255,
        (color & 0xFF) / 255,
    )
    return fontname, float(span["size"]), text_color, float(span["origin"][1])


def _get_page_spans(page: pymupdf.Page) -> list[dict]:
    return [
        span
        for block in page.get_text("dict")["blocks"]
        if "lines" in block
        for line in block["lines"]
        for span in line["spans"]
    ]


def _is_overlapping(rect: pymupdf.Rect, existing_rects: list[pymupdf.Rect]) -> bool:
    rect_area = rect.get_area()
    if rect_area <= 0:
        return False
    for existing in existing_rects:
        inter = rect.intersect(existing)
        if not inter.is_empty and (inter.get_area() / rect_area) > 0.5:
            return True
    return False


def write_pdf(
    input_path: str,
    output_path: str,
    anonymized_text: str,
    replacements: dict[str, str] | None = None,
) -> str:
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    unicode_fontfile = _get_unicode_fontfile()
    unicode_font = pymupdf.Font(fontfile=unicode_fontfile) if unicode_fontfile else None

    with pymupdf.open(input_path) as document:
        page_replacements: list[
            list[
                tuple[
                    pymupdf.Rect,
                    str,
                    str,
                    float,
                    tuple[float, float, float],
                    float,
                ]
            ]
        ] = []

        sorted_replacements = sorted(
            (replacements or {}).items(),
            key=lambda item: len(item[0]),
            reverse=True,
        )

        for page in document:
            replacements_for_page = []
            claimed_rects: list[pymupdf.Rect] = []
            spans = _get_page_spans(page)

            for original_text, replacement in sorted_replacements:
                if not original_text or not original_text.strip():
                    continue

                rects = page.search_for(original_text)
                if not rects:
                    normalized = " ".join(original_text.split())
                    if normalized and normalized != original_text:
                        rects = page.search_for(normalized)

                for rect in rects:
                    if _is_overlapping(rect, claimed_rects):
                        continue
                    claimed_rects.append(rect)
                    fontname, fontsize, text_color, baseline = _get_replacement_style(
                        spans, rect
                    )
                    replacements_for_page.append(
                        (rect, replacement, fontname, fontsize, text_color, baseline)
                    )
                    page.add_redact_annot(rect, fill=None, cross_out=False)
            page_replacements.append(replacements_for_page)

        for page, replacements_for_page in zip(document, page_replacements):
            page.apply_redactions(images=0, graphics=0)
            for (
                rect,
                replacement,
                fontname,
                fontsize,
                text_color,
                baseline,
            ) in replacements_for_page:
                if not replacement:
                    continue

                use_unicode_font = bool(
                    NON_LATIN_REGEX.search(replacement) and unicode_fontfile and unicode_font
                )
                if use_unicode_font:
                    replacement_width = unicode_font.text_length(
                        replacement,
                        fontsize=fontsize,
                    )
                else:
                    replacement_width = pymupdf.get_text_length(
                        replacement,
                        fontname=fontname,
                        fontsize=fontsize,
                    )

                if replacement_width > rect.width and replacement_width > 0:
                    fontsize *= rect.width / replacement_width

                if use_unicode_font:
                    page.insert_text(
                        (rect.x0, baseline),
                        replacement,
                        fontname="unicode_font",
                        fontfile=unicode_fontfile,
                        fontsize=fontsize,
                        color=text_color,
                    )
                else:
                    page.insert_text(
                        (rect.x0, baseline),
                        replacement,
                        fontname=fontname,
                        fontsize=fontsize,
                        color=text_color,
                    )

        document.save(output_path)

    return output_path
