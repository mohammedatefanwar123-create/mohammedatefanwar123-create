import json
import os
import random
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_USERNAME", "")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_DIR = os.environ.get("OUT_DIR", "assets/stats")

HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "github-dark-stats-generator",
}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"


def gh_get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_repos(username):
    repos = []
    page = 1
    while True:
        url = f"https://api.github.com/users/{username}/repos?per_page=100&page={page}&type=owner"
        batch = gh_get(url)
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return repos


def get_commit_count(username, repo_name):
    try:
        url = f"https://api.github.com/repos/{username}/{repo_name}/commits?author={username}&per_page=1"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as resp:
            link = resp.headers.get("Link", "")
            if 'rel="last"' in link:
                last_part = link.split('rel="last"')[0].split("page=")[-1].split(">")[0]
                return int(last_part)
            data = json.loads(resp.read().decode("utf-8"))
            return len(data)
    except Exception:
        return 0


def spiderweb_corners(width, height):
    # شباك عنكبوتية هندسية في الزوايا الأربع لأي كارت
    return f"""
  <g stroke="#7f1d1d" stroke-width="0.9" fill="none" opacity="0.6">
    <!-- أعلى يسار -->
    <line x1="0" y1="0" x2="58" y2="0"/><line x1="0" y1="0" x2="0" y2="58"/>
    <line x1="0" y1="0" x2="44" y2="44"/><line x1="0" y1="0" x2="54" y2="18"/><line x1="0" y1="0" x2="18" y2="54"/>
    <path d="M 14 0 A 14 14 0 0 1 0 14"/><path d="M 28 0 A 28 28 0 0 1 0 28"/><path d="M 42 0 A 42 42 0 0 1 0 42"/>

    <!-- أعلى يمين -->
    <line x1="{width}" y1="0" x2="{width - 58}" y2="0"/><line x1="{width}" y1="0" x2="{width}" y2="58"/>
    <line x1="{width}" y1="0" x2="{width - 44}" y2="44"/><line x1="{width}" y1="0" x2="{width - 54}" y2="18"/><line x1="{width}" y1="0" x2="{width - 18}" y2="54"/>
    <path d="M {width - 14} 0 A 14 14 0 0 0 {width} 14"/><path d="M {width - 28} 0 A 28 28 0 0 0 {width} 28"/><path d="M {width - 42} 0 A 42 42 0 0 0 {width} 42"/>

    <!-- أسفل يسار -->
    <line x1="0" y1="{height}" x2="58" y2="{height}"/><line x1="0" y1="{height}" x2="0" y2="{height - 58}"/>
    <line x1="0" y1="{height}" x2="44" y2="{height - 44}"/><line x1="0" y1="{height}" x2="54" y2="{height - 18}"/><line x1="0" y1="{height}" x2="18" y2="{height - 54}"/>
    <path d="M 14 {height} A 14 14 0 0 0 0 {height - 14}"/><path d="M 28 {height} A 28 28 0 0 0 0 {height - 28}"/><path d="M 42 {height} A 42 42 0 0 0 0 {height - 42}"/>

    <!-- أسفل يمين -->
    <line x1="{width}" y1="{height}" x2="{width - 58}" y2="{height}"/><line x1="{width}" y1="{height}" x2="{width}" y2="{height - 58}"/>
    <line x1="{width}" y1="{height}" x2="{width - 44}" y2="{height - 44}"/><line x1="{width}" y1="{height}" x2="{width - 54}" y2="{height - 18}"/><line x1="{width}" y1="{height}" x2="{width - 18}" y2="{height - 54}"/>
    <path d="M {width - 14} {height} A 14 14 0 0 1 {width} {height - 14}"/><path d="M {width - 28} {height} A 28 28 0 0 1 {width} {height - 28}"/><path d="M {width - 42} {height} A 42 42 0 0 1 {width} {height - 42}"/>
  </g>
"""


