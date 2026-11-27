# 方案四「沉浸式数字特刊长卷」八案正式下载版交付说明（html-editorial-final）

根据用户最终选型（采用 **方案四 · 沉浸式数字特刊长卷**），本目录已完成全部八案的自包含单文件下载 HTML 制作与多端前端验收。全部改动严格限定在 `research/html-editorial-final/` 内，未修改 `research/html-options-bolt-20261127/`、`research/frontend-d-final/`、`research/frontend-v2/`、源 JSON、正式 `downloads/`、官网或全局技能目录，未做 PPT 转换、Git 提交或部署。

## 1. 核心交付绝对路径

- **八案预览与下载入口（index.html）**：
  `C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/html-editorial-final/index.html`
- **八案封面与核心正文/表格总览图（真实 Chromium 1440×900 渲染）**：
  `C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/html-editorial-final/overview-8cases.png`
- **结构化清单与来源元数据（manifest.json）**：
  `C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/html-editorial-final/manifest.json`
- **可重复生成脚本（Python 标准库）**：
  `C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/html-editorial-final/build.py`
- **总览拼图脚本**：
  `C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/html-editorial-final/make_overview.py`
- **本交付文档**：
  `C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual/research/html-editorial-final/OUT.md`

## 2. 八案单文件 HTML 清单（全部自包含离线可双击 `file://` 打开）

| 案例 ID | 案例名称 | 模式 | 章节数 | 内嵌选图 | 单文件体量 | HTML 绝对路径（相对仓库根） | 编排适配 |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| `taoxichuan` | 陶溪川 | `standard` | 4 | 7 | 1650.4 KB | `research/html-editorial-final/cases/taoxichuan.html` | 全幅烟囱英雄图 + 非对称三联图阵（含竖图 `figure-6`）+ 档案对照 + 夜市通栏 |
| `kendall` | 肯德尔创新区 | `standard` | 4 | 7 | 1480.3 KB | `research/html-editorial-final/cases/kendall.html` | 第 2 节以 3.13:1 全景街景 `figure-4` 开篇，研究图解 `figure-2/3/5` 全部 `contain` 可放大 |
| `htce` | 埃因霍温高科技园区 | `report` | 5 | 7 | 2122.3 KB | `research/html-editorial-final/cases/htce.html` | 八章 39 段/小标题 + 5 张表（55 单元格）+ `source_note` 舒展纵览，窄屏表内横滚 |
| `one-north` | 新加坡纬壹科技城 | `standard` | 4 | 7 | 1393.7 KB | `research/html-editorial-final/cases/one-north.html` | 第 2 节双栏分析下接总体示意 `figure-1` 与分区规划图 `figure-2`（均 `contain` 保留完整图例） |
| `caojing` | 漕泾数字游民国际村 | `document` | 3 | 5 | 809.2 KB | `research/html-editorial-final/cases/caojing.html` | 维持重复段落去重仅呈一次，保留关键词与高亮；第 3 节 4 项实绩卡 + 高清导览图 `figure-2` |
| `xinfeng` | 张江新丰村 | `standard` | 3 | 3 | 582.8 KB | `research/html-editorial-final/cases/xinfeng.html` | 第 2 节左三段分析配右木屋实景与三类载体总结；第 3 节启幕全景 + 6 项特征网格 |
| `jianghai` | 南桥江海村 | `standard` | 3 | 3 | 663.4 KB | `research/html-editorial-final/cases/jianghai.html` | 第 2、3 节分别以 2.26:1 超宽全景图 `figure-2`/`figure-3` 通栏展开，下接三栏正文与 6 项机制 |
| `kunshan-chain` | 昆山之链 | `standard` | 4 | 7 | 5085.4 KB | `research/html-editorial-final/cases/kunshan-chain.html` | 保留段落高亮，首链空间示意图 `figure-4` `contain` 完整呈现六段关系，配航拍与桥梁节点 |
| **合计** | **八案** | — | **30 节** | **46 图** | — | 全部单文件自包含，无外链/无 CDN | — |

