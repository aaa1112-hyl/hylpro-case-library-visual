# 方案四数字特刊 HTML 下载

用户于 2026-11-27 选定方案四。八案共 30 个纵向章节、46 张原图，自包含单文件 HTML；PPT 现已同步加深蓝主题，保留原有演示分页，详见 [PPT 改色交付](download-ppt-deep-blue.md)。

同日用户选定 T2 蓝色并要求加深，现正式 HTML 已改为深钴蓝 `#1644C4`、重点蓝字 `#0F35A3`，保留冷白底与原照片色彩。八案桌面/手机 file 协议实测通过；蓝色版核验记录见 `docs/download-editorial-blue-qa.json`。此前绿色版保留在 Git 历史及独立研究目录。

## 入口与构建

- 交付入口：`deliverables/html-editorial/index.html`
- 离线合集：`deliverables/case-downloads-editorial-html.zip`
- 正式下载：`downloads/*.html`；首页和案例页下载窗口沿用原入口。
- 制作入口：`research/html-editorial-blue-final/build.py`；配色入口为同目录 `tokens.json`。
- 重新生成：`python research/html-editorial-blue-final/build.py`，再运行 `python scripts/build.py` 与 `python scripts/build_release.py`。
- `research/build_editorial_downloads.py` 核对候选与生成源码一致，保留原 PPT 来源及摘要检查，将 HTML 静态行内样式转为样式表规则，兼容网站原有严格 CSP。

## 本轮验收

- `research/check_downloads.py` 检查八案正文、55 个表格单元格、46 张内嵌原图及来源许可，全部通过；PPT 文件摘要未变。
- Codex 补齐了原候选来源弹窗中缺失的逐图原始链接、许可链接、完整署名与正文参考资料；未改正文和已选版式。
- 八案在 1440×900、768×1024、390×844 的 file 协议检查共 24 组：无页面横溢出、断图或外部运行依赖。
- 使用实际发布包 CSP 的本地 HTTP 预览，验证 HTCE 目录、来源、图片放大和键盘章节跳转；实际点击网站下载按钮生成八案 HTML ZIP，逐文件与正式清单摘要一致。另核对离线合集中的八案摘要一致。
- 已审阅八案总览及 HTCE 手机端正文表格。单项浏览器检查初次因测试保留上一页滚动位置未达到预期章节，改为新页面加载后通过；不是宣称所有交互路径都做过穷举测试。
- 证据：`docs/download-editorial-package-qa.json`、`docs/download-editorial-browser-qa.json`。

本轮只更新本地正式下载和发布包，并同步 Git 源码。生产网站未部署，既有线上内容不代表此版已上线。
