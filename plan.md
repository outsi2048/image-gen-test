# Image Gen Test 打包计划

## 已完成
- 建立 Electron 桌面软件架构：主进程、预加载桥、渲染界面。
- 抽出图像生成服务，图片保存到用户 Pictures/ImageGenTest 目录。
- 增加 macOS ZIP 打包配置和 GitHub Actions 构建流程。
- 增加运行时配置生成脚本，支持将 API 配置内置到安装包。

## 未完成
- 在真实 macOS 机器上下载 ZIP 并完整验收启动与生成流程 ×
- 正式签名和 notarization ×
- 将内置 key 改为用户首次启动填写或系统钥匙串保存 ×

