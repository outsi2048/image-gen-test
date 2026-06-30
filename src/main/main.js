import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import { getAppConfig } from "./config.js";
import { ImageGenerator } from "./image-generator.js";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const require = createRequire(import.meta.url);
const { app, BrowserWindow, ipcMain, shell } = require("electron");

let mainWindow;
let generator;

function createMainWindow() {
  mainWindow = new BrowserWindow({
    width: 980,
    height: 720,
    minWidth: 760,
    minHeight: 560,
    title: "Image Gen Test",
    backgroundColor: "#f6f2ea",
    webPreferences: {
      preload: path.join(__dirname, "preload.cjs"),
      contextIsolation: true,
      nodeIntegration: false,
    },
  });

  mainWindow.loadFile(path.join(__dirname, "..", "renderer", "index.html"));
}

function registerIpcHandlers() {
  ipcMain.handle("app:get-defaults", () => {
    const config = getAppConfig();
    return {
      model: config.model,
      size: config.size,
      count: new ImageGenerator(config).normalizeCount(Number.parseInt(config.count, 10)),
    };
  });

  ipcMain.handle("image:generate", async (_event, payload) => generator.generate(payload));
  ipcMain.handle("app:open-output-dir", async () => shell.openPath(generator.outputDir));
}

app.whenReady().then(() => {
  generator = new ImageGenerator(getAppConfig());
  registerIpcHandlers();
  createMainWindow();

  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) createMainWindow();
  });
});

app.on("window-all-closed", () => {
  mainWindow = null;
  if (process.platform !== "darwin") app.quit();
});
