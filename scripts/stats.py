#!/usr/bin/env python3
"""Fetch live GitHub telemetry stats via GraphQL API, falling back to stats.json."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATS_PATH = ROOT / "scripts" / "stats.json"

sys.path.insert(0, str(ROOT / "scripts"))
from content import EXTERNAL_OSS, IDENTITY  # noqa: E402

GRAPHQL_URL = "https://api.github.com/graphql"


def get_token() -> str | None:
    """Resolve GITHUB_TOKEN from environment or `gh auth token` if available."""
    for var in ("GITHUB_TOKEN", "GH_TOKEN"):
        value = os.environ.get(var, "").strip()
        if value:
            return value
    try:
        proc = subprocess.run(
            ["gh", "auth", "token"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        token = proc.stdout.strip()
        if proc.returncode == 0 and token:
            return token
    except (FileNotFoundError, subprocess.SubprocessError):
        pass
    return None


def build_query(username: str) -> str:
    """Build a single GraphQL query for user telemetry and external OSS PR counts."""
    search_aliases: list[str] = []
    for idx, org in enumerate(EXTERNAL_OSS):
        repo = org["repo"]
        search_aliases.append(
            f'merged_{idx}: search(query: "repo:{repo} is:pr is:merged author:{username}", '
            f'type: ISSUE, first: 1) {{ issueCount }}'
        )
        search_aliases.append(
            f'open_{idx}: search(query: "repo:{repo} is:pr is:open author:{username}", '
            f'type: ISSUE, first: 1) {{ issueCount }}'
        )
    aliases_block = "\n  ".join(search_aliases)
    return f"""
query {{
  user(login: "{username}") {{
    contributionsCollection {{
      totalCommitContributions
      restrictedContributionsCount
      totalIssueContributions
      totalPullRequestContributions
      contributionCalendar {{
        totalContributions
        weeks {{
          firstDay
          contributionDays {{
            contributionCount
          }}
        }}
      }}
    }}
  }}
  {aliases_block}
}}
""".strip()


def graphql_request(query: str, token: str) -> dict:
    payload = json.dumps({"query": query}).encode("utf-8")
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "obsidian-telemetry-deck/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("errors"):
        raise RuntimeError(f"GraphQL errors: {data['errors']}")
    return data["data"]


def load_fallback() -> dict:
    if not STATS_PATH.exists():
        raise FileNotFoundError(f"Fallback stats file missing: {STATS_PATH}")
    return json.loads(STATS_PATH.read_text(encoding="utf-8"))


def main() -> int:
    username = IDENTITY["handle"]
    fallback = load_fallback()
    token = get_token()

    if not token:
        print(
            "[stats] No GITHUB_TOKEN / gh auth token found — "
            f"keeping fallback snapshot from {STATS_PATH.relative_to(ROOT)}."
        )
        return 0

    try:
        data = graphql_request(build_query(username), token)
    except (urllib.error.URLError, TimeoutError, RuntimeError, ValueError) as exc:
        print(
            f"[stats] Warning: GitHub GraphQL request failed ({exc}); "
            "keeping existing stats.json snapshot.",
            file=sys.stderr,
        )
        return 0

    collection = (data.get("user") or {}).get("contributionsCollection") or {}
    calendar = collection.get("contributionCalendar") or {}
    weeks_raw = calendar.get("weeks") or []

    weekly = []
    for week in weeks_raw[-52:]:
        total = sum(day.get("contributionCount", 0) for day in week.get("contributionDays", []))
        weekly.append(
            {
                "week_start": week.get("firstDay", ""),
                "count": total,
            }
        )

    oss_prs: dict[str, dict[str, int]] = {}
    external_merged_total = 0
    for idx, org in enumerate(EXTERNAL_OSS):
        merged = int(((data.get(f"merged_{idx}") or {}).get("issueCount")) or 0)
        opened = int(((data.get(f"open_{idx}") or {}).get("issueCount")) or 0)
        oss_prs[org["repo"]] = {"merged": merged, "open": opened}
        external_merged_total += merged

    # Preserve fallback counts if a repo search unexpectedly returns 0 while live query succeeded
    commits = int(collection.get("totalCommitContributions") or 0)
    contributions = int(calendar.get("totalContributions") or fallback["contributions"])
    issues = int(collection.get("totalIssueContributions") or 0)

    updated = {
        "username": username,
        "source": "github-graphql",
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "window_label": "LAST 12 MONTHS",
        "contributions": contributions,
        "commits": commits if commits > 0 else fallback["commits"],
        "external_merged_prs": (
            external_merged_total
            if external_merged_total > 0
            else fallback["external_merged_prs"]
        ),
        "issues": issues if issues > 0 else fallback["issues"],
        "oss_prs": oss_prs if external_merged_total > 0 else fallback["oss_prs"],
        "weekly_contributions": weekly if len(weekly) >= 26 else fallback["weekly_contributions"],
    }

    STATS_PATH.write_text(json.dumps(updated, indent=2) + "\n", encoding="utf-8")
    print(
        f"[stats] Updated {STATS_PATH.relative_to(ROOT)} from GitHub GraphQL: "
        f"{updated['contributions']} contributions, {updated['commits']} commits, "
        f"{updated['external_merged_prs']} external merged PRs, {updated['issues']} issues."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
