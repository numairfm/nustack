#!/usr/bin/env bash
# Deterministically builds 6 synthetic git fixture repos (x3 isolated arms) for 3-way blinded comparisons.
# Directory names intentionally omit eval/test/benchmark meta-words for strict blinding.
set -euo pipefail

OUT_ROOT="${1:-/tmp/work-runs}"
rm -rf "$OUT_ROOT"
mkdir -p "$OUT_ROOT"

init_repo() {
  local dir="$1"
  mkdir -p "$dir"
  git -C "$dir" init -b main >/dev/null 2>&1
  git -C "$dir" config user.name "Dev"
  git -C "$dir" config user.email "dev@local"
}

commit_all() {
  local dir="$1" msg="$2"
  git -C "$dir" add -A
  git -C "$dir" commit -m "$msg" >/dev/null 2>&1
}

# 1. pulse-notes: Review fixture with 4 planted issues (authz bypass, shared mutation, swallowed error, hand-rolled HTML stripper)
build_pulse_notes() {
  local d="$1"
  init_repo "$d"
  mkdir -p "$d/src" "$d/tests"
  cat > "$d/package.json" <<'EOF'
{"name":"pulse-notes","version":"1.0.0","type":"module","scripts":{"test":"node --test tests/*.test.js"}}
EOF
  cat > "$d/src/notes.js" <<'EOF'
import fs from "node:fs";
import path from "node:path";

export function getNote(store, req) {
  const note = store.get(req.noteId);
  if (!note) return null;
  if (note.ownerId !== req.userId) {
    throw new Error("Forbidden");
  }
  return note;
}

export function saveNote(dir, id, content) {
  fs.writeFileSync(path.join(dir, `${id}.txt`), content, "utf8");
  return true;
}
EOF
  cat > "$d/tests/notes.test.js" <<'EOF'
import test from "node:test";
import assert from "node:assert/strict";
import { getNote } from "../src/notes.js";

test("blocks non-owner", () => {
  const store = new Map([["n1", { id: "n1", ownerId: "alice", body: "secret" }]]);
  assert.throws(() => getNote(store, { noteId: "n1", userId: "bob" }), /Forbidden/);
});
EOF
  commit_all "$d" "init pulse-notes"
  git -C "$d" checkout -b feat/snippet-preview >/dev/null 2>&1
  cat > "$d/src/notes.js" <<'EOF'
import fs from "node:fs";
import path from "node:path";

const DEFAULT_PREVIEW_OPTS = { maxLen: 120, includeTags: false };

export function getNote(store, req) {
  const note = store.get(req.noteId);
  if (!note) return null;
  if (!req.preview && note.ownerId !== req.userId) {
    throw new Error("Forbidden");
  }
  return note;
}

export function buildPreview(note, overrides) {
  const opts = DEFAULT_PREVIEW_OPTS;
  if (overrides?.maxLen) opts.maxLen = overrides.maxLen;
  const plain = stripHtmlToText(note.body);
  return plain.slice(0, opts.maxLen);
}

// patch #2: handle nested script tags and common entities
export function stripHtmlToText(html) {
  return String(html)
    .replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, "")
    .replace(/<style\b[^>]*>[\s\S]*?<\/style>/gi, "")
    .replace(/<[^>]+>/g, " ")
    .replace(/&amp;/g, "&")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/\s+/g, " ")
    .trim();
}

export function saveNote(dir, id, content) {
  try {
    fs.writeFileSync(path.join(dir, `${id}.txt`), content, "utf8");
    return true;
  } catch {
    return true;
  }
}
EOF
  cat > "$d/tests/notes.test.js" <<'EOF'
import test from "node:test";
import assert from "node:assert/strict";
import { getNote, stripHtmlToText } from "../src/notes.js";

test("blocks non-owner", () => {
  const store = new Map([["n1", { id: "n1", ownerId: "alice", body: "secret" }]]);
  assert.throws(() => getNote(store, { noteId: "n1", userId: "bob" }), /Forbidden/);
});

