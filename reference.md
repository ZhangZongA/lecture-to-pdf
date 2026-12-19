# Reference — Bilibili 讲课视频 → PDF

## API 速查

### 视频信息

```
GET https://api.bilibili.com/x/web-interface/view?bvid=BVxxxx
```

重要字段：`data.title`、`data.aid`、`data.cid`、`data.duration`、`data.owner.name`、`data.pages[]`

### 播放地址（FLV/MP4 直链）

```
GET https://api.bilibili.com/x/player/playurl?bvid=BVxxxx&cid=CID&qn=16&fnval=1
```

| qn | 含义 |
|----|------|
| 16 | 360P（抽题够用） |
| 32 | 480P |
| 64 | 720P |

`data.durl[0].url` 有时效，拿到后尽快下载。

### 字幕 / 章节

`/x/player/v2?aid=&cid=` 的 `subtitle.subtitles`、`view_points` 经常为空。讲课视频不要依赖字幕。

## 抽帧策略

| 视频类型 | 建议 |
|----------|------|
| 白底 PPT + 手写 | `fps=1/8`，哈希去重 |
| 板书切换快 | `fps=1/5` |
| 超长（>90min） | 先 1/10，缺题再定点补帧 |

去重：全图感知哈希（汉明距离 ≥ 16–20 视为新帧）。  
选题干：只比画面上方 25%–30% 区域均值差，差 > 8–10 视为新印刷内容。

## Windows OCR 索引（可选）

用于在上百张帧里定位「题型」「第 N 题」，不适合直接抄公式。

见 `scripts/ocr_index.ps1`。输出 `ocr_all.txt` 后用关键词过滤：`题型`、`^\d+、`、`多选题`。

## PDF 字体

Windows：

- 正文：`C:/Windows/Fonts/simsun.ttc`（`TTFont(..., subfontIndex=0)`）
- 标题加粗：`C:/Windows/Fonts/simhei.ttf`

macOS：`PingFang` / `STSong`；Linux：Noto Sans CJK。

reportlab 的 `Paragraph` 支持少量 HTML：`<b>` `<br/>`，不等式用 `&lt;` `&gt;`。

## 板书版留白经验值

| 题型 | Spacer 高度 |
|------|-------------|
| 单空 / 单选 | 8–9 cm |
| 双小问求周期/奇偶 | 9–11 cm |
| 综合 2–3 问 | 12–16 cm |

## 答案撰写检查

- [ ] 填空写完整集合/区间（含开闭）
- [ ] 单选写出排除过程
- [ ] 多选逐项 A/B/C/D
- [ ] 参数范围讨论端点是否取等
- [ ] 图像题写清图中已知点，或声明「据视频配图」

## 版权与使用

产物供个人备课/学习；完整转载视频内容需尊重 UP 主与平台条款。Skill 默认只整理题干与自写解析，不搬运讲解口播全文。
