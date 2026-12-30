"""SVG panel generators for the Obsidian Telemetry Deck profile."""

from __future__ import annotations

import html
import math
from datetime import datetime
from typing import Sequence

from theme import (
    COLORS,
    DESKTOP_WIDTH,
    FONT_MONO,
    FONT_SANS,
    MOBILE_WIDTH,
    PAD_DESKTOP,
    PAD_MOBILE,
    RADIUS_CARD,
    RADIUS_INNER,
    RADIUS_PILL,
    SVG_STYLE,
)


def esc(text: object) -> str:
    """Escape text for safe XML/SVG embedding."""
    return html.escape(str(text), quote=True)


def est_mono_width(text: str, font_size: float, tracking: float = 0.0) -> float:
    """Conservative pixel width estimator for monospace text."""
    return len(text) * (font_size * 0.63 + tracking)


def est_sans_width(text: str, font_size: float, bold: bool = False) -> float:
    """Conservative pixel width estimator for system sans-serif text."""
    factor = 0.58 if bold else 0.53
    wide = sum(1 for ch in text if ch in "MW@#%&")
    narrow = sum(1 for ch in text if ch in "ilIj.,:;!'|()[] ")
    base = (len(text) - wide - narrow) * font_size * factor
    return base + wide * font_size * 0.85 + narrow * font_size * 0.30


def wrap_text(text: str, max_width: float, font_size: float, mono: bool = False) -> list[str]:
    """Greedy word-wrap returning lines that fit comfortably within max_width."""
    words = text.split()
    lines: list[str] = []
    current: list[str] = []
    measure = est_mono_width if mono else est_sans_width

    for word in words:
        candidate = " ".join(current + [word])
        if current and measure(candidate, font_size) > max_width:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))
    return lines


def corner_brackets(
    x: float,
    y: float,
    w: float,
    h: float,
    arm: float = 12,
    color: str | None = None,
    stroke_width: float = 1.6,
    opacity: float = 0.9,
) -> str:
    """Return crisp vector corner brackets (┌ ┐ └ ┘)."""
    c = color or COLORS["cyber_teal"]
    return (
        f'<g fill="none" stroke="{c}" stroke-width="{stroke_width}" '
        f'stroke-linecap="square" opacity="{opacity}">'
        f'<path d="M {x},{y + arm} V {y} H {x + arm}" />'
        f'<path d="M {x + w - arm},{y} H {x + w} V {y + arm}" />'
        f'<path d="M {x},{y + h - arm} V {y + h} H {x + arm}" />'
        f'<path d="M {x + w - arm},{y + h} H {x + w} V {y + h - arm}" />'
        f"</g>"
    )


def svg_shell(
    width: int | float,
    height: int | float,
    title: str,
    desc: str,
    body: str,
    pattern_id: str,
    extra_defs: str = "",
) -> str:
    """Wrap panel body inside an accessible, self-contained SVG document."""
    w = int(math.ceil(width))
    h = int(math.ceil(height))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">\n'
        f"  <title>{esc(title)}</title>\n"
        f"  <desc>{esc(desc)}</desc>\n"
        f"  <defs>\n"
        f"    <style>{SVG_STYLE}</style>\n"
        f'    <pattern id="{pattern_id}" width="18" height="18" patternUnits="userSpaceOnUse">\n'
        f'      <circle cx="2" cy="2" r="0.95" fill="{COLORS["grid_dot"]}" opacity="0.72" />\n'
        f"    </pattern>\n"
        f"{extra_defs}"
        f"  </defs>\n"
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" '
        f'rx="{RADIUS_CARD}" fill="{COLORS["void"]}" stroke="{COLORS["border"]}" stroke-width="1" />\n'
        f'  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" '
        f'rx="{RADIUS_CARD - 1}" fill="url(#{pattern_id})" />\n'
        f"{body}\n"
        f"</svg>\n"
    )


def badge_pill(
    x: float,
    y: float,
    label: str,
    accent: str,
    surface: str | None = None,
    dot: bool = False,
    pulse: bool = False,
    font_size: float = 10.5,
    height: float = 24,
    pad_x: float = 10,
    tracking: float = 0.6,
) -> tuple[str, float]:
    """Render a compact monospace telemetry badge and return (svg_snippet, total_width)."""
    text_w = est_mono_width(label, font_size, tracking)
    dot_space = 13 if dot else 0
    width = round(text_w + pad_x * 2 + dot_space, 1)
    bg = surface or COLORS["electric_slate"]
    parts = [
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="6" '
        f'fill="{bg}" stroke="{accent}" stroke-opacity="0.55" stroke-width="1" />'
    ]
    tx = x + pad_x
    cy = y + height / 2
    if dot:
        cx = x + pad_x + 3.5
        if pulse:
            parts.append(
                f'<circle class="pulse-ring" cx="{cx}" cy="{cy}" r="3.4" fill="{accent}" />'
            )
            parts.append(
                f'<circle class="pulse" cx="{cx}" cy="{cy}" r="3.4" fill="{accent}" />'
            )
        else:
            parts.append(f'<circle cx="{cx}" cy="{cy}" r="3" fill="{accent}" />')
        tx += dot_space
    parts.append(
        f'<text x="{tx}" y="{cy + 3.6}" class="mono" font-size="{font_size}" '
        f'font-weight="600" letter-spacing="{tracking}" fill="{accent}">{esc(label)}</text>'
    )
    return "\n".join(parts), width


def tag_chips(
    x: float,
    y: float,
    max_width: float,
    tags: Sequence[str],
    accent: str,
    font_size: float = 10.5,
    height: float = 24,
    gap_x: float = 8,
    gap_y: float = 8,
) -> tuple[str, float]:
    """Render flowing monospace chips constrained to max_width; returns (svg, total_height)."""
    cx = x
    cy = y
    parts: list[str] = []
    for tag in tags:
        tw = round(est_mono_width(tag, font_size, 0.25) + 18, 1)
        if cx > x and (cx + tw) > (x + max_width):
            cx = x
            cy += height + gap_y
        parts.append(
            f'<rect x="{cx}" y="{cy}" width="{tw}" height="{height}" rx="5" '
            f'fill="{COLORS["electric_slate"]}" stroke="{COLORS["border_bright"]}" stroke-width="1" />'
        )
        parts.append(
            f'<circle cx="{cx + 9}" cy="{cy + height / 2}" r="2" fill="{accent}" opacity="0.85" />'
        )
        parts.append(
            f'<text x="{cx + 15}" y="{cy + height / 2 + 3.5}" class="mono" '
            f'font-size="{font_size}" fill="{COLORS["text"]}">{esc(tag)}</text>'
        )
        cx += tw + gap_x
    total_h = (cy - y) + height
    return "\n".join(parts), total_h


def hero_reticle(cx: float, cy: float) -> str:
    """Pure vector aerospace telemetry reticle for the desktop hero card."""
    accent = COLORS["cyber_teal"]
    sky = COLORS["sky_blue"]
    indigo = COLORS["soft_indigo"]
    return f"""
  <g transform="translate({cx},{cy})">
    <circle cx="0" cy="0" r="62" fill="none" stroke="{COLORS['border_bright']}" stroke-width="1" stroke-dasharray="3 5" />
    <circle cx="0" cy="0" r="46" fill="{COLORS['obsidian_alt']}" fill-opacity="0.7" stroke="{accent}" stroke-opacity="0.45" stroke-width="1.2" />
    <path d="M -32,-22 A 39,39 0 0 1 22,-32" fill="none" stroke="{accent}" stroke-width="2.2" stroke-linecap="round" />
    <path d="M 32,22 A 39,39 0 0 1 -22,32" fill="none" stroke="{sky}" stroke-width="1.8" stroke-linecap="round" />
    <circle cx="0" cy="0" r="24" fill="none" stroke="{COLORS['border']}" stroke-width="1" />
    <line x1="-68" y1="0" x2="-50" y2="0" stroke="{accent}" stroke-width="1.2" opacity="0.75" />
    <line x1="50" y1="0" x2="68" y2="0" stroke="{accent}" stroke-width="1.2" opacity="0.75" />
    <line x1="0" y1="-68" x2="0" y2="-50" stroke="{sky}" stroke-width="1.2" opacity="0.75" />
    <line x1="0" y1="50" x2="0" y2="68" stroke="{sky}" stroke-width="1.2" opacity="0.75" />
    <polygon points="0,-16 14,0 0,16 -14,0" fill="{COLORS['deep_teal']}" stroke="{accent}" stroke-width="1.5" />
    <circle class="pulse-ring" cx="0" cy="0" r="4.5" fill="{accent}" />
    <circle class="pulse" cx="0" cy="0" r="4" fill="{accent}" />
    <circle cx="32" cy="-32" r="2.6" fill="{COLORS['signal_amber']}" />
    <circle cx="-36" cy="24" r="2.4" fill="{indigo}" />
    <text x="0" y="80" text-anchor="middle" class="mono" font-size="8.5" letter-spacing="1.2" fill="{COLORS['dim']}">UNIT // NTH-943</text>
  </g>"""


