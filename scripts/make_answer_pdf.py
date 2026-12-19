#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Build detailed answer PDF from JSON.

{
  "title": "…（答案详解版）",
  "output": "answers.pdf",
  "sections": [
    {
      "type": "题型一、…",
      "items": [
        {
          "title": "第1题",
          "problem": "题干…",
          "steps": ["步骤1…", "步骤2…"],
          "answer": "最终答案…"
        }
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
        "TypeCN", fontName="Hei", fontSize=13, leading=18, spaceBefore=8, spaceAfter=6
    )
    q_style = ParagraphStyle(
        "QCN", fontName="Hei", fontSize=11, leading=16, spaceBefore=6, spaceAfter=4
    )
    body_style = ParagraphStyle(
        "BodyCN", fontName="Song", fontSize=10.5, leading=17, spaceAfter=3
    )
    step_style = ParagraphStyle(
        "StepCN",
        fontName="Song",
        fontSize=10.5,
        leading=17,
        leftIndent=12,
        spaceAfter=2,
    )
    ans_style = ParagraphStyle(
        "AnsCN",
        fontName="Hei",
        fontSize=10.5,
        leading=16,
        spaceBefore=4,
        spaceAfter=8,
        backColor="#f5f5f5",
        borderPadding=4,
    )

    doc = SimpleDocTemplate(
        str(out),
        pagesize=A4,
        leftMargin=1.7 * cm,
        rightMargin=1.7 * cm,
        topMargin=1.4 * cm,
        bottomMargin=1.4 * cm,
        title=data.get("title", "answers"),
    )
    story = [Paragraph(data["title"], title_style)]
    story.append(HRFlowable(width="100%", thickness=1, color="#333333", spaceAfter=10))

    for section in data["sections"]:
        story.append(Paragraph(section["type"], type_style))
        story.append(
            HRFlowable(width="100%", thickness=0.5, color="#aaaaaa", spaceAfter=6)
        )
        for item in section["items"]:
            block = [
                Paragraph(f"<b>{item['title']}</b>", q_style),
                Paragraph(f"<b>【题目】</b>{item['problem']}", body_style),
                Paragraph("<b>【详解】</b>", body_style),
            ]
            for i, s in enumerate(item.get("steps") or [], 1):
                block.append(Paragraph(f"{i}. {s}", step_style))
            block.append(Paragraph(f"<b>【答案】</b>{item['answer']}", ans_style))
            block.append(Spacer(1, 6))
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
    out = args.output or Path(data.get("output") or "answers.pdf")
    build(data, out)


if __name__ == "__main__":
    main()
