"""Read the pinned UCI Online Retail workbook, keeping only anonymous sale baskets.

Daqing Chen (2015), Online Retail, UCI ML Repository, doi:10.24432/C5BW33,
CC BY 4.0. The archive and per-customer data stay in the local artifacts directory.
"""

from __future__ import annotations

import hashlib
import io
import re
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from zipfile import ZipFile

from backend.config import REPO_ROOT

SOURCE = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"
SHA256 = "f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b"
ARCHIVE = REPO_ROOT / "backend/.artifacts/eval/personalization/online-retail.zip"
XML = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
STOCK = re.compile(r"[0-9]{5}[A-Z]{0,2}")
DAY = 24 * 60


@dataclass(frozen=True, slots=True)
class Basket:
    minute: int
    customer: int
    items: dict[str, float]


def minute(day: str) -> int:
    return (date.fromisoformat(day) - date(1899, 12, 30)).days * DAY


def read_archive(path: Path, *, download=False):
    if path.is_file():
        data = path.read_bytes()
    elif download:
        with urllib.request.urlopen(SOURCE, timeout=120) as response:
            data = response.read(32 * 1024 * 1024)
    else:
        raise FileNotFoundError(
            f"Missing {path}. Run make download-retail or provide the original UCI archive."
        )
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("UCI Online Retail archive checksum mismatch")
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return data


def sales_rows(archive):
    """Use cell references for sparse rows. This reader accepts only the pinned XLSX."""
    with ZipFile(io.BytesIO(archive)) as data, ZipFile(io.BytesIO(data.read("Online Retail.xlsx"))) as book:
        strings = ["".join(node.itertext()) for node in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        if strings[:7] != [
            "InvoiceNo",
            "StockCode",
            "Description",
            "Quantity",
            "InvoiceDate",
            "UnitPrice",
            "CustomerID",
        ]:
            raise ValueError("Unexpected workbook columns")
        with book.open("xl/worksheets/sheet1.xml") as sheet:
            for _, row in ET.iterparse(sheet, events=("end",)):
                if row.tag != XML + "row":
                    continue
                if row.get("r") != "1":
                    values = {}
                    for cell in row:
                        column = cell.get("r")[0]
                        if column not in "ABDEFG":
                            continue
                        value = cell.findtext(XML + "v")
                        if value:
                            values[column] = strings[int(value)] if cell.get("t") == "s" else value
                    yield values
                row.clear()


def group_sales(rows):
    """Deduplicate SKUs and merge all invoices for a shopper in the same minute."""
    grouped = {}
    users = {}
    total = kept = 0
    for row in rows:
        total += 1
        code = row.get("B", "").strip().upper()
        user = row.get("G", "")
        if (
            not user.isdecimal()
            or not row.get("A", "").isdecimal()
            or not STOCK.fullmatch(code)
            or float(row.get("D", 0)) <= 0
            or float(row.get("F", 0)) <= 0
        ):
            continue
        when = round(float(row["E"]) * DAY)
        shopper = users.setdefault(user, len(users))
        grouped.setdefault((when, shopper), {}).setdefault(code, float(row["F"]))
        kept += 1
    baskets = [Basket(t, c, sales) for (t, c), sales in sorted(grouped.items())]
    return baskets, {"rows": total, "sale_rows": kept, "baskets": len(baskets), "customers": len(users)}


def load_baskets(path=ARCHIVE):
    return group_sales(sales_rows(read_archive(path)))


if __name__ == "__main__":
    read_archive(ARCHIVE, download=True)
    print("Verified UCI Online Retail", SHA256)
