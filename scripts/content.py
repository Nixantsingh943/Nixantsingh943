"""Single source of truth for Nishant Singh's GitHub profile content."""

from __future__ import annotations

IDENTITY = {
    "name": "Nishant Singh",
    "handle": "Nixantsingh943",
    "location": "NIT Hamirpur • India",
    "status": "OPEN TO COLLAB",
    "deck_title": "OBSIDIAN TELEMETRY DECK",
    "deck_rev": "REV 2.6",
    "roles": ["FULL-STACK", "MOBILE / EXPO", "AI AGENTS", "OPEN SOURCE"],
    "bio": (
        "Software developer at NIT Hamirpur building scalable full-stack web apps, "
        "mobile products, and multi-agent AI systems. I combine strong DSA and "
        "system design fundamentals with clean, well-documented code."
    ),
    "links": [
        {
            "key": "linkedin",
            "label": "LINKEDIN",
            "alt": "Connect with Nishant Singh on LinkedIn",
            "url": "https://www.linkedin.com/in/nishant-singh-586315325/",
            "accent": "sky_blue",
            "surface": "electric_slate",
            "icon": "in",
            "pill_width": 168,
        },
        {
            "key": "hashnode",
            "label": "HASHNODE",
            "alt": "Read Nishant Singh's engineering blog on Hashnode",
            "url": "https://hashnode.com/@nixant943",
            "accent": "soft_indigo",
            "surface": "electric_slate",
            "icon": "hn",
            "pill_width": 168,
        },
        {
            "key": "email",
            "label": "EMAIL",
            "alt": "Email Nishant Singh at niahuthakurnishant943@gmail.com",
            "url": "mailto:niahuthakurnishant943@gmail.com",
            "accent": "cyber_teal",
            "surface": "deep_teal",
            "icon": "mail",
            "pill_width": 152,
        },
    ],
    "email_display": "niahuthakurnishant943@gmail.com",
    "github_url": "https://github.com/Nixantsingh943",
}

# Verified external open source contributions (52 merged external PRs)
# Explicitly excludes team hackathon fork Resume-Mountain.
EXTERNAL_OSS = [
    {
        "slug": "meshery",
        "repo": "meshery/meshery",
        "owner": "meshery",
        "name": "meshery",
        "channel": "OSS-01",
        "merged_prs": 46,
        "open_prs": 0,
        "count_note": "MERGED PRs",
        "badge": "CNCF SANDBOX",
        "summary": "Go server fixes, UI improvements & codebase audits",
        "detail": "Primary external upstream target · 88.5% share of verified external merges",
        "url": "https://github.com/meshery/meshery/pulls?q=is%3Apr+is%3Amerged+author%3ANixantsingh943",
        "accent": "cyber_teal",
        "surface": "deep_teal",
        "status": "ACTIVE",
    },
    {
        "slug": "blowhorn",
        "repo": "blowhorn-ai/blowhorn-site",
        "owner": "blowhorn-ai",
        "name": "blowhorn-site",
        "channel": "OSS-02",
        "merged_prs": 5,
        "open_prs": 0,
        "count_note": "MERGED PRs",
        "badge": "CI & WEB",
        "summary": "CI checks & site fixes",
        "detail": "Automated validation pipelines and production frontend corrections",
        "url": "https://github.com/blowhorn-ai/blowhorn-site/pulls?q=is%3Apr+is%3Amerged+author%3ANixantsingh943",
        "accent": "sky_blue",
        "surface": "electric_slate",
        "status": "MERGED",
    },
    {
        "slug": "nomistakes",
        "repo": "kunchenguid/no-mistakes",
        "owner": "kunchenguid",
        "name": "no-mistakes",
        "channel": "OSS-03",
        "merged_prs": 1,
        "open_prs": 1,
        "count_note": "MERGED · +1 OPEN",
        "badge": "IN FLIGHT",
        "summary": "PR #1871 merged, #1877 active",
        "detail": "Continuous contribution track with active upstream review in progress",
        "url": "https://github.com/kunchenguid/no-mistakes/pulls?q=is%3Apr+is%3Amerged+author%3ANixantsingh943",
        "accent": "signal_amber",
        "surface": "electric_slate",
        "status": "OPEN #1877",
    },
]