def render_hero(identity: dict, mobile: bool = False) -> str:
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    pad = PAD_MOBILE if mobile else PAD_DESKTOP
    inner_x = pad - 12 if mobile else 16
    inner_y = 14
    inner_w = w - inner_x * 2

    extra_defs = f"""
    <linearGradient id="hero-topbar-{'m' if mobile else 'd'}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{COLORS['cyber_teal']}" />
      <stop offset="52%" stop-color="{COLORS['sky_blue']}" />
      <stop offset="100%" stop-color="{COLORS['soft_indigo']}" stop-opacity="0.7" />
    </linearGradient>
    <radialGradient id="hero-glow-{'m' if mobile else 'd'}" cx="16%" cy="22%" r="55%">
      <stop offset="0%" stop-color="{COLORS['cyber_teal']}" stop-opacity="0.16" />
      <stop offset="100%" stop-color="{COLORS['obsidian']}" stop-opacity="0" />
    </radialGradient>"""

    role_accents = [COLORS["cyber_teal"], COLORS["sky_blue"], COLORS["soft_indigo"], COLORS["signal_amber"]]

    if not mobile:
        bio_lines = wrap_text(identity["bio"], inner_w - 76, 13.5)
        bio_box_h = 22 + len(bio_lines) * 21
        bio_y = inner_y + 188
        card_h = (bio_y - inner_y) + bio_box_h + 34
        h = card_h + inner_y * 2

        status_svg, status_w = badge_pill(
            inner_x + inner_w - 22 - 156,
            inner_y + 13,
            identity["status"],
            COLORS["cyber_teal"],
            surface=COLORS["deep_teal"],
            dot=True,
            pulse=True,
            font_size=10,
            height=24,
            pad_x=11,
            tracking=0.7,
        )
        # Re-align precisely to right edge
        status_svg, status_w = badge_pill(
            inner_x + inner_w - 24 - status_w,
            inner_y + 13,
            identity["status"],
            COLORS["cyber_teal"],
            surface=COLORS["deep_teal"],
            dot=True,
            pulse=True,
            font_size=10,
            height=24,
            pad_x=11,
            tracking=0.7,
        )

        # Roles row
        rx = inner_x + 28
        ry = inner_y + 148
        roles_parts = []
        for idx, role in enumerate(identity["roles"]):
            rs, rw = badge_pill(
                rx,
                ry,
                role,
                role_accents[idx % len(role_accents)],
                surface=COLORS["electric_slate"],
                dot=True,
                font_size=10,
                height=24,
                pad_x=10,
                tracking=0.65,
            )
            roles_parts.append(rs)
            rx += rw + 10

        bio_text_svg = "\n".join(
            f'<text x="{inner_x + 44}" y="{bio_y + 24 + i * 21}" class="title-sans" '
            f'font-size="13.5" fill="{COLORS["text"]}" opacity="0.92">{esc(line)}</text>'
            for i, line in enumerate(bio_lines)
        )

        body = f"""
  <rect x="{inner_x}" y="{inner_y}" width="{inner_w}" height="{card_h}" rx="10"
        fill="{COLORS['obsidian']}" stroke="{COLORS['border']}" stroke-width="1" />
  <rect x="{inner_x}" y="{inner_y}" width="{inner_w}" height="{card_h}" rx="10"
        fill="url(#hero-glow-d)" />
  <rect x="{inner_x}" y="{inner_y}" width="{inner_w}" height="3" rx="1.5"
        fill="url(#hero-topbar-d)" />
  {corner_brackets(inner_x + 8, inner_y + 10, inner_w - 16, card_h - 18, arm=11, color=COLORS['cyber_teal'], opacity=0.65)}

  <line x1="{inner_x}" y1="{inner_y + 49}" x2="{inner_x + inner_w}" y2="{inner_y + 49}"
        stroke="{COLORS['border']}" stroke-width="1" />
  <text x="{inner_x + 26}" y="{inner_y + 29}" class="mono" font-size="10.5" font-weight="600"
        letter-spacing="1.4" fill="{COLORS['muted']}">{esc(identity['deck_title'])}  //  {esc(identity['deck_rev'])}</text>
  {status_svg}

  <text x="{inner_x + 28}" y="{inner_y + 103}" class="title-sans" font-size="40"
        font-weight="700" letter-spacing="-0.6" fill="{COLORS['text']}">{esc(identity['name'])}</text>
  <text x="{inner_x + 30}" y="{inner_y + 130}" class="mono" font-size="13"
        fill="{COLORS['sky_blue']}">@{esc(identity['handle'])}</text>
  <text x="{inner_x + 30 + est_mono_width('@' + identity['handle'], 13) + 14:.1f}" y="{inner_y + 130}" class="mono" font-size="12.5"
        fill="{COLORS['muted']}">•  {esc(identity['location'])}</text>

  {''.join(roles_parts)}
  {hero_reticle(inner_x + inner_w - 118, inner_y + 114)}

  <rect x="{inner_x + 28}" y="{bio_y}" width="{inner_w - 56}" height="{bio_box_h}" rx="7"
        fill="{COLORS['obsidian_alt']}" stroke="{COLORS['border']}" stroke-width="1" />
  <rect x="{inner_x + 28}" y="{bio_y + 8}" width="3" height="{bio_box_h - 16}" rx="1.5"
        fill="{COLORS['cyber_teal']}" />
  {bio_text_svg}

  <text x="{inner_x + 28}" y="{inner_y + card_h - 14}" class="mono" font-size="9.5"
        letter-spacing="0.8" fill="{COLORS['dim']}">HOST: GITHUB.COM/{esc(identity['handle'].upper())}</text>
  <text x="{inner_x + inner_w - 28}" y="{inner_y + card_h - 14}" text-anchor="end" class="mono"
        font-size="9.5" letter-spacing="0.8" fill="{COLORS['dim']}">MODE: OBSIDIAN COMMAND  •  STATIC SVG DECK</text>"""
    else:
        inner_x = 12
        inner_w = w - 24
        bio_lines = wrap_text(identity["bio"], inner_w - 52, 12.2)
        bio_box_h = 26 + len(bio_lines) * 18.5

        status_svg, status_w = badge_pill(
            0, 0, identity["status"], COLORS["cyber_teal"], surface=COLORS["deep_teal"],
            dot=True, pulse=True, font_size=9.5, height=22, pad_x=9, tracking=0.5,
        )
        status_svg, _ = badge_pill(
            inner_x + 18, inner_y + 14, identity["status"], COLORS["cyber_teal"],
            surface=COLORS["deep_teal"], dot=True, pulse=True, font_size=9.5, height=22,
            pad_x=9, tracking=0.5,
        )

        # Wrap role pills on 2 clean rows
        roles_parts = []
        rx = inner_x + 18
        ry = inner_y + 140
        for idx, role in enumerate(identity["roles"]):
            rs, rw = badge_pill(
                rx, ry, role, role_accents[idx % len(role_accents)],
                surface=COLORS["electric_slate"], dot=True, font_size=9.5, height=22,
                pad_x=9, tracking=0.5,
            )
            if rx > inner_x + 18 and rx + rw > inner_x + inner_w - 18:
                rx = inner_x + 18
                ry += 30
                rs, rw = badge_pill(
                    rx, ry, role, role_accents[idx % len(role_accents)],
                    surface=COLORS["electric_slate"], dot=True, font_size=9.5, height=22,
                    pad_x=9, tracking=0.5,
                )
            roles_parts.append(rs)
            rx += rw + 8
        roles_end_y = ry + 22

        bio_y = roles_end_y + 20
        card_h = (bio_y - inner_y) + bio_box_h + 56
        h = card_h + inner_y * 2

        bio_text_svg = "\n".join(
            f'<text x="{inner_x + 32}" y="{bio_y + 24 + i * 18.5}" class="title-sans" '
            f'font-size="12.2" fill="{COLORS["text"]}" opacity="0.92">{esc(line)}</text>'
            for i, line in enumerate(bio_lines)
        )

        body = f"""
  <rect x="{inner_x}" y="{inner_y}" width="{inner_w}" height="{card_h}" rx="10"
        fill="{COLORS['obsidian']}" stroke="{COLORS['border']}" stroke-width="1" />
  <rect x="{inner_x}" y="{inner_y}" width="{inner_w}" height="{card_h}" rx="10"
        fill="url(#hero-glow-m)" />
  <rect x="{inner_x}" y="{inner_y}" width="{inner_w}" height="3" rx="1.5"
        fill="url(#hero-topbar-m)" />
  {corner_brackets(inner_x + 7, inner_y + 9, inner_w - 14, card_h - 16, arm=10, color=COLORS['cyber_teal'], opacity=0.65)}

  {status_svg}
  <text x="{inner_x + inner_w - 18}" y="{inner_y + 29}" text-anchor="end" class="mono"
        font-size="9.5" letter-spacing="0.9" fill="{COLORS['dim']}">{esc(identity['deck_rev'])}</text>
  <line x1="{inner_x}" y1="{inner_y + 46}" x2="{inner_x + inner_w}" y2="{inner_y + 46}"
        stroke="{COLORS['border']}" stroke-width="1" />

  <text x="{inner_x + 18}" y="{inner_y + 84}" class="title-sans" font-size="30"
        font-weight="700" letter-spacing="-0.4" fill="{COLORS['text']}">{esc(identity['name'])}</text>
  <text x="{inner_x + 19}" y="{inner_y + 106}" class="mono" font-size="11.5"
        fill="{COLORS['sky_blue']}">@{esc(identity['handle'])}</text>
  <text x="{inner_x + 19}" y="{inner_y + 124}" class="mono" font-size="11"
        fill="{COLORS['muted']}">{esc(identity['location'])}</text>

  {''.join(roles_parts)}

  <rect x="{inner_x + 18}" y="{bio_y}" width="{inner_w - 36}" height="{bio_box_h}" rx="7"
        fill="{COLORS['obsidian_alt']}" stroke="{COLORS['border']}" stroke-width="1" />
  <rect x="{inner_x + 18}" y="{bio_y + 7}" width="3" height="{bio_box_h - 14}" rx="1.5"
        fill="{COLORS['cyber_teal']}" />
  {bio_text_svg}

  <text x="{inner_x + 18}" y="{inner_y + card_h - 16}" class="mono" font-size="9"
        letter-spacing="0.7" fill="{COLORS['dim']}">OBSIDIAN TELEMETRY DECK  •  STATIC SVG</text>"""

    return svg_shell(
        w,
        h,
        f"{identity['name']} — Obsidian Telemetry Deck",
        f"{identity['name']} ({identity['handle']}), {identity['location']}. Status: {identity['status']}.",
        body,
        f"dots-hero-{'m' if mobile else 'd'}",
        extra_defs,
    )


