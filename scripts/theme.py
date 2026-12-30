"""Obsidian Telemetry Deck — visual identity, palette, typography, and layout tokens."""

from __future__ import annotations

# Core color palette — Obsidian Command / aerospace telemetry aesthetic
COLORS = {
    "void": "#07090F",            # Outer canvas
    "obsidian": "#0F141F",        # Card surface
    "obsidian_alt": "#0B1019",    # Recessed inner well / track
    "border": "#1E293B",          # Crisp 1px borders
    "border_bright": "#334155",   # Subtle highlighted hairline
    "deep_teal": "#042F2E",       # Primary accent surface
    "electric_slate": "#162032",  # Secondary accent surface
    "cyber_teal": "#00D4AA",      # Primary accent
    "sky_blue": "#38BDF8",        # Secondary accent / links
    "signal_amber": "#F59E0B",    # Peak / caution / active PR telemetry
    "soft_indigo": "#818CF8",     # Tertiary accent / AI / stack
    "text": "#F1F5F9",            # Primary text
    "muted": "#94A3B8",           # Secondary / metadata text
    "dim": "#64748B",             # Subtle grid / footer label text
    "grid_dot": "#1B263B",        # Dot-grid background texture
    "scanline": "#0E1624",        # Subtle telemetry rule
}

# System font stacks (zero external font requests)
FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace"

# Responsive SVG widths
DESKTOP_WIDTH = 880
MOBILE_WIDTH = 440

# Spacing & radii
PAD_DESKTOP = 28
PAD_MOBILE = 20
RADIUS_CARD = 12
RADIUS_INNER = 8
RADIUS_PILL = 8
STROKE_CARD = 1

# Shared SVG CSS animations (respecting prefers-reduced-motion)
SVG_STYLE = f"""
    .title-sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
    .pulse {{
      animation: pulse-beacon 2.2s ease-in-out infinite;
    }}
    .pulse-ring {{
      transform-box: fill-box;
      transform-origin: center;
      animation: pulse-ring 2.2s ease-out infinite;
    }}
    .grow {{
      transform-box: fill-box;
      transform-origin: center bottom;
      animation: bar-grow 0.75s cubic-bezier(0.22, 1, 0.36, 1) both;
    }}
    @keyframes pulse-beacon {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.48; }}
    }}
    @keyframes pulse-ring {{
      0% {{ transform: scale(1); opacity: 0.75; }}
      70%, 100% {{ transform: scale(2.4); opacity: 0; }}
    }}
    @keyframes bar-grow {{
      0% {{ transform: scaleY(0.06); opacity: 0.35; }}
      100% {{ transform: scaleY(1); opacity: 1; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .pulse, .pulse-ring, .grow {{
        animation: none !important;
        transform: none !important;
        opacity: 1 !important;
      }}
      .pulse-ring {{
        opacity: 0 !important;
      }}
    }}
"""
