import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import fs from "fs";
const tl = JSON.parse(fs.readFileSync("src/timeline.json"));
const out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
const frac = parseFloat(process.argv[3] ?? "0.7");
const serveUrl = await bundle({ entryPoint: "src/index.ts" });
const opts = { serveUrl, id: process.env.COMP ?? "Cotard", browserExecutable: "/opt/pw-browsers/chromium" };
const composition = await selectComposition(opts);
let frames = tl.map((s) => s.start + Math.round(s.dur * frac));
frames.push(composition.durationInFrames - 60);
const only = process.argv[4] ? process.argv[4].split(",").map(Number) : null;
for (let i = 0; i < frames.length; i++) {
  if (only && !only.includes(i)) continue;
  await renderStill({ ...opts, composition, frame: frames[i], output: `${out}/s${String(i).padStart(2, "0")}.png`, scale: 0.5 });
}
console.log("done", frames.length);
