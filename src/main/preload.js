import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { contextBridge, ipcRenderer } = require("electron");

// 只暴露渲染层需要的 API，避免页面直接访问 Node 能力。
contextBridge.exposeInMainWorld("imageGen", {
  getDefaults: () => ipcRenderer.invoke("app:get-defaults"),
  generate: (payload) => ipcRenderer.invoke("image:generate", payload),
  openOutputDir: () => ipcRenderer.invoke("app:open-output-dir"),
});
