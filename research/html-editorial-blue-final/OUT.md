# 方案四「沉浸式数字特刊长卷」最终蓝版（深邃钴蓝 · 全八案）交付说明

> 依据用户最终确认「采用蓝色，但是蓝色要再重一些」，本轮以 T2「冷白炭灰 + 钴蓝」为基线，将主强调色与重点蓝字进一步加深增饱和，完成全部 **8 个案例** 最终离线 HTML、预览/下载入口、色板 Token、构建清单及真实渲染验收。

---

## 一、交付文件绝对路径

- **预览与下载入口**：`C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/html-editorial-blue-final/index.html`
- **原 T2 vs 加深钴蓝改色对照证据图**：`C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/html-editorial-blue-final/compare/t2-vs-deep-blue.png`
- **全八案真实渲染总览图（1440×900 封面 + 代表正文/表格）**：`C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/html-editorial-blue-final/compare/overview-8cases.png`
- **语义化颜色 Token 定义**：`C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/html-editorial-blue-final/tokens.json`
- **构建清单（含各案章节/图数/原文表与 HTML `<table>` 区分计数）**：`C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/html-editorial-blue-final/manifest.json`
- **生成与验收拼图脚本**：
  - `C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/html-editorial-blue-final/build.py`
  - `C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/html-editorial-blue-final/make_compare.py`

### 全八案自包含单文件 HTML（`cases/<id>.html`）

根目录：`C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/html-editorial-blue-final/cases/`

| 案例 ID | 案例名称 | 章节数 | 内嵌图数 | 原文表 / 单元格 | HTML `<table>` 数 | 去重来源项 | 文件大小 |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| `taoxichuan` | 陶溪川 | 4 | 7 | 0 / 0 | 0 | 11 | 1,654 KB |
| `kendall` | 肯德尔创新区 | 4 | 7 | 0 / 0 | 0 | 12 | 1,484 KB |
| `htce` | 埃因霍温高科技园区 | 5 | 7 | **5 表 / 55 单元格** | **4** | 8 | 2,125 KB |
| `one-north` | 新加坡纬壹科技城 | 4 | 7 | 0 / 0 | 0 | 12 | 1,397 KB |
| `caojing` | 漕泾数字游民国际村 | **3** | 5 | 0 / 0 | 0 | 4 | 811 KB |
| `xinfeng` | 张江新丰村 | 3 | 3 | 0 / 0 | 0 | 7 | 586 KB |
| `jianghai` | 南桥江海村 | 3 | 3 | 0 / 0 | 0 | 7 | 667 KB |
| `kunshan-chain` | 昆山之链 | 4 | 7 | 0 / 0 | 0 | 10 | 5,090 KB |
| **合计** | **8 案** | **30** | **46** | **5 表 / 55 单元格** | **4** | **71** | **13,814 KB** |

> 注：HTCE 原文第 1 表（4 项核心 KPI 单元格）呈现为封面 KPI 卡片组，其余 4 表呈现为 4 个 HTML `<table>` 元素，原文 5 表共 55 个单元格全部逐字保留并通过自动校验。

---

## 二、最终主题色值与对比度核验（原 T2 → 深邃钴蓝）

