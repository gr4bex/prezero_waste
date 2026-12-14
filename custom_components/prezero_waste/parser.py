"""Parser for the tabular PreZero Tarczyn DOCX calendar."""
from datetime import date
from io import BytesIO
import re
from docx import Document

MONTH_COLUMNS = {
    "I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6,
    "VII": 7, "VIII": 8, "IX": 9, "X": 10, "XI": 11, "XII": 12,
}
FRACTIONS = {
    "zmieszane": "mixed",
    "tworzywa sztuczne/metale": "plastic",
    "papier": "paper",
    "szkło": "glass",
    "szklo": "glass",
    "bio": "bio",
    "odpady wielkogabarytowe i elektroodpady": "bulky",
    "popiół": "ash",
    "popiol": "ash",
}

def _norm(value):
    return re.sub(r"\s+", " ", (value or "").replace("\xa0", " ")).strip().lower()

def _year_from_document(doc):
    for table in doc.tables:
        for row in table.rows[:2]:
            for cell in row.cells:
                match = re.search(r"\b(20\d{2})\b", cell.text)
                if match:
                    return int(match.group(1))
    for paragraph in doc.paragraphs:
        match = re.search(r"\b(20\d{2})\b", paragraph.text)
        if match:
            return int(match.group(1))
    return date.today().year

def _fraction_key(label):
    label = _norm(label)
    # Longest labels first, so "odpady wielkogabarytowe..." is not misclassified.
    for source, key in sorted(FRACTIONS.items(), key=lambda item: len(item[0]), reverse=True):
        if source in label:
            return key
    return None

def parse_docx(content: bytes, region: int) -> dict:
    doc = Document(BytesIO(content))
    year = _year_from_document(doc)
    events = {}

    for table in doc.tables:
        if len(table.rows) < 3:
            continue

        # In this PreZero table: col 0 = region, col 1 = locality,
        # col 2 = waste type, cols 3..14 = months I..XII.
        header = [_norm(c.text).upper() for c in table.rows[1].cells]
        month_map = {}
        for col_idx, header_value in enumerate(header):
            if header_value in MONTH_COLUMNS:
                month_map[col_idx] = MONTH_COLUMNS[header_value]
        if len(month_map) < 10:
            continue

        for row in table.rows[2:]:
            cells = [c.text for c in row.cells]
            if len(cells) < 15:
                continue
            region_text = _norm(cells[0])
            region_match = re.search(r"\brejon\s*(\d+)\b", region_text)
            if not region_match or int(region_match.group(1)) != int(region):
                continue

            fraction = _fraction_key(cells[2])
            if not fraction:
                continue

            for col_idx, month in month_map.items():
                if col_idx >= len(cells):
                    continue
                # Cell values contain only day numbers, comma separated, or '-'.
                days = [int(x) for x in re.findall(r"(?<!\d)(\d{1,2})(?!\d)", cells[col_idx])]
                for day in days:
                    try:
                        pickup = date(year, month, day)
                    except ValueError:
                        continue
                    key = (pickup.isoformat(), fraction)
                    events[key] = {
                        "date": pickup.isoformat(),
                        "fraction": fraction,
                    }

    return {
        "region": int(region),
        "year": year,
        "events": sorted(events.values(), key=lambda item: (item["date"], item["fraction"])),
    }
