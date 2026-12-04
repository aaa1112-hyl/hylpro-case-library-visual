# 一页案例下载稿 · 2026-12-04

按用户“每个案例就 1 页，最多 2 页，把核心内容写上去”的要求，16 案 HTML 与 PPT 均调整为一页摘要，沿用深蓝配色。

- 内容：项目名称与地点、精简概况、现行借鉴点对应的具体做法、1–2 张代表图片。
- 概况源：`research/case-copy-draft.json` 的 `download_summary`；借鉴点共用 `research/lesson-points.json`。原材料依据保留于 `research/lesson-sources.json`。
- 图片：共 25 张，保留实景、研究图解、效果图或参考照片的性质标记；HTML 来源说明与 PPT 备注保留作者、来源、许可及修改说明。
- HTML：图片与样式内嵌；桌面以 16:9 摘要页呈现，手机自适应。打印隐藏折叠的来源说明，正文为一页。
- PPT：使用 Artifact Tool 生成，文字与图片分别可编辑；通过 Presentations finalizer 的包结构、字体、页数和版面几何校验。

验收包括 16 案正文、图片及来源完整性检查；本机 PowerPoint 实际打开、导出预览与文字边界检查；浏览器打印 16 份 HTML 各一页。当前文件摘要见 `downloads/manifest.json`。

入口：[下载稿目录](../deliverables/deep-blue/index.html)。网站下载窗口读取同一清单。此记录说明本地成果；线上状态须以单独的部署验收为准。
