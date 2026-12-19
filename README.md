# lecture-to-pdf

Cursor Agent Skill：从 B 站讲课视频抽取题目，生成**板书留白版**与**答案详解版** PDF。

## 安装到 Cursor

把本仓库内容放到个人 Skill 目录：

```text
~/.cursor/skills/bilibili-lecture-to-pdf/
```

Windows 示例：

```powershell
git clone https://github.com/ZhangZongA/lecture-to-pdf.git "$env:USERPROFILE\.cursor\skills\bilibili-lecture-to-pdf"
```

或在对话里 `@bilibili-lecture-to-pdf` / 粘贴 B 站链接并说明要截题、出板书 PDF、出答案 PDF。

## 目录

| 路径 | 说明 |
|------|------|
| `SKILL.md` | 主流程说明 |
| `reference.md` | API / 抽帧 / 字体参数 |
| `scripts/` | 元数据、下载、去重、OCR 索引、生成 PDF |
| `examples/` | worksheet / answers 的 JSON 样例 |

## 依赖

- Python 3.10+
- `Pillow`、`reportlab`
- `ffmpeg`（抽帧）
- 可选：Windows OCR（`scripts/ocr_index.ps1`）

## 快速脚本

```bash
# 查视频信息
python scripts/fetch_bilibili.py BV1jN4y1W781 --playurl

# 帧去重
python scripts/dedupe_frames.py work/frames work/unique --top-band 0.3

# 板书 PDF / 答案 PDF
python scripts/make_worksheet_pdf.py examples/sample_worksheet.json
python scripts/make_answer_pdf.py examples/sample_answers.json
```

## License

MIT（题干来自公开讲课视频时，请遵守 UP 主与平台规范，仅供个人备课学习。）
