import io
import re
import zipfile
from datetime import date, datetime, time
from decimal import Decimal, InvalidOperation
from zoneinfo import ZoneInfo
from xml.etree import ElementTree

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main", "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
SHEET_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
MAX_BYTES = 10 * 1024 * 1024
MAX_ROWS = 5000
ALIASES = {
    "date": {"date", "transaction date", "txn date", "value date"},
    "time": {"time", "transaction time", "txn time"},
    "id": {"transaction id", "txn id", "utr", "rrn", "reference number", "upi ref no"},
    "amount": {"amount", "transaction amount", "txn amount"},
    "direction": {"direction", "type", "dr/cr", "credit/debit", "transaction type"},
    "status": {"status", "transaction status"},
    "method": {"payment method", "method", "mode", "channel"},
    "currency": {"currency"},
    "remarks": {"remarks", "description", "narration", "particulars"},
}


def _column_index(reference: str) -> int:
    letters = re.match(r"[A-Z]+", reference.upper())
    if not letters:
        return 0
    index = 0
    for letter in letters.group():
        index = index * 26 + ord(letter) - 64
    return index - 1


def read_xlsx(content: bytes) -> list[list[str]]:
    if len(content) > MAX_BYTES:
        raise ValueError("File exceeds 10 MB.")
    with zipfile.ZipFile(io.BytesIO(content)) as book:
        workbook = ElementTree.fromstring(book.read("xl/workbook.xml"))
        relationship = workbook.find(".//m:sheets/m:sheet", NS)
        if relationship is None:
            raise ValueError("Workbook has no worksheet.")
        rel_id = relationship.attrib[f"{{{NS['r']}}}id"]
        relations = ElementTree.fromstring(book.read("xl/_rels/workbook.xml.rels"))
        target = next(item.attrib["Target"] for item in relations.findall(f"{{{REL_NS}}}Relationship") if item.attrib["Id"] == rel_id)
        sheet_path = target.lstrip("/") if target.startswith("/") else "xl/" + target
        sheet = ElementTree.fromstring(book.read(sheet_path))
        shared = []
        if "xl/sharedStrings.xml" in book.namelist():
            root = ElementTree.fromstring(book.read("xl/sharedStrings.xml"))
            shared = ["".join(node.itertext()) for node in root.findall("m:si", NS)]
        rows = []
        for row in sheet.findall(".//m:sheetData/m:row", NS):
            cells = []
            for cell in row.findall("m:c", NS):
                index = _column_index(cell.attrib.get("r", "A"))
                while len(cells) <= index:
                    cells.append("")
                value = cell.findtext("m:v", "", NS)
                if cell.attrib.get("t") == "s" and value:
                    value = shared[int(value)]
                elif cell.attrib.get("t") == "inlineStr":
                    value = "".join(cell.find("m:is", NS).itertext())
                cells[index] = value.strip()
            if any(cells):
                rows.append(cells)
        if len(rows) > MAX_ROWS + 1:
            raise ValueError("Workbook exceeds 5,000 data rows.")
        return rows


def parse_statement(content: bytes) -> list[dict]:
    rows = read_xlsx(content)
    if len(rows) < 2:
        raise ValueError("Workbook needs a header row and at least one data row.")
    headers = [re.sub(r"\s+", " ", value.lower().strip()) for value in rows[0]]
    columns = {key: next((i for i, name in enumerate(headers) if name in aliases), None) for key, aliases in ALIASES.items()}
    missing = [key for key in ("date", "id", "amount", "direction") if columns[key] is None]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    result = []
    for number, row in enumerate(rows[1:], start=2):
        def field(key: str) -> str:
            index = columns[key]
            return row[index].strip() if index is not None and index < len(row) else ""
        try:
            raw_date = field("date")
            try:
                when = datetime.fromisoformat(raw_date.replace("Z", "+00:00"))
            except ValueError:
                when = datetime.combine(date.fromisoformat(raw_date[:10]), time.min)
            if not when.tzinfo:
                when = when.replace(tzinfo=ZoneInfo("Asia/Kolkata"))
            amount = Decimal(field("amount").replace(",", "").replace("₹", "").strip())
            if not amount.is_finite() or amount <= 0 or amount.as_tuple().exponent < -2:
                raise ValueError
            direction = field("direction").lower()
            if direction in {"credit", "cr", "in", "incoming", "received"}:
                kind = "credit"
            elif direction in {"debit", "dr", "out", "outgoing", "paid"}:
                kind = "debit"
            else:
                raise ValueError
            status = (field("status") or "SUCCESS").upper().replace(" ", "_")
            aliases = {"COMPLETED": "SUCCESS", "SUCCESSFUL": "SUCCESS", "IN_PROGRESS": "PENDING", "DECLINED": "FAILED"}
            status = aliases.get(status, status)
            if status not in {"SUCCESS", "FAILED", "PENDING", "REFUNDED", "PARTIALLY_REFUNDED", "REVERSED", "UNKNOWN"}:
                raise ValueError
            currency = (field("currency") or "INR").upper()
            if currency != "INR":
                raise ValueError
            result.append({"row": number, "id": field("id"), "occurred_at": when, "amount": amount, "direction": kind, "status": status, "method": field("method") or None, "remarks": field("remarks") or None})
            if not result[-1]["id"]:
                raise ValueError
        except (ValueError, InvalidOperation, OverflowError):
            result.append({"row": number, "error": "Invalid date, transaction ID, INR amount, direction, or status."})
    return result
