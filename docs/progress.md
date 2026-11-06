# 工作进度

## 2026-11-06 昆山之链增补

第八案已完成本地增补、静态及桌面/手机验证、私有源码同步和独立站生产部署。既有七案正文及标签保持不变，原六邮箱权限未扩大。部署后台返回success，12项匿名访问保护检查通过；登录后的线上内容复核因浏览器工具阻塞未完成，详见 [本轮更新](kunshan-chain-update.md) 与 [发布状态](deployment-status.md)。

## 2026-10-23 六标签更新

已完成七案各六标签、逐项公开来源、网页润色、本地事实复核、协调六色与关键词强调，并通过桌面、平板、手机视口验收。原28段正文与39张选图保留。源码已推送私有仓库，独立Cloudflare站已更新并完成线上内容、权限及原库不变检查。详见 [六标签更新与验收](six-tag-update.md)；本轮上线结果见 [发布状态](deployment-status.md)。

以下为 2026-10-22 初次发布记录。

截至 2026-10-22，本轮三项视觉选择已完成，并已作为独立站点部署至 [visual-library.hylpro.com](https://visual-library.hylpro.com)，与原案例库并存。

## 已完成

- 首页采用 Hugo Gallery 三列入口：深色底、白字、圆角矩形图片与项目卡片，七个真实项目均可进入详情。
- 提供城市/乡村筛选、项目/地点/标签搜索、空结果恢复，以及图集/拼贴布局切换。
- 七个详情页采用 nanogallery2 Mosaic 的视觉方式：左上主图、完整矩形、零间距、直角无边框；按素材数量提供 3/5/7 图排布。
- 内容卡片采用 MosaicFolio 深灰底、浅白文字与 14px 圆角，图片图阵保留直角。
- 七案 28 段正文、21 个标签逐字保留，`docs/project-copy.md` 与既定版本内容一致。
- 39 张原图从原库 V3 只读复制，与源文件 SHA256 一致。原库未修改；来源、许可、实景/历史/图纸性质保留。本轮未选择 AI 意向图，原始快照中已有 AI 标记未更改。
- 找到 Open Lovable：`firecrawl/open-lovable`。已保存其 README/许可证，以及三种设计参考的关键公开源码；14 份取样固定到 commit 并核对 SHA256。未安装或运行外部框架。

## 验证

- 标准生成入口 `python scripts/build.py` 已运行成功；Python 和 JavaScript 语法检查通过。
- [静态完整性记录](qa-report.json)：9 个 HTML 页面，39 张源图，28 段正文、21 标签、153 个本地引用与 59 个锚点检查通过；失败项为 0。
- [浏览器记录](browser-qa.json)：Chrome 实际运行；七案各在 1440/768/390px 下完成 21 组检查，首页在三种宽度另行检查。无横向溢出、缺图、脚本错误和失败资源请求。
- 图阵无描边、无圆角、间距为 0；图块面积覆盖完整矩形，左上主图面积最大；资料图纸采用完整显示。
- 图片放大、左右键、Esc 关闭、关闭后的焦点恢复、标签定位、来源展开、上下项目导航、返回首页均通过。
- 首页与陶溪川独立样例以本地 file 地址打开通过；图片可显示，样例灯箱可操作。
- 桌面/手机截图已人工查看：[桌面总览](../deliverables/qa-contact-1440.jpg)、[手机总览](../deliverables/qa-contact-390.jpg)。手机验收指浏览器视口模拟，不表示已在实体手机或其他浏览器逐一测试。
- 设计扫描使用降级的正则模式，不能独立证明视觉质量；其系统字体和灯箱初始化警告经实际页面检查确认属于预期实现。没有为扫描安装额外依赖。

## 独立站发布

- 私有 Git 仓库已同步发布前提交 `6f376e8`；新 Pages 项目为 `hylpro-case-library-visual`，完整内容部署 `7a90d360-74d7-4864-a5c5-da18bc113d90` 状态为 `success`，自定义域名状态为 `active`。
- 新站 Access 沿用原站当前有效策略的六个互异邮箱，逐项一致；仅一个 Allow 策略，没有其他规则，使用 One-time PIN 和 8 小时会话。
- 自定义域名、Pages 默认域名及通配预览域名在真实内容上传前已受保护。上线后四类域名的首页、项目页和代表图片共 12 项匿名访问均进入 Access。
- 使用用户本人邮箱登录实测首页和七案交互；47 个可服务文件 SHA-256 与本地一致，39 张图片实际加载、解码通过，无横向溢出。六邮箱配置已核对，但未逐个账号登录测试。
- 可选 analytics beacon 被现有 CSP 阻止，不影响功能；未放宽 CSP，也未修改整个 zone 设置。
- 原站 `hylpro-library` / `library.hylpro.com` 保留，原部署未改变；旧 Access 应用、Pages 项目和 DNS 的 JSON 摘要前后完全一致。
- 用户修复网络后继续发布，始终使用原 Tokyo2 出口，未切换路由。详细状态见 [独立站发布状态](deployment-status.md)，线上证据见 [Cloudflare 发布验收记录](cloudflare-deployment-qa.json)。

## 交付与边界

正式入口仍为 `C:/Users/HYL/Documents/Codex/Projects/019-城乡案例库/hylpro-case-library-visual`，当前聊天目录是该仓库的联接。源码按本地修改、验证、提交、推送流程维护，仓库仍为私有。

新图阵站和原案例库是两个独立站点。后续只更新 `hylpro-case-library-visual` Pages 项目，不修改原案例库；保持 Git 私有属性及经核实的六邮箱访问范围。文档不记录邮箱明文、验证码或 Cookie。

继续修改时：正文/标签改 `research/case-copy-draft.json`；入口改 `research/build_home.py` 和 `research/templates/home.*`；项目页改 `research/build_demo.py` 和 `research/templates/project.*`；然后运行生成与必要验证，提交并推送 Git，重新生成发布包及 CSP 哈希后更新独立 Pages 站点。
