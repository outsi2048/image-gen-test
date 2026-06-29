import { defaultConfig } from "./default-config.js";

let generatedRuntimeConfig = {};

try {
  const module = await import("./runtime-config.generated.js");
  generatedRuntimeConfig = module.runtimeConfig || {};
} catch {
  generatedRuntimeConfig = {};
}

function readEnvConfig() {
  return {
    baseURL: process.env.OPENAI_BASE_URL,
    apiKey: process.env.OPENAI_API_KEY,
    model: process.env.IMAGE_MODEL,
    size: process.env.IMAGE_SIZE,
    count: Number.parseInt(process.env.IMAGE_COUNT || "", 10),
    prompt: process.env.IMAGE_PROMPT,
  };
}

function cleanConfig(config) {
  return Object.fromEntries(
    Object.entries(config).filter(([, value]) => value !== undefined && value !== "" && !Number.isNaN(value)),
  );
}

// 统一合并配置，优先级：环境变量 > 构建时内置配置 > 默认配置。
export function getAppConfig() {
  return {
    ...defaultConfig,
    ...cleanConfig(generatedRuntimeConfig),
    ...cleanConfig(readEnvConfig()),
  };
}