def render_telemetry(stats: dict, mobile: bool = False) -> str:
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    total = max(int(stats.get("contributions", 0)), 1)
    cards = [
        ("TLM-01", "CONTRIBUTIONS", str(stats["contributions"]), stats.get("window_label", "LAST 12 MONTHS"), COLORS["cyber_teal"], 1.0),
        ("TLM-02", "COMMITS", str(stats["commits"]), "PUSHED TO REPOS", COLORS["sky_blue"], min(1.0, stats["commits"] / total)),
        ("TLM-03", "EXT. MERGED PRs", str(stats["external_merged_prs"]), "3 VERIFIED ORGS", COLORS["soft_indigo"], min(1.0, max(0.14, stats["external_merged_prs"] / total * 3.0))),
        ("TLM-04", "ISSUES OPENED", str(stats["issues"]), "TRIAGE & REPORTS", COLORS["signal_amber"], min(1.0, max(0.14, stats["issues"] / total * 3.0))),
    ]
    source_tag = "LIVE GRAPHQL SYNC" if stats.get("source") == "github-graphql" else "VERIFIED SNAPSHOT"
    updated_date = str(stats.get("updated_at", ""))[:10] or "2026-12-31"

    parts: list[str] = []
    if not mobile:
        h = 160
        gap = 14
        pad_x = 16
        cw = (w - pad_x * 2 - gap * 3) / 4
        ch = 104
        cy = 16
        for i, (code, label, value, sub, accent, ratio) in enumerate(cards):
            cx = pad_x + i * (cw + gap)
            bar_w = cw - 32
            fill_w = max(8, round(bar_w * ratio, 1))
            parts.append(f"""
  <rect x="{cx:.1f}" y="{cy}" width="{cw:.1f}" height="{ch}" rx="{RADIUS_INNER}"
        fill="{COLORS['obsidian']}" stroke="{COLORS['border']}" stroke-width="1" />
  <rect x="{cx:.1f}" y="{cy}" width="{cw:.1f}" height="2.5" rx="1.2" fill="{accent}" />
  <text x="{cx + 16:.1f}" y="{cy + 22}" class="mono" font-size="9.5" letter-spacing="0.9"
        fill="{COLORS['muted']}">{esc(label)}</text>
  <text x="{cx + cw - 14:.1f}" y="{cy + 22}" text-anchor="end" class="mono" font-size="8.5"
        fill="{COLORS['dim']}">{code}</text>
  <text x="{cx + 16:.1f}" y="{cy + 62}" class="mono" font-size="34" font-weight="700"
        fill="{COLORS['text']}">{esc(value)}</text>
  <text x="{cx + 16:.1f}" y="{cy + 80}" class="mono" font-size="9" letter-spacing="0.5"
        fill="{accent}">{esc(sub)}</text>
  <rect x="{cx + 16:.1f}" y="{cy + 90}" width="{bar_w:.1f}" height="3" rx="1.5"
        fill="{COLORS['electric_slate']}" />
  <rect x="{cx + 16:.1f}" y="{cy + 90}" width="{fill_w:.1f}" height="3" rx="1.5"
        fill="{accent}" opacity="0.9" />""")
        parts.append(
            f'<text x="20" y="{h - 15}" class="mono" font-size="9.5" letter-spacing="0.8" '
            f'fill="{COLORS["dim"]}">TELEMETRY FEED // {source_tag}  •  UPDATED {esc(updated_date)}</text>'
        )
        parts.append(
            f'<text x="{w - 20}" y="{h - 15}" text-anchor="end" class="mono" font-size="9.5" '
            f'letter-spacing="0.8" fill="{COLORS["dim"]}">WINDOW: PAST 12 MONTHS</text>'
        )
    else:
        h = 248
        gap = 12
        pad_x = 12
        cw = (w - pad_x * 2 - gap) / 2
        ch = 96
        for i, (code, label, value, sub, accent, ratio) in enumerate(cards):
            col = i % 2
            row = i // 2
            cx = pad_x + col * (cw + gap)
            cy = 14 + row * (ch + gap)
            bar_w = cw - 28
            fill_w = max(8, round(bar_w * ratio, 1))
            parts.append(f"""
  <rect x="{cx:.1f}" y="{cy}" width="{cw:.1f}" height="{ch}" rx="{RADIUS_INNER}"
        fill="{COLORS['obsidian']}" stroke="{COLORS['border']}" stroke-width="1" />
  <rect x="{cx:.1f}" y="{cy}" width="{cw:.1f}" height="2.5" rx="1.2" fill="{accent}" />
  <text x="{cx + 14:.1f}" y="{cy + 20}" class="mono" font-size="8.8" letter-spacing="0.6"
        fill="{COLORS['muted']}">{esc(label)}</text>
  <text x="{cx + 14:.1f}" y="{cy + 56}" class="mono" font-size="30" font-weight="700"
        fill="{COLORS['text']}">{esc(value)}</text>
  <text x="{cx + 14:.1f}" y="{cy + 73}" class="mono" font-size="8.5" letter-spacing="0.4"
        fill="{accent}">{esc(sub)}</text>
  <rect x="{cx + 14:.1f}" y="{cy + 83}" width="{bar_w:.1f}" height="3" rx="1.5"
        fill="{COLORS['electric_slate']}" />
  <rect x="{cx + 14:.1f}" y="{cy + 83}" width="{fill_w:.1f}" height="3" rx="1.5"
        fill="{accent}" opacity="0.9" />""")
        parts.append(
            f'<text x="16" y="{h - 12}" class="mono" font-size="8.8" letter-spacing="0.5" '
            f'fill="{COLORS["dim"]}">{source_tag} • {esc(updated_date)}</text>'
        )

    return svg_shell(
        w,
        h,
        "GitHub Telemetry KPI Summary",
        (
            f"Contributions: {stats['contributions']}, Commits: {stats['commits']}, "
            f"External merged PRs: {stats['external_merged_prs']}, Issues: {stats['issues']}."
        ),
        "\n".join(parts),
        f"dots-tlm-{'m' if mobile else 'd'}",
    )


