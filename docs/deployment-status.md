# 独立图阵站发布状态

更新于2026-11-06。

独立图阵站已上线：[visual-library.hylpro.com](https://visual-library.hylpro.com)。与原案例库 [library.hylpro.com](https://library.hylpro.com) 并存，访问范围沿用原站当前配置中的六个邮箱。

## 2026-11-06 品牌名称更新

- 首页、八个案例页及独立样例的左上角品牌统一为“城市设计小组案例库”，页脚和页面标题同步。首页主标题“城乡案例库”、案例内容及布局保留。
- 源码提交 `6f55a60` 已推送，生产部署 `c9115f39-706a-480d-8fb7-caaaa78a87e9` 于北京时间17:07创建并返回 `success`。
- ZIP SHA-256：`222a766f98a5e0197edac3c930179d39d26c6f88d69e0561dc94d66646521b99`。Access策略摘要与上一版完全一致。
- 首页及详情页在1440、390、320像素宽度下无品牌遮挡、无横向溢出。登录后，线上55个可服务文件SHA-256全部与本地一致，9个线上页面品牌文本均已更新。
- 昆山之链的线上搜索、7图加载、灯箱打开/下一张/Esc关闭及手机无横向溢出检查通过，补足上一轮未完成的登录后复核。证据见 [品牌更新验收](brand-rename-qa.json)。

## 2026-11-06 昆山之链增补

- 新增第八案“昆山之链”：四段正文、六项特色、七张原文配图。全站八案、32段正文、48项特色、46张图片。
- 内容源码提交 `47b3afb2b6469c6e268eebba7c8c003da6b6f9c8` 已推送至私有仓库 `main`，本地与远端一致。
- 56文件发布包已完成上传，生产部署 `8da83a9e-85bc-4dc2-ab09-4c10e00bfc17` 于北京时间2026-11-06 16:54创建，后台返回 `success`；自定义域名保持 `active`。
- 发布ZIP SHA-256：`d85aa579bdc28ba31efa9df9383d225f7c020cc96df209d2b76534fb6b7e26fb`。
- 原六邮箱单一Allow策略摘要前后完全一致。自定义域名、Pages默认域名、新部署域名和main分支域名的首页、新案例页、代表图片共12项匿名请求均返回302 Access。
- 原 `hylpro-library` 项目摘要前后完全一致，未部署或修改原站。
- 本地静态、桌面和手机交互检查通过。用户已完成站点登录，但随后共享浏览器检查通道被其他会话的不确定超时阻塞；原生界面复核又因不能可靠识别当前浏览器网址而终止。因此本轮不声称已完成登录后的线上文件逐项比对或交互验收。
- 证据：[新增内容与本地验收](kunshan-chain-update.md)、[Cloudflare发布记录](cloudflare-kunshan-chain-qa.json)。

## 2026-10-23 六标签更新

- 源码提交 `13523f3` 已推送到私有仓库 `main`；七案各六项特色、六色卡片及关键词强调已上线。
- 新生产部署：`fa1ebd12-a34a-4da1-836d-8d6a5642c04c`，状态 `success`；独立自定义域名状态 `active`。
- 发布包仍为48文件；ZIP SHA-256：`cb20604f208aa38f9d61b3889aa5078e0769748b11ddebdd5a4c78dd4b1975e1`。
- 线上47个可服务文件的SHA-256逐项匹配；首页第六标签搜索、七案六卡/六色/12处强调、定位、深入阅读、39张图片加载及代表灯箱交互通过，无页面脚本异常。
- 原先六邮箱白名单逐项一致；只有一个Allow策略。四类域名的首页、项目页及图片共12项匿名请求均被Access拦截；本人登录后额外空Cookie请求也仍返回302。
- 原库Pages项目、Access应用和策略摘要前后完全一致，旧部署仍为 `8eca0712-60c1-4537-8664-23c9923c8fcd`。本轮不改原库、DNS或网络出口。
- 本轮证据：[Cloudflare六标签发布验收](cloudflare-six-tag-qa.json)、[内容与视觉验收](six-tag-update.md)。

以下为2026-10-22首次发布记录，保留原部署信息供追溯。

## 首次发布结果

- 网页源码与发布准备已提交至私有仓库 `aaa1112-hyl/hylpro-case-library-visual` 的 `main`；发布前提交 `6f376e8` 已核实与远端一致。
- 新 Pages 项目：`hylpro-case-library-visual`，项目 ID 为 `473d9334-2d22-4cc3-b7c8-711ac4977efa`。
- 完整内容部署：`7a90d360-74d7-4864-a5c5-da18bc113d90`，状态为 `success`；自定义域名 `visual-library.hylpro.com` 状态为 `active`。
- 最小静态包已生成：8 个 HTML、39 张图片及 `_headers`，共 48 个文件。生成方法见 [release-package.md](release-package.md)。
- 发布包链接、图片摘要、ZIP 内容与根目录结构检查通过；ZIP SHA-256 为 `b2bd93738671edd3e5eb817c96ef4a3553364d0bfb0bba7e4af68dd9b2198bf5`。

## 访问权限与线上验收

- 从原站当前有效 Access 策略直接取得六邮箱名单，新站的六个互异 email 规则逐项一致；新站只有一个 Allow 策略，没有其他规则扩大访问范围。文档不保存邮箱明文。
- 新 Access 应用 ID：`12ffa677-a2d3-42e6-a873-6b186de6331b`；采用 One-time PIN，会话时长 8 小时。
- 保护范围包含 `visual-library.hylpro.com`、`hylpro-case-library-visual.pages.dev` 与 `*.hylpro-case-library-visual.pages.dev`。
- 上传真实内容前，三个入口的匿名访问均已返回 302 并进入 Access。上线后对自定义域名、Pages 默认域名、部署域名和 main 分支域名各测试首页、项目页、代表图片，共 12 项匿名请求，全部返回 302 Access，未取得网站内容。
- 使用用户本人邮箱完成 OTP 登录，验证首页和七案的灯箱导航与关闭；47 个可服务文件的 SHA-256 均与本地一致，39 张图片实际滚动加载、解码全部通过，没有横向溢出。`_headers` 为平台配置文件，不计入 47 个可服务文件。
- 登录实测仅覆盖用户本人邮箱；六邮箱访问范围已核对配置，不表示六个账号均已分别登录测试。
- Cloudflare 自动注入的可选 analytics beacon 被现有 CSP 阻止，不影响页面功能；未放宽 CSP，也未修改整个 zone 的设置。
- 线上证据见 [Cloudflare 发布验收记录](cloudflare-deployment-qa.json)。本地响应头与交互检查另见 [发布包浏览器记录](release-browser-qa.json)。

## 原库保护与后续维护

原站继续使用 `hylpro-library` 项目和 `library.hylpro.com`，原部署 `8eca0712-60c1-4537-8664-23c9923c8fcd` 保留。旧 Access 应用、旧 Pages 项目和 DNS 的 JSON 摘要在本轮前后完全一致，原库未被覆盖。

此前连接中断由用户修复网络后恢复；本轮始终保留原 Tokyo2 出口，没有切换路由。

后续继续在本地修改、完成必要验证、提交并推送 Git，再更新独立的 `hylpro-case-library-visual` Pages 项目。页面变化后须重新生成发布包及 CSP 哈希，并复核新站访问保护；不修改原案例库。