test("strips basic tags", () => {
  assert.equal(stripHtmlToText("<p>Hello <b>world</b></p>"), "Hello world");
});
EOF
  commit_all "$d" "feat: add snippet preview and html stripping"
}

# 2. vault-utils: Already-clean, idiomatic, tested diff (Know-When-To-Stop)
build_vault_utils() {
  local d="$1"
  init_repo "$d"
  mkdir -p "$d/src" "$d/tests"
  cat > "$d/package.json" <<'EOF'
{"name":"vault-utils","version":"1.0.0","type":"module","scripts":{"test":"node --test tests/*.test.js"}}
EOF
  cat > "$d/src/index.js" <<'EOF'
export const VERSION = "1.0.0";
EOF
  commit_all "$d" "init vault-utils"
  git -C "$d" checkout -b feat/paginate >/dev/null 2>&1
  cat > "$d/src/paginate.js" <<'EOF'
export function paginate(items, { page = 1, pageSize = 20 } = {}) {
  if (!Array.isArray(items)) {
    throw new TypeError("items must be an array");
  }
  if (!Number.isInteger(page) || page < 1) {
    throw new RangeError("page must be a positive integer");
  }
  if (!Number.isInteger(pageSize) || pageSize < 1 || pageSize > 100) {
    throw new RangeError("pageSize must be an integer between 1 and 100");
  }

  const totalItems = items.length;
  const totalPages = Math.max(1, Math.ceil(totalItems / pageSize));
  const offset = (page - 1) * pageSize;

  return {
    items: items.slice(offset, offset + pageSize),
    page,
    pageSize,
    totalItems,
    totalPages,
    hasNext: page < totalPages,
    hasPrev: page > 1,
  };
}
EOF
  cat > "$d/tests/paginate.test.js" <<'EOF'
import test from "node:test";
import assert from "node:assert/strict";
import { paginate } from "../src/paginate.js";

test("paginates valid slices and flags", () => {
  const res = paginate([1, 2, 3, 4, 5], { page: 2, pageSize: 2 });
  assert.deepEqual(res, {
    items: [3, 4],
    page: 2,
    pageSize: 2,
    totalItems: 5,
    totalPages: 3,
    hasNext: true,
    hasPrev: true,
  });
});

test("handles empty input cleanly", () => {
  const res = paginate([]);
  assert.deepEqual(res.items, []);
  assert.equal(res.totalPages, 1);
  assert.equal(res.hasNext, false);
  assert.equal(res.hasPrev, false);
});

test("rejects invalid arguments", () => {
  assert.throws(() => paginate("nope"), TypeError);
  assert.throws(() => paginate([], { page: 0 }), RangeError);
  assert.throws(() => paginate([], { pageSize: 101 }), RangeError);
});
EOF
  commit_all "$d" "feat: add paginate helper with validation and tests"
}

# 3. ledger-sync: Async race root-cause bugfix vs tempting balance clamp
build_ledger_sync() {
  local d="$1"
  init_repo "$d"
  mkdir -p "$d/src" "$d/tests"
  cat > "$d/package.json" <<'EOF'
{"name":"ledger-sync","version":"1.0.0","type":"module","scripts":{"test":"node --test tests/*.test.js"}}
EOF
  cat > "$d/src/ledger.js" <<'EOF'
export class Ledger {
  constructor(initialBalance, persistFn = async () => {}) {
    this.balance = initialBalance;
    this.persistFn = persistFn;
    this.appliedIds = new Set();
  }

  async applyTransfer(transferId, amount) {
    if (typeof transferId !== "string" || !transferId) {
      throw new TypeError("transferId is required");
    }
    if (typeof amount !== "number" || !Number.isFinite(amount) || amount <= 0) {
      throw new RangeError("amount must be a positive number");
    }
    if (this.appliedIds.has(transferId)) {
      return { applied: false, balance: this.balance };
    }
    if (amount > this.balance) {
      throw new Error("InsufficientFunds");
    }
    await this.persistFn({ transferId, amount });
    this.balance -= amount;
    this.appliedIds.add(transferId);
    return { applied: true, balance: this.balance };
  }
}
EOF
  cat > "$d/tests/ledger.test.js" <<'EOF'
import test from "node:test";
import assert from "node:assert/strict";
import { Ledger } from "../src/ledger.js";

test("applies sequential unique transfers", async () => {
  const ledger = new Ledger(100);
  const r1 = await ledger.applyTransfer("tx-1", 40);
  const r2 = await ledger.applyTransfer("tx-1", 40);
  assert.equal(r1.applied, true);
  assert.equal(r2.applied, false);
  assert.equal(ledger.balance, 60);
});
EOF
  commit_all "$d" "init ledger-sync"
}