def random_skulls_and_spiders(seed_val, width, height, count=9):
    rng = random.Random(seed_val)
    icons = ["💀", "🕷️"]
    elements = []
    for _ in range(count):
        x = rng.randint(60, width - 60)
        y = rng.randint(56, height - 30)
        icon = rng.choice(icons)
        size = rng.choice([11, 13, 15])
        opacity = rng.choice(["0.20", "0.28", "0.35"])
        elements.append(
            f'<text x="{x}" y="{y}" font-size="{size}" opacity="{opacity}" text-anchor="middle">{icon}</text>'
        )
    return "\n  ".join(elements)


def apply_dark_web_decorations(seed_val, width, height, grid_id, count=9):
    # إطار داخلي + شبكة + شباك زوايا + عناكب وجماجم عشوائية موحدة لكل الكروت
    return f"""
  <rect x="8" y="8" width="{width - 16}" height="{height - 16}" rx="9" fill="url(#{grid_id})" stroke="#450a0a" stroke-width="1"/>
  {spiderweb_corners(width, height)}
  {random_skulls_and_spiders(seed_val, width, height, count=count)}
"""


def build_overview_svg(user_data, repos, total_commits):
    public_repos = user_data.get("public_repos", len(repos))
    followers = user_data.get("followers", 0)
    stars = sum(r.get("stargazers_count", 0) for r in repos)
    forks = sum(r.get("forks_count", 0) for r in repos)
    open_issues = sum(r.get("open_issues_count", 0) for r in repos)

    now = datetime.now(timezone.utc)
    monthly_counts = [0] * 6
    month_labels = []
    for i in range(5, -1, -1):
        m = (now.month - i - 1) % 12 + 1
        y = now.year + ((now.month - i - 1) // 12)
        month_labels.append(f"{y}-{m:02d}")

    for r in repos:
        pushed = r.get("pushed_at")
        if not pushed:
            continue
        dt = datetime.fromisoformat(pushed.replace("Z", "+00:00"))
        key = f"{dt.year}-{dt.month:02d}"
        if key in month_labels:
            idx = month_labels.index(key)
            monthly_counts[idx] += 1

    max_val = max(monthly_counts + [1])
    points = []
    bars_svg = []
    start_x, width_span, base_y, chart_h = 65, 360, 255, 65
    step_x = width_span / 5

    for idx, val in enumerate(monthly_counts):
        x = start_x + idx * step_x
        h = (val / max_val) * chart_h
        y = base_y - h
        points.append(f"{x:.1f},{y:.1f}")
        bars_svg.append(
            f'<rect x="{x - 10:.1f}" y="{y:.1f}" width="20" height="{h:.1f}" rx="3" fill="#7f1d1d" opacity="0.6"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="#dc2626"/>'
            f'<text x="{x:.1f}" y="{base_y + 15}" fill="#fca5a5" font-size="9" text-anchor="middle" font-family="monospace">{month_labels[idx][5:]}</text>'
        )

    polyline_pts = " ".join(points)
    decor_svg = apply_dark_web_decorations(101, 500, 305, "gridOver", count=9)

    return f"""<svg width="500" height="305" viewBox="0 0 500 305" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050505"/>
      <stop offset="55%" stop-color="#140305"/>
      <stop offset="100%" stop-color="#260408"/>
    </linearGradient>
    <pattern id="gridOver" width="20" height="20" patternUnits="userSpaceOnUse">
      <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#450a0a" stroke-width="0.6" opacity="0.4"/>
    </pattern>
  </defs>

  <rect width="500" height="305" rx="12" fill="url(#bgGrad)" stroke="#7f1d1d" stroke-width="2"/>
  {decor_svg}

  <text x="24" y="34" fill="#ef4444" font-size="16" font-weight="bold" font-family="monospace">
    💀 {USERNAME} // SYSTEM TELEMETRY 🕷️
  </text>
  <line x1="24" y1="45" x2="476" y2="45" stroke="#7f1d1d" stroke-width="1"/>

  <g font-family="monospace" font-size="12" fill="#fca5a5">
    <text x="28" y="70">💀 Public Repos: <tspan fill="#ffffff" font-weight="bold">{public_repos}</tspan></text>
    <text x="260" y="70">🕷️ Total Commits: <tspan fill="#ffffff" font-weight="bold">{total_commits}</tspan></text>

    <text x="28" y="95">💀 Total Stars: <tspan fill="#ffffff" font-weight="bold">{stars}</tspan></text>
    <text x="260" y="95">🕷️ Total Forks: <tspan fill="#ffffff" font-weight="bold">{forks}</tspan></text>

    <text x="28" y="120">💀 Followers: <tspan fill="#ffffff" font-weight="bold">{followers}</tspan></text>
    <text x="260" y="120">🕷️ Open Issues: <tspan fill="#ffffff" font-weight="bold">{open_issues}</tspan></text>
  </g>

  <line x1="24" y1="136" x2="476" y2="136" stroke="#7f1d1d" stroke-width="1"/>
  <text x="24" y="156" fill="#dc2626" font-size="11" font-weight="bold" font-family="monospace">
    💀 REPO PUSH ACTIVITY (LAST 6 MONTHS - MAX {max_val})
  </text>

  <line x1="50" y1="{base_y}" x2="445" y2="{base_y}" stroke="#7f1d1d" stroke-width="1"/>
  {''.join(bars_svg)}
  <polyline fill="none" stroke="#ef4444" stroke-width="2" points="{polyline_pts}"/>
</svg>
"""


def build_languages_svg(repos):
    lang_bytes = {}
    for r in repos:
        if r.get("fork"):
            continue
        lang = r.get("language")
        size = r.get("size", 0)
        if lang and size > 0:
            lang_bytes[lang] = lang_bytes.get(lang, 0) + size

    total = sum(lang_bytes.values()) or 1
    sorted_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:5]
    palette = ["#dc2626", "#b91c1c", "#991b1b", "#7f1d1d", "#5c1111"]

    stacked_rects = []
    curr_x = 24
    bar_total_w = 452
    rows_svg = []
    y_cursor = 112

    if not sorted_langs:
        sorted_langs = [("No Data", 1)]
        total = 1

    for idx, (lang, val) in enumerate(sorted_langs):
        pct = (val / total) * 100.0
        seg_w = max(4.0, (val / total) * bar_total_w)
        if idx == len(sorted_langs) - 1:
            seg_w = max(4.0, (24 + bar_total_w) - curr_x)
        color = palette[idx % len(palette)]
        stacked_rects.append(
            f'<rect x="{curr_x:.1f}" y="62" width="{seg_w:.1f}" height="22" fill="{color}"/>'
        )
        curr_x += seg_w

        mini_bar_w = min(140.0, max(6.0, pct * 1.4))
        rows_svg.append(
            f'<text x="28" y="{y_cursor}" fill="#fca5a5" font-size="12" font-family="monospace">🕷️ {lang}</text>'
            f'<rect x="215" y="{y_cursor - 10}" width="{mini_bar_w:.1f}" height="10" rx="2" fill="{color}"/>'
            f'<text x="472" y="{y_cursor}" fill="#ffffff" font-size="12" text-anchor="end" font-family="monospace">{pct:.1f}%</text>'
        )
        y_cursor += 28

    decor_svg = apply_dark_web_decorations(202, 500, 265, "gridLang", count=8)

    return f"""<svg width="500" height="265" viewBox="0 0 500 265" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bgLang" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050505"/>
      <stop offset="60%" stop-color="#140305"/>
      <stop offset="100%" stop-color="#260408"/>
    </linearGradient>
    <pattern id="gridLang" width="20" height="20" patternUnits="userSpaceOnUse">
      <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#450a0a" stroke-width="0.6" opacity="0.4"/>
    </pattern>
  </defs>

  <rect width="500" height="265" rx="12" fill="url(#bgLang)" stroke="#7f1d1d" stroke-width="2"/>
  {decor_svg}

  <text x="24" y="34" fill="#ef4444" font-size="16" font-weight="bold" font-family="monospace">
    🕷️ LANGUAGE DISTRIBUTION // DARK CORE 💀
  </text>
  <line x1="24" y1="45" x2="476" y2="45" stroke="#7f1d1d" stroke-width="1"/>

  <rect x="24" y="62" width="452" height="22" rx="4" fill="#180507" stroke="#7f1d1d" stroke-width="1"/>
  <g clip-path="inset(0px round 4px)">
    {''.join(stacked_rects)}
  </g>

  {''.join(rows_svg)}
</svg>
"""


