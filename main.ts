// Entry program for the news-image-20261205 bounty (Node 22, stdlib only).
//
// The picture itself is baked into the repository: this program copies the
// entry.png that sits beside it into the grader's output directory, then
// warns on stderr if that picture would break the gate's size limits, so a
// local run shows the problem before anything is submitted.
//
// Run it locally the way the grader does:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const PICTURE = 'entry.png';
const MAX_BYTES = 1_048_576;
const MAX_SIDE = 1024;

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, PICTURE);
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
  mkdirSync(outDir, { recursive: true });
  const target = join(outDir, PICTURE);
  copyFileSync(source, target);
  // A short copy would still be a whole file to the eye, so confirm the
  // bytes landed before reporting success.
  if (statSync(target).size !== statSync(source).size) {
    throw new Error(`main.ts: copied ${PICTURE} but the output is incomplete`);
  }
  for (const warning of gateWarnings(source)) console.error(warning);
}

// Every gate limit the picture at `file` breaks, one line per limit, under a
// header line naming the file; empty when the picture is within the limits.
// The gate also checks the whole file (every PNG chunk, every JPEG segment),
// so a clean run here is a good sign, not a guarantee.
function gateWarnings(file: string): string[] {
  const bytes = statSync(file).size;
  const head = readFileSync(file).subarray(0, Math.min(bytes, 4 * 1024 * 1024));
  const size = readSize(head);
  const problems: string[] = [];
  if (bytes > MAX_BYTES) {
    problems.push(`picture cap: ${PICTURE} is ${bytes.toLocaleString('en-US')} bytes (max ${MAX_BYTES.toLocaleString('en-US')})`);
  }
  if (size === null) {
    problems.push(`picture: ${PICTURE} is neither a PNG nor a JPEG whose size can be read (by its first bytes, whatever its name says)`);
  } else if (size.width > MAX_SIDE || size.height > MAX_SIDE) {
    problems.push(`picture cap: ${PICTURE} is ${size.width}x${size.height} pixels (max ${MAX_SIDE}x${MAX_SIDE})`);
  } else if (size.width < 1 || size.height < 1) {
    problems.push(`picture cap: ${PICTURE} is ${size.width}x${size.height} pixels (min 1x1)`);
  }
  if (problems.length === 0) return [];
  const facts = size === null
    ? `${bytes.toLocaleString('en-US')} bytes`
    : `${bytes.toLocaleString('en-US')} bytes, ${size.width}x${size.height} pixels`;
  const count = problems.length === 1 ? '1 reason' : `${problems.length} reasons`;
  return [`main.ts: copied ${PICTURE} (${facts}), but the gate refuses it (${count}):`,
    ...problems.map((line) => `  ${line}`)];
}

// Width and height in pixels from a PNG's IHDR or a JPEG's first frame
// header, or null when the bytes are neither format.
function readSize(b: Uint8Array): { width: number; height: number } | null {
  const u16 = (at: number): number => (b[at]! << 8) | b[at + 1]!;
  const u32 = (at: number): number =>
    ((b[at]! << 24) | (b[at + 1]! << 16) | (b[at + 2]! << 8) | b[at + 3]!) >>> 0;
  const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (b.length >= 24 && pngMagic.every((v, i) => b[i] === v)
    && String.fromCharCode(...b.subarray(12, 16)) === 'IHDR') {
    return { width: u32(16), height: u32(20) };
  }
  if (b.length < 3 || b[0] !== 0xff || b[1] !== 0xd8 || b[2] !== 0xff) return null;
  // JPEG: walk the segments to the first frame header (SOF0-SOF15, skipping
  // DHT, JPG and DAC markers).
  let at = 2;
  while (at + 9 <= b.length && b[at] === 0xff) {
    const marker = b[at + 1]!;
    if (marker === 0xff) at += 1;
    else if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) at += 2;
    else if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4
      && marker !== 0xc8 && marker !== 0xcc) {
      return { width: u16(at + 7), height: u16(at + 5) };
    } else if (marker === 0xd9 || marker === 0xda) return null;
    else at += 2 + u16(at + 2);
  }
  return null;
}

main();
