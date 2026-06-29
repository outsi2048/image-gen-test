import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import OpenAI from "openai";

export const fallbackPrompt = [
  "A polished fantasy card game illustration of floating islands above clouds,",
  "ancient stone bridges, glowing magical crystals, warm cinematic light,",
  "high detail, game concept art, no text, no watermark",
].join(" ");

export class ImageGenerator {
  constructor(config) {
    this.config = config;
    this.outputDir = path.join(os.homedir(), "Pictures", "ImageGenTest");
  }

  normalizeCount(count) {
    if (!Number.isFinite(count) || count < 1) return 1;
    return Math.min(count, 2);
  }

  assertConfig() {
    const missing = [];
    if (!this.config.apiKey) missing.push("OPENAI_API_KEY");
    if (!this.config.baseURL) missing.push("OPENAI_BASE_URL");
    if (missing.length > 0) throw new Error(`缺少配置：${missing.join(", ")}`);
  }

  createClient() {
    return new OpenAI({
      apiKey: this.config.apiKey,
      baseURL: this.config.baseURL,
    });
  }

  async saveBase64Image(base64Image, index) {
    await fs.mkdir(this.outputDir, { recursive: true });
    const timestamp = new Date().toISOString().replace(/[:.]/g, "-");
    const filePath = path.join(this.outputDir, `image-${timestamp}-${index + 1}.png`);
    await fs.writeFile(filePath, Buffer.from(base64Image, "base64"));
    return filePath;
  }

  // 生成图片并保存到用户 Pictures 目录，避免安装目录只读导致失败。
  async generate(options = {}) {
    this.assertConfig();

    const prompt = (options.prompt || this.config.prompt || fallbackPrompt).trim();
    const size = options.size || this.config.size || "1024x1024";
    const count = this.normalizeCount(Number.parseInt(options.count || this.config.count, 10));
    const client = this.createClient();

    const result = await client.images.generate({
      model: this.config.model,
      prompt,
      size,
      n: count,
      response_format: "b64_json",
    });

    if (!Array.isArray(result.data) || result.data.length === 0) {
      throw new Error("接口没有返回图片数据。");
    }

    const files = [];
    for (const [index, item] of result.data.entries()) {
      if (!item.b64_json) throw new Error("接口没有返回 b64_json。请检查中转站兼容性。");
      files.push(await this.saveBase64Image(item.b64_json, index));
    }

    return { files, outputDir: this.outputDir };
  }
}

