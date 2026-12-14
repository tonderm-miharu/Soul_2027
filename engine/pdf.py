"""Resolve blank TOC page numbers from Chromium PDF named destinations.

The guide renderer emits a second, invisible internal link in each blank TOC
page-number cell. Chromium preserves that link as a PDF annotation. Its named
destination points at the actual section page, so this postprocessor can add
the correct one-based page number without estimating CSS layout or hard-coding
pagination.
"""
from __future__ import annotations

import argparse
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas


def add_dynamic_toc_page_numbers(pdf_bytes: bytes) -> bytes:
    """Overlay resolved page numbers into blank TOC cells in a Chromium PDF."""
    reader = PdfReader(BytesIO(pdf_bytes))
    named_destinations = reader.named_destinations
    overlays: dict[int, list[tuple[list[float], int]]] = {}

    for page_index, page in enumerate(reader.pages):
        links_by_destination: dict[str, list[tuple[list[float], int]]] = {}
        for annotation_ref in page.get("/Annots", []):
            annotation = annotation_ref.get_object()
            if annotation.get("/Subtype") != "/Link":
                continue
            destination = annotation.get("/Dest")
            if destination is None:
                action = annotation.get("/A")
                if action and action.get("/S") == "/GoTo":
                    destination = action.get("/D")
            if destination is None:
                continue
            destination_key = str(destination)
            if destination_key in named_destinations:
                destination_page = reader.get_destination_page_number(
                    named_destinations[destination_key]
                )
            elif isinstance(destination, (list, tuple)) and destination:
                destination_page = next(
                    (
                        index for index, target_page in enumerate(reader.pages)
                        if target_page.indirect_reference == destination[0]
                    ),
                    None,
                )
            else:
                destination_page = None
            if destination_page is None:
                continue
            rectangle = annotation.get("/Rect")
            if rectangle is None or len(rectangle) != 4:
                continue
            links_by_destination.setdefault(destination_key, []).append(
                ([float(value) for value in rectangle], destination_page)
            )

        for destination_key, links in links_by_destination.items():
            # A blank page-number cell and its TOC title both link to the same
            # target. Authored, explicit page values have only the title link.
            if len(links) < 2:
                continue
            number_cell, destination_page = max(
                links, key=lambda entry: entry[0][2]
            )
            overlays.setdefault(page_index, []).append(
                (number_cell, destination_page + 1)
            )

    if not overlays:
        return pdf_bytes

    writer = PdfWriter()
    writer.clone_document_from_reader(reader)
    for page_index, entries in overlays.items():
        page = writer.pages[page_index]
        width = float(page.mediabox.width)
        height = float(page.mediabox.height)
        buffer = BytesIO()
        layer = canvas.Canvas(buffer, pagesize=(width, height))
        layer.setFillColor(HexColor("#c41e3a"))
        layer.setFont("Helvetica", 9)
        for rectangle, page_number in entries:
            _, bottom, right, top = rectangle
            baseline = bottom + max(1.0, (top - bottom - 9.0) / 2.0 + 1.0)
            layer.drawRightString(right - 1.5, baseline, str(page_number))
        layer.save()
        buffer.seek(0)
        page.merge_page(PdfReader(buffer).pages[0])

    output = BytesIO()
    writer.write(output)
    return output.getvalue()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fill blank A4 guide TOC page numbers from PDF internal links."
    )
    parser.add_argument("input_pdf", type=Path)
    parser.add_argument("output_pdf", type=Path)
    args = parser.parse_args()
    args.output_pdf.write_bytes(add_dynamic_toc_page_numbers(args.input_pdf.read_bytes()))


if __name__ == "__main__":
    main()
