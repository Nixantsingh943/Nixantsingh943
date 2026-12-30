#!/usr/bin/env python3
"""Build all Obsidian Telemetry Deck SVG panels and pill buttons into assets/."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
STATS_PATH = ROOT / "scripts" / "stats.json"

sys.path.insert(0, str(ROOT / "scripts"))
from content import EXTERNAL_OSS, IDENTITY, PROJECTS, STACK_ROWS  # noqa: E402
from panels import (  # noqa: E402
    render_activity,
    render_contact,
    render_hero,
    render_oss_card,
    render_pill_button,
    render_project_card,
    render_section_header,
    render_stack,
    render_telemetry,
)
from theme import COLORS  # noqa: E402


def write_svg(filename: str, content: str) -> None:
    path = ASSETS_DIR / filename
    path.write_text(content, encoding="utf-8")


def merge_live_oss(stats: dict) -> list[dict]:
    """Overlay live PR counts from stats.json onto EXTERNAL_OSS without mutating content.py."""
    oss_stats = stats.get("oss_prs") or {}
    merged_list = []
    for org in EXTERNAL_OSS:
        entry = dict(org)
        live = oss_stats.get(org["repo"])
        if isinstance(live, dict):
            merged_val = int(live.get("merged", entry["merged_prs"]))
            open_val = int(live.get("open", entry.get("open_prs", 0)))
            entry["merged_prs"] = merged_val
            entry["open_prs"] = open_val
            if open_val > 0:
                entry["count_note"] = f"MERGED · +{open_val} OPEN"
            else:
                entry["count_note"] = "MERGED PRs"
        merged_list.append(entry)
    return merged_list


def main() -> int:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    stats = json.loads(STATS_PATH.read_text(encoding="utf-8"))
    oss_orgs = merge_live_oss(stats)
    total_ext_merged = int(stats.get("external_merged_prs", sum(o["merged_prs"] for o in oss_orgs)))

    # 1. Hero
    for mobile, suffix in ((False, ""), (True, "-mobile")):
        write_svg(f"hero{suffix}.svg", render_hero(IDENTITY, mobile=mobile))

    # 2. Telemetry KPI deck
    for mobile, suffix in ((False, ""), (True, "-mobile")):
        write_svg(f"telemetry{suffix}.svg", render_telemetry(stats, mobile=mobile))

    # 3. Open Source header & cards (3 verified external orgs)
    for mobile, suffix in ((False, ""), (True, "-mobile")):
        write_svg(
            f"oss-header{suffix}.svg",
            render_section_header(
                index_label="01 // OPEN SOURCE TELEMETRY",
                title="Verified External Contributions",
                subtitle="Excludes hackathon team fork",
                pill_text=f"{total_ext_merged} MERGED EXTERNAL PRs",
                accent=COLORS["cyber_teal"],
                pattern_key="oss",
                mobile=mobile,
            ),
        )
        for org in oss_orgs:
            write_svg(
                f"oss-{org['slug']}{suffix}.svg",
                render_oss_card(org, total_ext_merged, mobile=mobile),
            )

    # 4. Featured Projects header, cards & pill buttons
    for mobile, suffix in ((False, ""), (True, "-mobile")):
        write_svg(
            f"projects-header{suffix}.svg",
            render_section_header(
                index_label="02 // FEATURED SYSTEMS",
                title="Flagship & Production Builds",
                subtitle="Multi-agent, MERN & hackathon builds",
                pill_text=f"{len(PROJECTS)} PRIMARY REPOS",
                accent=COLORS["sky_blue"],
                pattern_key="proj",
                mobile=mobile,
            ),
        )
        for project in PROJECTS:
            write_svg(
                f"project-{project['slug']}{suffix}.svg",
                render_project_card(project, mobile=mobile),
            )

    for project in PROJECTS:
        for btn in project["buttons"]:
            write_svg(
                btn["filename"],
                render_pill_button(
                    label=btn["label"],
                    alt=btn["alt"],
                    accent_key=btn["accent"],
                    surface_key=btn["surface"],
                    icon_kind=btn["icon"],
                    width=btn.get("width"),
                    height=42,
                ),
            )

    # 5. Core Tech Stack
    for mobile, suffix in ((False, ""), (True, "-mobile")):
        write_svg(f"stack{suffix}.svg", render_stack(STACK_ROWS, mobile=mobile))

    # 6. Contribution Activity Bar Chart (52-week desktop / 26-week mobile)
    for mobile, suffix in ((False, ""), (True, "-mobile")):
        write_svg(f"activity{suffix}.svg", render_activity(stats, mobile=mobile))

    # 7. Contact card & 3 pill CTA buttons (LinkedIn, Hashnode, Email)
    for mobile, suffix in ((False, ""), (True, "-mobile")):
        write_svg(f"contact{suffix}.svg", render_contact(IDENTITY, mobile=mobile))

    for link in IDENTITY["links"]:
        write_svg(
            f"btn-contact-{link['key']}.svg",
            render_pill_button(
                label=link["label"],
                alt=link["alt"],
                accent_key=link["accent"],
                surface_key=link["surface"],
                icon_kind=link["icon"],
                width=link.get("pill_width"),
                height=42,
            ),
        )

    svgs = sorted(ASSETS_DIR.glob("*.svg"))
    print(f"[build] Generated {len(svgs)} SVG assets in {ASSETS_DIR.relative_to(ROOT)}/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