## 3. 生成与验证命令

```bash
# 重新生成全部 8 份自包含单文件 HTML（含原文逐字校验）、manifest.json 与 index.html
python research/html-editorial-final/build.py

# 若更新 thumbs/*.png 后需重新合成八案总览图
python research/html-editorial-final/make_overview.py
```

## 4. 内容完整性与离线/多端实测证据

1. **原文、表格与来源完整性**：
   - `build.py` 内置 `verify_copy` 逐字核对全部八案退出码 `0`：常规案 4 段 + 6 标签详述、漕泾 4 段去重（不重复呈现 `tag_details`）+ 关键词、`htce` 8 章 39 段/小标题 + 5 表 55 单元格 + `source_note` 均 100% 原文保留，无删减改写。
   - 全部 46 张选图的图像性质（`kind`）、作者（`credit`）、许可（`license`）、来源、处理说明与 AI 标记（`非AI生成`）均显示在图注并完整汇总于底栏「来源与许可」（`I` 键）弹窗。
2. **离线自包含验证（Playwright Chromium）**：
   - 全部 8 份 HTML：`broken === 0`（46/46 图全部正常解码）、`nonEmbedded === 0`（全部 `<img>` 为 base64 `data:image/...` 内嵌）、`extLinks === 0`（零外部 CSS/JS/CDN 字体引用），支持双击 `file://` 离线直接浏览。
3. **三端响应式实测（1440×900 / 768×1024 / 390×844）**：
   - **1440×900 宽屏**：8/8 案 `hOverflow === false`，`index.html` 9 张缩略图与总览图 `broken: []`。
   - **768×1024 平板**：8/8 案 `hOverflow === false`，多栏网格平滑自适应为 2 栏/1 栏。
   - **390×844 手机**：8/8 案 `hOverflow === false`（`scrollWidth === 375 <= 390`），底栏自动精简为 `204px` 紧凑悬浮胶囊；`htce` 宽表在 `.data-table-wrap` 容器内可横向滚动（`tblScrollable: true`）而不触发页面整体横溢出；末章预留 `116px` 底部留白避免底栏遮挡正文或图注。
4. **交互功能实测（`htce.html` @ `1440×900`）**：
   - `S` 键打开可收起目录抽屉：`railOpen === true`；
   - `I` 键打开来源与许可弹窗：`srcOpen === true`；
   - 点击图片打开灯箱放大：`lbOpen === true`；
   - `ArrowRight` 键盘切换章节与顶部阅读进度条同步正常。
5. **实测截图与目视审阅**：
   - 已保存 20 张实测截图于 `research/html-editorial-final/thumbs/`（八案封面 `*-ch1.png`、正文/表格/图解页 `*-ch2.png`、`htce-ch5.png`、`caojing-ch3.png` 以及手机端 `mobile-htce-ch2.png`、`mobile-taoxichuan-ch1.png`），并合成 `overview-8cases.png` 完成桌面与手机端大图目视审阅。

## 5. 范围与限制说明

- **实现架构说明**：沿用已选定的方案四架构，采用借鉴 Bolt Slides 视觉与交互语言的独立自包含单文件 HTML/CSS/JS 实现（非 React/Vite 运行时），优先保证下载后双击 `file://` 零依赖离线可读。
- **昆山之链文件体量**：`kunshan-chain.html` 因源图包含多张高分辨率 PNG（`figure-1/5/6/7.png`），base64 内嵌后单文件约 `5.08 MB`，其余七案在 `583 KB – 2.12 MB` 之间；在 Chromium 中加载解码无卡顿。
- **字体与 PPT 边界**：仅使用本地中文字体栈（`Microsoft YaHei UI` / `Microsoft YaHei`），不依赖外网字体；本轮仅交付正式下载版 HTML，不做 PPT 转换，也不声称与现有 PPT 同版式。
