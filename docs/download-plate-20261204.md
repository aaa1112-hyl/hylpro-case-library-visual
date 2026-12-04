# 下载版方案 B

当前正式入口为仓库首页和 downloads/；不再维护多套 deliverables 导出副本。

16 案 HTML 与 PPTX 共用 research/download_plate.py 的内容、字体测量和版面数据。7 个富图案例各 2 页，其余 9 案各 1 页，共 23 页、62 张不同配图。正文以 case-copy-draft.json 的关键原文为主，并补入 lesson-sources.json 的实施要点；借鉴点与网站共用 lesson-points.json。只去除整段已被其他段落完整包含的重复文字，不以截断省略号删减内容。

桌面及打印保持 1280×720，手机自然流式。导览、分析、历史与参考图完整显示；实景照片按版面适度裁切。HTML 内嵌原图片字节并保留来源说明；PPT 原生文字、图片及形状可编辑，来源与许可保留在备注。

构建：用配置的 bundled Python 运行 scripts/build.py，Artifact Tool 生成 PPTX。只更新页面可分别运行 research/build_demo.py、build_lessons.py、build_home.py、build_docs.py。

验收：research/check_downloads.py 核对正文、图片及清单；research/check_download_layout.cjs 检查 HTML 桌面/窄屏、截图和打印；research/check_download_powerpoint.ps1 使用本机 PowerPoint 实际打开渲染；research/check_download_ui.cjs 检查首页筛选和真实 ZIP 下载。发布包由 scripts/build_release.py 生成，保持原私有访问保护。

最终验收结果保留在 download-plate-qa.json、download-plate-browser-qa.json、download-plate-native-qa.json 和发布记录中。截图、测试下载及历史 Demo 为可再生成的过程文件，验收后清理。
