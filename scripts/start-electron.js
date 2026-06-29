import { spawn } from "node:child_process";
import path from "node:path";
import process from "node:process";

const electronBin = process.platform === "win32" ? "electron.cmd" : "electron";
const electronPath = path.resolve("node_modules", ".bin", electronBin);

const env = { ...process.env };
delete env.ELECTRON_RUN_AS_NODE;

// 部分自动化环境会设置 ELECTRON_RUN_AS_NODE，这里清除后再启动真正的 Electron。
const child = spawn(electronPath, ["."], {
  env,
  stdio: "inherit",
  shell: process.platform === "win32",
});

child.on("exit", (code) => {
  process.exitCode = code ?? 0;
});

