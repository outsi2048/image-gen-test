# Image Gen Test

这是一个 OpenAI 兼容图片生成接口的桌面封装项目。当前支持命令行生成、Electron 图形界面，以及通过 GitHub Actions 构建未签名的 macOS `.app.zip` 下载包。

## 本地使用

1. 安装依赖：

```bash
npm install
```

2. 复制并填写配置：

```bash
copy .env.example .env
```

`.env` 示例：

```env
OPENAI_BASE_URL=https://你的中转站地址/v1
OPENAI_API_KEY=你的中转站key
IMAGE_MODEL=gpt-image-2
IMAGE_SIZE=1024x1024
IMAGE_COUNT=1
IMAGE_PROMPT=
```

3. 命令行生成：

```bash
npm run generate -- 一张干净的蓝色方形图标，白色背景，没有文字
```

4. 启动桌面界面：

```bash
npm start
```

生成结果会保存到用户图片目录下的 `ImageGenTest` 文件夹。

如果只填写根地址，例如 `https://api.gpteamservices.com`，应用会自动补成 `/v1`。更推荐直接填写完整的 `https://api.gpteamservices.com/v1`。

## macOS ZIP 安装包

Windows 不能直接构建 macOS app。请使用 GitHub Actions 或真实 Mac 机器构建：

1. 在 GitHub 仓库设置 Secrets：
   - `OPENAI_BASE_URL`
   - `OPENAI_API_KEY`
2. 可选设置 Repository variables：
   - `IMAGE_MODEL`
   - `IMAGE_SIZE`
   - `IMAGE_COUNT`
3. 手动运行 `Build macOS ZIP` workflow，或推送 `v*` tag。
4. 在 workflow artifact 中下载 `Image-Gen-Test-macOS`。

产物是未签名 ZIP。macOS 首次打开可能需要在系统设置中允许该应用运行。

## 常用脚本

```bash
npm run prepare:config
npm run start
npm run dist:mac
```

`prepare:config` 会从 `.env` 或 CI 环境变量生成内置运行配置。生成文件不会提交到 Git，但会被打进最终软件包。
