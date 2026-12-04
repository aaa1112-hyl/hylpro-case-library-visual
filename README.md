# 城市设计小组案例库 · 深色图阵版

16 个项目的独立案例库：深色入口、白色文字、圆角项目卡片，以及直角无边框的完整矩形项目图阵。原始资料来自私有仓库 `aaa1112-hyl/hylpro-case-library`；本仓库独立维护，不修改原库。

## 小案例库借鉴稿

[按借鉴点阅读，或按项目查阅文案](lessons.html)。本稿将《产业空间更新｜灵感地图》、漕泾和张江新丰村的 OPC 社区材料与在库案例对应到同一组策划问题。借鉴点及其案例关系维护于 research/lesson-points.json，引述文段与原材料链接收录于 research/lesson-sources.json。首页按城市与乡村组织借鉴点。城市当前设产业子模块，下分过渡性利用、产业升级、建筑功能转型、资源整合、混合开发；乡村下分业态空间需求、乡村空间底色、空间利用思路、土地与建筑利用路径。每个借鉴点可对应多个案例，每个案例也可关联多个借鉴点。卡片显示项目图片、名称和地点，选中借鉴点后显示各案对应做法。

## 查看页面

- [在线深色图阵版](https://visual-library.hylpro.com/)：独立 Cloudflare 站点，限原先指定的六个邮箱通过验证码登录；与 [原案例库](https://library.hylpro.com/) 并存。
- [案例库入口](index.html)：已选方案 B，桌面侧栏索引与三列图集，手机折叠借鉴点目录；支持城乡筛选、项目/地点/做法搜索及案例下载。
- [陶溪川项目页](cases/taoxichuan.html)：完整矩形图阵、图片放大与来源、四段既定正文、六色特色卡片。
- [陶溪川独立 HTML 样例](deliverables/taoxichuan-case-demo.html)：图片与样式内嵌，可单独下载离线查看。
- [案例文字与标签](docs/project-copy.md)、[素材署名](docs/asset-credits.md)。
- 首页和案例页提供“下载案例”：多选案例，选择 HTML / PPT（`.pptx`）；多个文件自动打包 ZIP。HTML 为一页摘要；PPT 保留关键原文段落，每案 1–2 页，16:9，沿用深蓝配色，文字和图片可编辑。来源与图片许可分别保留在 HTML 来源说明和 PPT 备注中。详见 [下载稿验收](docs/download-compact-20261204.md)。
- [反重力首页方案对比](research/home-options-20261204/index.html)：保留三套选型 demo。用户已选 B，本地正式首页已接入；按用户最新要求，先检查下载稿，暂不上线。
- [设计参考提取与 Open Lovable 仓库](docs/design-reference-extraction.md)。
- [当前进度与验证记录](docs/progress.md)。

GitHub 的代码页面不直接运行 HTML。完整站点可在下载仓库后打开 `index.html`；页面和图片均为本地资源，无需安装前端依赖。

## 已选设计

| 层次 | 参考 | 落实方式 |
| --- | --- | --- |
| 入口 | 已选方案 B · 侧栏索引 | 桌面树状借鉴点目录与三列图集；手机折叠目录；保留下载入口 |
| 单页图库 | nanogallery2 Mosaic | 主图位于左上，完整矩形，直角、无边框、零间距；1/2/3/5/7/8/9/10 图版式 |
| 首页卡片 | 暗调图阵 | 项目图片、名称与地点，无关键词；选中借鉴点后就地显示具体做法 |

本站以原生 HTML/CSS Grid/JavaScript 实现参考中的设计方式，不同时运行三套框架。公开参考源码的取样、固定 commit、许可与 SHA256 保存在 `research/reference-sources/`。Open Lovable 仅完成查找和资料下载，未安装或运行。

## 内容与维护

当前收录 16 案、69 张图。产业空间更新材料分别归入对应项目。漕泾沿用 12 月 1 日文稿的 10 张原图，结合早期定稿整理工居分布、旧厂房共享、农房统租、景区设施共用、创业服务与青银互教；张江新丰村保留 8 张文内原图。独立下载稿从现行正文提炼概况，借鉴点及案例关系与网站共用数据，选用代表图片。各图的来源、作者与许可详见[素材署名](docs/asset-credits.md)。

正式本地仓库：`C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual`。

当前聊天目录 `C:/Users/HYL/Documents/ChatGPT/案例库` 通过目录联接访问同一仓库。先本地修改和验证，再提交并推送 [GitHub 私有仓库](https://github.com/aaa1112-hyl/hylpro-case-library-visual)，再更新独立的 `hylpro-case-library-visual` Pages 项目。当前采用直接上传发布包，Git 推送不会自动触发部署；不得覆盖原 `hylpro-library` 项目。实际部署与权限验收见 [发布状态](docs/deployment-status.md)。

| 修改入口 | 用途 |
| --- | --- |
| `research/case-copy-draft.json` | 案例正文与标签的唯一编辑源 |
| `research/source-cases.json` | 原库资料快照、新增案例及来源索引 |
| `research/build_demo.py`、`research/templates/project.*` | 案例详情与独立样例 |
| `research/build_home.py`、`research/templates/home.*` | 首页、筛选、搜索与卡片排布 |
| `research/build_docs.py` | 同步可读文案与素材署名 |
| `research/selected-assets.json` | 当前选图与原文件校验摘要 |
| `research/check_site.py` | 原文、图片、链接与运行依赖检查 |
| `scripts/build_release.py` | 生成并校验最小 Cloudflare 发布包 |
| `research/build_downloads.py`、`research/build_compact_downloads.py`、`research/build_compact_decks.mjs` | 生成一页摘要 HTML 和保留关键原文段落的 1–2 页可编辑 PPTX |
| `research/download_ui.py`、`research/templates/download.*` | 共享下载窗口、选案、格式选择及 ZIP 打包 |
| `research/check_downloads.py` | 验证导出摘要、页数、可编辑文字、内嵌图片和署名完整性 |

当前本地成果：[案例下载入口](deliverables/deep-blue/index.html)。PowerPoint 已逐页实测；网站是否更新以 [发布状态](docs/deployment-status.md) 为准。

## 本地生成

页面运行无需第三方前端依赖。下载稿构建使用 Codex bundled Python、同目录 Node/Artifact Tool，以及本机 Presentations 技能的生成与校验工具；用该 Python 执行以下命令：

```sh
python -m pip install -r requirements-build.txt
python scripts/build.py
python research/check_site.py
python research/check_downloads.py
python scripts/build_release.py
```

`downloads/` 与页面同步生成并纳入发布包，不需下载时调用在线服务。网站下载功能通过同源 HTTP(S) 读取文件；直接双击本地 `index.html` 仍可浏览，下载功能请从网站或本地 HTTP 服务使用。导出的 HTML 自身可直接双击离线打开。

`deliverables/case-library-reference-and-copy-20261022.html` 保留最初选型参考并同步现行文字，其前期推荐属于当时记录；本轮最终选择与状态以本 README 和 `docs/progress.md` 为准。
