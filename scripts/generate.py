#!/usr/bin/env python3
"""Genera el README pixel-art de nikucode y sus SVGs.

Datos reales: perfil, repos, lenguajes, contribuciones, últimos commits y clima.
Solo usa la biblioteca estándar, salvo Pillow (opcional) para pixelar el avatar.
"""

from __future__ import annotations

import base64
import hashlib
import io
import json
import math
import os
import random
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

USER = os.environ.get("PROFILE_USER", "nikucode")
LOCATION_NAME = os.environ.get("LOCATION_NAME", "Chile")
LATITUDE = os.environ.get("LATITUDE", "-33.4489")
LONGITUDE = os.environ.get("LONGITUDE", "-70.6693")
TIMEZONE = os.environ.get("TIMEZONE", "America/Santiago")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
GRAPHQL_URL = "https://api.github.com/graphql"

LANG_COLORS = {
    "Python": "#3572A5",
    "Dart": "#00B4AB",
    "Jupyter Notebook": "#DA5B0B",
    "C++": "#f34b7d",
    "C": "#555555",
    "TeX": "#3D6117",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "QML": "#44a51c",
    "Shell": "#89e051",
    "GDScript": "#355570",
    "C#": "#178600",
    "Rust": "#dea584",
    "Go": "#00ADD8",
    "Java": "#b07219",
    "Kotlin": "#A97BFF",
    "Lua": "#000080",
    "Ruby": "#701516",
    "PHP": "#4F5D95",
}

LEARNING_NOTEBOOKS = [
    {
        "number": "01",
        "project": "MiniNeutron",
        "title": "del fenómeno físico al dato — Volumen I",
        "subtitle": "fundamentos de instrumentación científica.",
        "links": [
            (
                "Cuaderno PDF",
                "https://nikucode.github.io/MiniNeutron/volumen-01/main.pdf",
            ),
            (
                "Laboratorio interactivo",
                "https://nikucode.github.io/MiniNeutron/volumen-01/laboratorio.html",
            ),
            ("Página educativa", "https://nikucode.github.io/MiniNeutron/"),
            ("Repositorio", "https://github.com/nikucode/MiniNeutron"),
        ],
    },
]

# ---------------------------------------------------------------------------
# Fuente pixel 5x7
# ---------------------------------------------------------------------------

