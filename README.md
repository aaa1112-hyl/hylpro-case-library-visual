# HYL 案例库 · 图阵版

独立维护的案例库视觉改版项目。原始案例资料来自 [aaa1112-hyl/hylpro-case-library](https://github.com/aaa1112-hyl/hylpro-case-library)。

本仓库用于保存本轮全部实质成果，并作为后续修改入口。当前完成 **7 个项目的文字与标签，以及陶溪川项目页样例**。

## 本地维护入口

正式本地仓库：`C:\Users\HYL\Documents\Codex\Projects\019-城乡案例库\hylpro-case-library-visual`。

GitHub 私有仓库：[aaa1112-hyl/hylpro-case-library-visual](https://github.com/aaa1112-hyl/hylpro-case-library-visual)，主分支为 `main`。

后续先在此本地仓库修改，完成与改动相称的检查，再提交并推送到 GitHub。上传源码不等于部署网站。

当前聊天的 `C:\Users\HYL\Documents\ChatGPT\案例库` 是指向上述正式仓库的目录联接，访问的是同一套文件。原临时工作目录 `C:\workspace\hylpro-case-library-visual` 已迁出；最初接收的 `Codextasktest` 成果目录仍保留，不作为日常编辑入口。

## 直接查看

- [七案文字与标签](docs/project-copy.md)：GitHub 页面和手机上均可阅读的 Markdown。
- [样式参考与推荐](docs/reference-research.md)：官方预览图、来源链接和采用建议。
- [当前进度与下一步](docs/progress.md)。
- [陶溪川 HTML 样页](index.html)：下载文件后用浏览器打开；图片已内嵌。GitHub 的代码页不会直接运行 HTML。
- [完整参考报告 HTML](deliverables/case-library-reference-and-copy-20261022.html)：保留本轮选型报告与七案初稿的原始交付版本。

## 已完成与待完成

| 工作 | 状态 |
| --- | --- |
| 7 案文案，28 段，21 个特色标签 | 暂定稿完成 |
| 现成前端方案与官方参考图 | 已整理 |
| 陶溪川矩形图阵项目页 | 已制作；7 张实景/历史图，标签、说明、放大查看 |
| 九宫格首页与另外 6 个项目页 | 待制作 |
| 手机/桌面浏览器完整验收 | 待完成 |
| 可访问网站部署 | 尚未完成 |

## 文件与修改入口

| 路径 | 用途 |
| --- | --- |
| `research/case-copy-draft.json` | 七案正文与标签的编辑源 |
| `research/source-cases.json` | 原库本轮读取的资料快照；保留来源索引 |
| `research/case-copy-structured.json` | 带项目资料、来源和字数的导出数据 |
| `research/build_demo.py` | 样页 HTML/CSS/JavaScript 模板与生成逻辑 |
| `research/build_report.py` | 选型报告生成源码 |
| `assets/taoxichuan/` | 样页使用的 7 张原库图片 |
| `deliverables/` | 完整 HTML 交付文件及官方参考截图 |
| `docs/` | 可在 GitHub 直接阅读的说明、文案、进度和署名 |

## 本地生成

需要 Python 3。生成过程只使用标准库，无需下载依赖：

```sh
python scripts/build.py
```

生成 `index.html`、`deliverables/taoxichuan-case-demo.html`、选型报告及结构化导出。修改样页时优先编辑 `research/build_demo.py`；修改文字时优先编辑 `research/case-copy-draft.json`，再同步生成结果及可读文档。

## 后续协作

用户后续提出修改意见时，以本仓库最新版本为准进行修改和提交。原案例库保留为资料来源。默认保持私有，不自行修改仓库访问权限。网站部署单独记录，不把源码上传等同于网站已经上线。

图片作者、来源和许可见 [素材署名](docs/asset-credits.md)。