def render_section_header(
    index_label: str,
    title: str,
    subtitle: str,
    pill_text: str,
    accent: str,
    pattern_key: str,
    mobile: bool = False,
) -> str:
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    if not mobile:
        h = 74
        pill_svg, pill_w = badge_pill(
            0, 0, pill_text, accent, surface=COLORS["deep_teal"] if accent == COLORS["cyber_teal"] else COLORS["electric_slate"],
            dot=True, font_size=10, height=24, pad_x=11, tracking=0.65,
        )
        pill_svg, _ = badge_pill(
            w - 28 - pill_w, 25, pill_text, accent,
            surface=COLORS["deep_teal"] if accent == COLORS["cyber_teal"] else COLORS["electric_slate"],
            dot=True, font_size=10, height=24, pad_x=11, tracking=0.65,
        )
        body = f"""
  <rect x="16" y="10" width="{w - 32}" height="54" rx="9"
        fill="{COLORS['obsidian']}" stroke="{COLORS['border']}" stroke-width="1" />
  <rect x="16" y="20" width="3" height="34" rx="1.5" fill="{accent}" />
  <text x="34" y="30" class="mono" font-size="9.5" font-weight="600" letter-spacing="1.2"
        fill="{accent}">{esc(index_label)}</text>
  <text x="34" y="51" class="title-sans" font-size="18.5" font-weight="700"
        fill="{COLORS['text']}">{esc(title)}</text>
  <text x="{34 + est_sans_width(title, 18.5, True) + 16:.1f}" y="50" class="mono"
        font-size="10.5" fill="{COLORS['dim']}">{esc(subtitle)}</text>
  {pill_svg}"""
    else:
        h = 84
        pill_svg, pill_w = badge_pill(
            0, 0, pill_text, accent,
            surface=COLORS["deep_teal"] if accent == COLORS["cyber_teal"] else COLORS["electric_slate"],
            dot=True, font_size=9, height=20, pad_x=8, tracking=0.45,
        )
        pill_svg, _ = badge_pill(
            w - 24 - pill_w, 18, pill_text, accent,
            surface=COLORS["deep_teal"] if accent == COLORS["cyber_teal"] else COLORS["electric_slate"],
            dot=True, font_size=9, height=20, pad_x=8, tracking=0.45,
        )
        body = f"""
  <rect x="12" y="8" width="{w - 24}" height="68" rx="9"
        fill="{COLORS['obsidian']}" stroke="{COLORS['border']}" stroke-width="1" />
  <rect x="12" y="18" width="3" height="48" rx="1.5" fill="{accent}" />
  <text x="26" y="31" class="mono" font-size="9" font-weight="600" letter-spacing="1.0"
        fill="{accent}">{esc(index_label)}</text>
  {pill_svg}
  <text x="26" y="54" class="title-sans" font-size="16" font-weight="700"
        fill="{COLORS['text']}">{esc(title)}</text>
  <text x="26" y="68" class="mono" font-size="9" fill="{COLORS['dim']}">{esc(subtitle)}</text>"""

    return svg_shell(w, h, title, f"{index_label}: {title} — {pill_text}", body, f"dots-hdr-{pattern_key}-{'m' if mobile else 'd'}")


def render_oss_card(org: dict, total_merged: int, mobile: bool = False) -> str:
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    accent = COLORS[org["accent"]]
    surface = COLORS[org["surface"]]
    merged = int(org["merged_prs"])
    opened = int(org.get("open_prs", 0))
    share = (merged / max(total_merged, 1)) if total_merged else 0.0
    share_pct = f"{share * 100:.1f}%"
    count_label = f"{merged} MERGED" + (f" (+{opened} OPEN)" if opened else "")

    if not mobile:
        h = 108
        ix, iy, iw, ih = 16, 8, w - 32, 92
        ch_svg, ch_w = badge_pill(ix + 20, iy + 14, org["channel"], accent, surface=surface, font_size=9.2, height=20, pad_x=8, tracking=0.6)
        st_svg, st_w = badge_pill(ix + 20 + ch_w + 8, iy + 14, org["status"], accent, surface=COLORS["electric_slate"], dot=True, font_size=9, height=20, pad_x=8, tracking=0.5)
        bar_x = ix + 20
        bar_w = iw - 236
        fill_w = max(8, round(bar_w * share, 1))
        sub_note = f"{org['count_note']}"
        body = f"""
  <rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="9"
        fill="{COLORS['obsidian']}" stroke="{COLORS['border']}" stroke-width="1" />
  <rect x="{ix}" y="{iy + 12}" width="3" height="{ih - 24}" rx="1.5" fill="{accent}" />
  {corner_brackets(ix + 6, iy + 6, iw - 12, ih - 12, arm=8, color=accent, stroke_width=1.2, opacity=0.45)}

  {ch_svg}
  {st_svg}
  <text x="{ix + 20 + ch_w + 8 + st_w + 12:.1f}" y="{iy + 28}" class="mono" font-size="9.2"
        letter-spacing="0.6" fill="{COLORS['dim']}">{esc(org['badge'])}</text>

  <text x="{ix + 20}" y="{iy + 55}" class="mono" font-size="18" font-weight="700"
        fill="{COLORS['text']}">{esc(org['owner'])}/<tspan fill="{accent}">{esc(org['name'])}</tspan></text>
  <text x="{ix + 20}" y="{iy + 75}" class="title-sans" font-size="12.5"
        fill="{COLORS['muted']}">{esc(org['summary'])}</text>

  <rect x="{bar_x}" y="{iy + 83}" width="{bar_w}" height="2.5" rx="1.2" fill="{COLORS['electric_slate']}" />
  <rect x="{bar_x}" y="{iy + 83}" width="{fill_w}" height="2.5" rx="1.2" fill="{accent}" />

  <line x1="{ix + iw - 196}" y1="{iy + 16}" x2="{ix + iw - 196}" y2="{iy + ih - 16}"
        stroke="{COLORS['border']}" stroke-width="1" />
  <text x="{ix + iw - 108}" y="{iy + 50}" text-anchor="middle" class="mono"
        font-size="34" font-weight="700" fill="{COLORS['text']}">{merged}</text>
  <text x="{ix + iw - 108}" y="{iy + 68}" text-anchor="middle" class="mono"
        font-size="9" letter-spacing="0.6" fill="{accent}">{esc(sub_note)}</text>
  <text x="{ix + iw - 108}" y="{iy + 82}" text-anchor="middle" class="mono"
        font-size="8.5" fill="{COLORS['dim']}">{share_pct} SHARE</text>
  <text x="{ix + iw - 22}" y="{iy + 29}" text-anchor="end" class="mono" font-size="13"
        fill="{COLORS['muted']}">↗</text>"""
    else:
        h = 124
        ix, iy, iw, ih = 12, 6, w - 24, 112
        ch_svg, ch_w = badge_pill(ix + 16, iy + 13, org["channel"], accent, surface=surface, font_size=9, height=20, pad_x=8, tracking=0.5)
        st_svg, _ = badge_pill(ix + 16 + ch_w + 6, iy + 13, org["status"], accent, surface=COLORS["electric_slate"], dot=True, font_size=8.5, height=20, pad_x=7, tracking=0.4)
        bar_w = iw - 32
        fill_w = max(8, round(bar_w * share, 1))
        summary_lines = wrap_text(org["summary"], iw - 32, 11.5)
        summary_svg = "\n".join(
            f'<text x="{ix + 16}" y="{iy + 77 + idx * 15}" class="title-sans" font-size="11.5" '
            f'fill="{COLORS["muted"]}">{esc(line)}</text>'
            for idx, line in enumerate(summary_lines[:2])
        )
        body = f"""
  <rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="9"
        fill="{COLORS['obsidian']}" stroke="{COLORS['border']}" stroke-width="1" />
  <rect x="{ix}" y="{iy + 12}" width="3" height="{ih - 24}" rx="1.5" fill="{accent}" />
  {ch_svg}
  {st_svg}
  <text x="{ix + iw - 18}" y="{iy + 36}" text-anchor="end" class="mono" font-size="28"
        font-weight="700" fill="{COLORS['text']}">{merged}</text>
  <text x="{ix + iw - 18}" y="{iy + 50}" text-anchor="end" class="mono" font-size="8.2"
        letter-spacing="0.4" fill="{accent}">{esc(org['count_note'])}</text>
  <text x="{ix + 16}" y="{iy + 56}" class="mono" font-size="13.5" font-weight="700"
        fill="{COLORS['text']}">{esc(org['owner'])}/<tspan fill="{accent}">{esc(org['name'])}</tspan></text>
  {summary_svg}
  <rect x="{ix + 16}" y="{iy + ih - 12}" width="{bar_w}" height="3" rx="1.5" fill="{COLORS['electric_slate']}" />
  <rect x="{ix + 16}" y="{iy + ih - 12}" width="{fill_w}" height="3" rx="1.5" fill="{accent}" />"""

    return svg_shell(
        w,
        h,
        f"{org['repo']} — {count_label}",
        f"{org['repo']}: {count_label}. {org['summary']}",
        body,
        f"dots-oss-{org['slug']}-{'m' if mobile else 'd'}",
    )


