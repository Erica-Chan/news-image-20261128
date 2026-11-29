// Entry point for news-image-20261128: place the drawn broadsheet where
// make.fun grades it. Run with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "out";
if (!existsSync(source)) {
  throw new Error("entry.png is missing from the repository root");
}
mkdirSync(outDir, { recursive: true });
const target = join(outDir, "entry.png");
writeFileSync(target, readFileSync(source));
console.log("wrote", target);
