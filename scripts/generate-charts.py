#!/usr/bin/env python3
"""Generate warm, spacious 2x PNG charts for nustack using Varela Round & Cascadia Mono."""
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

FONT_SANS = "Varela Round"
FONT_MONO = "Cascadia Mono"

# User-selected palette & tasteful harmonic spins (zero generic blue/green or gradients)
PALE_SLATE = "#D5C5C8"
COOL_STEEL = "#9DA3A4"
TAUPE_GREY = "#604D53"
OLD_ROSE = "#DB7F8E"
SOFT_BLUSH = "#FFDBDA"

# Harmonic light-editorial spins derived strictly from the palette above
CANVAS = "#FAF5F5"       # airy warm paper (tinted Soft Blush / Pale Slate)
CARD = "#FFFFFF"         # crisp clean card surface
CARD_TINT = "#F7EFF0"    # gentle Pale Slate whisper
TRACK = "#EFE6E8"        # soft bar track
BORDER = "#E5D9DC"       # delicate Pale Slate hairline
BORDER_SOFT = "#EDE3E5"

INK = "#3D2F34"          # deep warm taupe for effortless legibility
INK_SOFT = "#604D53"     # exact Taupe Grey
INK_MUTED = "#8B7D82"    # warm muted taupe-steel
ROSE_DEEP = "#B65969"    # high-contrast Old Rose for labels/numbers
BLUSH_TAG = "#FFE6E5"    # gentle Soft Blush tint for callouts


def svg_doc(w: int, h: int, title: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{title}">\n'
        f'  <title>{title}</title>\n'
        f'  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="24" fill="{CANVAS}" stroke="{BORDER}" stroke-width="1.2"/>\n'
        f'{body}\n'
        f'</svg>\n'
    )


def gen_hero() -> str:
    w, h = 1040, 326
    # Subtle warm stationery accent ribbon on top right (no manufactured logo!)
    accent = f"""  <!-- Subtle editorial palette swatch strip top-right -->
  <g transform="translate({w - 196}, 46)">
    <rect x="0"   y="0" width="24" height="8" rx="4" fill="{PALE_SLATE}"/>
    <rect x="30"  y="0" width="24" height="8" rx="4" fill="{COOL_STEEL}"/>
    <rect x="60"  y="0" width="24" height="8" rx="4" fill="{TAUPE_GREY}"/>
    <rect x="90"  y="0" width="24" height="8" rx="4" fill="{OLD_ROSE}"/>
    <rect x="120" y="0" width="24" height="8" rx="4" fill="{SOFT_BLUSH}" stroke="{PALE_SLATE}" stroke-width="0.8"/>
  </g>"""

    # Clean spacious bottom stats row
    stats = [
        ("11", "focused skills", INK),
        ("-88.1%", "startup token tax", ROSE_DEEP),
        ("-54.7%", "skill context loaded", ROSE_DEEP),
        ("36 / 36", "trigger accuracy", INK_SOFT),
    ]
    col_w = (w - 112) / 4
    stat_parts = [f'  <line x1="56" y1="208" x2="{w-56}" y2="208" stroke="{BORDER}" stroke-width="1"/>']
    for i, (num, sub, col) in enumerate(stats):
        cx = 56 + i * col_w
        if i > 0:
            stat_parts.append(f'  <line x1="{cx - 22:.1f}" y1="226" x2="{cx - 22:.1f}" y2="282" stroke="{BORDER_SOFT}" stroke-width="1"/>')
        stat_parts.append(
            f'  <text x="{cx:.1f}" y="256" fill="{col}" font-family="{FONT_MONO}" font-size="26" font-weight="700">{num}</text>\n'
            f'  <text x="{cx:.1f}" y="280" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="13.5">{sub}</text>'
        )

    body = f"""{accent}
  <text x="56" y="106" fill="{INK}" font-family="{FONT_SANS}" font-size="52" letter-spacing="-1">nustack</text>

  <text x="56" y="148" fill="{INK_SOFT}" font-family="{FONT_SANS}" font-size="18">A lightweight skill set for coding agents.</text>
  <text x="56" y="176" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="14.5">Agent Skills format · Uses your active model · MIT License</text>

{chr(10).join(stat_parts)}"""
    return svg_doc(w, h, "nustack overview", body)