def amira_topology_mini(x: float, y: float) -> str:
    """Compact vector architecture diagram on the desktop AMIRA flagship card."""
    teal = COLORS["cyber_teal"]
    sky = COLORS["sky_blue"]
    indigo = COLORS["soft_indigo"]
    return f"""
  <g transform="translate({x},{y})">
    <rect x="0" y="0" width="218" height="62" rx="7" fill="{COLORS['obsidian_alt']}" stroke="{COLORS['border']}" stroke-width="1" />
    <text x="12" y="15" class="mono" font-size="8" letter-spacing="0.8" fill="{COLORS['dim']}">AGENT PIPELINE // LIVE</text>
    <line x1="48" y1="38" x2="86" y2="38" stroke="{teal}" stroke-width="1.3" stroke-dasharray="3 2" />
    <line x1="132" y1="38" x2="170" y2="38" stroke="{sky}" stroke-width="1.3" stroke-dasharray="3 2" />
    <rect x="12" y="25" width="38" height="26" rx="5" fill="{COLORS['deep_teal']}" stroke="{teal}" stroke-width="1" />
    <text x="31" y="41" text-anchor="middle" class="mono" font-size="8.2" font-weight="700" fill="{teal}">EXPO</text>
    <rect x="86" y="25" width="46" height="26" rx="5" fill="{COLORS['electric_slate']}" stroke="{sky}" stroke-width="1" />
    <text x="109" y="41" text-anchor="middle" class="mono" font-size="8.2" font-weight="700" fill="{sky}">QUEUE</text>
    <rect x="168" y="25" width="38" height="26" rx="5" fill="{COLORS['electric_slate']}" stroke="{indigo}" stroke-width="1" />
    <text x="187" y="41" text-anchor="middle" class="mono" font-size="8.2" font-weight="700" fill="{indigo}">CMD</text>
  </g>"""


def render_project_card(project: dict, mobile: bool = False) -> str:
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    accent = COLORS[project["accent"]]
    surface = COLORS[project["surface"]]
    is_flagship = project["slug"] == "amira"

    extra_defs = ""
    if is_flagship:
        extra_defs = f"""
    <radialGradient id="proj-glow-{project['slug']}-{'m' if mobile else 'd'}" cx="12%" cy="18%" r="55%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.14" />
      <stop offset="100%" stop-color="{COLORS['obsidian']}" stop-opacity="0" />
    </radialGradient>"""

    if not mobile:
        ix, iy, iw = 16, 8, w - 32
        summary_max = iw - 280 if is_flagship else iw - 60
        summary_lines = wrap_text(project["summary"], summary_max, 13.0)
        chip_svg, chip_h = tag_chips(ix + 24, 0, iw - 48, project["tags"], accent, font_size=10, height=23)
        fork_offset = 24 if project.get("fork_note") else 0
        summary_y = iy + 88 + fork_offset
        chips_y = summary_y + len(summary_lines) * 19.5 + 14
        ih = (chips_y - iy) + chip_h + 18
        h = ih + iy * 2

        code_svg, code_w = badge_pill(ix + 24, iy + 16, project["code"], accent, surface=surface, font_size=9.5, height=20, pad_x=8, tracking=0.6)
        tier_svg, _ = badge_pill(ix + 24 + code_w + 8, iy + 16, project["tier"], accent, surface=COLORS["electric_slate"], dot=is_flagship, pulse=is_flagship, font_size=9.2, height=20, pad_x=9, tracking=0.55)

        fork_svg = ""
        if project.get("fork_note"):
            fork_svg, _ = badge_pill(
                ix + 24, iy + 72, project["fork_note"].upper(), COLORS["signal_amber"],
                surface=COLORS["obsidian_alt"], dot=True, font_size=9, height=19, pad_x=8, tracking=0.45,
            )

        summary_svg = "\n".join(
            f'<text x="{ix + 24}" y="{summary_y + 14 + idx * 19.5}" class="title-sans" '
            f'font-size="13" fill="{COLORS["text"]}" opacity="0.90">{esc(line)}</text>'
            for idx, line in enumerate(summary_lines)
        )
        # Re-render chips at actual y
        chip_svg, _ = tag_chips(ix + 24, chips_y, iw - 48, project["tags"], accent, font_size=10, height=23)
        mini_diagram = amira_topology_mini(ix + iw - 242, iy + 48) if is_flagship else ""

        glow_rect = (
            f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="10" '
            f'fill="url(#proj-glow-{project["slug"]}-d)" />'
            if is_flagship
            else ""
        )
        top_bar = f'<rect x="{ix}" y="{iy}" width="{iw}" height="2.8" rx="1.4" fill="{accent}" />' if is_flagship else f'<rect x="{ix}" y="{iy + 14}" width="3" height="{ih - 28}" rx="1.5" fill="{accent}" />'

        body = f"""
  <rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="10"
        fill="{COLORS['obsidian']}" stroke="{accent if is_flagship else COLORS['border']}" stroke-opacity="{0.55 if is_flagship else 1}" stroke-width="1" />
  {glow_rect}
  {top_bar}
  {corner_brackets(ix + 7, iy + 7, iw - 14, ih - 14, arm=10, color=accent, opacity=0.75 if is_flagship else 0.45)}

  {code_svg}
  {tier_svg}
  <text x="{ix + iw - 24}" y="{iy + 30}" text-anchor="end" class="mono" font-size="9.5"
        fill="{COLORS['dim']}">{esc(project['subtitle'].upper())}</text>

  <text x="{ix + 24}" y="{iy + 68}" class="title-sans" font-size="26" font-weight="700"
        letter-spacing="-0.3" fill="{COLORS['text']}">{esc(project['name'])}</text>
  {fork_svg}
  {summary_svg}
  {mini_diagram}
  {chip_svg}"""
    else:
        ix, iy, iw = 12, 6, w - 24
        summary_lines = wrap_text(project["summary"], iw - 36, 11.8)
        fork_offset = 24 if project.get("fork_note") else 0
        summary_y = iy + 84 + fork_offset
        chips_y = summary_y + len(summary_lines) * 17 + 12
        chip_svg, chip_h = tag_chips(ix + 18, chips_y, iw - 36, project["tags"], accent, font_size=9.2, height=22, gap_x=6, gap_y=6)
        ih = (chips_y - iy) + chip_h + 16
        h = ih + iy * 2

        code_svg, code_w = badge_pill(ix + 18, iy + 14, project["code"], accent, surface=surface, font_size=8.8, height=19, pad_x=7, tracking=0.5)
        tier_svg, _ = badge_pill(ix + 18 + code_w + 6, iy + 14, project["tier"], accent, surface=COLORS["electric_slate"], dot=is_flagship, pulse=is_flagship, font_size=8.5, height=19, pad_x=8, tracking=0.45)

        fork_svg = ""
        if project.get("fork_note"):
            fork_svg, _ = badge_pill(
                ix + 18, iy + 70, project["fork_note"].upper(), COLORS["signal_amber"],
                surface=COLORS["obsidian_alt"], dot=True, font_size=8.2, height=18, pad_x=7, tracking=0.35,
            )

        summary_svg = "\n".join(
            f'<text x="{ix + 18}" y="{summary_y + 12 + idx * 17}" class="title-sans" '
            f'font-size="11.8" fill="{COLORS["text"]}" opacity="0.90">{esc(line)}</text>'
            for idx, line in enumerate(summary_lines)
        )
        glow_rect = (
            f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="10" '
            f'fill="url(#proj-glow-{project["slug"]}-m)" />'
            if is_flagship
            else ""
        )
        top_bar = f'<rect x="{ix}" y="{iy}" width="{iw}" height="2.6" rx="1.3" fill="{accent}" />' if is_flagship else f'<rect x="{ix}" y="{iy + 12}" width="3" height="{ih - 24}" rx="1.5" fill="{accent}" />'

        body = f"""
  <rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="10"
        fill="{COLORS['obsidian']}" stroke="{accent if is_flagship else COLORS['border']}" stroke-opacity="{0.55 if is_flagship else 1}" stroke-width="1" />
  {glow_rect}
  {top_bar}
  {corner_brackets(ix + 6, iy + 6, iw - 12, ih - 12, arm=8, color=accent, opacity=0.7 if is_flagship else 0.45)}

  {code_svg}
  {tier_svg}
  <text x="{ix + 18}" y="{iy + 61}" class="title-sans" font-size="22" font-weight="700"
        fill="{COLORS['text']}">{esc(project['name'])}</text>
  {fork_svg}
  {summary_svg}
  {chip_svg}"""

    return svg_shell(
        w,
        h,
        f"{project['name']} — {project['subtitle']}",
        f"{project['name']}: {project['summary']}",
        body,
        f"dots-proj-{project['slug']}-{'m' if mobile else 'd'}",
        extra_defs,
    )


