# 图阵版最小静态发布包

运行 `python scripts/build_release.py`。脚本仅使用 Python 标准库，从当前已生成的网页和 `research/selected-assets.json` 生成发布包，不重新生成或改写七案正文。

## 输出

- `release/site/`：Cloudflare Pages 直接上传目录。
- `release/hylpro-case-library-visual.zip`：等价上传压缩包；`index.html` 位于 ZIP 根层，没有外套目录。
- `release/manifest.json`：本地核对清单，含每个上传文件的相对路径、字节数和 SHA-256；此文件不进入上传目录和 ZIP。

发布包采用允许清单，仅包含首页、七个项目单页、选择清单中的 39 张图片及生成的 `_headers`。研究资料、文案源数据、文档、参考源码、截图、其他图片及 Git 元数据均不进入发布包。`release/` 已忽略，不提交生成副本。

脚本验证所有本地链接和锚点、图片来源清单哈希、引用图片数量、每个文件不超过 25 MiB、复制与 ZIP 内容一致，并确认打包前后 `case-copy-draft.json` 哈希一致。ZIP 文件顺序和时间固定，输入内容相同则结果相同。

## 响应头

全部路径使用 `Cache-Control: private, no-store, max-age=0`、`X-Robots-Tag: noindex, nofollow, noarchive, nosnippet`、`X-Content-Type-Options: nosniff`、`Referrer-Policy: same-origin` 及 `X-Frame-Options: DENY`。

CSP 默认拒绝资源，只允许当前 HTML 中经过 SHA-256 校验的内联脚本和样式；不允许 `unsafe-inline`、`unsafe-eval` 或事件处理器属性。图片允许同源与 data URI，同源连接和字体允许；对象、表单提交、基地址修改、嵌入框架和 Worker 禁用。脚本为全部网页收集允许哈希，并按浏览器 HTML 预处理规则统一换行后计算，页面字节本身保持不变。每次网页内容变化后必须重新打包，以同步哈希。

这些响应头不能替代身份验证。上线需要独立 Cloudflare Pages 项目，并在任何含实际内容的部署前，完成新站自定义域名、Pages 默认域名、预览域名的 Access 保护；沿用经核实的六邮箱访问范围。原 `hylpro-library` 项目及 `library.hylpro.com` 不属于此包的部署目标。

此脚本不调用外部服务、不使用凭据、不提交或推送 Git，也不部署网站。当前独立站点已完成实际 Cloudflare 配置和访问测试，见 [发布状态](deployment-status.md) 与 [线上验收记录](cloudflare-deployment-qa.json)。后续每次更新仍需上传发布包并核验，Git 推送不会自动部署。