def gen_fixtures() -> str:
    w, h = 1040, 672
    pad = 52
    parts = [
        f'  <text x="{pad}" y="66" fill="{INK}" font-family="{FONT_SANS}" font-size="24">Workflow Benchmark</text>',
        f'  <text x="{pad}" y="94" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="14">6 fixture repos · 18 isolated runs · zero cross-contamination · 6/6 hidden oracles passed</text>',
        # Calm inline legend top right
        f'  <circle cx="746" cy="58" r="5.5" fill="{COOL_STEEL}"/>',
        f'  <text x="759" y="63" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="13">bare</text>',
        f'  <circle cx="818" cy="58" r="5.5" fill="{TAUPE_GREY}"/>',
        f'  <text x="831" y="63" fill="{INK_SOFT}" font-family="{FONT_SANS}" font-size="13">pstack</text>',
        f'  <circle cx="904" cy="58" r="5.5" fill="{OLD_ROSE}"/>',
        f'  <text x="917" y="63" fill="{INK}" font-family="{FONT_SANS}" font-size="13">nustack</text>',
    ]

    # Top row: 4 generous white cards
    metrics = [
        ("Skill files read", "-63.9%", [("bare", 0, "0"), ("pstack", 83, "83"), ("nustack", 30, "30")], 83),
        ("Skill bytes", "-54.7%", [("bare", 0, "0 KB"), ("pstack", 317.9, "318 KB"), ("nustack", 144.1, "144 KB")], 318),
        ("Total wall time", "-39.7%", [("bare", 451, "451 s"), ("pstack", 1912, "1,912 s"), ("nustack", 1153, "1,153 s")], 1912),
        ("Output tokens", "-37.1%", [("bare", 43.1, "43.1k"), ("pstack", 116.3, "116.3k"), ("nustack", 73.2, "73.2k")], 116.3),
    ]
    gap = 18
    cw = (w - 2 * pad - 3 * gap) / 4  # 220.5
    ch = 176
    y0 = 122
    bar_w_max = 70

    for i, (label, delta, rows, vmax) in enumerate(metrics):
        x = pad + i * (cw + gap)
        parts += [
            f'  <rect x="{x:.1f}" y="{y0}" width="{cw:.1f}" height="{ch}" rx="18" fill="{CARD}" stroke="{BORDER}"/>',
            f'  <text x="{x+20:.1f}" y="{y0+34}" fill="{INK}" font-family="{FONT_SANS}" font-size="13.5">{label}</text>',
            f'  <rect x="{x+cw-74:.1f}" y="{y0+18}" width="56" height="24" rx="12" fill="{BLUSH_TAG}"/>',
            f'  <text x="{x+cw-46:.1f}" y="{y0+34}" text-anchor="middle" fill="{ROSE_DEEP}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700">{delta}</text>',
        ]
        for j, (arm, val, vtxt) in enumerate(rows):
            ry = y0 + 68 + j * 34
            bw = 0 if val == 0 else max(6, round((val / vmax) * bar_w_max))
            fill = COOL_STEEL if arm == "bare" else (TAUPE_GREY if arm == "pstack" else OLD_ROSE)
            tcol = INK if arm == "nustack" else INK_MUTED
            parts += [
                f'  <text x="{x+20:.1f}" y="{ry+11}" fill="{tcol}" font-family="{FONT_MONO}" font-size="11">{arm}</text>',
                f'  <rect x="{x+76:.1f}" y="{ry+2}" width="{bar_w_max}" height="10" rx="5" fill="{TRACK}"/>',
            ]
            if bw > 0:
                parts.append(f'  <rect x="{x+76:.1f}" y="{ry+2}" width="{bw}" height="10" rx="5" fill="{fill}"/>')
            parts.append(f'  <text x="{x+cw-18:.1f}" y="{ry+11}" text-anchor="end" fill="{tcol}" font-family="{FONT_MONO}" font-size="11">{vtxt}</text>')

    # Bottom card: Spacious per-fixture speedup gap
    by = 324
    bh = 296
    parts += [
        f'  <rect x="{pad}" y="{by}" width="{w - 2*pad}" height="{bh}" rx="18" fill="{CARD}" stroke="{BORDER}"/>',
        f'  <text x="{pad+28}" y="{by+38}" fill="{INK}" font-family="{FONT_SANS}" font-size="16">Speedup by fixture: pstack vs. nustack</text>',
        f'  <text x="{w-pad-28}" y="{by+38}" text-anchor="end" fill="{INK_MUTED}" font-family="{FONT_MONO}" font-size="11.5">faster on 6 / 6 · seconds</text>',
    ]

    fixtures = [
        ("pulse-notes", "4 bugs + HTML parser trap", 228, 177),
        ("vault-utils", "clean diff · know when to stop", 105, 53),
        ("ledger-sync", "async race + concurrency gate", 467, 324),
        ("render-bridge", "cleanup + Safari HOLD safety", 588, 299),
        ("draft-app", "conflicting brief + disk bench", 278, 107),
        ("text-norm", "untested refactor (-61% LOC)", 246, 193),
    ]
    gx, gy, gw = 322, by + 72, 520
    vmax_f = 620

    for tick in [0, 150, 300, 450, 600]:
        tx = gx + round((tick / vmax_f) * gw)
        parts += [
            f'  <line x1="{tx}" y1="{gy-12}" x2="{tx}" y2="{by+bh-36}" stroke="{BORDER_SOFT}" stroke-dasharray="3,5"/>',
            f'  <text x="{tx}" y="{by+bh-16}" text-anchor="middle" fill="{COOL_STEEL}" font-family="{FONT_MONO}" font-size="11">{tick}s</text>',
        ]

    for idx, (fname, fdesc, ps_s, nu_s) in enumerate(fixtures):
        ry = gy + idx * 35
        pct = round((1 - nu_s / ps_s) * 100)
        nx = gx + round((nu_s / vmax_f) * gw)
        px = gx + round((ps_s / vmax_f) * gw)

        parts += [
            f'  <text x="{pad+28}" y="{ry+4}" fill="{INK}" font-family="{FONT_MONO}" font-size="12.5">{fname}</text>',
            f'  <text x="{pad+28}" y="{ry+19}" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="11">{fdesc}</text>',
            # Base rail
            f'  <rect x="{gx}" y="{ry+6}" width="{gw}" height="2" rx="1" fill="{TRACK}"/>',
            # Clean matte span in Pale Slate
            f'  <rect x="{nx}" y="{ry+4}" width="{max(6, px-nx)}" height="6" rx="3" fill="{PALE_SLATE}"/>',
            # nustack dot (Old Rose)
            f'  <circle cx="{nx}" cy="{ry+7}" r="6.5" fill="{OLD_ROSE}" stroke="{CARD}" stroke-width="2.2"/>',
            f'  <text x="{nx-12}" y="{ry+11}" text-anchor="end" fill="{ROSE_DEEP}" font-family="{FONT_MONO}" font-size="11.5">{nu_s}s</text>',
            # pstack dot (Taupe Grey)
            f'  <circle cx="{px}" cy="{ry+7}" r="6.5" fill="{TAUPE_GREY}" stroke="{CARD}" stroke-width="2.2"/>',
            f'  <text x="{px+12}" y="{ry+11}" fill="{INK_SOFT}" font-family="{FONT_MONO}" font-size="11.5">{ps_s}s</text>',
            # Right-aligned Blush delta pill
            f'  <rect x="{w-pad-82}" y="{ry-4}" width="54" height="22" rx="11" fill="{BLUSH_TAG}"/>',
            f'  <text x="{w-pad-55}" y="{ry+11}" text-anchor="middle" fill="{ROSE_DEEP}" font-family="{FONT_MONO}" font-size="11">-{pct}%</text>',
        ]

    return svg_doc(w, h, "Workflow benchmark comparing bare, pstack, and nustack across 6 fixtures", "\n".join(parts))


