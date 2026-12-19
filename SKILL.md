---
name: bilibili-lecture-to-pdf
description: >-
  Extract math/lecture problems from Bilibili teaching videos, then generate
  blank board-note worksheets and detailed answer PDFs. Use when the user pastes
  a b23.tv / bilibili.com video link and asks to 截取题目、整理题干、生成板书版 PDF、
  答案详解 PDF, or process similar lecture-video → worksheet workflows.
---

# Bilibili 讲课视频 → 题目 PDF

把「B 站讲课视频」变成可讲课用的**题干板书版 PDF**和**答案详解版 PDF**。

## 何时使用

- 用户给出 `b23.tv` / `bilibili.com/video/BVxxxx` 链接
- 要求：截取题目、整理题型、留白板书、写详解并出 PDF

## 工作流清单

```
Progress:
- [ ] 1. 解析视频元数据（标题、BV、cid、时长）
- [ ] 2. 下载低清晰度视频（足够读题即可）
- [ ] 3. 抽帧 + 去重，得到题干关键帧
- [ ] 4. OCR / 读图，整理《题目汇总.md》
- [ ] 5. 生成板书版 PDF（题干 + 空白留白，无横线）
- [ ] 6. （若需要）逐题详解 → 答案详解版 PDF
- [ ] 7. 交付路径，清理或保留 temp 目录按用户意愿
```

## Step 1 — 元数据

用 B 站公开 API（PowerShell 用 `curl.exe`，不要用 `curl` 别名）：

```bash
curl.exe -sL "https://api.bilibili.com/x/web-interface/view?bvid=BVxxxx"
```

记下：`title`、`aid`、`cid`、`duration`（秒）、UP 主。

短链 `b23.tv/...` 先打开/请求得到真实 `BVxxxx`。

## Step 2 — 下载视频

优先最低清晰度（`qn=16`），减小体积：

```bash
curl.exe -sL -A "Mozilla/5.0" \
  "https://api.bilibili.com/x/player/playurl?bvid=BVxxxx&cid=CID&qn=16&fnval=1"
```

用返回的 `durl[0].url` 下载，**必须带 Referer**：

```bash
curl.exe -L --referer "https://www.bilibili.com" -A "Mozilla/5.0" \
  -o work/video.mp4 "STREAM_URL"
```

备选：`yt-dlp`（若已安装）。

工作目录建议：`temp_<topic>_extract/`（勿提交仓库）。

## Step 3 — 抽帧与去重

依赖：`ffmpeg`、`Pillow`。

1. 按间隔抽帧（讲课 PPT 建议 6–10 秒一帧）：

```bash
ffmpeg -y -i work/video.mp4 -vf "fps=1/8,scale=1280:-1" work/frames/f_%04d.jpg
```

2. 感知哈希去重 → `work/unique/`（脚本：`scripts/dedupe_frames.py`）。

3. 再对画面**上方约 30%（印刷题干区）**做差分，筛「新题出现」帧 → `work/problems/`。

4. 关键时刻可定点抽帧：`ffmpeg -ss HH:MM:SS -i video.mp4 -frames:v 1 out.jpg`

## Step 4 — 读题与汇总

**优先级：**

1. 用 Read 工具直接读关键帧图片（公式准确率高于系统 OCR）
2. Windows OCR 仅作「找题号 / 题型标题」索引（`scripts/ocr_index.ps1`）
3. 禁止用网上「同名九大题型」讲义顶替本视频题干

输出 `题目汇总.md` 结构：

```markdown
# 《视频标题》— 题目汇总
来源：BVxxxx

## 题型一、…
1. …
2. …

## 题型二、…
…
```

规则：

- 只保留**印刷题干**，不抄手写解析
- 公式用 LaTeX 或清晰 Unicode
- 多选题 / 填空 / 解答标清题型
- 依赖配图的题写清图中关键点；不确定处在文末标注

## Step 5 — 板书版 PDF

用 `reportlab` + 系统中文字体（Windows：`simsun.ttc` / `simhei.ttf`）。

模板要点（见 `scripts/make_worksheet_pdf.py`）：

- 标题：课题名（**不要**加「讲课板书版｜BV…」类副标题，除非用户要）
- 按题型分节
- 每题：题号 + 题干
- 题后 **空白 Spacer 留白**（约 8–14 cm，综合题更大）
- **不要**画横线格、不要「【板书区】」字样
- 页脚页码即可

若目标 PDF 正被占用 → 换文件名写出（如 `_空白.pdf`），并告知用户。

## Step 6 — 答案详解版 PDF

对汇总中每题给出：

1. 【题目】
2. 【详解】分步（换元、区间、图像、检验选项）
3. 【答案】最终结果

生成脚本可参考同目录 `scripts/make_answer_pdf.py` 的数据结构（`SECTIONS` 列表）。

注意：

- 选择题要代入验证，不要只写「应选 X」
- 多选题逐项判断真伪
- 选项与推导矛盾时：写清一般结论，并注明「选项可能与画面不一致」
- 零点个数、参数范围题必须讨论端点开闭

## Step 7 — 交付

告知用户：

| 产物 | 典型路径 |
|------|----------|
| 题目汇总 | `…/题目汇总.md` |
| 题干截图 | `…/题目截图/` |
| 板书版 PDF | `…/…_讲课板书版.pdf` |
| 答案版 PDF | `…/…_答案详解版.pdf` |

默认保留抽帧缓存便于改版；用户说清再删 `video.mp4` / `frames/`。

## 常见坑

| 问题 | 处理 |
|------|------|
| PowerShell `curl` | 改用 `curl.exe` |
| 下载 403 | 加 Referer + User-Agent |
| 场景检测几乎无帧 | PPT 白底变化小，改用 `fps=1/N` |
| OCR 公式乱 | 以 Read 读图为准 |
| PDF Permission denied | 文件被占用，换输出名 |
| 副标题多余 | 板书版默认只留大标题 |

## 额外说明

- 详细命令与参数见 [reference.md](reference.md)
- 脚本在 `scripts/`，优先**执行**脚本再按需改参数，避免每次从零重写
