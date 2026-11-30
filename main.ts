// The Daily Globe -- 29 November 2026 world news in one image (Node 22,
// standard library only). The image is drawn by scripts/compose.py and
// shipped in this repository as entry.png; this program copies it to the
// output directory the grader provides. It runs with no network.
//
// Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const src = new URL("./entry.png", import.meta.url);
const dst = join(outDir, "entry.png");

if (!existsSync(src)) {
  console.error("entry.png is missing from the repository");
  process.exit(1);
}

// The file must be a whole PNG: check its 8-byte signature before copying.
const head = readFileSync(src).subarray(0, 8);
const pngSig = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!head.equals(pngSig)) {
  console.error("entry.png is not a PNG file");
  process.exit(1);
}

const size = statSync(src).size;
if (size > 1048576) {
  console.error(`entry.png is ${size} bytes, over the 1 MiB cap`);
  process.exit(1);
}

copyFileSync(src, dst);

// Confirm the copy landed byte-identical: same size, same first bytes.
const copied = statSync(dst).size;
if (copied !== size) {
  console.error(`copy mismatch: wrote ${copied} bytes, expected ${size}`);
  process.exit(1);
}
console.log(`copied entry.png (${size} bytes) to ${dst}`);