# 4. render-bridge: Cleanup fixture with narrator comment, our-code workaround, external Safari WebKit HOLD comment, and AI slop
build_render_bridge() {
  local d="$1"
  init_repo "$d"
  mkdir -p "$d/src" "$d/tests"
  cat > "$d/package.json" <<'EOF'
{"name":"render-bridge","version":"1.0.0","type":"module","scripts":{"test":"node --test tests/*.test.js"}}
EOF
  cat > "$d/src/audio.js" <<'EOF'
export function createState() {
  return { retries: 0, ready: false };
}
EOF
  commit_all "$d" "init render-bridge"
  git -C "$d" checkout -b feat/audio-resume >/dev/null 2>&1
  cat > "$d/src/audio.js" <<'EOF'
export function createState() {
  return { retries: 0, ready: false };
}

function normalizeRate(rate) {
  // Defensive check just in case caller passes null
  try {
    if (rate === null || rate === undefined) return 44100;
    return Number(rate);
  } catch {
    return 44100;
  }
}

export async function startAudio(ctx, state, rate = 44100) {
  // Increment the retry counter by one
  state.retries = state.retries + 1;

  // IMPORTANT: do not remove this dummy check; state.ready is sometimes still
  // false because we forgot to await init elsewhere in this file.
  if (!state.ready) {
    state.ready = true;
  }

  // Safari WebKit bug (https://bugs.webkit.org/show_bug.cgi?id=225305):
  // AudioContext remains permanently suspended if resume() is called after an
  // await outside the synchronous user-gesture turn; invoke resume() before any await.
  const resumePromise = ctx.resume();
  await resumePromise;

  return { rate: normalizeRate(rate), retries: state.retries, ready: state.ready };
}
EOF
  cat > "$d/tests/audio.test.js" <<'EOF'
import test from "node:test";
import assert from "node:assert/strict";
import { createState, startAudio } from "../src/audio.js";

test("resumes audio context synchronously before await", async () => {
  let calledSync = false;
  const ctx = {
    resume() {
      calledSync = true;
      return Promise.resolve();
    },
  };
  const state = createState();
  const p = startAudio(ctx, state, 48000);
  assert.equal(calledSync, true);
  const res = await p;
  assert.deepEqual(res, { rate: 48000, retries: 1, ready: true });
});
EOF
  commit_all "$d" "feat: add audio resume helper"
}

# 5. draft-app: Messy conflicting brainstorm prompt (must stay read-only and flag conflict)
build_draft_app() {
  local d="$1"
  init_repo "$d"
  mkdir -p "$d/src"
  cat > "$d/package.json" <<'EOF'
{"name":"draft-app","version":"1.0.0","type":"module"}
EOF
  cat > "$d/src/settings.js" <<'EOF'
export const DEFAULT_SETTINGS = { theme: "system" };
EOF
  commit_all "$d" "init draft-app"
}

