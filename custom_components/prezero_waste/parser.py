"""Parser for the official PreZero Tarczyn 2026 DOCX table."""
from datetime import date
from io import BytesIO
import re
from docx import Document

MONTH_COLUMNS = {"I":1,"II":2,"III":3,"IV":4,"V":5,"VI":6,
                 "VII":7,"VIII":8,"IX":9,"X":10,"XI":11,"XII":12}

def _norm(s):
    return re.sub(r"\s+", " ", (s or "").replace("\xa0", " ")).strip().lower()

def _year(doc):
    for table in doc.tables:
        for row in table.rows[:2]:
            for cell in row.cells:
                m = re.search(r"\b(20\d{2})\b", cell.text)
                if m:
                    return int(m.group(1))
    for p in doc.paragraphs:
        m = re.search(r"\b(20\d{2})\b", p.text)
        if m:
            return int(m.group(1))
    raise ValueError("Nie udało się odczytać roku harmonogramu")

def _fraction(label):
    s = _norm(label)
    if "wielkogabarytowe" in s or "elektroodpady" in s:
        return "bulky"
    if "zmieszane" in s:
        return "mixed"
    if "tworzywa sztuczne" in s or "metale" in s:
        return "plastic"
    if "papier" in s:
        return "paper"
    if "szkło" in s or "szklo" in s:
        return "glass"
    if "bio" in s:
        return "bio"
    if "popiół" in s or "popiol" in s:
        return "ash"
    return None

def parse_docx(content: bytes, region: int) -> dict:
    doc = Document(BytesIO(content))
    year = _year(doc)
    events = {}
    found_region = False
    found_fraction_rows = set()

    for table in doc.tables:
        if len(table.rows) < 3:
            continue
        # The official PreZero table uses month labels in row 1, columns 3..14.
        header = [_norm(c.text).upper() for c in table.rows[1].cells]
        month_map = {i: MONTH_COLUMNS[v] for i, v in enumerate(header) if v in MONTH_COLUMNS}
        if len(month_map) != 12:
            continue

        for row in table.rows[2:]:
            cells = [c.text for c in row.cells]
            if len(cells) < 15:
                continue
            region_match = re.search(r"\brejon\s*(\d+)\b", _norm(cells[0]))
            if not region_match or int(region_match.group(1)) != int(region):
                continue
            found_region = True
            frac = _fraction(cells[2])
            if not frac:
                continue
            found_fraction_rows.add(frac)

            for col, month in month_map.items():
                if col >= len(cells):
                    continue
                cell_value = _norm(cells[col])
                if not cell_value or cell_value in {"-", "–", "—"}:
                    continue
                # Extract every day; values may be "1, 15, 29" or "1,15,29".
                for token in re.findall(r"(?<!\d)(\d{1,2})(?!\d)", cell_value):
                    day = int(token)
                    try:
                        dt = date(year, month, day)
                    except ValueError:
                        continue
                    events[(dt.isoformat(), frac)] = {
                        "date": dt.isoformat(), "fraction": frac
                    }

    if not found_region:
        raise ValueError(f"Nie znaleziono rejonu {region} w tabeli DOCX")
    if not events:
        raise ValueError(f"Rejon {region} znaleziony, ale nie odczytano terminów")
    return {
        "region": int(region),
        "year": year,
        "fractions_found": sorted(found_fraction_rows),
        "events": sorted(events.values(), key=lambda e: (e["date"], e["fraction"])),
    }