| 语义变量 | 原 T2 色值 | 最终深邃钴蓝色值 | 角色与对比度说明 |
| --- | --- | --- | --- |
| `--accent` | `#2155CD` | **`#1644C4`** | 主强调色（章节 2.5px 底线、表头 2.5px 底线、结论框 4.5px 左竖条、进度条、弹窗主钮）；纯正深钴、不发紫不近黑；配 `#FFFFFF` 白字对比度 **8.2:1 (AAA)** |
| `--accent-text` | `#1C49B5` | **`#0F35A3`** | 重点蓝字（Kicker、表格首列、`.em-hi` 强调词、来源链接、浮栏页码、目录激活项）；配 `#FFFFFF` 对比度 **10.4:1 (AAA)**，配 `#EAF1FC` 对比度 **9.0:1 (AAA)** |
| `--accent-hover` | `#1C49B5` | **`#0C2A85`** | 按钮与链接悬停/按压态 |
| `--table-head-bg` / `--table-head-fg` | `#EEF2F8` / `#111827` | **`#E8EFFB`** / **`#0E2B7A`** | 浅蓝冷灰表头配深钴表头字（对比度 **11.5:1 AAA**），轻盈且有明确蓝色分量 |
| `--callout-bg` / `--callout-outline` | `#EFF4FC` / `#DCE3EE` | **`#EAF1FC`** / **`#C4D6F6`** | 结论框浅蓝底 + `4.5px solid #1644C4` 左竖条，不厚重不抢正文 |
| `--chip-bg` / `--chip-border` | `#EEF3FF` / `#C7D8FC` | **`#E9F0FF`** / **`#ADC6FA`** | 标签与目录激活背景 |
| `--bg` / `--surface` / `--fg` | `#F5F7FA` / `#FFFFFF` / `#111827` | 保持不变 | 浅冷白画布 + 纯白卡片 + 炭黑主字，不全页染蓝 |
| `--hero-scrim` / `--hero-accent` | 中性炭黑渐变 / `#9CC0FF` | 中性炭黑渐变 / **`#82B3FF`** | 封面保持无色偏中性暗幕（`rgba(11,14,20,...)`），图片原色零染色 |

---

## 三、真实渲染与质量验收记录

1. **构建期内容、来源与零绿色残留自动断言（`build.py`）**：
   - 全 8 案原文段落、标签详情、HTCE 5 表 55 单元格、46 张原图及逐图 `sourceUrl`/`licenseUrl`/作者/许可/AI 标记、去重合并的 `sources + source_refs + tag_details.source_refs` 全部通过校验（`missing = 0`）。
   - 零绿色残留扫描：`total_green_residue_hits = 0`。
2. **Playwright Chromium `1440×900` 全八案实测**：
   - 8/8 案均达到 `__CASE_READY__ === true`，`broken === 0`（46/46 图完整解码），`nonEmbedded === 0`（100% base64 内嵌），`extLinks === 0`（零外网依赖），`hOverflow === false`（`scrollWidth: 1425 <= 1440`）。
   - 交互逐案自动化测试通过：章节跳转（`goTo(2)` → `current() === 2`）、目录抽屉展开（`#bolt-rail.open`）、来源弹窗展开与链接渲染（`#bolt-sources.open`，各案 4–12 条外链完整可点）、图片点击灯箱放大（`#bolt-lightbox.open` 且 `#lb-img` 正常加载内嵌图）。
3. **Playwright Chromium `390×844` 全八案实测**：
   - 8/8 案均为 `hOverflow === false`（`scrollWidth: 375 <= 390`）、`broken === 0`，底部悬浮导航栏宽度 `204px` 居中紧凑无溢出，HTCE 表格在 `.data-table-wrap` 内完整可读无整页横溢。
4. **预览入口 `index.html` 实测**：
   - 10 张图片（8 案封面缩略图 + 2 张总览/对照图）全部加载成功（`broken: []`），8 个下载链接齐备，无水平溢出。

---

## 四、范围边界与已知限制

- **范围边界**：本轮仅创建并写入 `research/html-editorial-blue-final/`，未修改 `research/html-editorial-final/`、`research/editorial-color-options-20261127/`、源 JSON、正式 `downloads/`、`deliverables/`、官网或全局技能目录，未做 PPT 转换、Git 提交或部署。
- **已知限制**：
  - 受 Playwright MCP 安全策略限制，自动化截屏通过本地临时 HTTP（`127.0.0.1`）加载，而非 `file://` 协议；但每份 HTML 均已校验 `nonEmbedded === 0` 且 `extLinks === 0`（无任何外部 CSS/JS/字体/图片请求），可确保双击 `file://` 完全离线打开。
  - `kunshan-chain.html` 因包含 7 张高清大图内嵌（Base64），单文件体积约 `5,090 KB`，属于保留原图清晰度的正常开销。