def _button_icon(kind: str, x: float, y: float, color: str) -> str:
    """Minimal geometric icons drawn purely with SVG primitives (16x16 box)."""
    if kind == "code":
        return (
            f'<g transform="translate({x},{y})" fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
            f'<polyline points="5.5,3.5 1.5,8 5.5,12.5" />'
            f'<polyline points="10.5,3.5 14.5,8 10.5,12.5" />'
            f'<line x1="9" y1="2.5" x2="7" y2="13.5" />'
            f"</g>"
        )
    if kind == "radar":
        return (
            f'<g transform="translate({x},{y})" fill="none" stroke="{color}" stroke-width="1.4">'
            f'<circle cx="8" cy="8" r="6" opacity="0.55" />'
            f'<circle cx="8" cy="8" r="2.2" fill="{color}" />'
            f"</g>"
        )
    if kind == "play":
        return (
            f'<g transform="translate({x},{y})">'
            f'<polygon points="4,2.5 13.5,8 4,13.5" fill="{color}" />'
            f"</g>"
        )
    if kind == "download":
        return (
            f'<g transform="translate({x},{y})" fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
            f'<line x1="8" y1="2" x2="8" y2="10.5" />'
            f'<polyline points="4.5,7 8,10.5 11.5,7" />'
            f'<line x1="3" y1="13.5" x2="13" y2="13.5" />'
            f"</g>"
        )
    if kind == "fork":
        return (
            f'<g transform="translate({x},{y})" fill="none" stroke="{color}" stroke-width="1.4" stroke-linecap="round">'
            f'<circle cx="4" cy="3.5" r="1.8" /><circle cx="12" cy="3.5" r="1.8" /><circle cx="8" cy="12.5" r="1.8" />'
            f'<path d="M 4,5.3 V 7.5 Q 4,9.5 8,9.5 Q 12,9.5 12,7.5 V 5.3" />'
            f'<line x1="8" y1="9.5" x2="8" y2="10.7" />'
            f"</g>"
        )
    if kind == "pr":
        return (
            f'<g transform="translate({x},{y})" fill="none" stroke="{color}" stroke-width="1.4" stroke-linecap="round">'
            f'<circle cx="4" cy="3.5" r="1.8" /><circle cx="4" cy="12.5" r="1.8" /><circle cx="12" cy="12.5" r="1.8" />'
            f'<line x1="4" y1="5.3" x2="4" y2="10.7" />'
            f'<path d="M 12,10.7 V 6 Q 12,3.5 9.5,3.5 H 7" />'
            f"</g>"
        )
    if kind == "in":
        return (
            f'<g transform="translate({x},{y})">'
            f'<rect x="1" y="1" width="14" height="14" rx="3" fill="none" stroke="{color}" stroke-width="1.4" />'
            f'<text x="8" y="11.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{color}">in</text>'
            f"</g>"
        )
    if kind == "hn":
        return (
            f'<g transform="translate({x},{y})" fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round">'
            f'<polygon points="8,1.5 14,5 14,11 8,14.5 2,11 2,5" />'
            f'<circle cx="8" cy="8" r="2.2" fill="{color}" />'
            f"</g>"
        )
    # mail default
    return (
        f'<g transform="translate({x},{y})" fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round">'
        f'<rect x="1.5" y="3.2" width="13" height="9.6" rx="1.8" />'
        f'<polyline points="2,4 8,8.8 14,4" />'
        f"</g>"
    )


def render_pill_button(
    label: str,
    alt: str,
    accent_key: str,
    surface_key: str,
    icon_kind: str,
    width: int | None = None,
    height: int = 42,
) -> str:
    """Render a crisp 42px-tall Obsidian CTA pill button SVG."""
    accent = COLORS[accent_key]
    surface = COLORS[surface_key]
    est_w = int(round(est_mono_width(label, 11.5, 0.85) + 60))
    w = max(width or est_w, est_w)
    text_x = 40

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{height}" '
        f'viewBox="0 0 {w} {height}" role="img" aria-label="{esc(alt)}">\n'
        f"  <title>{esc(alt)}</title>\n"
        f"  <desc>{esc(label)} action button</desc>\n"
        f'  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{height - 1.5}" '
        f'rx="{RADIUS_PILL}" fill="{surface}" stroke="{accent}" stroke-opacity="0.72" stroke-width="1.2" />\n'
        f'  <line x1="12" y1="1.6" x2="{w - 12}" y2="1.6" stroke="{accent}" stroke-opacity="0.45" stroke-width="1" />\n'
        f'  <path d="M 1,9 V 2 Q 1,1 2,1 H 9" fill="none" stroke="{accent}" stroke-width="1.4" opacity="0.8" transform="translate(3,3)" />\n'
        f"  {_button_icon(icon_kind, 16, (height - 16) / 2, accent)}\n"
        f'  <text x="{text_x}" y="{height / 2 + 4.1}" font-family="{FONT_MONO}" '
        f'font-size="11.2" font-weight="700" letter-spacing="0.8" fill="{COLORS["text"]}">{esc(label)}</text>\n'
        f"</svg>\n"
    )


