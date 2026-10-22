# 样式参考

2026-10-22 已按用户选择落实：入口采用 Hugo Gallery 的三列圆角图片卡片；项目详情采用 nanogallery2 Mosaic 的完整矩形、直角无边框图阵；内容卡片采用 MosaicFolio 深色系。主色为 `#111111`，卡片为 `#1c1c1c`，主文字为 `#f5f5f5`。

首页提供图集与拼贴两种排布，七个项目均可打开详情页。本站以原生 HTML/CSS Grid 实现这些视觉规则；三种框架未作为运行依赖引入。准确源码、下载清单与 Open Lovable 查找结果见 [设计参考取样](design-reference-extraction.md)。以下保留初始候选比较。

| 方案 | 适用点 | 需要调整 |
| --- | --- | --- |
| [Hugo Gallery](https://github.com/nicokaiser/hugo-theme-gallery) | 三列图像入口、项目名称、相册详情 | 卡片下常显标签；替换默认图库布局 |
| [nanogallery2](https://github.com/nanostudio-org/nanogallery2) | 紧密拼图、图片放大、标签 | 固定左上主图；增加项目文章层；留意 GPLv3 代码许可 |
| [egjs-grid](https://github.com/naver/egjs-grid) | FrameGrid 可明确控制图片位置和大小 | 另做卡片、标签和正文；MIT 代码许可 |
| [Airspace Hugo](https://github.com/themefisher/airspace-hugo) | 项目列表、分类和详情结构 | 名称标签常显；替换图库 |
| [MosaicFolio](https://github.com/Nihdao/MosaicFolio) | 已采用其深色卡片、圆角与大小组合方式 | 本站使用既有 JSON 生成页面，未引入模板的可视化编辑器 |

## 入口参考：Hugo Gallery

![Hugo Gallery 官方预览](../deliverables/hugo-gallery-preview.jpg)

## 图阵参考：nanogallery2

![nanogallery2 Mosaic 官方示例](../deliverables/ngy2_mosaic2.jpg)

![nanogallery2 另一种拼图布局](../deliverables/ngy2_mosaic1.jpg)

## 可控图阵：FrameGrid

![FrameGrid 官方布局示意](../deliverables/framegrid-official.png)

以上图像为项目作者提供的预览图或官方布局示意。更多候选、限制及完整出处见原始 [HTML 参考报告](../deliverables/case-library-reference-and-copy-20261022.html)。
