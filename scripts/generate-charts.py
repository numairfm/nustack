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
        ("-83.9%", "startup token tax", ROSE_DEEP),
        ("-54.7%", "skill context loaded", ROSE_DEEP),
        ("28 / 28", "trigger accuracy", INK_SOFT),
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
        f'  <text x="{x1+24:.1f}" y="{y0+57}" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="12">Extra Step-1 tokens on OpenCode</text>',
        f'  <rect x="{x1+24:.1f}" y="{y0+72}" width="174" height="26" rx="13" fill="{BLUSH_TAG}"/>',
        f'  <text x="{x1+111:.1f}" y="{y0+89}" text-anchor="middle" fill="{ROSE_DEEP}" font-family="{FONT_MONO}" font-size="11.5">6.2x lighter (-83.9%)</text>',
    ]
    for i, (arm, val, lbl, fill) in enumerate([
        ("bare", 0, "+0 tok · 0 skills", COOL_STEEL),
        ("nustack", 935, "+935 tok · 7 visible", OLD_ROSE),
        ("pstack", 5802, "+5,802 tok · 70 skills", TAUPE_GREY),
    ]):
        ry = y0 + 128 + i * 54
        bw = 6 if val == 0 else round((val / 5802) * 250)
        tcol = INK if arm == "nustack" else INK_MUTED
        parts += [
            f'  <text x="{x1+24:.1f}" y="{ry}" fill="{tcol}" font-family="{FONT_MONO}" font-size="12">{arm}</text>',
            f'  <text x="{x1+pw-24:.1f}" y="{ry}" text-anchor="end" fill="{tcol}" font-family="{FONT_MONO}" font-size="11">{lbl}</text>',
            f'  <rect x="{x1+24:.1f}" y="{ry+9}" width="250" height="12" rx="6" fill="{TRACK}"/>',
            f'  <rect x="{x1+24:.1f}" y="{ry+9}" width="{bw}" height="12" rx="6" fill="{fill}"/>',
        ]
    parts.append(f'  <text x="{x1+24:.1f}" y="{y0+ph-20}" fill="{INK_MUTED}" font-family="{FONT_SANS}" font-size="11">Identical delta on marked &amp; axios (±1 tok)</text>')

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
    }
    for name, svg_text in charts.items():
        out = ASSETS / name
        render_svg_to_png(svg_text, out)
        print(f"Rendered {out} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