def render_stack(rows: Sequence[dict], mobile: bool = False) -> str:
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    total_items = sum(len(r["items"]) for r in rows)

    if not mobile:
        ix, iy, iw = 16, 10, w - 32
        row_h = 46
        ih = 76 + len(rows) * row_h + 28
        h = ih + iy * 2
        row_parts = []
        for idx, row in enumerate(rows):
            ry = iy + 68 + idx * row_h
            accent = COLORS[row["accent"]]
            if idx > 0:
                row_parts.append(
                    f'<line x1="{ix + 24}" y1="{ry - 1}" x2="{ix + iw - 24}" y2="{ry - 1}" '
                    f'stroke="{COLORS["border"]}" stroke-width="1" />'
                )
            row_parts.append(
                f'<circle cx="{ix + 30}" cy="{ry + row_h / 2}" r="3" fill="{accent}" />'
            )
            row_parts.append(
                f'<text x="{ix + 42}" y="{ry + row_h / 2 + 3.8}" class="mono" font-size="10.2" '
                f'font-weight="700" letter-spacing="0.7" fill="{accent}">{esc(row["category"])}</text>'
            )
            chip_svg, _ = tag_chips(
                ix + 184, ry + 11, iw - 208, row["items"], accent,
                font_size=10.2, height=24, gap_x=8, gap_y=6,
            )
            row_parts.append(chip_svg)

        pill_svg, pill_w = badge_pill(0, 0, f"{total_items} CORE TECH", COLORS["soft_indigo"], font_size=9.5, height=22, pad_x=10, tracking=0.55)
        pill_svg, _ = badge_pill(ix + iw - 24 - pill_w, iy + 19, f"{total_items} CORE TECH", COLORS["soft_indigo"], dot=True, font_size=9.5, height=22, pad_x=10, tracking=0.55)

        body = f"""
  <rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="10"
        fill="{COLORS['obsidian']}" stroke="{COLORS['border']}" stroke-width="1" />
  {corner_brackets(ix + 7, iy + 7, iw - 14, ih - 14, arm=10, color=COLORS['soft_indigo'], opacity=0.55)}
  <text x="{ix + 26}" y="{iy + 26}" class="mono" font-size="9.5" font-weight="600"
        letter-spacing="1.2" fill="{COLORS['soft_indigo']}">03 // SYSTEM STACK MATRIX</text>
  <text x="{ix + 26}" y="{iy + 47}" class="title-sans" font-size="18.5" font-weight="700"
        fill="{COLORS['text']}">Core Technologies</text>
  {pill_svg}
  <line x1="{ix}" y1="{iy + 60}" x2="{ix + iw}" y2="{iy + 60}" stroke="{COLORS['border']}" stroke-width="1" />
  {''.join(row_parts)}
  <text x="{ix + 26}" y="{iy + ih - 12}" class="mono" font-size="9" letter-spacing="0.7"
        fill="{COLORS['dim']}">{len(rows)} ARCHITECTURE LAYERS  •  {total_items} VERIFIED TOOLS</text>"""
    else:
        ix, iy, iw = 12, 8, w - 24
        y_cursor = iy + 68
        row_parts = []
        for idx, row in enumerate(rows):
            accent = COLORS[row["accent"]]
            if idx > 0:
                row_parts.append(
                    f'<line x1="{ix + 16}" y1="{y_cursor - 6}" x2="{ix + iw - 16}" y2="{y_cursor - 6}" '
                    f'stroke="{COLORS["border"]}" stroke-width="1" />'
                )
            row_parts.append(
                f'<circle cx="{ix + 22}" cy="{y_cursor + 6}" r="2.8" fill="{accent}" />'
            )
            row_parts.append(
                f'<text x="{ix + 32}" y="{y_cursor + 9.5}" class="mono" font-size="9.5" '
                f'font-weight="700" letter-spacing="0.7" fill="{accent}">{esc(row["category"])}</text>'
            )
            chip_svg, chip_h = tag_chips(
                ix + 18, y_cursor + 18, iw - 36, row["items"], accent,
                font_size=9.2, height=22, gap_x=6, gap_y=6,
            )
            row_parts.append(chip_svg)
            y_cursor += 18 + chip_h + 16

        ih = (y_cursor - iy) + 18
        h = ih + iy * 2
        body = f"""
  <rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="10"
        fill="{COLORS['obsidian']}" stroke="{COLORS['border']}" stroke-width="1" />
  <text x="{ix + 18}" y="{iy + 25}" class="mono" font-size="9" font-weight="600"
        letter-spacing="1.0" fill="{COLORS['soft_indigo']}">03 // SYSTEM STACK</text>
  <text x="{ix + 18}" y="{iy + 45}" class="title-sans" font-size="16" font-weight="700"
        fill="{COLORS['text']}">Core Technologies</text>
  <text x="{ix + iw - 18}" y="{iy + 44}" text-anchor="end" class="mono" font-size="9"
        fill="{COLORS['dim']}">{total_items} ITEMS</text>
  <line x1="{ix}" y1="{iy + 56}" x2="{ix + iw}" y2="{iy + 56}" stroke="{COLORS['border']}" stroke-width="1" />
  {''.join(row_parts)}
  <text x="{ix + 18}" y="{iy + ih - 10}" class="mono" font-size="8.6" letter-spacing="0.5"
        fill="{COLORS['dim']}">{len(rows)} LAYERS • {total_items} CORE TECHNOLOGIES</text>"""

    return svg_shell(
        w,
        h,
        "Core Tech Stack Matrix",
        f"4-row matrix of {total_items} technologies across languages, mobile & web, backend & data, and infra & web3.",
        body,
        f"dots-stack-{'m' if mobile else 'd'}",
    )


def _format_month(date_str: str) -> str:
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").strftime("%b").upper()
    except ValueError:
        return ""


def _bar_color(count: int, max_count: int, is_peak: bool) -> str:
    if is_peak:
        return COLORS["signal_amber"]
    if count <= 0:
        return COLORS["border"]
    ratio = math.sqrt(count) / math.sqrt(max(max_count, 1))
    if ratio >= 0.62:
        return COLORS["cyber_teal"]
    if ratio >= 0.38:
        return "#00A689"
    if ratio >= 0.18:
        return "#0B6E60"
    return "#0E4A45"


def render_activity(stats: dict, mobile: bool = False) -> str:
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    all_weeks = stats.get("weekly_contributions") or []
    weeks = all_weeks[-26:] if mobile else all_weeks[-52:]
    if not weeks:
        weeks = [{"week_start": "", "count": 0}]

    counts = [int(item.get("count", 0)) for item in weeks]
    max_count = max(max(counts), 1)
    sqrt_max = math.sqrt(max_count)
    peak_idx = counts.index(max(counts))
    peak_val = counts[peak_idx]
    peak_date = str(weeks[peak_idx].get("week_start", ""))
    total_window = sum(counts)
    avg_week = total_window / len(counts)
    active_weeks = sum(1 for c in counts if c > 0)

    if not mobile:
        h = 264
        ix, iy, iw, ih = 16, 10, w - 32, 244
        chart_x = ix + 56
        chart_y = iy + 78
        chart_w = iw - 82
        chart_h = 112
        bar_gap = 3.2
        bar_w = (chart_w - bar_gap * (len(weeks) - 1)) / len(weeks)
        pill_label = f"PEAK: {peak_val} / WK"
        pill_svg, pill_w = badge_pill(0, 0, pill_label, COLORS["signal_amber"], surface=COLORS["obsidian_alt"], dot=True, font_size=9.5, height=22, pad_x=10, tracking=0.55)
        pill_svg, _ = badge_pill(ix + iw - 24 - pill_w, iy + 19, pill_label, COLORS["signal_amber"], surface=COLORS["obsidian_alt"], dot=True, font_size=9.5, height=22, pad_x=10, tracking=0.55)
        title_txt = "52-Week Contribution Activity"
        range_label = "52-WEEK TELEMETRY"
        label_step = 4
    else:
        h = 238
        ix, iy, iw, ih = 12, 8, w - 24, 222
        chart_x = ix + 44
        chart_y = iy + 72
        chart_w = iw - 60
        chart_h = 98
        bar_gap = 3.5
        bar_w = (chart_w - bar_gap * (len(weeks) - 1)) / len(weeks)
        pill_label = f"PEAK {peak_val}"
        pill_svg, pill_w = badge_pill(0, 0, pill_label, COLORS["signal_amber"], surface=COLORS["obsidian_alt"], dot=True, font_size=8.8, height=20, pad_x=8, tracking=0.45)
        pill_svg, _ = badge_pill(ix + iw - 16 - pill_w, iy + 17, pill_label, COLORS["signal_amber"], surface=COLORS["obsidian_alt"], dot=True, font_size=8.8, height=20, pad_x=8, tracking=0.45)
        title_txt = "26-Week Activity"
        range_label = "26-WEEK TELEMETRY · SQRT"
        label_step = 4

    # Y-axis horizontal guides aligned to soft square-root scale (true numeric labels)
    mid_val = round(max_count / 2)
    grid_parts = []
    for val in (0, mid_val, max_count):
        ratio = (math.sqrt(val) / sqrt_max) if val > 0 else 0.0
        gy = chart_y + chart_h - ratio * chart_h
        dash = "" if val == 0 else 'stroke-dasharray="3 4"'
        grid_parts.append(
            f'<line x1="{chart_x}" y1="{gy:.1f}" x2="{chart_x + chart_w}" y2="{gy:.1f}" '
            f'stroke="{COLORS["border_bright"] if val == 0 else COLORS["border"]}" stroke-width="1" {dash} />'
        )
        grid_parts.append(
            f'<text x="{chart_x - 8}" y="{gy + 3.2:.1f}" text-anchor="end" class="mono" '
            f'font-size="8.8" fill="{COLORS["dim"]}">{val}</text>'
        )

    # Bars using soft square-root scale with 3px minimum height for non-zero weeks
    bar_parts = []
    for i, count in enumerate(counts):
        bx = chart_x + i * (bar_w + bar_gap)
        if count <= 0:
            bh = 2.0
        else:
            bh = max(3.0, (math.sqrt(count) / sqrt_max) * chart_h)
        by = chart_y + chart_h - bh
        is_peak = i == peak_idx and count > 0
        color = _bar_color(count, max_count, is_peak)
        delay = min(0.52, round(i * 0.01, 3))
        bar_parts.append(
            f'<rect class="grow" x="{bx:.2f}" y="{by:.2f}" width="{bar_w:.2f}" height="{bh:.2f}" '
            f'rx="2" fill="{color}" style="animation-delay: {delay}s;" />'
        )

    # Peak callout marker positioned safely inside chart bounds
    px = chart_x + peak_idx * (bar_w + bar_gap) + bar_w / 2
    callout_text = f"PEAK {peak_val} ({peak_date[5:]})" if (not mobile and len(peak_date) >= 10) else f"MAX {peak_val}"
    callout_w = round(est_mono_width(callout_text, 8.6, 0.3) + 12, 1)
    cx_box = max(chart_x, min(chart_x + chart_w - callout_w, px - callout_w / 2))
    cy_box = chart_y - 20
    peak_marker = (
        f'<line x1="{px:.1f}" y1="{chart_y - 2}" x2="{px:.1f}" y2="{chart_y + 1}" '
        f'stroke="{COLORS["signal_amber"]}" stroke-width="1.2" />'
        f'<rect x="{cx_box:.1f}" y="{cy_box}" width="{callout_w}" height="15" rx="3" '
        f'fill="{COLORS["obsidian_alt"]}" stroke="{COLORS["signal_amber"]}" stroke-opacity="0.7" stroke-width="0.9" />'
        f'<text x="{cx_box + callout_w / 2:.1f}" y="{cy_box + 10.6}" text-anchor="middle" '
        f'class="mono" font-size="8.4" font-weight="700" fill="{COLORS["signal_amber"]}">{esc(callout_text)}</text>'
    )

    # X-axis month labels
    month_parts = []
    last_month = ""
    for i, item in enumerate(weeks):
        if i % label_step != 0 and i != 0:
            continue
        m = _format_month(str(item.get("week_start", "")))
        if m and m != last_month:
            mx = chart_x + i * (bar_w + bar_gap) + bar_w / 2
            month_parts.append(
                f'<text x="{mx:.1f}" y="{chart_y + chart_h + 15}" text-anchor="middle" '
                f'class="mono" font-size="8.5" fill="{COLORS["dim"]}">{esc(m)}</text>'
            )
            last_month = m

    footer_left = f"TOTAL: {total_window}   •   AVG: {avg_week:.1f}/WK   •   ACTIVE: {active_weeks}/{len(weeks)} WKS"
    if mobile:
        footer_left = f"26W TOTAL: {total_window} • AVG: {avg_week:.1f}/WK"

    body = f"""
  <rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="10"
        fill="{COLORS['obsidian']}" stroke="{COLORS['border']}" stroke-width="1" />
  {corner_brackets(ix + 7, iy + 7, iw - 14, ih - 14, arm=10, color=COLORS['cyber_teal'], opacity=0.55)}
  <text x="{ix + (24 if not mobile else 16)}" y="{iy + 25}" class="mono" font-size="{9.5 if not mobile else 8.8}"
        font-weight="600" letter-spacing="1.1" fill="{COLORS['cyber_teal']}">04 // {range_label}</text>
  <text x="{ix + (24 if not mobile else 16)}" y="{iy + (46 if not mobile else 44)}" class="title-sans"
        font-size="{18 if not mobile else 15.5}" font-weight="700" fill="{COLORS['text']}">{esc(title_txt)}</text>
  {pill_svg}
  {''.join(grid_parts)}
  {''.join(bar_parts)}
  {peak_marker}
  {''.join(month_parts)}
  <line x1="{ix + 16}" y1="{iy + ih - 30}" x2="{ix + iw - 16}" y2="{iy + ih - 30}" stroke="{COLORS['border']}" stroke-width="1" />
  <text x="{ix + (24 if not mobile else 16)}" y="{iy + ih - 12}" class="mono" font-size="{9.2 if not mobile else 8.5}"
        letter-spacing="0.6" fill="{COLORS['muted']}">{esc(footer_left)}</text>
  {'' if mobile else f'<text x="{ix + iw - 24}" y="{iy + ih - 12}" text-anchor="end" class="mono" font-size="8.8" fill="{COLORS["dim"]}">SQRT SCALE  •  <tspan fill="{COLORS["signal_amber"]}">■ PEAK WEEK</tspan></text>'}"""

    return svg_shell(
        w,
        h,
        title_txt,
        f"{title_txt}: total {total_window}, average {avg_week:.1f} per week, peak {peak_val} contributions.",
        body,
        f"dots-act-{'m' if mobile else 'd'}",
    )


