# 方案 D：下载版交付与维护

2026-11-26 用户选定“编辑式案例档案”。左侧深墨绿目录侧栏、当前页高亮和白色图文画布统一应用于八案。每案 3–5 页，共 30 页。

## 当前成果

- 本地入口：`deliverables/frontend-d/index.html`。
- 单案离线 HTML / 可编辑 PPTX：`deliverables/frontend-d/`。
- 本地全包：`deliverables/case-downloads-D.zip`，用于交付，不纳入网站发布包。
- 正式下载载荷：`downloads/`，构建后首页和八个详情页读取同一清单。
- 前端设计源：`research/frontend-d-final/generate.py`、`styles.css`、`pages/`。
- 正文、标签及选图仍从原有三个 JSON 编辑源读取，未改写。

## 验证及使用边界

八案 30 页均通过浏览器几何检查、PPTX 包结构和字体检查，以及 PowerPoint 16.0 实际打开、逐页输出和目视审阅。1853 个文字片段均可编辑，46 张图片为独立对象。五张表的 55 个单元格内容完整、可编辑；表格用文字与原生线框组成，不是 PowerPoint 的表格对象。文字按浏览器的实际行和加粗片段拆分，因此大幅改稿后应重新生成，不宜期待文本自动跨行流动。

全部原文、图片原始解码像素、来源备注及字体字号回读通过。文字起点与 HTML 对应；PowerPoint 与浏览器的字体度量仍有差异，不能承诺逐像素完全一致。30 页无不同文字内容块互相遮挡、无文字超出页面。图片原有水印、历史图像性质与许可标记保留。

发布用 HTML 内嵌原图片和样式，布局样式属性转入带选择器的样式表，兼容站点原有严格 CSP。浏览器加载八份最终 HTML 后，所有元素坐标与选定源版逐项一致，46 张图片全部解码成功。390px 下载窗口无横向溢出。真实浏览器下载八案双格式 ZIP：16 文件 CRC 正常，所有 SHA-256 与 `downloads/manifest.json` 一致。

检查记录：`docs/download-d-conversion-qa.json`、`docs/download-d-browser-qa.json`。PowerPoint 总览：`deliverables/frontend-d/powerpoint-overview.jpg`。逐页原尺寸渲染与验证回执保留在不入库的 `release/frontend-d-qa/`。

## 后续构建

日常 `python scripts/build.py` 使用已验收的 D 版文件，并检查源 JSON、选图、分页 HTML、样式和转换核心的摘要。任何相关源文件改变都会停止构建，避免新文案配旧下载文件，或意外退回旧版式。

源内容或版式变更后的流程：

1. 运行 `python research/frontend-d-final/generate.py`。
2. 运行 `python research/ppt-conversion/prepare_browser_capture.py research/frontend-d-final release/frontend-d-qa`；通过已配置浏览器执行生成的每案捕获脚本，将 Result JSON 保存为 `<id>.capture.json`。捕获时使用内嵌素材，输出原尺寸 HTML 截图及几何审计。
3. 将捕获 metadata 引用的原选图无损转为 `release/frontend-d-qa/images/<case>-<figure>.png`，只转换编码，不缩放。通过 `load_workspace_dependencies` 获取当前捆绑 Node/Python 和 Artifact Tool 路径；设置 `ARTIFACT_MODULE` 后逐案运行 `build_artifact.mjs <id>`。转换器按实际 DOM 放置可编辑文字、图片与形状。
4. 设置 `PRESENTATION_SKILL`、`RUNTIME_PYTHON`、`RUNTIME_NODE_MODULES`，运行 `finalize_artifact.mjs`。已有成果应先备份并采用新输出版本，finalizer 不覆盖旧文件。
5. 运行 `render_powerpoint.ps1`，逐页审阅实际 PowerPoint 输出；此脚本仅关闭自己打开的只读文稿，不退出用户的 PowerPoint。运行 `package_d.py` 检查原文、原图、备注与实际文字边界，并生成离线 HTML、检查报告和交付包。
6. 运行 `python scripts/build.py`、`python research/check_downloads.py`、`python research/check_site.py`、`python scripts/build_release.py`；实际测试浏览器下载。

源码推送与网站部署是两件事。生产站为手动上传的独立 Pages 项目；本次是否部署见 `deployment-status.md`。现有私有属性、Access 邮箱策略、原案例库均不变。
