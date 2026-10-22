# 独立图阵站发布状态

更新于 2026-10-22。

独立图阵站已上线：[visual-library.hylpro.com](https://visual-library.hylpro.com)。与原案例库 [library.hylpro.com](https://library.hylpro.com) 并存，访问范围沿用原站当前配置中的六个邮箱。

## 发布结果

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