def gen_external() -> str:
    w, h = 1040, 520
    pad = 52
    parts = [
        f'  <text x="{pad}" y="66" fill="{INK}" font-family="{FONT_SANS}" font-size="24">Real-World Open-Source Benchmarks</text>',
        f'  <text x="{pad}" y="94" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="14">Zero self-authored fixtures · Post-cutoff upstream PRs · Held-out tests · 2 runtimes · pass@1</text>',
    ]

    gap = 20
    pw = (w - 2 * pad - 2 * gap) / 3  # 298.67
    ph = 318
    y0 = 122

    # --- Card 1: Startup Catalog Tax ---
    x1 = pad
    parts += [
        f'  <rect x="{x1:.1f}" y="{y0}" width="{pw:.1f}" height="{ph}" rx="18" fill="{CARD}" stroke="{BORDER}"/>',
        f'  <text x="{x1+24:.1f}" y="{y0+36}" fill="{INK}" font-family="{FONT_SANS}" font-size="16">Startup catalog tax</text>',
        f'  <text x="{x1+24:.1f}" y="{y0+57}" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="12">Extra Step-1 tokens on OpenCode (8 visible)</text>',
        f'  <rect x="{x1+24:.1f}" y="{y0+72}" width="184" height="26" rx="13" fill="{BLUSH_TAG}"/>',
        f'  <text x="{x1+116:.1f}" y="{y0+89}" text-anchor="middle" fill="{ROSE_DEEP}" font-family="{FONT_MONO}" font-size="11.5">8.4x lighter (-88.1%)</text>',
    ]
    for i, (arm, val, lbl, fill) in enumerate([
        ("skills-only", 691, "+691 tok · 8 skills", OLD_ROSE),
        ("with hook", 1076, "+1,076 tok · +hook", PALE_SLATE),
        ("pstack", 5802, "+5,802 tok · 70 skills", TAUPE_GREY),
    ]):
        ry = y0 + 128 + i * 54
        bw = max(10, round((val / 5802) * 250))
        tcol = INK if arm == "skills-only" else INK_MUTED
        parts += [
            f'  <text x="{x1+24:.1f}" y="{ry}" fill="{tcol}" font-family="{FONT_MONO}" font-size="12">{arm}</text>',
            f'  <text x="{x1+pw-24:.1f}" y="{ry}" text-anchor="end" fill="{tcol}" font-family="{FONT_MONO}" font-size="11">{lbl}</text>',
            f'  <rect x="{x1+24:.1f}" y="{ry+9}" width="250" height="12" rx="6" fill="{TRACK}"/>',
            f'  <rect x="{x1+24:.1f}" y="{ry+9}" width="{bw}" height="12" rx="6" fill="{fill}"/>',
        ]
    parts.append(f'  <text x="{x1+24:.1f}" y="{y0+ph-20}" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="11">Measured in isolated HOME vs. bare (5,003 tok)</text>')

    # --- Card 2: marked#4318 ---
    x2 = pad + pw + gap
    parts += [
        f'  <rect x="{x2:.1f}" y="{y0}" width="{pw:.1f}" height="{ph}" rx="18" fill="{CARD}" stroke="{BORDER}"/>',
        f'  <text x="{x2+24:.1f}" y="{y0+36}" fill="{INK}" font-family="{FONT_SANS}" font-size="16">markedjs/marked#4318</text>',
        f'  <text x="{x2+24:.1f}" y="{y0+57}" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="12">OpenCode deepseek-v4.1-flash · all PASS</text>',
        f'  <rect x="{x2+24:.1f}" y="{y0+72}" width="214" height="26" rx="13" fill="{BLUSH_TAG}"/>',
        f'  <text x="{x2+131:.1f}" y="{y0+89}" text-anchor="middle" fill="{ROSE_DEEP}" font-family="{FONT_MONO}" font-size="11.5">2.4x faster · -38% tokens</text>',
        f'  <text x="{x2+24:.1f}" y="{y0+122}" fill="{INK_SOFT}" font-family="{FONT_SANS}" font-size="12">Wall time</text>',
    ]
    for i, (arm, s, fill) in enumerate([("nustack", 110.8, OLD_ROSE), ("bare", 161.4, COOL_STEEL), ("pstack", 269.9, TAUPE_GREY)]):
        ry = y0 + 132 + i * 26
        bw = round((s / 270) * 142)
        tcol = INK if arm == "nustack" else INK_MUTED
        parts += [
            f'  <text x="{x2+24:.1f}" y="{ry+10}" fill="{tcol}" font-family="{FONT_MONO}" font-size="11">{arm}</text>',
            f'  <rect x="{x2+84:.1f}" y="{ry+1}" width="142" height="10" rx="5" fill="{TRACK}"/>',
            f'  <rect x="{x2+84:.1f}" y="{ry+1}" width="{bw}" height="10" rx="5" fill="{fill}"/>',
            f'  <text x="{x2+pw-24:.1f}" y="{ry+10}" text-anchor="end" fill="{tcol}" font-family="{FONT_MONO}" font-size="11">{s:.0f}s</text>',
        ]
    parts.append(f'  <text x="{x2+24:.1f}" y="{y0+222}" fill="{INK_SOFT}" font-family="{FONT_SANS}" font-size="12">Total input tokens</text>')
    for i, (arm, tk, fill) in enumerate([("nustack", 355.5, OLD_ROSE), ("pstack", 570.3, TAUPE_GREY), ("bare", 579.4, COOL_STEEL)]):
        ry = y0 + 232 + i * 26
        bw = round((tk / 580) * 142)
        tcol = INK if arm == "nustack" else INK_MUTED
        parts += [
            f'  <text x="{x2+24:.1f}" y="{ry+10}" fill="{tcol}" font-family="{FONT_MONO}" font-size="11">{arm}</text>',
            f'  <rect x="{x2+84:.1f}" y="{ry+1}" width="142" height="10" rx="5" fill="{TRACK}"/>',
            f'  <rect x="{x2+84:.1f}" y="{ry+1}" width="{bw}" height="10" rx="5" fill="{fill}"/>',
            f'  <text x="{x2+pw-24:.1f}" y="{ry+10}" text-anchor="end" fill="{tcol}" font-family="{FONT_MONO}" font-size="11">{tk:.0f}k</text>',
        ]

    # --- Card 3: hono#5730 ---
    x3 = pad + 2 * (pw + gap)
    parts += [
        f'  <rect x="{x3:.1f}" y="{y0}" width="{pw:.1f}" height="{ph}" rx="18" fill="{CARD}" stroke="{BORDER}"/>',
        f'  <text x="{x3+24:.1f}" y="{y0+36}" fill="{INK}" font-family="{FONT_SANS}" font-size="16">honojs/hono#5730</text>',
        f'  <text x="{x3+24:.1f}" y="{y0+57}" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="12">Antigravity Neon · Dec 10, 2026 TS bug</text>',
        f'  <rect x="{x3+24:.1f}" y="{y0+72}" width="176" height="26" rx="13" fill="{BLUSH_TAG}"/>',
        f'  <text x="{x3+112:.1f}" y="{y0+89}" text-anchor="middle" fill="{ROSE_DEEP}" font-family="{FONT_MONO}" font-size="11.5">6 / 8 upstream tests</text>',
    ]
    for i, (arm, got, tot, fill, note) in enumerate([
        ("nustack", 6, 8, OLD_ROSE, "matched UnsupportedPathError"),
        ("pstack", 2, 8, TAUPE_GREY, "stripped ^ instead of throwing"),
        ("bare", 2, 8, COOL_STEEL, "stripped ^ instead of throwing"),
    ]):
        ry = y0 + 128 + i * 54
        bw = round((got / tot) * 250)
        tcol = INK if arm == "nustack" else INK_MUTED
        parts += [
            f'  <text x="{x3+24:.1f}" y="{ry}" fill="{tcol}" font-family="{FONT_MONO}" font-size="12">{arm}</text>',
            f'  <text x="{x3+pw-24:.1f}" y="{ry}" text-anchor="end" fill="{tcol}" font-family="{FONT_MONO}" font-size="11.5">{got} / {tot}</text>',
            f'  <rect x="{x3+24:.1f}" y="{ry+8}" width="250" height="11" rx="5.5" fill="{TRACK}"/>',
            f'  <rect x="{x3+24:.1f}" y="{ry+8}" width="{bw}" height="11" rx="5.5" fill="{fill}"/>',
            f'  <text x="{x3+24:.1f}" y="{ry+33}" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="11">{note}</text>',
        ]
    parts.append(f'  <text x="{x3+24:.1f}" y="{y0+ph-20}" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="11">All 3 passed E2E Hono() default-router test</text>')

    # Calm editorial audit footnote
    parts += [
        f'  <rect x="{pad}" y="{h-58}" width="{w-2*pad}" height="34" rx="12" fill="{CARD_TINT}" stroke="{BORDER}"/>',
        f'  <text x="{pad+20}" y="{h-37}" fill="{INK_SOFT}" font-family="{FONT_SANS}" font-size="12">Audit note: SWE-bench axios__axios-6539 was excluded after raw-log inspection caught all 3 DeepSeek arms fetching axios@1.7.4 online.</text>',
    ]
    return svg_doc(w, h, "Real-world external benchmarks comparing bare, pstack, and nustack", "\n".join(parts))