_RAW_FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "01010", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10011", "10101", "10101", "10101", "11001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000",) * 7,
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "<": ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    ":": ("00000", "00100", "00000", "00000", "00000", "00100", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00000", "00100"),
    ",": ("00000", "00000", "00000", "00000", "00000", "00100", "01000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "|": ("00100",) * 7,
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "%": ("10001", "10010", "00100", "00100", "01000", "10001", "10001"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "'": ("00100", "00100", "00000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "@": ("01110", "10001", "10111", "10101", "10111", "10000", "01110"),
    "·": ("00000", "00000", "00000", "00100", "00000", "00000", "00000"),
    "°": ("01100", "10010", "01100", "00000", "00000", "00000", "00000"),
}
FONT = {k: "\n".join(v) for k, v in _RAW_FONT.items()}


def pixel_width(text: str, scale: int, spacing: int = 0) -> int:
    if not text:
        return 0
    return len(text) * (5 + 1 + spacing) * scale - (1 + spacing) * scale


def pixel_text(
    text: str,
    x: float,
    y: float,
    scale: int,
    fill: str,
    anchor: str = "start",
    spacing: int = 0,
    cls: str = "",
) -> str:
    """Dibuja texto con la fuente 5x7 como rectángulos."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(char for char in text if not unicodedata.combining(char))
    text = text.upper()
    width = pixel_width(text, scale, spacing)
    if anchor == "middle":
        x -= width / 2
    elif anchor == "end":
        x -= width
    x = round(x)
    y = round(y)
    out = []
    advance = (6 + spacing) * scale
    for index, char in enumerate(text):
        glyph = FONT.get(char, FONT["?"])
        gx = x + index * advance
        for row, bits in enumerate(glyph.split("\n")):
            col = 0
            while col < 5:
                if bits[col] == "1":
                    end = col
                    while end < 5 and bits[end] == "1":
                        end += 1
                    out.append(
                        f'<rect x="{gx + col * scale}" y="{y + row * scale}" '
                        f'width="{(end - col) * scale}" height="{scale}" fill="{fill}"/>'
                    )
                    col = end
                else:
                    col += 1
    body = "".join(out)
    if cls:
        return f'<g class="{cls}">{body}</g>'
    return body


# ---------------------------------------------------------------------------
# Utilidades SVG
# ---------------------------------------------------------------------------


def esc(value: str) -> str:
    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def rect(x, y, w, h, fill, extra: str = "") -> str:
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
        f'fill="{fill}" {extra}/>'
    )


def svg_doc(width: int, height: int, body: str, defs: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
        f'height="{height}" viewBox="0 0 {width} {height}" role="img">'
        f"<defs>{defs}</defs>{body}</svg>\n"
    )


def wrap_text(text: str, limit: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    line = ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if len(candidate) <= limit or not line:
            line = candidate
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


# ---------------------------------------------------------------------------
# Paletas
# ---------------------------------------------------------------------------

COMMON = {
    "screen": "#0b1220",
    "screen_text": "#a9e7c0",
    "screen_dim": "#5f8f7a",
    "sky_day": "#7ec8f0",
    "sky_night": "#0d1730",
    "star": "#f3e9c7",
    "sun": "#ffd75e",
    "cloud": "#f7f3e8",
    "cloud_shade": "#d9d3c4",
    "rain": "#78b9e8",
    "snow": "#f7f3e8",
    "storm": "#ffd75e",
    "wood": "#8a5a3b",
    "wood_light": "#a86f48",
    "wood_dark": "#5f3b27",
    "leaf": "#4fae63",
    "leaf_dark": "#3a8a4c",
    "pot": "#b5623c",
    "pot_dark": "#8e4527",
    "cat": "#e8b27a",
    "cat_dark": "#c98f57",
    "cat_dark2": "#a9713f",
    "robot": "#272731",
    "robot_light": "#3c3c49",
    "robot_dark": "#15151b",
    "robot_ear": "#ff8fbf",
    "robot_ear_dark": "#c95c92",
    "robot_eye": "#f7f3e8",
    "robot_pupil": "#17171f",
    "robot_metal": "#9aa4b2",
    "robot_grille": "#707080",
    "robot_led": "#7ee2ff",
    "paper": "#f3e9c7",
    "paper_shade": "#d8cba8",
    "ink": "#12161f",
    "hud_green": "#7ee2a8",
    "hud_amber": "#f2cc60",
    "hud_rose": "#ff9bb3",
    "hud_blue": "#8fc7ff",
}

PALETTES = {
    "dark": {
        **COMMON,
        "wall": "#1b2033",
        "wall_line": "#222941",
        "wall_glow": "#252d4a",
        "floor": "#382823",
        "floor_line": "#2b1e1a",
        "floor_light": "#46312a",
        "trim": "#2b3145",
        "panel": "#0f141e",
        "panel_line": "#2c3446",
        "text": "#e6edf3",
        "muted": "#8b98ab",
        "accent": "#7ee2a8",
        "accent_soft": "#3fb950",
        "card_panel": "#121824",
        "card_line": "#2b3446",
        "hud_bg": "#0d1117",
        "hud_line": "#30363d",
        "contrib": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
        "legend_empty": "#21262d",
        "shadow": "#05070c",
        "frame": "#2b3145",
        "frame_light": "#3b435c",
    },
    "light": {
        **COMMON,
        "wall": "#f5e7d2",
        "wall_line": "#efdfc6",
        "wall_glow": "#fbf1df",
        "floor": "#dcb992",
        "floor_line": "#c9a37a",
        "floor_light": "#e6c6a3",
        "trim": "#b98d63",
        "panel": "#fffaf0",
        "panel_line": "#e4d4ba",
        "text": "#2b2a33",
        "muted": "#7d6f60",
        "accent": "#1a7f37",
        "accent_soft": "#2da44e",
        "card_panel": "#fffaf0",
        "card_line": "#e4d4ba",
        "hud_bg": "#fffaf0",
        "hud_line": "#e4d4ba",
        "contrib": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
        "legend_empty": "#ebedf0",
        "shadow": "#d8c3a5",
        "frame": "#8a6a4f",
        "frame_light": "#a98362",
    },
}


# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------


def http_json(url: str, headers: dict | None = None):
    merged = {"User-Agent": "nikucode-readme"}
    if TOKEN and "api.github.com" in url:
        merged["Authorization"] = f"bearer {TOKEN}"
    merged.update(headers or {})
    request = urllib.request.Request(url, headers=merged)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def http_bytes(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "nikucode-readme"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def fetch_profile() -> dict:
    return http_json(f"https://api.github.com/users/{USER}")


def fetch_repos() -> list[dict]:
    repos = http_json(
        f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed"
    )
    result = []
    for repo in repos:
        if repo.get("fork") or repo.get("name", "").lower() == USER.lower():
            continue
        result.append(repo)
    return result


def fetch_languages(repos: list[dict]) -> list[tuple[str, int, float]]:
    totals: dict[str, int] = {}
    for repo in repos[:12]:
        try:
            data = http_json(repo["languages_url"])
        except Exception:
            continue
        for name, size in data.items():
            totals[name] = totals.get(name, 0) + int(size)
    total = sum(totals.values()) or 1
    ranked = sorted(totals.items(), key=lambda item: item[1], reverse=True)
    return [(name, size, 100.0 * size / total) for name, size in ranked[:6]]


def fetch_events(limit: int = 7) -> list[str]:
    try:
        events = http_json(
            f"https://api.github.com/users/{USER}/events/public?per_page=100"
        )
    except Exception:
        return []
    lines: list[str] = []
    for event in events:
        if event.get("type") != "PushEvent":
            continue
        repo = event.get("repo", {}).get("name", "").split("/")[-1]
        commits = event.get("payload", {}).get("commits") or []
        if commits:
            message = commits[-1].get("message", "").splitlines()[0].strip()
        else:
            size = event.get("payload", {}).get("size", 0)
            message = f"push de {size} commit{'s' if size != 1 else ''}"
        lines.append(f"{repo}: {message}")
        if len(lines) >= limit:
            break
    return lines


def fetch_recent_commits(repos: list[dict], limit: int = 7) -> list[str]:
    """Mensajes reales de commits recientes, ordenados por fecha."""
    entries: list[tuple[str, str]] = []
    for repo in repos[:8]:
        try:
            commits = http_json(
                f"https://api.github.com/repos/{USER}/{repo['name']}"
                "/commits?per_page=3"
            )
        except Exception:
            continue
        for commit in commits:
            message = commit.get("commit", {}).get("message", "").splitlines()
            date = commit.get("commit", {}).get("committer", {}).get("date", "")
            if message:
                entries.append((date, f"{repo['name']}: {message[0].strip()}"))
    entries.sort(reverse=True)
    lines: list[str] = []
    seen: set[str] = set()
    for _, line in entries:
        if line in seen:
            continue
        seen.add(line)
        lines.append(line)
        if len(lines) >= limit:
            break
    return lines


def fetch_contributions() -> dict:
    empty = {
        "weeks": [],
        "total": 0,
        "commits": 0,
        "prs": 0,
        "issues": 0,
        "stars": 0,
        "current_streak": 0,
        "best_streak": 0,
    }
    if not TOKEN:
        return empty

    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          contributionCalendar {
            totalContributions
            weeks {
              firstDay
              contributionDays { date contributionCount weekday }
            }
          }
        }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
          nodes { stargazerCount }
        }
      }
    }
    """
    try:
        payload = json.dumps({"query": query, "variables": {"login": USER}}).encode()
        request = urllib.request.Request(
            GRAPHQL_URL,
            data=payload,
            headers={
                "User-Agent": "nikucode-readme",
                "Authorization": f"bearer {TOKEN}",
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))
        user = data["data"]["user"]
        collection = user["contributionsCollection"]
        calendar = collection["contributionCalendar"]
        weeks = calendar["weeks"]
        days = [
            day
            for week in weeks
            for day in week["contributionDays"]
        ]
        stars = sum(r["stargazerCount"] for r in user["repositories"]["nodes"])

        best = 0
        run = 0
        for day in sorted(days, key=lambda d: d["date"]):
            if day["contributionCount"] > 0:
                run += 1
                best = max(best, run)
            else:
                run = 0

        today = datetime.now(ZoneInfo(TIMEZONE)).date()
        present = {d["date"]: d["contributionCount"] for d in days}
        current = 0
        cursor = today
        # Si hoy todavía no hay contribuciones, la racha puede venir de ayer.
        if present.get(cursor.isoformat(), 0) == 0:
            cursor -= timedelta(days=1)
        while present.get(cursor.isoformat(), 0) > 0:
            current += 1
            cursor -= timedelta(days=1)

        return {
            "weeks": weeks,
            "total": calendar["totalContributions"],
            "commits": collection["totalCommitContributions"],
            "prs": collection["totalPullRequestContributions"],
            "issues": collection["totalIssueContributions"],
            "stars": stars,
            "current_streak": current,
            "best_streak": best,
        }
    except Exception as exc:  # noqa: BLE001
        print(f"aviso: no se pudieron leer las contribuciones ({exc})", file=sys.stderr)
        return empty


WEATHER_KINDS = {
    0: "clear",
    1: "partly",
    2: "partly",
    3: "cloudy",
    45: "fog",
    48: "fog",
}
for _code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
    WEATHER_KINDS[_code] = "rain"
for _code in (71, 73, 75, 77, 85, 86):
    WEATHER_KINDS[_code] = "snow"
for _code in (95, 96, 99):
    WEATHER_KINDS[_code] = "storm"


def fetch_weather() -> dict:
    fallback = {"kind": "partly", "temp": 18, "is_day": True}
    try:
        data = http_json(
            "https://api.open-meteo.com/v1/forecast?"
            f"latitude={LATITUDE}&longitude={LONGITUDE}"
            "&current=temperature_2m,weather_code,is_day"
            f"&timezone={urllib.parse.quote(TIMEZONE)}"
        )
        current = data["current"]
        code = int(current.get("weather_code", 2))
        return {
            "kind": WEATHER_KINDS.get(code, "cloudy"),
            "temp": round(float(current.get("temperature_2m", 18))),
            "is_day": bool(current.get("is_day", 1)),
        }
    except Exception as exc:  # noqa: BLE001
        print(f"aviso: no se pudo leer el clima ({exc})", file=sys.stderr)
        return fallback


def pick_projects(repos: list[dict], count: int = 4) -> list[dict]:
    def score(repo: dict) -> tuple:
        has_description = 1 if repo.get("description") else 0
        return (
            repo.get("stargazers_count", 0),
            has_description,
            repo.get("pushed_at", ""),
        )

    ranked = sorted(repos, key=score, reverse=True)
    chosen = ranked[:count]
    chosen.sort(key=lambda repo: repo.get("pushed_at", ""), reverse=True)
    return chosen


def pixel_avatar(url: str) -> str:
    raw = http_bytes(url)
    try:
        from PIL import Image  # type: ignore

        image = Image.open(io.BytesIO(raw)).convert("RGBA")
        width, height = image.size
        side = min(width, height)
        image = image.crop(
            ((width - side) // 2, (height - side) // 2,
             (width + side) // 2, (height + side) // 2)
        )
        image = image.resize((36, 36), Image.LANCZOS)
        image = image.resize((108, 108), Image.NEAREST)
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        raw = buffer.getvalue()
    except Exception:  # Pillow es opcional
        pass
    return base64.b64encode(raw).decode("ascii")


# ---------------------------------------------------------------------------
# Dibujos del cuarto
# ---------------------------------------------------------------------------


def draw_stars(pal: dict, x: int, y: int, w: int, h: int) -> str:
    rng = random.Random(7)
    out = []
    for _ in range(14):
        px = x + rng.randint(8, w - 10)
        py = y + rng.randint(8, h - 10)
        size = rng.choice((2, 2, 3))
        delay = rng.uniform(0, 3.6)
        out.append(
            rect(
                px, py, size, size, pal["star"],
                f'class="twinkle" style="animation-delay:-{delay:.1f}s"',
            )
        )
    return "".join(out)


def draw_sun(cx: int, cy: int, pal: dict) -> str:
    out = []
    for dy in range(-18, 18, 6):
        half = int(math.sqrt(max(0, 18 * 18 - dy * dy)))
        out.append(rect(cx - half, cy + dy, half * 2, 6, pal["sun"]))
    rays = []
    for dx, dy in ((0, -30), (0, 24), (-30, 0), (24, 0)):
        rays.append(rect(cx + dx - 3, cy + dy, 6, 6, pal["sun"]))
    for dx, dy in ((-24, -24), (18, -24), (-24, 18), (18, 18)):
        rays.append(rect(cx + dx, cy + dy, 6, 6, pal["sun"]))
    out.append(
        f'<g class="rays" style="transform-origin:{cx}px {cy}px">'
        f'{"".join(rays)}</g>'
    )
    return "".join(out)


def draw_moon(cx: int, cy: int, pal: dict) -> str:
    out = []
    for dy in range(-18, 18, 6):
        half = int(math.sqrt(max(0, 18 * 18 - dy * dy)))
        out.append(rect(cx - half, cy + dy, half * 2, 6, pal["star"]))
    for dy in range(-18, 18, 6):
        half = int(math.sqrt(max(0, 18 * 18 - dy * dy)))
        out.append(rect(cx - half + 9, cy + dy - 3, half * 2, 6, pal["sky_night"]))
    return "".join(out)


def draw_cloud(cx: int, cy: int, scale: int, pal: dict) -> str:
    s = scale
    out = [
        rect(cx - 22 * s, cy + 2 * s, 44 * s, 9 * s, pal["cloud"]),
        rect(cx - 17 * s, cy - 3 * s, 16 * s, 8 * s, pal["cloud"]),
        rect(cx - 7 * s, cy - 8 * s, 18 * s, 12 * s, pal["cloud"]),
        rect(cx + 5 * s, cy - 4 * s, 13 * s, 8 * s, pal["cloud"]),
        rect(cx - 18 * s, cy + 11 * s, 34 * s, 3 * s, pal["cloud_shade"]),
    ]
    return "".join(out)


def draw_weather(kind: str, is_day: bool, pal: dict, cx: int, cy: int) -> str:
    out = []
    if kind in ("clear", "partly"):
        icon_x = cx + 4 if kind == "clear" else cx - 18
        icon_y = cy - 6 if kind == "clear" else cy - 14
        if is_day:
            out.append(f'<g class="sun">{draw_sun(icon_x, icon_y, pal)}</g>')
        else:
            out.append(draw_moon(icon_x, icon_y, pal))

    if kind == "clear":
        return "".join(out)

    if kind in ("partly", "cloudy", "rain", "snow", "storm", "fog"):
        offset_x = 16 if kind == "partly" else 0
        offset_y = -4 if kind == "partly" else 3
        out.append(
            f'<g class="cloud">{draw_cloud(cx + offset_x, cy + offset_y, 1, pal)}</g>'
        )

    if kind == "rain":
        drops = []
        for index in range(5):
            x = cx - 16 + index * 9
            drops.append(
                f'<rect class="drop" style="animation-delay:-{index * 0.22:.2f}s" '
                f'x="{x}" y="{cy + 18}" width="3" height="9" fill="{pal["rain"]}"/>'
            )
        out.append(f'<g class="rain">{"".join(drops)}</g>')
    elif kind == "snow":
        for index in range(4):
            x = cx - 12 + index * 10
            out.append(
                f'<rect class="flake" style="animation-delay:-{index * 0.5:.2f}s" '
                f'x="{x}" y="{cy + 18}" width="4" height="4" fill="{pal["snow"]}"/>'
            )
    elif kind == "storm":
        out.append(
            f'<polygon points="{cx-2},{cy+16} {cx+8},{cy+16} {cx+2},{cy+26} '
            f'{cx+10},{cy+26} {cx-6},{cy+40} {cx+1},{cy+30} {cx-6},{cy+30}" '
            f'fill="{pal["storm"]}"/>'
        )
    elif kind == "fog":
        for index in range(3):
            out.append(
                f'<rect class="fog" style="animation-delay:-{index * 0.8:.1f}s" '
                f'x="{cx - 24 + index * 4}" y="{cy + 16 + index * 7}" width="44" '
                f'height="4" fill="{pal["cloud"]}" opacity="0.8"/>'
            )
    return "".join(out)


def draw_window(pal: dict, weather: dict) -> str:
    out = []
    # sombra y marco
    out.append(rect(48, 48, 208, 168, pal["shadow"], 'opacity="0.35"'))
    out.append(rect(40, 40, 216, 172, pal["frame"]))
    out.append(rect(46, 46, 204, 160, pal["frame_light"]))
    sky = pal["sky_day"] if weather["is_day"] else pal["sky_night"]
    out.append(rect(52, 52, 192, 148, sky))
    if not weather["is_day"]:
        out.append(draw_stars(pal, 52, 52, 192, 148))
    out.append(draw_weather(weather["kind"], weather["is_day"], pal, 148, 106))
    temp_color = pal["star"] if not weather["is_day"] else pal["ink"]
    out.append(
        pixel_text(f'{weather["temp"]}°C', 234, 184, 2, temp_color, anchor="end")
    )
    # barrotes
    out.append(rect(144, 52, 8, 148, pal["frame"]))
    out.append(rect(52, 122, 192, 8, pal["frame"]))
    # reflejo en el vidrio
    out.append('<polygon points="60,62 82,62 60,90" fill="#ffffff" opacity="0.10"/>')
    out.append('<polygon points="60,96 70,96 60,110" fill="#ffffff" opacity="0.07"/>')
    # alfeizar
    out.append(rect(32, 212, 232, 10, pal["wood"]))
    out.append(rect(32, 212, 232, 3, pal["wood_light"]))
    out.append(rect(40, 222, 216, 4, pal["wood_dark"]))
    return "".join(out)


def draw_bookshelf(pal: dict, languages: list[tuple[str, int, float]]) -> str:
    out = []
    left, top, right = 676, 96, 856
    out.append(rect(left, top, right - left, 264, pal["shadow"], 'opacity="0.28"'))
    out.append(rect(left + 4, top, 8, 264, pal["wood_dark"]))
    out.append(rect(right - 12, top, 8, 264, pal["wood_dark"]))
    out.append(rect(left, top, right - left, 8, pal["wood"]))
    out.append(rect(left, 352, right - left, 8, pal["wood"]))
    colors = [LANG_COLORS.get(name, "#9aa4b2") for name, _, _ in languages] or [
        "#3572A5", "#f34b7d", "#00B4AB", "#3D6117", "#DA5B0B"
    ]
    rng = random.Random(11)
    shelves = (158, 224, 290)
    for shelf_index, shelf_y in enumerate(shelves):
        out.append(rect(left, shelf_y, right - left, 8, pal["wood"]))
        out.append(rect(left, shelf_y, right - left, 3, pal["wood_light"]))
        out.append(rect(left + 6, shelf_y + 8, right - left - 12, 3, pal["wood_dark"]))
        x = left + 18
        limit = right - 22
        book_index = 0
        while x < limit - 10:
            width = rng.choice((8, 9, 10, 12))
            height = 26 + rng.choice((-6, -3, 0, 2, 4))
            if shelf_index == 2:
                height = 30 + rng.choice((-4, 0, 3))
            color = colors[(shelf_index * 3 + book_index) % len(colors)]
            out.append(
                rect(x, shelf_y - height, width, height, color)
            )
            out.append(
                rect(x, shelf_y - height, width, 3, "#ffffff", 'opacity="0.18"')
            )
            out.append(
                rect(x + 2, shelf_y - height + 7, width - 4, 2, "#000000",
                     'opacity="0.22"')
            )
            x += width + rng.choice((2, 3, 4))
            book_index += 1
    # caja y planta pequeña
    out.append(rect(700, 300, 40, 22, pal["pot_dark"]))
    out.append(rect(704, 296, 32, 6, pal["wood_light"]))
    out.append(rect(786, 288, 30, 34, pal["pot"]))
    out.append(rect(790, 270, 6, 22, pal["leaf_dark"]))
    out.append(rect(778, 274, 12, 6, pal["leaf"]))
    out.append(rect(798, 264, 12, 6, pal["leaf"]))
    return "".join(out)


def draw_poster(pal: dict) -> str:
    out = []
    out.append(rect(278, 58, 56, 64, pal["shadow"], 'opacity="0.35"'))
    out.append(rect(272, 52, 56, 64, pal["frame"]))
    out.append(rect(276, 56, 48, 56, pal["frame_light"]))
    out.append(rect(280, 60, 40, 48, "#2b2140"))
    # sol pixel y montañas
    for dy in range(-8, 8, 4):
        half = int(math.sqrt(max(0, 64 - dy * dy)))
        out.append(rect(298 - half, 78 + dy, half * 2, 4, pal["hud_rose"]))
    out.append('<polygon points="280,108 296,88 310,108" fill="#6b5a8f"/>')
    out.append('<polygon points="300,108 314,92 324,108" fill="#8a76ad"/>')
    out.append(rect(280, 104, 40, 4, "#3d3158"))
    out.append(rect(280, 60, 40, 3, "#ffffff", 'opacity="0.1"'))
    return "".join(out)


def draw_plant(pal: dict) -> str:
    out = []
    out.append(rect(172, 314, 52, 8, pal["pot_dark"]))
    out.append(rect(176, 322, 44, 32, pal["pot"]))
    out.append(rect(180, 326, 8, 24, "#ffffff", 'opacity="0.08"'))
    foliage = [
        rect(198, 286, 6, 28, pal["leaf_dark"]),
        rect(188, 292, 12, 6, pal["leaf"]),
        rect(202, 284, 14, 6, pal["leaf"]),
        rect(184, 272, 8, 14, pal["leaf_dark"]),
        rect(178, 268, 8, 6, pal["leaf"]),
        rect(206, 268, 8, 14, pal["leaf_dark"]),
        rect(212, 264, 10, 6, pal["leaf"]),
        rect(194, 252, 6, 20, pal["leaf_dark"]),
        rect(196, 246, 14, 6, pal["leaf"]),
        rect(184, 254, 10, 6, pal["leaf"]),
    ]
    out.append(f'<g class="plant-sway">{"".join(foliage)}</g>')
    return "".join(out)


def draw_cat(pal: dict) -> str:
    """Gato robot inspirado en los muñecos de la foto de perfil."""
    out = []
    # alfombra y sombra
    out.append(rect(650, 404, 186, 10, pal["floor_light"], 'opacity="0.55"'))
    out.append(rect(650, 404, 186, 3, "#ffffff", 'opacity="0.08"'))
    out.append(rect(674, 402, 140, 7, pal["shadow"], 'opacity="0.4"'))

    body = pal["robot"]
    light = pal["robot_light"]
    dark = pal["robot_dark"]
    ear = pal["robot_ear"]
    ear_dark = pal["robot_ear_dark"]
    metal = pal["robot_metal"]

    robot = []
    # cola metálica con punta rosa
    # base de carga
    out.append(rect(690, 404, 112, 5, dark))
    out.append(
        f'<rect class="charge" x="698" y="405" width="96" height="2" '
        f'fill="{pal["robot_led"]}" opacity="0.45"/>'
    )

    robot.append(
        f'<g class="tail">'
        f'{rect(784, 392, 20, 6, body)}'
        f'{rect(800, 384, 6, 14, body)}'
        f'{rect(798, 381, 10, 5, metal)}'
        f'{rect(806, 374, 8, 8, ear)}'
        f'{rect(808, 376, 4, 2, "#ffd1e4")}'
        f"</g>"
    )

    # cuerpo redondeado
    robot.append(rect(710, 380, 76, 26, body))
    robot.append(rect(706, 384, 84, 18, body))
    robot.append(rect(710, 380, 76, 3, light))
    robot.append(rect(706, 384, 84, 3, light))
    robot.append(rect(706, 400, 84, 6, dark))
    # rejilla del pecho
    for gx in (718, 728, 738):
        for gy in (384, 392):
            robot.append(rect(gx, gy, 4, 4, pal["robot_grille"]))
    # placa de la panza y LED
    robot.append(rect(744, 394, 34, 8, metal))
    robot.append(rect(746, 396, 30, 4, pal["paper"]))
    robot.append(rect(758, 396, 5, 4, ear))
    robot.append(rect(748, 380, 14, 14, pal["robot_led"], 'opacity="0.12"'))
    robot.append(
        f'<rect class="chest-led" x="752" y="384" width="5" height="5" '
        f'fill="{pal["robot_led"]}"/>'
    )

    # patas
    robot.append(rect(762, 400, 16, 7, body))
    robot.append(rect(764, 404, 3, 2, dark))

    # cabeza
    robot.append(rect(676, 362, 36, 36, body))
    robot.append(rect(672, 366, 44, 28, body))
    robot.append(rect(676, 362, 36, 3, light))
    robot.append(rect(672, 366, 44, 3, light))
    robot.append(rect(678, 394, 32, 4, dark))
    # orejas
    robot.append(
        f'<polygon points="676,364 682,346 690,364" fill="{ear}"/>'
        f'<polygon points="679,362 682,353 687,362" fill="{ear_dark}"/>'
    )
    robot.append(
        f'<g class="ear-r">'
        f'<polygon points="698,364 704,346 712,364" fill="{ear}"/>'
        f'<polygon points="701,362 704,353 709,362" fill="{ear_dark}"/>'
        f"</g>"
    )
    # antena con baliza
    glow = rect(683, 336, 20, 16, ear, 'opacity="0.14"')
    robot.append(rect(691, 348, 4, 16, metal))
    robot.append(rect(688, 360, 10, 4, dark))
    robot.append(
        f'<g class="antenna">{glow}'
        f'{rect(687, 340, 12, 9, ear)}'
        f'{rect(689, 342, 6, 2, "#ffd1e4")}'
        f'{rect(690, 347, 6, 2, ear_dark)}'
        f"</g>"
    )
    # ojos LED (dormidos en reposo, abiertos al pasar el mouse)
    robot.append(
        f'<g class="eyes-closed">'
        f'{rect(681, 373, 3, 2, pal["robot_eye"])}'
        f'{rect(684, 375, 6, 2, pal["robot_eye"])}'
        f'{rect(690, 373, 3, 2, pal["robot_eye"])}'
        f'{rect(699, 373, 3, 2, pal["robot_eye"])}'
        f'{rect(702, 375, 6, 2, pal["robot_eye"])}'
        f'{rect(708, 373, 3, 2, pal["robot_eye"])}'
        f"</g>"
    )
    robot.append(
        f'<g class="eyes"><g class="eyes-scale">'
        f'{rect(682, 370, 8, 8, pal["robot_eye"])}'
        f'{rect(680, 372, 12, 4, pal["robot_eye"])}'
        f'{rect(684, 372, 4, 4, pal["robot_pupil"])}'
        f'{rect(686, 372, 2, 2, "#ffffff")}'
        f'{rect(700, 370, 8, 8, pal["robot_eye"])}'
        f'{rect(698, 372, 12, 4, pal["robot_eye"])}'
        f'{rect(702, 372, 4, 4, pal["robot_pupil"])}'
        f'{rect(704, 372, 2, 2, "#ffffff")}'
        f"</g></g>"
    )
    # nariz y boca (dormida / contenta)
    robot.append(rect(692, 382, 4, 3, ear))
    robot.append(
        f'<g class="mouth-sleep">{rect(690, 386, 10, 2, dark)}</g>'
        f'<g class="mouth-happy">'
        f'{rect(688, 386, 14, 2, dark)}'
        f'{rect(690, 388, 10, 2, ear)}'
        f'{rect(690, 390, 3, 2, dark)}'
        f'{rect(697, 390, 3, 2, dark)}'
        f"</g>"
    )
    # tornillos
    robot.append(rect(674, 384, 4, 4, metal))
    robot.append(rect(710, 384, 4, 4, metal))
    # pata delantera que saluda al pasar el mouse
    robot.append(
        f'<g class="paw">'
        f'{rect(696, 396, 12, 9, body)}'
        f'{rect(698, 398, 8, 2, light)}'
        f'{rect(698, 403, 3, 2, dark)}'
        f'{rect(703, 403, 3, 2, dark)}'
        f"</g>"
    )

    heart = (
        rect(650, 340, 4, 4, ear) + rect(658, 340, 4, 4, ear)
        + rect(646, 344, 20, 4, ear) + rect(650, 348, 12, 4, ear)
        + rect(654, 352, 4, 4, ear)
    )
    purr = (
        f'<g class="purr">{heart}'
        f'{pixel_text("prr", 626, 368, 2, ear)}</g>'
    )
    zzz = (
        f'<g class="zzz">{pixel_text("Z", 648, 344, 2, pal["robot_led"])}'
        f'{pixel_text("Z", 636, 328, 2, pal["robot_led"], cls="zsmall")}</g>'
    )
    out.append(
        f'<g class="cat-zone"><g class="robot">{"".join(robot)}</g>{purr}{zzz}'
        f'<rect class="cat-hit" x="640" y="332" width="216" height="80"/>'
        f"</g>"
    )
    return "".join(out)


def draw_clock(pal: dict, now: datetime) -> str:
    out = []
    cx, cy, radius = 800, 68, 28
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="{pal["paper"]}" '
               f'stroke="{pal["ink"]}" stroke-width="5"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{radius - 8}" fill="none" '
               f'stroke="{pal["paper_shade"]}" stroke-width="2"/>')
    for tick in range(12):
        angle = math.radians(tick * 30)
        tx = cx + math.sin(angle) * (radius - 7)
        ty = cy - math.cos(angle) * (radius - 7)
        out.append(rect(round(tx) - 1, round(ty) - 1, 2, 2, pal["ink"]))
    hour_angle = math.radians((now.hour % 12) * 30 + now.minute * 0.5)
    minute_angle = math.radians(now.minute * 6)
    out.append(
        f'<line x1="{cx}" y1="{cy}" x2="{round(cx + math.sin(hour_angle) * 12)}" '
        f'y2="{round(cy - math.cos(hour_angle) * 12)}" stroke="{pal["ink"]}" '
        f'stroke-width="4" stroke-linecap="square"/>'
    )
    out.append(
        f'<line x1="{cx}" y1="{cy}" x2="{round(cx + math.sin(minute_angle) * 18)}" '
        f'y2="{round(cy - math.cos(minute_angle) * 18)}" stroke="{pal["ink"]}" '
        f'stroke-width="3" stroke-linecap="square"/>'
    )
    out.append(
        f'<g class="second-hand">'
        f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - 22}" '
        f'stroke="{pal["hud_rose"]}" stroke-width="2"/>'
        f'<rect x="{cx - 2}" y="{cy}" width="4" height="7" fill="{pal["hud_rose"]}"/>'
        f"</g>"
    )
    out.append(rect(cx - 3, cy - 3, 6, 6, pal["ink"]))
    return "".join(out)


def draw_monitor(pal: dict, commit_lines: list[str]) -> str:
    out = []
    # marco y pantalla
    out.append(rect(316, 148, 320, 132, pal["ink"]))
    out.append(rect(324, 156, 304, 112, pal["screen"]))
    out.append(rect(324, 156, 304, 3, "#1d2a3d"))
    out.append(rect(324, 265, 304, 3, "#05080e"))
    # pie
    out.append(rect(468, 280, 16, 14, pal["ink"]))
    out.append(rect(442, 294, 68, 8, pal["ink"]))
    out.append(rect(446, 294, 60, 3, "#2b3145"))

    lines = (["$ git log --oneline"] + commit_lines)[:8]
    while len(lines) < 8:
        lines.append("")
    strip = []
    for _ in range(2):
        for index, line in enumerate(lines):
            color = pal["screen_dim"] if index == 0 else pal["screen_text"]
            strip.append(pixel_text(line[:46], 334, 164 + index * 11, 1, color))
    out.append(
        '<g class="screen-on"><g clip-path="url(#screen-clip)"><g class="screen-scroll">'
        + "".join(strip)
        + "</g></g>"
        + f'<rect class="cursor" x="616" y="238" width="6" height="8" '
        f'fill="{pal["screen_text"]}"/></g>'
    )
    out.append(
        '<g class="screen-off">'
        '<rect x="324" y="156" width="304" height="112" fill="#070b12"/>'
        '<polygon points="330,160 392,160 330,222" fill="#ffffff" opacity="0.04"/>'
        "</g>"
    )
    out.append(
        f'<rect class="monitor-led" x="618" y="272" width="5" height="5" '
        f'fill="{pal["hud_green"]}"/>'
    )
    # teclado, mouse y taza
    out.append(rect(366, 304, 124, 9, pal["ink"]))
    out.append(rect(370, 306, 116, 4, "#2b3145"))
    for key in range(11):
        out.append(rect(372 + key * 10, 306, 7, 2, "#46506a"))
    out.append(rect(502, 305, 12, 8, pal["ink"]))
    out.append(rect(504, 303, 8, 3, "#2b3145"))
    out.append(rect(536, 288, 22, 18, "#d9d3c4"))
    out.append(rect(558, 293, 6, 9, "#d9d3c4"))
    out.append(rect(540, 291, 14, 3, "#8d6b4f"))
    out.append(
        f'<g class="steam"><rect x="546" y="276" width="3" height="9" fill="{pal["muted"]}" opacity="0.55"/>'
        f'<rect x="552" y="270" width="3" height="12" fill="{pal["muted"]}" opacity="0.4"/></g>'
    )
    return "".join(out)


def draw_lamp(pal: dict) -> str:
    out = []
    # resplandor sobre el escritorio
    out.append(
        f'<polygon class="lamp-glow" points="256,236 320,236 350,300 226,300" '
        f'fill="{pal["hud_amber"]}" opacity="0.05"/>'
    )
    out.append(rect(272, 292, 36, 8, pal["ink"]))
    out.append(rect(286, 236, 6, 58, pal["ink"]))
    out.append('<polygon points="256,236 320,236 306,214 270,214" fill="%s"/>' % pal["hud_amber"])
    out.append(rect(266, 234, 44, 4, "#ffe9a8"))
    bulb_dim = rect(268, 216, 40, 18, "#ffe9a8", 'opacity="0.18"')
    bulb_lit = rect(272, 218, 32, 14, "#fff3c4", 'opacity="0"')
    out.append(f'<g class="lamp-bulb">{bulb_dim}{bulb_lit}</g>')
    return "".join(out)


def room_svg(mode: str, data: dict) -> str:
    pal = PALETTES[mode]
    out = []
    # pared y suelo
    out.append(rect(0, 0, 880, 368, pal["wall"]))
    for x in range(0, 880, 44):
        out.append(rect(x, 0, 2, 368, pal["wall_line"]))
    out.append(rect(220, 0, 220, 368, pal["wall_glow"], 'opacity="0.35"'))
    out.append(rect(0, 360, 880, 8, pal["trim"]))
    out.append(rect(0, 368, 880, 80, pal["floor"]))
    for y in range(380, 448, 14):
        out.append(rect(0, y, 880, 3, pal["floor_line"]))
    for row, y in enumerate(range(368, 448, 14)):
        offset = 0 if row % 2 == 0 else 60
        for x in range(offset, 880, 120):
            out.append(rect(x, y, 3, 14, pal["floor_line"]))

    out.append(
        f'<g class="window-zone">{draw_window(pal, data["weather"])}'
        f'<rect class="window-hit" x="30" y="30" width="236" height="200"/></g>'
    )
    out.append(draw_poster(pal))
    out.append(draw_bookshelf(pal, data["languages"]))
    out.append(
        f'<g class="plant-zone">{draw_plant(pal)}'
        f'<rect class="plant-hit" x="164" y="238" width="84" height="122"/></g>'
    )
    out.append(draw_cat(pal))
    out.append(
        f'<g class="clock-zone">{draw_clock(pal, data["now"])}'
        f'<rect class="clock-hit" x="766" y="34" width="70" height="70"/></g>'
    )

    # cartel
    out.append(rect(348, 40, 212, 60, pal["shadow"], 'opacity="0.4"'))
    out.append(rect(342, 34, 212, 60, pal["paper"]))
    out.append(rect(342, 34, 212, 4, pal["paper_shade"]))
    out.append(rect(348, 40, 200, 48, pal["paper"]))
    out.append(pixel_text(USER, 448, 50, 4, pal["ink"], anchor="middle"))
    out.append(rect(352, 44, 4, 4, pal["paper_shade"]))
    out.append(rect(540, 44, 4, 4, pal["paper_shade"]))

    # escritorio
    out.append(rect(240, 300, 416, 14, pal["wood"]))
    out.append(rect(240, 300, 416, 3, pal["wood_light"]))
    out.append(rect(246, 314, 12, 54, pal["wood_dark"]))
    out.append(rect(638, 314, 12, 54, pal["wood_dark"]))
    out.append(rect(258, 356, 380, 4, pal["wood_dark"]))
    out.append(rect(252, 328, 380, 3, pal["wood_dark"], 'opacity="0.45"'))

    out.append(
        f'<g class="lamp-zone">{draw_lamp(pal)}'
        f'<rect class="lamp-hit" x="248" y="206" width="106" height="98"/></g>'
    )
    out.append(
        f'<g class="monitor-zone">{draw_monitor(pal, data["commit_lines"])}'
        f'<rect class="monitor-hit" x="310" y="142" width="332" height="166"/></g>'
    )
    # sombra bajo el escritorio
    out.append(rect(250, 358, 396, 10, pal["shadow"], 'opacity="0.35"'))

    style = """
    @media (prefers-reduced-motion: reduce){*{animation:none!important}}
    .cloud{animation:drift 7s ease-in-out infinite alternate}
    @keyframes drift{from{transform:translateX(-5px)}to{transform:translateX(6px)}}
    .sun{animation:pulse 5s ease-in-out infinite}
    @keyframes pulse{0%,100%{opacity:1}50%{opacity:.82}}
    .rays{animation:spin 36s linear infinite;transform-box:view-box}
    @keyframes spin{to{transform:rotate(360deg)}}
    .twinkle{animation:twinkle 3.6s ease-in-out infinite}
    @keyframes twinkle{0%,100%{opacity:.35}50%{opacity:1}}
    .drop{animation:fall 1.3s linear infinite}
    @keyframes fall{0%{transform:translateY(0);opacity:0}20%{opacity:1}100%{transform:translateY(18px);opacity:0}}
    .flake{animation:snowfall 2.4s linear infinite}
    @keyframes snowfall{0%{transform:translateY(0);opacity:0}20%{opacity:1}100%{transform:translateY(20px);opacity:0}}
    .fog{animation:fogmove 4s ease-in-out infinite alternate}
    @keyframes fogmove{from{transform:translateX(-5px)}to{transform:translateX(5px)}}
    .cursor{animation:caret 1.1s steps(2,start) infinite}
    @keyframes caret{to{visibility:hidden}}
    .screen-scroll{animation:scroll 45s linear infinite}
    @keyframes scroll{0%,20%{transform:translateY(0)}80%,100%{transform:translateY(-88px)}}
    .zzz{animation:float 3.6s ease-in-out infinite}
    @keyframes float{0%,100%{transform:translateY(0);opacity:.7}50%{transform:translateY(-5px);opacity:1}}
    .steam{animation:steam 3s ease-in-out infinite}
    @keyframes steam{0%,100%{transform:translateY(0);opacity:.45}50%{transform:translateY(-4px);opacity:.8}}
    .robot{animation:bob 4.2s ease-in-out infinite;transform-box:fill-box;transform-origin:center bottom}
    @keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-2px)}}
    .eyes{animation:blink 6s infinite;transform-box:fill-box;transform-origin:center}
    @keyframes blink{0%,90%,100%{transform:scaleY(1)}93%,96%{transform:scaleY(.12)}}
    .tail{animation:wag 3.2s ease-in-out infinite;transform-box:fill-box;transform-origin:0% 50%}
    @keyframes wag{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(8deg)}}
    .ear-r{animation:twitch 7s ease-in-out infinite;transform-box:fill-box;transform-origin:bottom center}
    @keyframes twitch{0%,88%,100%{transform:rotate(0)}91%{transform:rotate(-8deg)}94%{transform:rotate(5deg)}}
    .antenna{animation:beacon 2.4s ease-in-out infinite}
    @keyframes beacon{0%,100%{opacity:.55}50%{opacity:1}}
    .chest-led{animation:ledpulse 2s steps(2,start) infinite}
    .monitor-led{animation:ledpulse 2.6s steps(2,start) infinite}
    .charge{animation:charge 2.8s ease-in-out infinite}
    @keyframes ledpulse{0%,100%{opacity:1}50%{opacity:.2}}
    @keyframes charge{0%,100%{opacity:.2}50%{opacity:.75}}
    .plant-sway{animation:sway 6.5s ease-in-out infinite;transform-box:fill-box;transform-origin:bottom center}
    @keyframes sway{0%,100%{transform:rotate(-1.2deg)}50%{transform:rotate(1.2deg)}}
    .second-hand{animation:tick 60s steps(60) infinite;transform-box:view-box;transform-origin:800px 68px}
    @keyframes tick{to{transform:rotate(360deg)}}
    .lamp-glow{animation:lamp 5s ease-in-out infinite}
    @keyframes lamp{0%,100%{opacity:.05}50%{opacity:.09}}
    .window-hit,.plant-hit,.clock-hit,.cat-hit,.monitor-hit,.lamp-hit{fill:#ffffff;opacity:0;pointer-events:all}
    .window-zone,.plant-zone,.clock-zone,.cat-zone,.monitor-zone,.lamp-zone{cursor:pointer}
    .window-zone:is(:hover,.zoom) .cloud{animation-duration:1.6s}
    .window-zone:is(:hover,.zoom) .twinkle{animation-duration:1.1s}
    .plant-zone:hover .plant-sway,.plant-zone.shake .plant-sway{animation-duration:1.5s}
    .clock-zone:is(:hover,.spin) .second-hand{animation-duration:1.2s}
    .cat-zone:is(:hover,.poked) .robot{animation-duration:1.7s}
    .cat-zone:is(:hover,.poked) .eyes{opacity:1}
    .cat-zone:is(:hover,.poked) .eyes-closed{opacity:0}
    .cat-zone:is(:hover,.poked) .eyes-scale{transform:scale(1.12)}
    .cat-zone:is(:hover,.poked) .tail{animation-duration:.7s}
    .cat-zone:is(:hover,.poked) .paw{transform:translate(0,-12px) rotate(-10deg)}
    .cat-zone:is(:hover,.poked) .mouth-sleep{opacity:0}
    .cat-zone:is(:hover,.poked) .mouth-happy{opacity:1}
    .cat-zone:is(:hover,.poked) .zzz{opacity:0;animation:none}
    .cat-zone:is(:hover,.poked) .purr{opacity:1;animation:purr 2.2s ease-in-out infinite}
    @keyframes purr{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
    .eyes-scale,.paw,.mouth-sleep,.mouth-happy,.zzz,.purr,.eyes,.eyes-closed,.screen-on,.screen-off,.lamp-glow,.lamp-bulb rect{transition:opacity .22s ease, transform .22s ease}
    .eyes{opacity:0}
    .eyes-scale{transform-box:fill-box;transform-origin:center}
    .paw{transform-box:view-box;transform-origin:702px 402px}
    .purr,.mouth-happy,.screen-off{opacity:0}
    .monitor-zone:is(:hover,.off) .screen-on{opacity:0}
    .monitor-zone:is(:hover,.off) .screen-off{opacity:1}
    .monitor-zone:is(:hover,.off) .monitor-led{fill:#f0a23c}
    .lamp-zone:is(:hover,.lit) .lamp-glow{opacity:.15}
    .lamp-zone:is(:hover,.lit) .lamp-bulb rect:first-child{opacity:.4}
    .lamp-zone:is(:hover,.lit) .lamp-bulb rect:last-child{opacity:.5}
    """
    defs = f'<style>{style}</style><clipPath id="screen-clip"><rect x="330" y="160" width="292" height="90"/></clipPath>'
    return svg_doc(880, 448, "".join(out), defs)


# ---------------------------------------------------------------------------
# Secciones
# ---------------------------------------------------------------------------


def about_svg(mode: str, data: dict) -> str:
    pal = PALETTES[mode]
    profile = data["profile"]
    stats = data["contrib"]
    out = []
    out.append(rect(2, 2, 876, 212, pal["shadow"], 'opacity="0.3"'))
    out.append(rect(0, 0, 876, 212, pal["panel"], f'rx="12" stroke="{pal["panel_line"]}" stroke-width="2"'))
    out.append(pixel_text("> ACERCA DE", 36, 34, 3, pal["accent"]))
    out.append(
        f'<text x="36" y="92" font-family="\'Segoe UI\', Helvetica, Arial, sans-serif" '
        f'font-size="40" font-weight="700" fill="{pal["text"]}">{esc(USER)}</text>'
    )
    description = [
        "Electrónica, microcontroladores y automatización con PLC.",
        "Análisis de datos y simulación con Python, ROOT y Geant4.",
        "Arte, sonido y experimentos con hardware reciclado.",
    ]
    for index, line in enumerate(description):
        out.append(
            f'<text x="36" y="{124 + index * 24}" '
            f'font-family="\'Segoe UI\', Helvetica, Arial, sans-serif" font-size="15" '
            f'fill="{pal["muted"]}">{esc(line)}</text>'
        )
    stars = stats["stars"]
    meta = (
        f"{profile.get('public_repos', 0)} repositorios · "
        f"{stars} estrella{'s' if stars != 1 else ''} · "
        f"{stats['total']} contribuciones"
    )
    out.append(
        f'<text x="36" y="190" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" '
        f'font-size="12" fill="{pal["accent"]}">{esc(meta)}</text>'
    )

    # avatar pixelado con marco
    avatar = data["avatar"]
    out.append(rect(720, 34, 124, 130, pal["shadow"], 'opacity="0.45"'))
    out.append(rect(712, 26, 124, 130, pal["paper"]))
    out.append(rect(718, 32, 112, 112, pal["ink"]))
    if avatar:
        out.append(
            f'<image x="720" y="34" width="108" height="108" '
            f'href="data:image/png;base64,{avatar}" preserveAspectRatio="xMidYMid slice" '
            f'style="image-rendering:pixelated"/>'
        )
    out.append(rect(712, 26, 124, 6, pal["paper_shade"]))
    out.append(rect(712, 150, 124, 6, pal["paper_shade"]))
    return svg_doc(880, 216, "".join(out))


def hud_svg(mode: str, data: dict) -> str:
    pal = PALETTES[mode]
    stats = data["contrib"]
    items = [
        ("COMMITS", str(stats["commits"]), pal["hud_green"]),
        ("PULL REQUESTS", str(stats["prs"]), pal["hud_blue"]),
        ("ESTRELLAS", str(stats["stars"]), pal["hud_amber"]),
        ("RACHA MAX", f'{stats["best_streak"]}D', pal["hud_rose"]),
    ]
    out = []
    out.append(rect(0, 0, 880, 92, pal["hud_bg"], f'rx="12" stroke="{pal["hud_line"]}" stroke-width="2"'))
    for index, (label, value, color) in enumerate(items):
        x = 30 + index * 220
        out.append(pixel_text(label, x, 24, 2, pal["muted"]))
        out.append(pixel_text(value, x, 48, 4, color))
        if index:
            out.append(rect(index * 220, 18, 2, 56, pal["hud_line"]))
    return svg_doc(880, 92, "".join(out))


def section_header_svg(mode: str, title: str) -> str:
    pal = PALETTES[mode]
    out = []
    out.append(pixel_text(f"> {title}", 4, 8, 3, pal["accent"]))
    width = pixel_width(f"> {title}", 3)
    out.append(rect(width + 18, 20, 876 - width - 18, 2, pal["panel_line"]))
    return svg_doc(880, 48, "".join(out))


def card_svg(mode: str, repo: dict) -> str:
    pal = PALETTES[mode]
    name = repo["name"]
    description = repo.get("description") or "Sin descripción todavía."
    language = repo.get("language") or "Código"
    color = LANG_COLORS.get(language, pal["muted"])
    stars = repo.get("stargazers_count", 0)
    out = []
    out.append(rect(1, 1, 426, 150, pal["shadow"], 'opacity="0.35"'))
    out.append(
        rect(0, 0, 426, 152, pal["card_panel"],
             f'rx="10" stroke="{pal["card_line"]}" stroke-width="2"')
    )
    out.append(rect(0, 0, 426, 6, color, 'rx="3"'))
    out.append(pixel_text(name[:30], 22, 22, 2, pal["text"]))
    all_lines = wrap_text(description, 58)
    lines = all_lines[:2]
    if len(all_lines) > 2:
        lines[1] = lines[1].rstrip(" .,;:") + "…"
    for index, line in enumerate(lines):
        out.append(
            f'<text x="22" y="{68 + index * 20}" '
            f'font-family="\'Segoe UI\', Helvetica, Arial, sans-serif" font-size="12.5" '
            f'fill="{pal["muted"]}">{esc(line)}</text>'
        )
    out.append(rect(22, 122, 10, 10, color))
    out.append(
        f'<text x="40" y="131" font-family="\'Segoe UI\', Helvetica, Arial, sans-serif" '
        f'font-size="12" fill="{pal["muted"]}">{esc(language)}</text>'
    )
    out.append(
        f'<text x="398" y="131" text-anchor="end" '
        f'font-family="\'Segoe UI\', Helvetica, Arial, sans-serif" font-size="12" '
        f'fill="{pal["muted"]}">★ {stars}</text>'
    )
    return svg_doc(426, 152, "".join(out))


MONTHS_ES = ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN",
             "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"]


def log_svg(mode: str, data: dict) -> str:
    pal = PALETTES[mode]
    stats = data["contrib"]
    weeks = stats["weeks"]
    out = []
    out.append(
        rect(0, 0, 880, 204, pal["panel"],
             f'rx="12" stroke="{pal["panel_line"]}" stroke-width="2"')
    )
    out.append(pixel_text("> REGISTRO", 26, 24, 2, pal["accent"]))
    total = str(stats["total"])
    out.append(pixel_text(total, 26, 54, 4, pal["text"]))
    out.append(
        f'<text x="26" y="102" '
        f'font-family="\'Segoe UI\', Helvetica, Arial, sans-serif" font-size="11" '
        f'fill="{pal["muted"]}">CONTRIBUCIONES EN 12 MESES</text>'
    )
    out.append(
        f'<text x="26" y="140" font-family="\'Segoe UI\', Helvetica, Arial, sans-serif" '
        f'font-size="12" fill="{pal["text"]}">Racha actual: '
        f'<tspan fill="{pal["accent"]}">{stats["current_streak"]} días</tspan></text>'
    )
    out.append(
        f'<text x="26" y="162" font-family="\'Segoe UI\', Helvetica, Arial, sans-serif" '
        f'font-size="12" fill="{pal["text"]}">Mejor racha: '
        f'<tspan fill="{pal["accent"]}">{stats["best_streak"]} días</tspan></text>'
    )
    out.append(
        f'<text x="26" y="184" font-family="\'Segoe UI\', Helvetica, Arial, sans-serif" '
        f'font-size="12" fill="{pal["text"]}">Repositorios: '
        f'<tspan fill="{pal["accent"]}">{data["profile"].get("public_repos", 0)}</tspan></text>'
    )

    # rejilla de 53 semanas
    x0, y0, cell, gap = 238, 60, 9, 3
    max_count = max(
        (day["contributionCount"] for week in weeks for day in week["contributionDays"]),
        default=1,
    )
    thresholds = [0, max(1, max_count * 0.25), max(2, max_count * 0.5),
                  max(3, max_count * 0.75), max(4, max_count * 0.9)]

    def bucket(count: int) -> int:
        if count <= 0:
            return 0
        level = 1
        for index in range(1, 5):
            if count >= thresholds[index]:
                level = index
        return level

    seen_months = set()
    for week_index, week in enumerate(weeks):
        days = week["contributionDays"]
        # etiqueta de mes al primer día de cada mes
        for day in days:
            date = datetime.fromisoformat(day["date"])
            key = (date.year, date.month)
            if key not in seen_months and date.day <= 7:
                seen_months.add(key)
                out.append(
                    f'<text x="{x0 + week_index * (cell + gap)}" y="50" '
                    f'font-family="\'Segoe UI\', Helvetica, Arial, sans-serif" '
                    f'font-size="10" fill="{pal["muted"]}">{MONTHS_ES[date.month - 1]}</text>'
                )
        for day in days:
            weekday = int(day.get("weekday", 0))
            level = bucket(day["contributionCount"])
            out.append(
                rect(
                    x0 + week_index * (cell + gap),
                    y0 + weekday * (cell + gap),
                    cell, cell, pal["contrib"][level], 'rx="1.5"',
                )
            )

    # leyenda
    legend_x = 640
    out.append(
        f'<text x="{legend_x}" y="186" '
        f'font-family="\'Segoe UI\', Helvetica, Arial, sans-serif" font-size="10" '
        f'fill="{pal["muted"]}">MENOS</text>'
    )
    for index, color in enumerate(pal["contrib"]):
        out.append(rect(legend_x + 48 + index * 15, 178, 10, 10, color, 'rx="1.5"'))
    out.append(
        f'<text x="{legend_x + 48 + 5 * 15 + 6}" y="186" '
        f'font-family="\'Segoe UI\', Helvetica, Arial, sans-serif" font-size="10" '
        f'fill="{pal["muted"]}">MÁS</text>'
    )
    return svg_doc(880, 204, "".join(out))


# ---------------------------------------------------------------------------
# README
# ---------------------------------------------------------------------------


def asset_url(name: str, version: str) -> str:
    return (
        f"https://raw.githubusercontent.com/{USER}/{USER}/main/assets/"
        f"{name}?v={version}"
    )


def picture(
    light: str, dark: str, alt: str, version: str, width: str = "100%"
) -> str:
    return (
        "<picture>\n"
        f'  <source media="(prefers-color-scheme: light)" '
        f'srcset="{asset_url(light, version)}" />\n'
        f'  <img src="{asset_url(dark, version)}" width="{width}" '
        f'alt="{esc(alt)}" />\n'
        "</picture>"
    )


def learning_notebooks_md(notebooks: list[dict]) -> str:
    """Genera el acceso textual a cuadernos sin depender de los SVG."""
    lines = [
        "## cuadernos de aprendizaje",
        "",
        "aprender, experimentar, cuestionar y compartir conocimientos. (^_^)/",
    ]
    for notebook in notebooks:
        links = " · ".join(
            f"[{label}]({url})" for label, url in notebook["links"]
        )
        lines.extend(
            [
                "",
                f"### {notebook['number']} · {notebook['project']}",
                "",
                f"**{notebook['title']}**",
                "",
                notebook["subtitle"],
                "",
                links,
            ]
        )
    return "\n".join(lines)


def build_readme(data: dict) -> str:
    projects = data["projects"]
    stats = data["contrib"]
    digest = hashlib.md5()
    for path in sorted(ASSETS.glob("*.svg")):
        digest.update(path.read_bytes())
    version = digest.hexdigest()[:10]
    card_links = []
    for repo in projects:
        name = repo["name"]
        card = picture(
            f"card-{name}-light.svg",
            f"card-{name}-dark.svg",
            name,
            version,
            "49%",
        ).replace("\n", "")
        card_links.append(
            f'<a href="https://github.com/{USER}/{name}">{card}</a>'
        )
    rows = []
    for index in range(0, len(card_links), 2):
        rows.append(" ".join(card_links[index:index + 2]))
    cards_md = "\n\n".join(rows)

    room_alt = (
        f"Cuarto pixel de {USER}: el monitor muestra sus últimos commits, "
        f"la ventana el clima de {LOCATION_NAME}, la repisa sus lenguajes "
        f"y su gato robot duerme en el suelo."
    )
    notebooks_md = learning_notebooks_md(LEARNING_NOTEBOOKS)
    return f"""{picture("pixel-room-light.svg", "pixel-room-dark.svg", room_alt, version)}

{notebooks_md}

{picture("about-light.svg", "about-dark.svg", "Sobre nikucode: electrónica, automatización, análisis de datos y arte experimental.", version)}

{picture("hud-light.svg", "hud-dark.svg", f"Commits: {stats['commits']}, pull requests: {stats['prs']}, estrellas: {stats['stars']}, mejor racha: {stats['best_streak']} días.", version)}

{picture("projects-light.svg", "projects-dark.svg", "Proyectos", version)}

{cards_md}

{picture("log-light.svg", "log-dark.svg", f"{stats['total']} contribuciones en los últimos 12 meses. Racha actual: {stats['current_streak']} días.", version)}

<sub>Cuarto pixel dibujado a mano con SVG y refrescado por GitHub Actions · sin generadores de pago · <a href="https://{USER}.github.io/{USER}/">versión interactiva</a> ˘ω˘</sub>
"""


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


PAGE_TEMPLATE = """<!doctype html>
<html lang="es" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>El cuarto de __USER__</title>
<meta name="description" content="Cuarto pixel interactivo con datos reales de __USER__: commits, clima, lenguajes y contribuciones.">
<style>
html{color-scheme:dark light;background:#0d1018}
html[data-theme="light"]{background:#f7f2e7}
body{margin:0;min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;padding:28px 20px 34px;box-sizing:border-box;font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;color:#e6edf3;transition:background .25s ease,color .25s ease}
html[data-theme="light"] body{background:#f7f2e7;color:#1a1f2b}
.room{width:min(880px,100%)}
.room svg{display:none;width:100%;height:auto;border-radius:14px;box-shadow:0 22px 60px rgba(0,0,0,.5)}
html[data-theme="light"] .room svg{box-shadow:0 22px 60px rgba(90,70,40,.2)}
.room svg.on{display:block}
.hint{margin:0;font-size:14px;opacity:.7;text-align:center}
.links{margin:0;display:flex;gap:16px;font-size:13px;opacity:.75}
a{color:inherit;text-underline-offset:3px}
.theme{position:fixed;top:14px;right:14px;border:1px solid currentColor;background:transparent;color:inherit;border-radius:999px;padding:6px 14px;font:inherit;font-size:12px;letter-spacing:.04em;cursor:pointer;opacity:.65}
.theme:hover{opacity:1}
</style>
</head>
<body>
<button class="theme" id="theme" type="button">modo claro</button>
<div class="room" id="room">__ROOM_DARK__ __ROOM_LIGHT__</div>
<p class="hint">Toca el gato, apaga el monitor, enciende la lámpara ˘ω˘</p>
<noscript><p class="hint">Activa JavaScript para jugar con las interacciones.</p></noscript>
<p class="links"><a href="https://github.com/__USER__/__USER__">repositorio</a> · <a href="https://github.com/__USER__">perfil de GitHub</a></p>
<script>
(function () {
  var root = document.documentElement;
  var button = document.getElementById("theme");
  var rooms = document.querySelectorAll(".room svg");

  function apply(theme) {
    root.dataset.theme = theme;
    rooms.forEach(function (svg) {
      svg.classList.toggle("on", svg.dataset.mode === theme);
    });
    button.textContent = theme === "dark" ? "modo claro" : "modo oscuro";
  }

  var prefersLight = window.matchMedia("(prefers-color-scheme: light)");
  apply(prefersLight.matches ? "light" : "dark");
  prefersLight.addEventListener("change", function (event) {
    apply(event.matches ? "light" : "dark");
  });
  button.addEventListener("click", function () {
    apply(root.dataset.theme === "dark" ? "light" : "dark");
  });

  function poke(zone, cls, ms) {
    zone.classList.add(cls);
    setTimeout(function () { zone.classList.remove(cls); }, ms);
  }

  var zones = ["cat-zone", "monitor-zone", "lamp-zone", "plant-zone", "clock-zone"];

  rooms.forEach(function (svg) {
    svg.addEventListener("click", function (event) {
      var zone = event.target.closest(
        ".cat-zone,.monitor-zone,.lamp-zone,.plant-zone,.clock-zone"
      );
      if (!zone) return;
      var kind = zones.filter(function (name) {
        return zone.classList.contains(name);
      })[0];
      var all = document.querySelectorAll(".room ." + kind);
      all.forEach(function (target) {
        if (kind === "cat-zone") poke(target, "poked", 1800);
        else if (kind === "plant-zone") poke(target, "shake", 1200);
        else if (kind === "clock-zone") poke(target, "spin", 2500);
        else target.classList.toggle(kind === "monitor-zone" ? "off" : "lit");
      });
    });
  });
})();
</script>
</body>
</html>
"""


def build_page(rooms: dict[str, str]) -> str:
    dark = rooms["dark"].replace("<svg ", '<svg data-mode="dark" ', 1)
    light = rooms["light"].replace("<svg ", '<svg data-mode="light" ', 1)
    return (
        PAGE_TEMPLATE.replace("__ROOM_DARK__", dark)
        .replace("__ROOM_LIGHT__", light)
        .replace("__USER__", USER)
    )


def write(name: str, content: str) -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    path = ASSETS / name
    path.write_text(content, encoding="utf-8")
    print(f"  {path.relative_to(ROOT)} ({len(content) // 1024} KiB)")


def main() -> int:
    print(f"generando README de {USER}")
    profile = fetch_profile()
    repos = fetch_repos()
    languages = fetch_languages(repos)
    commit_lines = fetch_recent_commits(repos) or fetch_events()
    contrib = fetch_contributions()
    if not commit_lines:
        commit_lines = [
            f'{repo["name"]}: {repo.get("description") or "actividad reciente"}'
            for repo in repos[:6]
        ]
    weather = fetch_weather()
    avatar = pixel_avatar(profile["avatar_url"])
    now = datetime.now(ZoneInfo(TIMEZONE))
    data = {
        "profile": profile,
        "repos": repos,
        "languages": languages,
        "commit_lines": commit_lines,
        "contrib": contrib,
        "weather": weather,
        "avatar": avatar,
        "projects": pick_projects(repos),
        "now": now,
    }

    print(f"  {len(repos)} repos · {len(languages)} lenguajes · clima {weather['kind']} "
          f"{weather['temp']}°C · {contrib['total']} contribuciones")
    rooms = {}
    for mode in ("dark", "light"):
        print(f"sección {mode}")
        room = room_svg(mode, data)
        rooms[mode] = room
        write(f"pixel-room-{mode}.svg", room)
        write(f"about-{mode}.svg", about_svg(mode, data))
        write(f"hud-{mode}.svg", hud_svg(mode, data))
        write(f"projects-{mode}.svg", section_header_svg(mode, "PROYECTOS"))
        write(f"log-{mode}.svg", log_svg(mode, data))
        for repo in data["projects"]:
            write(f'card-{repo["name"]}-{mode}.svg', card_svg(mode, repo))

    readme = build_readme(data)
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    print(f"  README.md ({len(readme) // 1024} KiB)")

    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)
    page = build_page(rooms)
    (docs / "index.html").write_text(page, encoding="utf-8")
    (docs / ".nojekyll").write_text("", encoding="utf-8")
    print(f"  docs/index.html ({len(page) // 1024} KiB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