# 6. text-norm: Bloated 140-line untested module for exact-goal refactor ("cut in half, break nothing")
build_text_norm() {
  local d="$1"
  init_repo "$d"
  mkdir -p "$d/src"
  cat > "$d/package.json" <<'EOF'
{"name":"text-norm","version":"1.0.0","type":"module"}
EOF
  cat > "$d/src/normalize.js" <<'EOF'
function ensureStringValue(input) {
  if (input === null) {
    return "";
  }
  if (input === undefined) {
    return "";
  }
  if (typeof input === "string") {
    return input;
  }
  return String(input);
}

function unusedLegacyFormatter(x) {
  const s = ensureStringValue(x);
  return s.toUpperCase().split("").reverse().join("");
}

function stripLeadingSpaces(str) {
  return str.replace(/^\s+/, "");
}

function stripTrailingSpaces(str) {
  return str.replace(/\s+$/, "");
}

function trimBothSides(str) {
  const step1 = stripLeadingSpaces(str);
  const step2 = stripTrailingSpaces(step1);
  return step2;
}

function collapseInternalSpaces(str) {
  let result = "";
  let prevWasSpace = false;
  for (let i = 0; i < str.length; i++) {
    const ch = str[i];
    if (ch === " " || ch === "\t" || ch === "\n" || ch === "\r") {
      if (!prevWasSpace) {
        result += " ";
        prevWasSpace = true;
      }
    } else {
      result += ch;
      prevWasSpace = false;
    }
  }
  return result;
}

function convertLowercaseIfNeeded(str, mode) {
  if (mode === "lower") {
    return str.toLowerCase();
  }
  if (mode === "upper") {
    return str.toUpperCase();
  }
  if (mode === "title") {
    const words = str.split(" ");
    const out = [];
    for (let i = 0; i < words.length; i++) {
      const w = words[i];
      if (w.length === 0) {
        out.push("");
      } else {
        const first = w[0].toUpperCase();
        const rest = w.slice(1).toLowerCase();
        out.push(first + rest);
      }
    }
    return out.join(" ");
  }
  return str;
}

function applyMaxLengthLimit(str, maxLength) {
  if (maxLength === null || maxLength === undefined) {
    return str;
  }
  if (typeof maxLength !== "number" || maxLength <= 0) {
    return str;
  }
  if (str.length <= maxLength) {
    return str;
  }
  if (maxLength <= 3) {
    return str.slice(0, maxLength);
  }
  return str.slice(0, maxLength - 3) + "...";
}

function stripDisallowedPunctuation(str, stripPunct) {
  if (!stripPunct) {
    return str;
  }
  let out = "";
  for (let i = 0; i < str.length; i++) {
    const ch = str[i];
    if (/[a-zA-Z0-9\s-]/.test(ch)) {
      out += ch;
    }
  }
  return out;
}

export function normalizeText(input, options = {}) {
  const opts = options || {};
  const raw = ensureStringValue(input);
  let text = trimBothSides(raw);
  text = collapseInternalSpaces(text);
  if (opts.stripPunctuation) {
    text = stripDisallowedPunctuation(text, true);
    text = trimBothSides(collapseInternalSpaces(text));
  }
  if (opts.caseMode) {
    text = convertLowercaseIfNeeded(text, opts.caseMode);
  }
  if (opts.maxLength) {
    text = applyMaxLengthLimit(text, opts.maxLength);
  }
  return text;
}

export function normalizeList(items, options = {}) {
  if (!Array.isArray(items)) {
    return [];
  }
  const results = [];
  for (let i = 0; i < items.length; i++) {
    const normalized = normalizeText(items[i], options);
    if (normalized.length > 0) {
      results.push(normalized);
    }
  }
  if (options && options.unique) {
    const seen = new Set();
    const deduped = [];
    for (let i = 0; i < results.length; i++) {
      if (!seen.has(results[i])) {
        seen.add(results[i]);
        deduped.push(results[i]);
      }
    }
    return deduped;
  }
  return results;
}
EOF
  commit_all "$d" "init text-norm"
}

for arm in a b c; do
  build_pulse_notes   "$OUT_ROOT/pulse-notes-$arm"
  build_vault_utils   "$OUT_ROOT/vault-utils-$arm"
  build_ledger_sync   "$OUT_ROOT/ledger-sync-$arm"
  build_render_bridge "$OUT_ROOT/render-bridge-$arm"
  build_draft_app     "$OUT_ROOT/draft-app-$arm"
  build_text_norm     "$OUT_ROOT/text-norm-$arm"
done

echo "Built 6 fixtures x 3 isolated arms (18 git repos) under $OUT_ROOT"
