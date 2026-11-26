# 城市设计小组案例库 · 深色图阵版

八个真实项目的独立案例库：深色入口、白色文字、圆角项目卡片，以及直角无边框的完整矩形项目图阵。原始资料来自私有仓库 `aaa1112-hyl/hylpro-case-library`；本仓库独立维护，不修改原库。

## 查看页面

- [在线深色图阵版](https://visual-library.hylpro.com/)：独立 Cloudflare 站点，限原先指定的六个邮箱通过验证码登录；与 [原案例库](https://library.hylpro.com/) 并存。
- [案例库入口](index.html)：Hugo Gallery 三列结构，城乡筛选、项目/地点/标签搜索、图集/拼贴排布切换。
- [陶溪川项目页](cases/taoxichuan.html)：完整矩形图阵、图片放大与来源、四段既定正文、六色特色卡片。
- [陶溪川独立 HTML 样例](deliverables/taoxichuan-case-demo.html)：图片与样式内嵌，可单独下载离线查看。
- [八案文字与标签](docs/project-copy.md)、[素材署名](docs/asset-credits.md)。
- 首页和案例页提供“下载案例”：多选案例，选择 HTML / PPT（`.pptx`）；多个文件自动打包 ZIP。HTML 内嵌图片，可离线阅读；HTML / PPT 采用已选方案 D，16:9，每案 3–5 页；保留可编辑文字、表格单元格文字与图片。详见 [方案 D 下载与验收](docs/download-d.md)。
- [设计参考提取与 Open Lovable 仓库](docs/design-reference-extraction.md)。
- [当前进度与验证记录](docs/progress.md)。

GitHub 的代码页面不直接运行 HTML。完整站点可在下载仓库后打开 `index.html`；页面和图片均为本地资源，无需安装前端依赖。

## 已选设计

| 层次 | 参考 | 落实方式 |
| --- | --- | --- |
| 入口 | Hugo Gallery | 桌面三列，圆角矩形图像，名称与标签常显，深色白字 |
| 单页图库 | nanogallery2 Mosaic | 主图位于左上，完整矩形，直角、无边框、零间距；3/5/7 图版式 |
| 卡片 | MosaicFolio | 六种协调深色底、浅色文字与关键词强调、14px 圆角 |

本站以原生 HTML/CSS Grid/JavaScript 实现参考中的设计方式，不同时运行三套框架。公开参考源码的取样、固定 commit、许可与 SHA256 保存在 `research/reference-sources/`。Open Lovable 仅完成查找和资料下载，未安装或运行。

## 内容与维护

当前收录八案。埃因霍温高科技园区按用户提供的《埃因霍温高科技园区案例分析.docx》完整显示八章正文与五张数据表，原文六张单格说明表转为段落；漕泾按用户定稿显示概况、三项主题和乡村产业、新业态、AI、数字候鸟四个补充关键词；其余六案各保留四段正文与六项特色。以上两项文字更新均为2026-11-06采用的用户文档内容。同日新增的昆山之链依据用户材料及公开政府、项目报道整理。既有六标签版本见 [六标签更新与验收](docs/six-tag-update.md)，新增案例见 [昆山之链更新记录](docs/kunshan-chain-update.md)，最新文字调整与上线结果见 [发布状态](docs/deployment-status.md)。现使用46张图像：39张原库实景、历史记录和图纸，以及新增材料内的6张实景标注照片、1张规划示意图；新增7图保留DOCX内嵌原始字节及原文图像属性，未选择意向图。原始快照里的AI标记保持不变。各图保留来源、作者、许可和转换说明。

正式本地仓库：`C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual`。

当前聊天目录 `C:/Users/HYL/Documents/ChatGPT/案例库` 通过目录联接访问同一仓库。先本地修改和验证，再提交并推送 [GitHub 私有仓库](https://github.com/aaa1112-hyl/hylpro-case-library-visual)，再更新独立的 `hylpro-case-library-visual` Pages 项目。当前采用直接上传发布包，Git 推送不会自动触发部署；不得覆盖原 `hylpro-library` 项目。实际部署与权限验收见 [发布状态](docs/deployment-status.md)。

| 修改入口 | 用途 |
| --- | --- |
| `research/case-copy-draft.json` | 案例正文与标签的唯一编辑源 |
| `research/source-cases.json` | 原库资料快照、新增案例及来源索引 |
| `research/build_demo.py`、`research/templates/project.*` | 案例详情与独立样例 |
| `research/build_home.py`、`research/templates/home.*` | 首页、筛选、搜索与卡片排布 |
| `research/build_docs.py` | 同步可读文案与素材署名 |
| `research/selected-assets.json` | 46张选图与原文件校验摘要 |
| `research/check_site.py` | 原文、图片、链接与运行依赖检查 |
| `scripts/build_release.py` | 生成并校验最小 Cloudflare 发布包 |
| `research/build_downloads.py` | 从同一正文和选图生成八案离线 HTML、PPTX 与校验清单 |
| `research/download_ui.py`、`research/templates/download.*` | 共享下载窗口、选案、格式选择及 ZIP 打包 |
| `research/check_downloads.py` | 验证导出正文、可编辑表格、内嵌图片和署名完整性 |

方案 D 本地成果：[八案下载入口](deliverables/frontend-d/index.html)。PowerPoint 已逐页实测；网站是否更新以 [发布状态](docs/deployment-status.md) 为准。

## 本地生成

页面运行无需第三方前端依赖；完整构建增加 PPT 导出所需的 Python 依赖：

```sh
python -m pip install -r requirements-build.txt
python scripts/build.py
python research/check_site.py
python research/check_downloads.py
python scripts/build_release.py
```

`downloads/` 与页面同步生成并纳入发布包，不需下载时调用在线服务。网站下载功能通过同源 HTTP(S) 读取文件；直接双击本地 `index.html` 仍可浏览，下载功能请从网站或本地 HTTP 服务使用。导出的 HTML 自身可直接双击离线打开。

`deliverables/case-library-reference-and-copy-20261022.html` 保留最初选型参考并同步现行文字，其前期推荐属于当时记录；本轮最终选择与状态以本 README 和 `docs/progress.md` 为准。
