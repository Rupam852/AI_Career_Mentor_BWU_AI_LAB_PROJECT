const fs = require("fs");
const path = require("path");

const frontendDir = path.resolve(__dirname, "..");
const envPath = path.join(frontendDir, ".env");
const outPath = path.join(frontendDir, "config.js");

function parseEnvFile(filePath) {
  const result = {};
  if (!fs.existsSync(filePath)) return result;
  const lines = fs.readFileSync(filePath, "utf8").split(/\r?\n/);
  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (!line || line.startsWith("#")) continue;
    const eqIndex = line.indexOf("=");
    if (eqIndex === -1) continue;
    const key = line.slice(0, eqIndex).trim();
    let val = line.slice(eqIndex + 1).trim();
    if ((val.startsWith('"') && val.endsWith('"')) || (val.startsWith("'") && val.endsWith("'"))) {
      val = val.slice(1, -1);
    }
    result[key] = val;
  }
  return result;
}

const fileEnv = parseEnvFile(envPath);
const backendUrl = (process.env.BACKEND_URL || fileEnv.BACKEND_URL || "").trim().replace(/\/+$/, "");
const localBackendUrl = (process.env.LOCAL_BACKEND_URL || fileEnv.LOCAL_BACKEND_URL || "http://localhost:8000").trim().replace(/\/+$/, "");

const content = `// Auto-generated at build time. Do not commit this file.
window.APP_CONFIG = {
  BACKEND_URL: ${JSON.stringify(backendUrl)},
  LOCAL_BACKEND_URL: ${JSON.stringify(localBackendUrl)}
};
`;

fs.writeFileSync(outPath, content, "utf8");
console.log(`Generated frontend/config.js (BACKEND_URL=${backendUrl ? "[configured]" : "[empty]"})`);