# Featured Projects (3 main projects)
PROJECTS = [
    {
        "slug": "amira",
        "code": "SYS-01",
        "tier": "FLAGSHIP HERO",
        "name": "AMIRA",
        "subtitle": "Autonomous Multi-Agent Safety Platform",
        "repo": "https://github.com/Nixantsingh943/amira-safety-ai",
        "fork_note": None,
        "summary": (
            "Autonomous multi-agent personal safety platform — Expo/React Native app, "
            "Node/Redis/BullMQ/Socket.IO backend & live Guardian Command dashboard."
        ),
        "accent": "cyber_teal",
        "surface": "deep_teal",
        "tags": [
            "TypeScript",
            "React Native / Expo",
            "Node.js",
            "Redis / BullMQ",
            "Socket.IO",
        ],
        "buttons": [
            {
                "filename": "btn-amira-source.svg",
                "label": "SOURCE",
                "alt": "View AMIRA source code on GitHub",
                "url": "https://github.com/Nixantsingh943/amira-safety-ai",
                "accent": "cyber_teal",
                "surface": "deep_teal",
                "icon": "code",
                "width": 134,
            },
            {
                "filename": "btn-amira-sandbox.svg",
                "label": "LIVE SANDBOX",
                "alt": "Open AMIRA live tracking sandbox",
                "url": "https://amira-22213.web.app/track/",
                "accent": "sky_blue",
                "surface": "electric_slate",
                "icon": "radar",
                "width": 168,
            },
            {
                "filename": "btn-amira-demo.svg",
                "label": "DEMO VIDEO",
                "alt": "Watch AMIRA demo video on YouTube",
                "url": "https://youtu.be/zS6-rvfkAZc",
                "accent": "signal_amber",
                "surface": "electric_slate",
                "icon": "play",
                "width": 156,
            },
            {
                "filename": "btn-amira-apk.svg",
                "label": "APK v1.0.0",
                "alt": "Download AMIRA Android APK v1.0.0 release",
                "url": "https://github.com/Nixantsingh943/amira-safety-ai/releases/tag/v1.0.0",
                "accent": "soft_indigo",
                "surface": "electric_slate",
                "icon": "download",
                "width": 146,
            },
        ],
    },
    {
        "slug": "hillconnect",
        "code": "SYS-02",
        "tier": "PRODUCTION BUILD",
        "name": "HillConnect",
        "subtitle": "Mountain & Remote Community Platform",
        "repo": "https://github.com/Nixantsingh943/hill_connect2.0",
        "fork_note": None,
        "summary": (
            "Community-driven MERN platform for mountain & remote regions: ride sharing, "
            "homestays, tool sharing & local events."
        ),
        "accent": "sky_blue",
        "surface": "electric_slate",
        "tags": ["JavaScript", "MongoDB", "Express", "React", "Node.js"],
        "buttons": [
            {
                "filename": "btn-hillconnect-source.svg",
                "label": "SOURCE",
                "alt": "View HillConnect source code on GitHub",
                "url": "https://github.com/Nixantsingh943/hill_connect2.0",
                "accent": "sky_blue",
                "surface": "electric_slate",
                "icon": "code",
                "width": 134,
            },
        ],
    },
    {
        "slug": "resumemountain",
        "code": "SYS-03",
        "tier": "TEAM HACKATHON",
        "name": "Resume Mountain",
        "subtitle": "Evidence-Grounded Recruitment Intelligence",
        "repo": "https://github.com/Nixantsingh943/Resume-Mountain",
        "fork_note": "Fork of TanmayThakur2209/Resume-Mountain",
        "summary": (
            "Evidence-grounded recruitment intelligence platform built for a hackathon. "
            "Contributed 5 merged team PRs covering security, rubric filters, validation, tests & docs."
        ),
        "accent": "soft_indigo",
        "surface": "electric_slate",
        "tags": ["TypeScript", "PLpgSQL", "CSS", "HTML"],
        "buttons": [
            {
                "filename": "btn-resumemountain-fork.svg",
                "label": "FORK REPO",
                "alt": "View Resume Mountain fork repository on GitHub",
                "url": "https://github.com/Nixantsingh943/Resume-Mountain",
                "accent": "soft_indigo",
                "surface": "electric_slate",
                "icon": "fork",
                "width": 146,
            },
            {
                "filename": "btn-resumemountain-prs.svg",
                "label": "MY 5 TEAM PRs",
                "alt": "View Nishant Singh's 5 merged team PRs on TanmayThakur2209/Resume-Mountain",
                "url": "https://github.com/TanmayThakur2209/Resume-Mountain/pulls?q=is%3Apr+is%3Amerged+author%3ANixantsingh943",
                "accent": "cyber_teal",
                "surface": "deep_teal",
                "icon": "pr",
                "width": 168,
            },
        ],
    },
]

# Core Tech Stack (4-row compact matrix, 24 items total)
STACK_ROWS = [
    {
        "category": "LANGUAGES",
        "accent": "cyber_teal",
        "items": ["C++", "Java", "Python", "TypeScript", "Go", "JavaScript"],
    },
    {
        "category": "MOBILE & WEB",
        "accent": "sky_blue",
        "items": ["React Native / Expo", "Flutter", "React", "Next.js", "Tailwind"],
    },
    {
        "category": "BACKEND & DATA",
        "accent": "soft_indigo",
        "items": [
            "Node.js",
            "Express",
            "GraphQL",
            "Redis / BullMQ",
            "PostgreSQL",
            "MongoDB",
            "Firebase",
        ],
    },
    {
        "category": "INFRA & WEB3",
        "accent": "signal_amber",
        "items": ["Docker", "Kubernetes", "Linux", "Git", "Ethereum", "Solana"],
    },
]
