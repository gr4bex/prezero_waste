"""Best-effort parser for PreZero DOCX calendar tables."""
from datetime import date
from io import BytesIO
import re
from docx import Document

MONTHS = {
    "styczeń":1,"stycznia":1,"lut y":2,"luty":2,"lutego":2,"marzec":3,"marca":3,
    "kwiecień":4,"kwietnia":4,"maj":5,"maja":5,"czerwiec":6,"czerwca":6,
    "lipiec":7,"lipca":7,"sierpień":8,"sierpnia":8,"wrzesień":9,"września":9,
    "październik":10,"października":10,"listopad":11,"listopada":11,"grudzień":12,"grudnia":12
}
FRACTIONS = {
    "zmieszane":"mixed","niesegregowane":"mixed","plastik":"plastic","metale i tworzywa":"plastic",
    "tworzywa":"plastic","papier":"paper","szkło":"glass","szklo":"glass","bio":"bio",
    "popiół":"ash","popiol":"ash","gabaryty":"bulky","wielkogabarytowe":"bulky"
}
def _norm(s):
    return re.sub(r"\s+", " ", (s or "").replace("\xa0"," ")).strip().lower()

def _cells_text(row):
    # DOCX merged cells can repeat the same underlying text; deduplicate adjacent repeats.
    out, prev = [], None
    for cell in row.cells:
        value = _norm(cell.text)
        if value and value != prev:
            out.append(value)
        prev = value
    return out

def _find_year(text):
    m = re.search(r"\b(20\d{2})\b", text)
    return int(m.group(1)) if m else date.today().year

def parse_docx(content: bytes, region: int) -> dict:
    doc = Document(BytesIO(content))
    full_text = "\n".join(p.text for p in doc.paragraphs) + "\n" + "\n".join(c.text for t in doc.tables for r in t.rows for c in r.cells)
    year = _find_year(full_text)
    events = []
    for table in doc.tables:
        rows = [[_norm(c.text) for c in row.cells] for row in table.rows]
        # Find a region-labelled row/cell; tolerate "Rejon 3", "3", and merged cells.
        active_region = False
        for ri, row in enumerate(rows):
            joined = " | ".join(x for x in row if x)
            if re.search(rf"\brejon\s*{region}\b", joined, re.I) or any(x == str(region) for x in row):
                active_region = True
            elif re.search(r"\brejon\s*\d+\b", joined, re.I):
                active_region = False
            if not active_region:
                continue
            cells = _cells_text(table.rows[ri])
            if not cells:
                continue
            rowtext = " ".join(cells)
            frac = next((v for k,v in FRACTIONS.items() if k in rowtext), None)
            if not frac:
                continue
            # Extract explicit dates, then day numbers associated with month headings.
            dates = []
            for match in re.finditer(r"\b(\d{1,2})[./-](\d{1,2})(?:[./-](20\d{2}))?\b", rowtext):
                d, m, y = int(match.group(1)), int(match.group(2)), int(match.group(3) or year)
                try: dates.append(date(y,m,d))
                except ValueError: pass
            if not dates:
                nums = [int(x) for x in re.findall(r"(?<!\d)(\d{1,2})(?!\d)", rowtext)]
                # Month/day grids are ambiguous without header alignment; only accept valid day values
                # when month names are present in the same row.
                for cell in cells:
                    for mn, month in MONTHS.items():
                        if mn in cell:
                            for n in nums:
                                try: dates.append(date(year, month, n))
                                except ValueError: pass
            for dt in set(dates):
                events.append({"date": dt.isoformat(), "fraction": frac})
    # Fallback: inspect all text rows if region marker is absent but table has a row explicitly naming it.
    unique = {(e["date"], e["fraction"]):e for e in events}
    return {"region": region, "year": year, "events": sorted(unique.values(), key=lambda e:(e["date"],e["fraction"]))}
