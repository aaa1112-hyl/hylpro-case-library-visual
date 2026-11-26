# 案例库下载版正式前端交付说明：方案 D · 编辑式案例档案（frontend-d-final）

根据用户最终选型（选定 **方案 D · 编辑式案例档案**），本目录已完成全部八案的正式分页 HTML 扩展与质量验收。全部改动严格限定在 `research/frontend-d-final/` 目录内，完整保留 `research/frontend-options-20261126/`、`research/frontend-v2/`、源 JSON、正式 `downloads/`、官网页面与既有未提交修改。

## 1. 核心交付绝对路径

- **交付说明文档（OUT.md）**：`C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/frontend-d-final/OUT.md`
- **结构化清单与来源元数据（manifest.json）**：`C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/frontend-d-final/manifest.json`
- **八案预览入口（index.html）**：`C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/frontend-d-final/index.html`
- **八案全 30 页真实渲染总览图**：`C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/frontend-d-final/overview-all-cases.png`
- **可重复生成脚本（Python 标准库）**：`C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/frontend-d-final/generate.py`
- **总览拼图脚本**：`C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/frontend-d-final/make_overview.py`
- **共享样式表**：`C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/frontend-d-final/styles.css`

## 2. 八案页数、选图与版式适配一览（合计 30 页 · 46 图）

全八案统一沿用已选定的 **方案 D · 编辑式案例档案** 视觉架构：左侧常驻深墨绿（`#1C2B26`）档案目录边栏（含案例编号、页码目录与当前页 `#3B7A63` 高亮、封面档案参数与索引标签），右侧纯白（`#FFFFFF`）研究画布，并针对每案真实图片比例与图纸属性做差异化编排：

| 案例 ID | 案例名称 | 模式 | 页数 | 选图数 | HTML 文件路径 | 版式适配亮点 |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `taoxichuan` | 陶溪川 | `standard` | 4 | 7 | `research/frontend-d-final/pages/taoxichuan.html` | 沿用已选样稿；第 2 页为竖图 `figure-6`（0.75）配置通高竖幅栏 |
| `kendall` | 肯德尔创新区 | `standard` | 4 | 7 | `research/frontend-d-final/pages/kendall.html` | 第 2 页顶部以超宽全景 `figure-4`（3.13:1）通栏展开，研究图解 `figure-2/3/5` 全部 `contain` 不裁切 |
| `htce` | 埃因霍温高科技园区 | `report` | 5 | 7 | `research/frontend-d-final/pages/htce.html` | 沿用已选样稿；8 章 39 段/小标题、5 表 55 单元格及 `source_note` 全量无删减收束于 5 页 |
| `one-north` | 新加坡纬壹科技城 | `standard` | 4 | 7 | `research/frontend-d-final/pages/one-north.html` | 第 2 页双栏分析下接三联图版，总体示意 `figure-1` 与分区规划图 `figure-2` 均 `contain` 保留完整图例 |
| `caojing` | 漕泾数字游民国际村 | `document` | 3 | 5 | `research/frontend-d-final/pages/caojing.html` | 沿用已选样稿；重复段落去重仅呈一次，保留关键词与重点高亮；第 3 页导览图 `figure-2` `contain` 大幅呈现 |
| `xinfeng` | 张江新丰村 | `standard` | 3 | 3 | `research/frontend-d-final/pages/xinfeng.html` | 第 2 页左三段分析配右大图与三类载体结语；第 3 页非对称启幕图 + 6 项特征矩阵 |
| `jianghai` | 南桥江海村 | `standard` | 3 | 3 | `research/frontend-d-final/pages/jianghai.html` | 第 2、3 页顶部均为 `figure-2`/`figure-3`（2.26:1 超宽图）配置通栏视窗，下接三栏分析与 3×2 要素矩阵 |
| `kunshan-chain` | 昆山之链 | `standard` | 4 | 7 | `research/frontend-d-final/pages/kunshan-chain.html` | 第 2 页保留段落高亮，首链空间示意图 `figure-4` `contain` 完整展示六段关系，配航拍与桥梁节点 |
| **合计** | **八案** | — | **30** | **46** | — | 全部在 3–5 页上限内，无机械重复卡片堆砌 |

