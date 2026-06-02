import { chromium } from "playwright";
import fs from "node:fs/promises";
import path from "node:path";

const root = path.resolve(import.meta.dirname, "..");
const outDir = path.join(root, "docs", "images");
const baseUrl = process.env.ARTIFACT_URL || "http://localhost:4187";

const shots = [
  { file: "cockpit.png", view: "Cockpit" },
  { file: "prd-studio.png", view: "PRD Studio" },
  { file: "experiments.png", view: "Experiments" },
];

await fs.mkdir(outDir, { recursive: true });

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 1100 }, deviceScaleFactor: 1 });
await page.goto(baseUrl, { waitUntil: "domcontentloaded" });
await page.waitForSelector(".view-root");

for (const shot of shots) {
  if (shot.view !== "Cockpit") {
    await page.getByRole("button", { name: shot.view }).click();
    await page.waitForTimeout(250);
  }
  await page.screenshot({ path: path.join(outDir, shot.file), fullPage: true });
}

await browser.close();
console.log(`Captured ${shots.length} screenshots to ${outDir}`);