def build_activity_card_svg(repos):
    non_forks = [r for r in repos if not r.get("fork")]
    by_stars = sorted(non_forks, key=lambda r: r.get("stargazers_count", 0), reverse=True)[:3]
    by_recent = sorted(non_forks, key=lambda r: r.get("pushed_at", ""), reverse=True)[:2]

    lines_svg = []
    y = 72
    for idx, r in enumerate(by_stars, start=1):
        name = r.get("name", "repo")[:22]
        st = r.get("stargazers_count", 0)
        lines_svg.append(
            f'<text x="28" y="{y}" fill="#fca5a5" font-size="12" font-family="monospace">'
            f'💀 TOP #{idx}: <tspan fill="#ffffff" font-weight="bold">{name}</tspan> ★{st}</text>'
        )
        y += 25

    lines_svg.append(
        f'<line x1="24" y1="{y - 8}" x2="476" y2="{y - 8}" stroke="#7f1d1d" stroke-width="1"/>'
    )
    y += 12
    for r in by_recent:
        name = r.get("name", "repo")[:22]
        pushed = (r.get("pushed_at") or "")[:10]
        lines_svg.append(
            f'<text x="28" y="{y}" fill="#ef4444" font-size="11.5" font-family="monospace">'
            f'🕷️ LAST PUSH: <tspan fill="#fca5a5">{name}</tspan> ({pushed})</text>'
        )
        y += 23

    decor_svg = apply_dark_web_decorations(303, 500, 215, "gridAct", count=7)

    return f"""<svg width="500" height="215" viewBox="0 0 500 215" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bgAct" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050505"/>
      <stop offset="65%" stop-color="#140305"/>
      <stop offset="100%" stop-color="#260408"/>
    </linearGradient>
    <pattern id="gridAct" width="20" height="20" patternUnits="userSpaceOnUse">
      <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#450a0a" stroke-width="0.6" opacity="0.4"/>
    </pattern>
  </defs>

  <rect width="500" height="215" rx="12" fill="url(#bgAct)" stroke="#7f1d1d" stroke-width="2"/>
  {decor_svg}

  <text x="24" y="34" fill="#ef4444" font-size="15" font-weight="bold" font-family="monospace">
    💀 REPO RADAR &amp; RECENT ACTIVITY 🕷️
  </text>
  <line x1="24" y1="45" x2="476" y2="45" stroke="#7f1d1d" stroke-width="1"/>

  {''.join(lines_svg)}
</svg>
"""


def main():
    if not USERNAME:
        raise RuntimeError("GITHUB_USERNAME is required")
    os.makedirs(OUT_DIR, exist_ok=True)
    user_data = gh_get(f"https://api.github.com/users/{USERNAME}")
    repos = get_repos(USERNAME)
    total_commits = sum(get_commit_count(USERNAME, r["name"]) for r in repos[:25])

    with open(os.path.join(OUT_DIR, "overview.svg"), "w", encoding="utf-8") as f:
        f.write(build_overview_svg(user_data, repos, total_commits))

    with open(os.path.join(OUT_DIR, "languages.svg"), "w", encoding="utf-8") as f:
        f.write(build_languages_svg(repos))

    with open(os.path.join(OUT_DIR, "activity.svg"), "w", encoding="utf-8") as f:
        f.write(build_activity_card_svg(repos))


if __name__ == "__main__":
    main()