## 3. 生成命令（无 CDN，纯本地素材）

```bash
# 重新生成八案 pages/*.html、manifest.json 与 index.html（内置原文逐字核验）
python research/frontend-d-final/generate.py

# 若更新 thumbs/*.png 后需重新合成全 30 页总览图
python research/frontend-d-final/make_overview.py
```

## 4. 原生可编辑 PPT 转换契约说明（供 Codex 接续转换）

1. **固定画幅与捕获模式**：每页 `.slide` 固定 `1600×900` CSS px、`data-page="1..N"`；URL 附加 `?capture=1` 后移除顶部工具栏、间距与缩放 `transform`，以原尺寸纵向排布。
2. **就绪信号**：等待 `document.fonts.ready` 与全部 `<img>` `decode()` 后设置 `window.__CASE_READY__ = true`。
3. **可映射 DOM 元素**：
   - 所有可见文字置于独立 `[data-ppt="text"]`（支持内联 `<strong>`，零嵌套 `data-ppt="text"`）；
   - 所有图片使用 `<img data-ppt="image">`，携带 `width`/`height`、`object-fit`/`object-position` 及 `data-asset`/`data-fig`/`data-kind`/`data-origin`/`data-credit`/`data-license`/`data-ai`；
   - 所有纯色色块/边框/分割线均拆分为独立的 `[data-ppt="shape"]`（`data-shape="rect"` 或 `"line"`）作为同级底层兄弟元素；
   - 表格全部使用 CSS Grid，每单元格由底层 `shape` + 顶层 `text` 组成，逐格可编辑；
   - 幻灯片内零伪元素内容、零渐变、零阴影、零滤镜、零圆角、零 `<canvas>`/`<svg>`；仅使用 `Microsoft YaHei` / `Arial`。
4. **来源与图注附加元数据**：完整来源列表、标签参考文献、`source_note` 及每张图的作者、许可、来源 URL、修改说明与 `generated`（AI）标记同时保存在各 HTML 的 `<script type="application/json" id="case-metadata">` 与 `manifest.json`，供写入 HTML 附加资料与 PPT Speaker Notes（未为来源新增第 6 页）。

## 5. 质量检查记录（真实执行）

1. **原文与表格完整性检查**：运行 `python research/frontend-d-final/generate.py` 退出码 `0`，内置 `verify_copy` 逐字核验全部八案正文段落、标签详述、`htce` 8 章 39 段与 5 表 55 单元格及 `source_note` 零遗漏，`caojing` 去重仅呈现一次。
2. **真实 Chromium 渲染与 DOM 几何审计（Playwright，`1600×900`，`?capture=1`）**：
   - 8 案 30 页全部触发 `window.__CASE_READY__ === true`；
   - 30/30 页精确 `1600×900` 且 `scrollHeight <= 900`；
   - 46/46 张选图全部正常解码（`naturalWidth > 0`），零断图；
   - 零文本/图片越界、零文本内部纵向溢出、零文本间重叠、零图文重叠、零嵌套 `data-ppt="text"`；
   - 零禁用 CSS（无 `box-shadow`、无 `filter`、无 `background-image`/渐变、无伪元素 `content`、无 `<canvas>`/`<svg>`）。
3. **入口与全页目视审阅**：
   - 在 Chromium 中验证 `index.html` 加载正常（封面缩略图与总览图 `broken: []`）；
   - 已基于真实 Chromium 渲染生成 30 张 `thumbs/<id>-p<n>.png` 并合成 `overview-all-cases.png`，完成全 30 页总览图及五项新增扩展案（`kendall`、`one-north`、`xinfeng`、`jianghai`、`kunshan-chain`）关键页大图目视检查，规划图与全景图显示完整清晰。
4. **范围与边界声明**：本轮仅负责方案 D 八案正式前端 HTML/CSS/生成脚本与前端渲染质检，未执行 PPTX 转换与 Office/WPS 渲染验证，PPT 转换与下载集成交由 Codex 接续完成。
