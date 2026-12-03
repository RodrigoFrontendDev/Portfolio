from __future__ import annotations

import re
import tempfile
from pathlib import Path

import pymupdf as fitz

ROOT = Path("cv")
SITE_URL = "https://nexo-64.vercel.app/"
OLD_PHONE_TEXT = "+54 381 221-7819"
NEW_PHONE_TEXT = "381 362-3608"
NEW_PHONE_URI = "tel:+543813623608"
PROJECT_OLD_URI_PART = "indec-api-explorer"

COPY = {
    "Rodrigo Nickler-CV-EN.pdf": {
        "subtitle": "Online chess platform",
        "technologies_label": "Technologies: ",
        "technologies": "Next.js, React, TypeScript, Supabase, react-chessboard, chess.js, Stockfish 19",
        "bullets": [
            "•  Built an online chess platform with real-time multiplayer and Stockfish 19 engine analysis.",
            "Players can review completed games and analyze positions.",
            "•  Added user accounts, friend invitations and live matches using Supabase.",
            "chess.js validates legal moves and game state.",
        ],
    },
    "Rodrigo Nickler-CV.pdf": {
        "subtitle": "Plataforma de ajedrez online",
        "technologies_label": "Tecnologías: ",
        "technologies": "Next.js, React, TypeScript, Supabase, react-chessboard, chess.js, Stockfish 19",
        "bullets": [
            "•  Desarrollé una plataforma de ajedrez con multijugador en tiempo real y análisis Stockfish 19.",
            "Permite revisar partidas y analizar posiciones después de jugar.",
            "•  Incorporé cuentas de usuario, invitaciones y partidas en vivo con Supabase.",
            "chess.js valida los movimientos y el estado de cada partida.",
        ],
    },
}


def line_text(line: dict) -> str:
    return "".join(span["text"] for span in line["spans"]).strip()


def collect_lines(page: fitz.Page) -> list[dict]:
    lines = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            if line.get("spans"):
                value = line_text(line)
                if value:
                    lines.append(line)
    return sorted(lines, key=lambda item: (item["bbox"][1], item["bbox"][0]))


def rgb(color: int) -> tuple[float, float, float]:
    return (
        ((color >> 16) & 255) / 255,
        ((color >> 8) & 255) / 255,
        (color & 255) / 255,
    )


def span_with_reference_style(target: dict, reference: dict, scale: float = 1.6) -> dict:
    styled = target.copy()
    for key in ("font", "size", "color", "flags", "ascender", "descender", "alpha", "char_flags"):
        if key in reference:
            styled[key] = reference[key]
    # PyMuPDF extracts these embedded CFF subsets with smaller effective
    # glyph metrics when reinserting them, so compensate while preserving
    # the original font family, weight, and color.
    styled["size"] = float(reference["size"]) * scale
    styled["origin"] = target["origin"]
    styled["bbox"] = target["bbox"]
    return styled


def extract_font_path(doc: fitz.Document, page: fitz.Page, span: dict, cache: dict, tmp: Path) -> str | None:
    name = span["font"]
    if name in cache:
        return cache[name]
    entries = page.get_fonts(full=True)
    print("FONT LOOKUP", name, "CANDIDATES", [(entry[0], entry[3], entry[2]) for entry in entries])
    for entry in entries:
        xref, base_name = entry[0], entry[3].split("+")[-1]
        if base_name != name:
            continue
        try:
            font_name, extension, _font_type, data = doc.extract_font(xref)
            print("FONT EXTRACTED", name, font_name, extension, len(data or b""))
            if data:
                path = tmp / f"{re.sub(r'[^a-zA-Z0-9_-]', '_', font_name)}.{extension or 'bin'}"
                path.write_bytes(data)
                cache[name] = str(path)
                return str(path)
        except Exception as exc:
            print("FONT EXTRACT ERROR", name, repr(exc))
    print("FONT NOT FOUND", name)
    cache[name] = None
    return None


def insert_styled(page: fitz.Page, span: dict, value: str, doc: fitz.Document, tmp: Path, cache: dict, max_x: float = 555.0) -> None:
    font_path = extract_font_path(doc, page, span, cache, tmp)
    size = float(span["size"])
    x, y = span["origin"]
    color = rgb(span["color"])
    if font_path:
        font = fitz.Font(fontfile=font_path)
        width = font.text_length(value, fontsize=size)
        available = max(10.0, max_x - x)
        if width > available:
            size = max(4.6, size * available / width)
        page.insert_text((x, y), value, fontfile=font_path, fontsize=size, color=color, overlay=True)
    else:
        page.insert_text((x, y), value, fontname="helv", fontsize=size, color=color, overlay=True)


