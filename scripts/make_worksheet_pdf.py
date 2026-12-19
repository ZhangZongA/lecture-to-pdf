#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Build a board-note worksheet PDF from JSON.

JSON schema:
{
  "title": "课题名",
  "output": "out.pdf",          # optional
  "font_song": "C:/Windows/Fonts/simsun.ttc",
  "font_hei": "C:/Windows/Fonts/simhei.ttf",
  "sections": [
    {
      "type": "题型一、…",
      "items": [
        {"title": "1.", "body": "题干 HTML（可用<br/>）", "space_cm": 9}
      ]
    }
  ]
}
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)


def build(data: dict, out: Path) -> None:
    song = data.get("font_song", r"C:\Windows\Fonts\simsun.ttc")
    hei = data.get("font_hei", r"C:\Windows\Fonts\simhei.ttf")
    pdfmetrics.registerFont(TTFont("Song", song, subfontIndex=0))
    pdfmetrics.registerFont(TTFont("Hei", hei))

    title_style = ParagraphStyle(
        "TitleCN", fontName="Hei", fontSize=16, leading=22, alignment=1, spaceAfter=10
    )
    type_style = ParagraphStyle(
        "TypeCN", fontName="Hei", fontSize=13, leading=18, spaceBefore=4, spaceAfter=8
    )
    body_style = ParagraphStyle(
        "BodyCN", fontName="Song", fontSize=11, leading=18, spaceAfter=4
    )

    doc = SimpleDocTemplate(
        str(out),
        pagesize=A4,
        leftMargin=1.8 * cm,
        rightMargin=1.8 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
        title=data.get("title", "worksheet"),
    )
    story = []
    story.append(Paragraph(data["title"], title_style))
    story.append(HRFlowable(width="100%", thickness=1, color="#333333", spaceAfter=10))

    for section in data["sections"]:
        story.append(Paragraph(section["type"], type_style))
        story.append(
            HRFlowable(width="100%", thickness=0.5, color="#aaaaaa", spaceAfter=8)
        )
        for item in section["items"]:
            block = [
                Paragraph(
                    f"<b>{item['title']}</b>　{item['body']}",
                    body_style,
                ),
                Spacer(1, float(item.get("space_cm", 9)) * cm),
            ]
            story.append(KeepTogether(block))

    def footer(canvas, doc_):
        canvas.saveState()
        canvas.setFont("Song", 8)
        canvas.setFillColorRGB(0.4, 0.4, 0.4)
        canvas.drawCentredString(A4[0] / 2, 1 * cm, f"— {doc_.page} —")
        canvas.restoreState()

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"OK: {out}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("json_path", type=Path)
    ap.add_argument("-o", "--output", type=Path, default=None)
    args = ap.parse_args()
    data = json.loads(args.json_path.read_text(encoding="utf-8"))
    out = args.output or Path(data.get("output") or "worksheet.pdf")
    build(data, out)


if __name__ == "__main__":
    main()
