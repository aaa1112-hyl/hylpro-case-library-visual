# 八案 PPT 同步加深蓝色

2026-11-27 用户要求将 PPT 同步为新版 HTML 的加深蓝色风格。本轮在已经验证的可编辑 PPTX 上仅修改颜色值，不重新排字、不替换原图。

## 成果

- 八案 HTML＋PPT 入口：`deliverables/deep-blue/index.html`。
- 双格式离线包：`deliverables/case-downloads-deep-blue.zip`。
- 新版 PPT 原件与核验报告：`deliverables/ppt-deep-blue/`。
- PowerPoint 实际渲染总览：`deliverables/ppt-deep-blue/powerpoint-overview.jpg`。
- 正式下载载荷 `downloads/*.pptx` 已替换；HTML 文件保持本轮之前已验收的加深蓝版。

## 修改与验证

主蓝为 `#1644C4`；侧栏和卡片改为冷白/浅蓝，深蓝目录选中态保留白字，表头及结论块用浅蓝底和深色字。正文、全部原图、来源与许可备注、字体字号和页面结构完整保留。HTML 是纵向阅读，PPT 保留原有 16:9 演示分页，两种格式采用统一配色。

逐一比较 PPTX 包内各部分：只有颜色节点值改变，图片媒体、备注及其他二进制内容均逐字节不变；去掉颜色值后，所有修改的 XML 结构与原稿完全相同。因此 1853 个可编辑文字片段、46 个独立图片对象及 55 个表格单元格文字均保留。表格继续以原生文字和线框组成。

八案 30 页使用 PowerPoint 16.0 实际输出，文本内容和页面位置与基准逐项比较通过，无新增越界；总览和代表性密集表格页已目视审阅。验收记录位于 `deliverables/ppt-deep-blue/qa-report.json`，原尺寸图片和坐标记录位于 `release/ppt-deep-blue-qa/powerpoint-final/`。

## 重建

1. `python research/ppt-conversion/recolor_deep_blue.py`
2. `powershell -NoProfile -File research/ppt-conversion/render_powerpoint.ps1 -DeckDirectory deliverables/ppt-deep-blue -RenderDirectory release/ppt-deep-blue-qa/powerpoint-final`
3. `python research/ppt-conversion/recolor_deep_blue.py --verify-render`
4. `python scripts/build.py`，`python research/check_downloads.py`，`python scripts/build_release.py`。

配色脚本保留原稿，输出独立目录；正式下载构建会检查来源、配色脚本及主题文件摘要，拒绝未经复核的变更。2026-11-27 已随下载功能部署生产站，最新发布和线上验收状态见 [发布状态](deployment-status.md)。