def render_contact(identity: dict, mobile: bool = False) -> str:
    w = MOBILE_WIDTH if mobile else DESKTOP_WIDTH
    if not mobile:
        h = 148
        ix, iy, iw, ih = 16, 10, w - 32, 128
        status_svg, status_w = badge_pill(0, 0, identity["status"], COLORS["cyber_teal"], surface=COLORS["deep_teal"], dot=True, pulse=True, font_size=9.5, height=22, pad_x=10, tracking=0.6)
        status_svg, _ = badge_pill(ix + iw - 24 - status_w, iy + 18, identity["status"], COLORS["cyber_teal"], surface=COLORS["deep_teal"], dot=True, pulse=True, font_size=9.5, height=22, pad_x=10, tracking=0.6)
        body = f"""
  <rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="10"
        fill="{COLORS['obsidian']}" stroke="{COLORS['border']}" stroke-width="1" />
  <rect x="{ix}" y="{iy}" width="{iw}" height="2.6" rx="1.3" fill="{COLORS['cyber_teal']}" />
  {corner_brackets(ix + 7, iy + 8, iw - 14, ih - 15, arm=10, color=COLORS['cyber_teal'], opacity=0.6)}
  <text x="{ix + 26}" y="{iy + 29}" class="mono" font-size="9.5" font-weight="600"
        letter-spacing="1.2" fill="{COLORS['cyber_teal']}">05 // ESTABLISH UPLINK</text>
  {status_svg}
  <text x="{ix + 26}" y="{iy + 65}" class="title-sans" font-size="22" font-weight="700"
        fill="{COLORS['text']}">Ready to Build Something Reliable</text>
  <text x="{ix + 26}" y="{iy + 89}" class="title-sans" font-size="13"
        fill="{COLORS['muted']}">Open to full-stack engineering, multi-agent AI systems, and high-impact open source collaborations.</text>
  <text x="{ix + 26}" y="{iy + 112}" class="mono" font-size="11"
        fill="{COLORS['sky_blue']}">DIRECT: {esc(identity['email_display'])}</text>
  <text x="{ix + iw - 26}" y="{iy + 112}" text-anchor="end" class="mono" font-size="9.5"
        letter-spacing="0.7" fill="{COLORS['dim']}">{esc(identity['location'].upper())}</text>"""
    else:
        h = 160
        ix, iy, iw, ih = 12, 8, w - 24, 144
        status_svg, status_w = badge_pill(0, 0, identity["status"], COLORS["cyber_teal"], surface=COLORS["deep_teal"], dot=True, pulse=True, font_size=8.8, height=20, pad_x=8, tracking=0.45)
        status_svg, _ = badge_pill(ix + iw - 16 - status_w, iy + 15, identity["status"], COLORS["cyber_teal"], surface=COLORS["deep_teal"], dot=True, pulse=True, font_size=8.8, height=20, pad_x=8, tracking=0.45)
        lines = wrap_text(
            "Open to full-stack, mobile, AI agents & open source collaborations.",
            iw - 34, 11.6,
        )
        lines_svg = "\n".join(
            f'<text x="{ix + 18}" y="{iy + 81 + i * 16}" class="title-sans" font-size="11.6" '
            f'fill="{COLORS["muted"]}">{esc(line)}</text>'
            for i, line in enumerate(lines)
        )
        body = f"""
  <rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="10"
        fill="{COLORS['obsidian']}" stroke="{COLORS['border']}" stroke-width="1" />
  <rect x="{ix}" y="{iy}" width="{iw}" height="2.4" rx="1.2" fill="{COLORS['cyber_teal']}" />
  {corner_brackets(ix + 6, iy + 7, iw - 12, ih - 13, arm=8, color=COLORS['cyber_teal'], opacity=0.6)}
  <text x="{ix + 18}" y="{iy + 29}" class="mono" font-size="8.8" font-weight="600"
        letter-spacing="0.9" fill="{COLORS['cyber_teal']}">05 // UPLINK</text>
  {status_svg}
  <text x="{ix + 18}" y="{iy + 61}" class="title-sans" font-size="18.5" font-weight="700"
        fill="{COLORS['text']}">Establish Uplink</text>
  {lines_svg}
  <text x="{ix + 18}" y="{iy + ih - 16}" class="mono" font-size="9.6"
        fill="{COLORS['sky_blue']}">{esc(identity['email_display'])}</text>"""

    return svg_shell(
        w,
        h,
        f"Contact {identity['name']}",
        f"Contact channels for {identity['name']}: LinkedIn, Hashnode, and {identity['email_display']}.",
        body,
        f"dots-contact-{'m' if mobile else 'd'}",
    )
