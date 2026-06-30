const promptInput = document.querySelector("#promptInput");
const sizeSelect = document.querySelector("#sizeSelect");
const countInput = document.querySelector("#countInput");
const generateBtn = document.querySelector("#generateBtn");
const openOutputBtn = document.querySelector("#openOutputBtn");
const statusText = document.querySelector("#statusText");
const fileList = document.querySelector("#fileList");
const fileCount = document.querySelector("#fileCount");

const generatedFiles = [];

function getImageGenApi() {
  if (!window.imageGen) {
    throw new Error("应用预加载脚本未加载，请安装最新版本后重试。");
  }

  return window.imageGen;
}

function setBusy(isBusy) {
  generateBtn.disabled = isBusy;
  generateBtn.textContent = isBusy ? "生成中..." : "生成图片";
}

function setStatus(message, type = "normal") {
  statusText.textContent = message;
  statusText.dataset.type = type;
}

function renderFileList() {
  fileList.innerHTML = "";
  fileCount.textContent = String(generatedFiles.length);

  for (const file of generatedFiles) {
    const item = document.createElement("li");
    item.textContent = file;
    fileList.appendChild(item);
  }
}

async function loadDefaults() {
  const defaults = await getImageGenApi().getDefaults();
  sizeSelect.value = defaults.size || "1024x1024";
  countInput.value = String(defaults.count || 1);
  setStatus(`模型：${defaults.model || "未配置"}`);
}

async function generateImage() {
  setBusy(true);
  setStatus("正在请求图像生成接口...");

  try {
    const result = await getImageGenApi().generate({
      prompt: promptInput.value,
      size: sizeSelect.value,
      count: countInput.value,
    });

    generatedFiles.unshift(...result.files);
    renderFileList();
    setStatus(`生成完成，已保存到：${result.outputDir}`, "success");
  } catch (error) {
    setStatus(error.message || "生成失败", "error");
  } finally {
    setBusy(false);
  }
}

generateBtn.addEventListener("click", generateImage);
openOutputBtn.addEventListener("click", () => getImageGenApi().openOutputDir());
loadDefaults().catch((error) => setStatus(error.message || "加载配置失败", "error"));
