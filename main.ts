// Hand-in for "The World in One Day" — Sunday 6 December 2026.
//
// Checks the pre-built entry.png (a 1024x1024 PNG under 1 MiB) and
// hands it to the competition runner by copying it into the directory
// named by $MAKEFUN_OUTPUT_DIR, as entry.png with mode 0644.
//
// Node 22+, standard library only. No network access, no randomness,
// no timestamps: running it twice writes the same file twice.

import {
  chmodSync,
  copyFileSync,
  existsSync,
  mkdirSync,
  readFileSync,
  statSync,
} from "node:fs";
import { basename, dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1 << 20; // 1 MiB, the competition's image cap
const SIDE = 1024; // pixels per side, exactly

// The first 8 bytes of every PNG file.
const SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

function fail(reason: string): never {
  console.error(`hand-in failed: ${reason}`);
  process.exit(1);
}

// Reads width and height out of the PNG header (the IHDR chunk's
// first 8 payload bytes are width and height, big-endian uint32),
// rejecting anything that is not exactly a 1024x1024 PNG.
function pngSize(data: Buffer): { width: number; height: number } {
  if (data.length < 33) {
    fail("entry.png is shorter than a PNG header (33 bytes)");
  }
  for (let i = 0; i < SIGNATURE.length; i += 1) {
    if (data[i] !== SIGNATURE[i]) {
      fail("entry.png does not begin with the PNG signature");
    }
  }
  const width = data.readUInt32BE(16);
  const height = data.readUInt32BE(20);
  if (width !== SIDE || height !== SIDE) {
    fail(
      `entry.png is ${width}x${height}; the competition wants exactly ` +
        `${SIDE}x${SIDE}`,
    );
  }
  return { width, height };
}

function main(): void {
  const outputDir = process.env.MAKEFUN_OUTPUT_DIR;
  if (!outputDir) {
    fail("MAKEFUN_OUTPUT_DIR is not set");
  }

  const here = dirname(fileURLToPath(import.meta.url));
  const source = resolve(here, "entry.png");
  if (!existsSync(source)) {
    fail(`no entry.png next to ${basename(here)}`);
  }

  let data: Buffer;
  try {
    data = readFileSync(source);
  } catch (error) {
    fail(`cannot read ${source}: ${(error as Error).message}`);
  }
  if (data.length > MAX_BYTES) {
    fail(`entry.png is ${data.length} bytes, over the 1 MiB limit`);
  }
  const { width, height } = pngSize(data);

  const targetDir = resolve(outputDir);
  mkdirSync(targetDir, { recursive: true });
  const target = join(targetDir, "entry.png");
  copyFileSync(source, target);
  chmodSync(target, 0o644);

  const written = statSync(target);
  if (written.size !== data.length) {
    fail(`copied ${written.size} bytes, expected ${data.length}`);
  }
  console.log(
    `ok: entry.png ${width}x${height}, ${written.size} bytes -> ${target}`,
  );
}

main();