def padded(rect: fitz.Rect, pad: float = 0.45) -> fitz.Rect:
    r = fitz.Rect(rect)
    r.x0 -= pad
    r.y0 -= pad
    r.x1 += pad
    r.y1 += pad
    return r


def process(path: Path, output_dir: Path) -> None:
    config = COPY[path.name]
    doc = fitz.open(path)
    if len(doc) != 1:
        raise RuntimeError(f"{path.name}: expected one page, found {len(doc)}")

    page = doc[0]
    lines = collect_lines(page)

    phone_span = next(
        (span for line in lines for span in line["spans"] if span["text"].strip() in (OLD_PHONE_TEXT, "+54 381 362-3608", NEW_PHONE_TEXT)),
        None,
    )
    if phone_span is None:
        raise RuntimeError("Could not find the current phone number span.")

    title_line = next((line for line in lines if line_text(line) in ("INDEC Explorer", "NEXO 64")), None)
    if title_line is None:
        raise RuntimeError("Could not find the INDEC/NEXO project title.")

    # Reuse the typography from the existing Open Sound project block so the
    # replacement inherits the original Inter bold/italic/regular styles.
    title_reference = next((line for line in lines if line_text(line) == "Open Sound"), None)
    subtitle_reference = next(
        (line for line in lines if line_text(line) in ("Music streaming web application", "Aplicación web de streaming musical")),
        None,
    )
    tech_reference = next(
        (line for line in lines if line_text(line).startswith(("Technologies:", "Tecnologías:"))),
        None,
    )
    bullet_reference = next(
        (line for line in lines if line_text(line).startswith(("•  Developed a music streaming", "•  Desarrollé una aplicación de streaming musical"))),
        None,
    )
    phone_reference = next(
        (span for line in lines for span in line["spans"] if span["text"].strip() == "Argentina"),
        None,
    )
    if not all((title_reference, subtitle_reference, tech_reference, bullet_reference, phone_reference)):
        raise RuntimeError("Could not find existing CV typography references.")

    title_y = title_line["bbox"][1]
    subtitle_line = next(
        (line for line in lines if line_text(line) in (config["subtitle"], "REST API explorer", "Explorador de API REST")),
        None,
    )
    tech_candidates = sorted(
        (
            line for line in lines
            if line["bbox"][1] > title_y
            and (
                line_text(line).startswith(("Technologies:", "Tecnologías:"))
                or line_text(line).startswith(config["technologies"])
            )
        ),
        key=lambda line: line["bbox"][0],
    )
    if subtitle_line is None or not tech_candidates:
        print("PROJECT BLOCK DEBUG", [(line_text(line), line["bbox"]) for line in lines if title_y - 5 < line["bbox"][1] < title_y + 150])
        raise RuntimeError(f"{path.name}: could not locate project subtitle/technologies")

    # In the already-generated draft the technology label and value became
    # separate text lines. In the source PDFs they are separate spans on one line.
    tech_anchor_line = tech_candidates[0]
    if len(tech_candidates) > 1:
        tech_label_target = tech_candidates[0]["spans"][0]
        tech_content_target = tech_candidates[-1]["spans"][0]
    elif len(tech_anchor_line["spans"]) >= 2:
        tech_label_target = tech_anchor_line["spans"][0]
        tech_content_target = tech_anchor_line["spans"][-1]
    else:
        raise RuntimeError(f"{path.name}: technology label/value spans could not be separated")

    tech_bottom = max(line["bbox"][3] for line in tech_candidates)
    bullets = [
        line for line in lines
        if line["bbox"][1] > tech_bottom + 0.2
        and line["bbox"][1] < page.rect.height - 30
    ]
    bullets = sorted(bullets, key=lambda line: line["bbox"][1])[:4]
    if len(bullets) != 4:
        raise RuntimeError(f"{path.name}: expected 4 project bullet lines, found {len(bullets)}")

    project_link = next(
        (link for link in page.get_links() if PROJECT_OLD_URI_PART in (link.get("uri") or "") or SITE_URL == (link.get("uri") or "")),
        None,
    )
    phone_link = next(
        (link for link in page.get_links() if (link.get("uri") or "").startswith("tel:")),
        None,
    )
    if project_link is None or phone_link is None:
        raise RuntimeError(f"{path.name}: missing existing project/phone link annotation")

    project_rect = fitz.Rect(project_link["from"])
    phone_rect = fitz.Rect(phone_link["from"])

    # Remove the old annotations before applying redactions, then add the updated links.
    page.delete_link(project_link)
    page.delete_link(phone_link)

    title_style = span_with_reference_style(title_line["spans"][0], title_reference["spans"][0])
    subtitle_style = span_with_reference_style(subtitle_line["spans"][0], subtitle_reference["spans"][0])
    tech_label_style = span_with_reference_style(tech_label_target, tech_reference["spans"][0])
    tech_content_style = span_with_reference_style(tech_content_target, tech_reference["spans"][-1])
    phone_style = span_with_reference_style(phone_span, phone_reference)
    bullet_style_reference = bullet_reference["spans"][0]

    for line in (title_line, subtitle_line, phone_span):
        rect = line["bbox"] if isinstance(line, dict) and "bbox" in line else None
        if rect is not None:
            page.add_redact_annot(padded(fitz.Rect(rect)), fill=(1, 1, 1), cross_out=False)
    for line in tech_candidates:
        page.add_redact_annot(padded(fitz.Rect(line["bbox"])), fill=(1, 1, 1), cross_out=False)
    for line in bullets:
        page.add_redact_annot(padded(fitz.Rect(line["bbox"])), fill=(1, 1, 1), cross_out=False)

    page.apply_redactions(images=0, graphics=0)

    with tempfile.TemporaryDirectory(prefix="cv-fonts-") as tmp_dir:
        tmp = Path(tmp_dir)
        font_cache = {}
        insert_styled(page, title_style, "NEXO 64", doc, tmp, font_cache, max_x=555)
        insert_styled(page, subtitle_style, config["subtitle"], doc, tmp, font_cache, max_x=555)
        insert_styled(page, tech_label_style, config["technologies_label"], doc, tmp, font_cache, max_x=555)
        insert_styled(page, tech_content_style, config["technologies"], doc, tmp, font_cache, max_x=555)
        insert_styled(page, phone_style, NEW_PHONE_TEXT, doc, tmp, font_cache, max_x=396.8)

        for line, value in zip(bullets, config["bullets"], strict=True):
            bullet_style = span_with_reference_style(line["spans"][0], bullet_style_reference)
            insert_styled(page, bullet_style, value, doc, tmp, font_cache, max_x=555)

    page.insert_link({"kind": fitz.LINK_URI, "from": project_rect, "uri": SITE_URL})
    page.insert_link({"kind": fitz.LINK_URI, "from": phone_rect, "uri": NEW_PHONE_URI})

    output_dir.mkdir(parents=True, exist_ok=True)
    tmp_pdf = path.with_suffix(".updated.pdf")
    doc.save(tmp_pdf, garbage=4, deflate=True)
    doc.close()
    tmp_pdf.replace(path)

    # Reopen the written PDF: link annotations are validated after serialization.
    final_doc = fitz.open(path)
    final_page = final_doc[0]
    text = final_page.get_text()
    links = [link.get("uri") for link in final_page.get_links() if link.get("uri")]
    if "NEXO 64" not in text or config["subtitle"] not in text:
        raise RuntimeError(f"{path.name}: updated project title/subtitle did not survive serialization")
    if "INDEC Explorer" in text or OLD_PHONE_TEXT in text:
        raise RuntimeError(f"{path.name}: old project or phone number still present")
    if NEW_PHONE_TEXT not in text:
        raise RuntimeError(f"{path.name}: updated phone number not found in serialized PDF text")
    if SITE_URL not in links or NEW_PHONE_URI not in links:
        raise RuntimeError(f"{path.name}: updated project/phone links missing after save: {links}")
    if not any("open-sound-music.vercel.app" in uri for uri in links):
        raise RuntimeError(f"{path.name}: Open Sound link was lost")
    if not any("price-search-three.vercel.app" in uri for uri in links):
        raise RuntimeError(f"{path.name}: Price Search link was lost")

    # Render the finished page so the PDF can be visually checked before merge.
    final_doc = fitz.open(path)
    final_page = final_doc[0]
    render_path = output_dir / f"{path.stem}.png"
    final_page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False).save(render_path)
    final_doc.close()

    print(f"UPDATED {path.name}")
    print(f"  phone: {NEW_PHONE_TEXT} -> {NEW_PHONE_URI}")
    print(f"  project: NEXO 64 -> {SITE_URL}")
    print(f"  links checked: {len(links)}; retained Open Sound and Price Search")


def main() -> None:
    render_dir = Path("cv-review")
    for filename in COPY:
        process(ROOT / filename, render_dir)


if __name__ == "__main__":
    main()