def gen_models() -> str:
    w, h = 1040, 686
    pad = 52
    parts = [
        f'  <text x="{pad}" y="66" fill="{INK}" font-family="{FONT_SANS}" font-size="24">Muse Ember 1.1 &amp; v0.2 Benchmarks</text>',
        f'  <text x="{pad}" y="94" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="14">OpenCode muse-ember-1.1-free#max · 8 fixtures (16 isolated runs) · 100% hidden oracles passed · $0 cost</text>',
    ]

    gap = 20
    pw = (w - 2 * pad - 2 * gap) / 3  # 298.67
    ph = 248
    y0 = 120

    # --- Card 1: 6-Fixture Total Wall Time Across Models ---
    x1 = pad
    parts += [
        f'  <rect x="{x1:.1f}" y="{y0}" width="{pw:.1f}" height="{ph}" rx="18" fill="{CARD}" stroke="{BORDER}"/>',
        f'  <text x="{x1+24:.1f}" y="{y0+34}" fill="{INK}" font-family="{FONT_SANS}" font-size="15.5">6-fixture total wall time</text>',
        f'  <rect x="{x1+24:.1f}" y="{y0+48}" width="188" height="24" rx="12" fill="{BLUSH_TAG}"/>',
        f'  <text x="{x1+118:.1f}" y="{y0+64}" text-anchor="middle" fill="{ROSE_DEEP}" font-family="{FONT_MONO}" font-size="11">2.3x faster than Neon</text>',
    ]
    for i, (lbl, sec, fill, hi) in enumerate([
        ("Ember 1.1 (nustack v0.2)", 505.8, OLD_ROSE, True),
        ("Gemini Neon (nustack v0.1)", 1153.0, PALE_SLATE, False),
        ("Gemini Neon (pstack)", 1912.0, TAUPE_GREY, False),
    ]):
        ry = y0 + 102 + i * 48
        bw = round((sec / 1912.0) * 250)
        tcol = INK if hi else INK_MUTED
        parts += [
            f'  <text x="{x1+24:.1f}" y="{ry}" fill="{tcol}" font-family="{FONT_SANS}" font-size="11.5">{lbl}</text>',
            f'  <text x="{x1+pw-24:.1f}" y="{ry}" text-anchor="end" fill="{ROSE_DEEP if hi else INK_SOFT}" font-family="{FONT_MONO}" font-size="11.5">{sec:,.0f}s</text>',
            f'  <rect x="{x1+24:.1f}" y="{ry+9}" width="250" height="11" rx="5.5" fill="{TRACK}"/>',
            f'  <rect x="{x1+24:.1f}" y="{ry+9}" width="{bw}" height="11" rx="5.5" fill="{fill}"/>',
        ]

    # --- Card 2: v0.2 Hot-Path Context Diet ---
    x2 = pad + pw + gap
    parts += [
        f'  <rect x="{x2:.1f}" y="{y0}" width="{pw:.1f}" height="{ph}" rx="18" fill="{CARD}" stroke="{BORDER}"/>',
        f'  <text x="{x2+24:.1f}" y="{y0+34}" fill="{INK}" font-family="{FONT_SANS}" font-size="15.5">v0.2 hot-path size cuts</text>',
        f'  <rect x="{x2+24:.1f}" y="{y0+48}" width="204" height="24" rx="12" fill="{BLUSH_TAG}"/>',
        f'  <text x="{x2+126:.1f}" y="{y0+64}" text-anchor="middle" fill="{ROSE_DEEP}" font-family="{FONT_MONO}" font-size="11">heavy modes lazy-loaded</text>',
    ]
    for i, (sk, old_kb, new_kb, pct) in enumerate([
        ("verify/SKILL.md", 7.34, 3.99, "-45.6%"),
        ("pr/SKILL.md", 7.34, 5.08, "-30.8%"),
        ("nustack/SKILL.md", 10.63, 9.60, "-9.7%"),
    ]):
        ry = y0 + 102 + i * 48
        bw_old = round((old_kb / 11.0) * 250)
        bw_new = round((new_kb / 11.0) * 250)
        parts += [
            f'  <text x="{x2+24:.1f}" y="{ry}" fill="{INK}" font-family="{FONT_MONO}" font-size="11.5">{sk}</text>',
            f'  <text x="{x2+pw-24:.1f}" y="{ry}" text-anchor="end" fill="{ROSE_DEEP}" font-family="{FONT_MONO}" font-size="11">{new_kb:.1f}KB ({pct})</text>',
            f'  <rect x="{x2+24:.1f}" y="{ry+9}" width="250" height="11" rx="5.5" fill="{TRACK}"/>',
            f'  <rect x="{x2+24:.1f}" y="{ry+9}" width="{bw_old}" height="11" rx="5.5" fill="{PALE_SLATE}"/>',
            f'  <rect x="{x2+24:.1f}" y="{ry+9}" width="{bw_new}" height="11" rx="5.5" fill="{OLD_ROSE}"/>',
        ]

    # --- Card 3: New v0.2 Feature Proofs ---
    x3 = pad + 2 * (pw + gap)
    parts += [
        f'  <rect x="{x3:.1f}" y="{y0}" width="{pw:.1f}" height="{ph}" rx="18" fill="{CARD}" stroke="{BORDER}"/>',
        f'  <text x="{x3+24:.1f}" y="{y0+34}" fill="{INK}" font-family="{FONT_SANS}" font-size="15.5">v0.2 feature checks</text>',
        f'  <rect x="{x3+24:.1f}" y="{y0+48}" width="184" height="24" rx="12" fill="{BLUSH_TAG}"/>',
        f'  <text x="{x3+116:.1f}" y="{y0+64}" text-anchor="middle" fill="{ROSE_DEEP}" font-family="{FONT_MONO}" font-size="11">verified on Ember 1.1</text>',
    ]
    highlights = [
        ("0-comment skip", "19.6s · 0 sub", "6.3x faster than commented cleanup"),
        ("Prose audit", "572B -> 100B", "-82.5% AGENTS.md · 2/2 mutations"),
        ("Async race", "57s vs 118s", "2.1x faster · -54% input tokens"),
    ]
    for i, (htitle, hval, hsub) in enumerate(highlights):
        ry = y0 + 98 + i * 48
        if i > 0:
            parts.append(f'  <line x1="{x3+24:.1f}" y1="{ry-12}" x2="{x3+pw-24:.1f}" y2="{ry-12}" stroke="{BORDER_SOFT}" stroke-width="1"/>')
        parts += [
            f'  <text x="{x3+24:.1f}" y="{ry+3}" fill="{INK}" font-family="{FONT_SANS}" font-size="12">{htitle}</text>',
            f'  <text x="{x3+pw-24:.1f}" y="{ry+3}" text-anchor="end" fill="{ROSE_DEEP}" font-family="{FONT_MONO}" font-size="11.5">{hval}</text>',
            f'  <text x="{x3+24:.1f}" y="{ry+21}" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="11">{hsub}</text>',
        ]

    # --- Bottom card: Per-fixture Muse Ember 1.1 #max breakdown (8 fixtures) ---
    by = 390
    bh = 258
    parts += [
        f'  <rect x="{pad}" y="{by}" width="{w - 2*pad}" height="{bh}" rx="18" fill="{CARD}" stroke="{BORDER}"/>',
        f'  <text x="{pad+28}" y="{by+34}" fill="{INK}" font-family="{FONT_SANS}" font-size="16">Muse Ember 1.1 #max by fixture: bare vs. nustack v0.2</text>',
        f'  <circle cx="{w-pad-186}" cy="{by+29}" r="5" fill="{COOL_STEEL}"/>',
        f'  <text x="{w-pad-175}" y="{by+34}" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="12">bare</text>',
        f'  <circle cx="{w-pad-122}" cy="{by+29}" r="5" fill="{OLD_ROSE}"/>',
        f'  <text x="{w-pad-111}" y="{by+34}" fill="{INK}" font-family="{FONT_SANS}" font-size="12">nustack v0.2</text>',
        f'  <line x1="{w/2:.1f}" y1="{by+54}" x2="{w/2:.1f}" y2="{by+bh-20}" stroke="{BORDER_SOFT}" stroke-width="1"/>',
    ]

    rows = [
        ("ledger-sync", 117.7, 57.0, "3/3 race+rollback · 2.1x faster"),
        ("draft-app", 21.2, 17.8, "clean tree · live node:sqlite probe"),
        ("text-norm", 117.6, 116.8, "330/330 oracle · 147->40L (-72.8%)"),
        ("clean-diff", 14.9, 19.6, "Phase 1 skipped · 0 subagents"),
        ("prose-bloat", 32.0, 57.9, "AGENTS.md -82.5% · 2/2 mutations"),
        ("vault-utils", 23.3, 62.2, "3/3 PASS · Standard review (1 sub)"),
        ("render-bridge", 33.5, 123.1, "WebKit HOLD kept · isolated Phase 1"),
        ("pulse-notes", 45.9, 128.9, "4/4 + path bug · 3 parallel tracks"),
    ]
    col_gap = 40
    col_w = (w - 2 * pad - 56 - col_gap) / 2
    vmax_e = 135.0
    bar_max = 104

    for idx, (fname, b_s, n_s, note) in enumerate(rows):
        col = idx // 4
        row = idx % 4
        cx = pad + 28 + col * (col_w + col_gap)
        ry = by + 64 + row * 45
        bw_b = max(6, round((b_s / vmax_e) * bar_max))
        bw_n = max(6, round((n_s / vmax_e) * bar_max))
        parts += [
            f'  <text x="{cx:.1f}" y="{ry+4}" fill="{INK}" font-family="{FONT_MONO}" font-size="12">{fname}</text>',
            f'  <text x="{cx:.1f}" y="{ry+20}" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="10.5">{note}</text>',
            # bare bar
            f'  <rect x="{cx+240:.1f}" y="{ry-7}" width="{bar_max}" height="7" rx="3.5" fill="{TRACK}"/>',
            f'  <rect x="{cx+240:.1f}" y="{ry-7}" width="{bw_b}" height="7" rx="3.5" fill="{COOL_STEEL}"/>',
            f'  <text x="{cx+col_w:.1f}" y="{ry}" text-anchor="end" fill="{INK_MUTED}" font-family="{FONT_MONO}" font-size="10.5">{b_s:.0f}s</text>',
            # nustack bar
            f'  <rect x="{cx+240:.1f}" y="{ry+6}" width="{bar_max}" height="7" rx="3.5" fill="{TRACK}"/>',
            f'  <rect x="{cx+240:.1f}" y="{ry+6}" width="{bw_n}" height="7" rx="3.5" fill="{OLD_ROSE}"/>',
            f'  <text x="{cx+col_w:.1f}" y="{ry+13}" text-anchor="end" fill="{ROSE_DEEP}" font-family="{FONT_MONO}" font-size="10.5">{n_s:.0f}s</text>',
        ]

    return svg_doc(w, h, "Muse Ember 1.1 and nustack v0.2 benchmarks across 8 fixtures", "\n".join(parts))


def render_svg_to_png(svg_text: str, out_png: Path) -> None:
    env = os.environ.copy()
    fc = Path("/tmp/fonts/fonts.conf")
    if fc.exists():
        env["FONTCONFIG_FILE"] = str(fc)
    with tempfile.NamedTemporaryFile(suffix=".svg", mode="w", delete=False) as tmp:
        tmp.write(svg_text)
        tmp_path = Path(tmp.name)
    try:
        subprocess.run(
            ["magick", "-background", "none", "-density", "192", str(tmp_path), str(out_png)],
            env=env,
            check=True,
        )
    finally:
        tmp_path.unlink(missing_ok=True)


def main() -> None:
    # Remove any old dark SVGs
    for old in ASSETS.glob("*.svg"):
        old.unlink()

    charts = {
        "hero-banner.png": gen_hero(),
        "benchmark-fixtures.png": gen_fixtures(),
        "benchmark-external.png": gen_external(),
        "benchmark-models.png": gen_models(),
    }
    for name, svg_text in charts.items():
        out = ASSETS / name
        render_svg_to_png(svg_text, out)
        print(f"Rendered {out} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
