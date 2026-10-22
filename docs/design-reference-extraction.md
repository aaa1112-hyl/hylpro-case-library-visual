# 设计参考取样与实现边界

核查与下载日期：2026-10-22（Asia/Shanghai）。本文件记录用户本轮确认的三项设计方向，以及 Open Lovable 的查找结果。七案正文和标签仍以 `research/case-copy-draft.json` 为准。

## 本轮采用的三项方向

| 页面层次 | 准确参考 | 提取的设计方式 | 在案例库中的处理 |
| --- | --- | --- | --- |
| 案例入口 | [Hugo Gallery / nicokaiser/hugo-theme-gallery](https://github.com/nicokaiser/hugo-theme-gallery) | 桌面三列相册入口，图片与标题形成一张可点击卡片，圆角矩形，深色主题与浅色文字 | 将相册入口转换为七个项目入口，保留项目名称和既定特色标签；固定采用深色系 |
| 项目单页图阵 | [nanogallery2 / nanostudio-org/nanogallery2](https://github.com/nanostudio-org/nanogallery2) | Mosaic 大小矩形拼图，整体形成完整矩形外框，紧密排列，点击查看大图 | 主图位于左上；图阵为直角、无描边矩形；按真实图片数量配置格位，保持图片来源和 AI 标记 |
| 内容卡片 | [MosaicFolio / Nihdao/MosaicFolio](https://github.com/Nihdao/MosaicFolio) | 大小卡片组合、清晰标题与标签、卡片留白和轻微交互 | 提取卡片层级与排布方式，改为固定深色系，承载本案例库已有内容 |

这里的 “Mosaic Portfolio” 对应上一轮参考报告中列出的 **MosaicFolio**。它与 nanogallery2 的 Mosaic 图库是两个不同项目。

本网站采用原生 HTML、CSS Grid 与现有页面脚本实现上述视觉和交互；不表示本站运行了 Hugo、nanogallery2 或 MosaicFolio 三套完整框架。`research/reference-sources/` 中的文件仅供设计取样、来源审查和日后比对，不作为网站运行依赖，没有加入页面加载链路。

## 提取依据

### Hugo Gallery：入口结构

官方 [`_styles.scss`](https://github.com/nicokaiser/hugo-theme-gallery/blob/748df10e7c9a42db91b55c1da1f4b9e903295ae0/assets/css/_styles.scss) 将相册入口设为一列、640px 起两列、1024px 起三列；相册图片比例为 3:2，圆角为 1rem。标题位于图片下方。官方 [`album-card.html`](https://github.com/nicokaiser/hugo-theme-gallery/blob/748df10e7c9a42db91b55c1da1f4b9e903295ae0/layouts/partials/album-card.html) 给出“整张卡片链接—图片—标题—辅助文字”的结构。

官方 [`_colors.scss`](https://github.com/nicokaiser/hugo-theme-gallery/blob/748df10e7c9a42db91b55c1da1f4b9e903295ae0/assets/css/_colors.scss) 已有深色变量：底色 `#0a0a0a`、主文字 `#fafafa`、次文字 `#a3a3a3`。本站按用户要求采用深色入口；特色标签是本案例库的信息结构，不把它描述成 Hugo 原模板已经自带的项目标签。

### nanogallery2：完整矩形图阵

官方 [README](https://github.com/nanostudio-org/nanogallery2/blob/35b4e095988e460a8bc79ce549764c0b98121bb1/README.md) 将 Mosaic 列为图库布局，并提供三张 Mosaic 示例截图和灯箱能力说明。[官方演示页](https://nanogallery2.nanostudio.org/demonstration.html) 是图阵的视觉参考。

本站取其矩形拼接与大图浏览方式，自行编排 CSS Grid；“左上主图、无描边、整体矩形闭合”是本轮案例库的明确设计要求，并非声称 nanogallery2 任意默认配置都会满足这些要求。图库 JavaScript 和 CSS 运行库未下载、未安装、未引入；本次仅留存官方 README 作为功能和来源证据。

### MosaicFolio：深色卡片

官方 [`globals.css`](https://github.com/Nihdao/MosaicFolio/blob/0cc8bdfafe882cb631bf0989b3fc953bb44fde70/src/app/globals.css) 已提供强制深色 `:root[data-theme="dark"]`，因此深色卡片有直接可查的参考依据：底色 `#111111`、卡片 `#1c1c1c`、主文字 `#f5f5f5`、次文字 `#9b9b9b`，圆角基准 `0.875rem`。

官方 [`TileGrid.tsx`](https://github.com/Nihdao/MosaicFolio/blob/0cc8bdfafe882cb631bf0989b3fc953bb44fde70/src/components/tiles/TileGrid.tsx) 与 [`tileLayout.ts`](https://github.com/Nihdao/MosaicFolio/blob/0cc8bdfafe882cb631bf0989b3fc953bb44fde70/src/lib/tileLayout.ts) 给出大小卡片的跨列规则；[`ProjectTile.tsx`](https://github.com/Nihdao/MosaicFolio/blob/0cc8bdfafe882cb631bf0989b3fc953bb44fde70/src/components/tiles/ProjectTile.tsx) 给出标题、说明、角标和卡片点击结构。本站使用已有项目资料重建卡片，不把模板中的个人作品、状态或示例文字带入案例库。

## Open Lovable 查找结果

用户描述的“输入网页地址，提取设计并下载重建代码”的开源仓库，最匹配的是 **[firecrawl/open-lovable](https://github.com/firecrawl/open-lovable)**。其 README 明确说明这是 Firecrawl 团队的示例项目；它与商业服务 Lovable.dev 是不同项目。

[Firecrawl 官方教程](https://www.firecrawl.dev/blog/open-lovable-tutorial) 说明了输入 URL、抓取网页、AI 生成 React 实现、预览和下载代码 ZIP 的流程。这属于根据可见网页内容重建前端，不是取得目标网站的原始仓库、后台或数据库。复杂动态交互仍需人工调整。

当前 [README](https://github.com/firecrawl/open-lovable/blob/806b8072f28afea11fa2b028cac1449eff74c511/README.md) 要求 Firecrawl API、模型服务，以及 Vercel 或 E2B 沙箱；本地启动该工具不等于完全离线。其工具代码采用 MIT 许可，不能据此推定被参考网站的图片、字体或其他内容也获得同样授权。

本轮只下载 Open Lovable 的 README 和 LICENSE，没有安装、启动或配置此工具。三个已选参考均有公开源码，直接查阅并保存关键样式与模板即可完成本次设计取样；没有把私有案例资料提交给该工具或外部模型服务。

## 本地参考包

目录：[`research/reference-sources/`](../research/reference-sources/)。其中 14 份公开参考文件均从 `raw.githubusercontent.com` 的固定 commit 地址下载，保留上游文件内容。清单 [`source-manifest.json`](../research/reference-sources/source-manifest.json) 逐份记录原始 URL、下载 URL、commit、文件长度、SHA256 和用途。

| 来源 | 固定 commit | 留存文件 | 许可记录 |
| --- | --- | --- | --- |
| Hugo Gallery | `748df10e7c9a42db91b55c1da1f4b9e903295ae0` | 入口样式、颜色变量、相册卡片模板、列表模板、LICENSE | MIT；原始 LICENSE 随包保存 |
| MosaicFolio | `0cc8bdfafe882cb631bf0989b3fc953bb44fde70` | 全局样式、TileGrid、ProjectTile、tileLayout、README、LICENSE | MIT；原始 LICENSE 随包保存 |
| nanogallery2 | `35b4e095988e460a8bc79ce549764c0b98121bb1` | README | README 标注 GPLv3；没有引入运行库 |
| Open Lovable | `806b8072f28afea11fa2b028cac1449eff74c511` | README、LICENSE | MIT；原始 LICENSE 随包保存 |

参考包不含示例图片、依赖目录、打包后的图库代码或 API 密钥。下载完成和摘要核对仅证明参考资料已落盘，不代表上述外部框架已经安装或完成运行测试，也不代表网站已经部署。
