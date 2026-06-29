import readline from "node:readline/promises";
import "dotenv/config";
import { getAppConfig } from "./src/main/config.js";
import { fallbackPrompt, ImageGenerator } from "./src/main/image-generator.js";

class PromptResolver {
  constructor(envPrompt, defaultPrompt) {
    this.envPrompt = envPrompt;
    this.defaultPrompt = defaultPrompt;
  }

  // 允许直接运行：npm run generate -- 美国总统吃苹果
  readCommandLinePrompt() {
    return process.argv.slice(2).join(" ").trim();
  }

  async readInteractivePrompt() {
    if (!process.stdin.isTTY) return "";

    const terminal = readline.createInterface({
      input: process.stdin,
      output: process.stdout,
    });

    try {
      return (await terminal.question("请输入图片提示词：")).trim();
    } finally {
      terminal.close();
    }
  }

  async resolve() {
    const commandLinePrompt = this.readCommandLinePrompt();
    if (commandLinePrompt) return commandLinePrompt;

    const interactivePrompt = await this.readInteractivePrompt();
    if (interactivePrompt) return interactivePrompt;

    return this.envPrompt || this.defaultPrompt;
  }
}

async function main() {
  const config = getAppConfig();
  const generator = new ImageGenerator(config);
  const prompt = await new PromptResolver(config.prompt, fallbackPrompt).resolve();

  console.log(`正在生成 ${generator.normalizeCount(Number.parseInt(config.count, 10))} 张图片...`);
  console.log(`模型：${config.model}`);
  console.log(`尺寸：${config.size}`);
  console.log(`提示词：${prompt}`);

  const result = await generator.generate({ prompt });

  console.log("生成完成：");
  for (const filePath of result.files) console.log(`- ${filePath}`);
}

main().catch((error) => {
  console.error("生成失败：");
  console.error(error.message);
  process.exitCode = 1;
});
