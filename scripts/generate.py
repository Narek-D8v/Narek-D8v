#!/usr/bin/env python3
"""Карточки профиля из GitHub REST API. Только стандартная библиотека."""
import json, os, sys, time, urllib.error, urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "scripts/config.json").read_text("utf-8"))
USER = CFG["user"]
THEMES = {
    "dark": dict(bg="#0d1117", panel="#0d2538", line="#2b5278", text="#e6edf3", muted="#a9bdd1",
                 c=["#e3b341", "#ff9e7a", "#d2a8ff", "#79c0ff", "#7ee787"], other="#8b949e"),
    "light": dict(bg="#ffffff", panel="#eef4fa", line="#8aa9c9", text="#14202b", muted="#465a6e",
                  c=["#7d5a00", "#a83c12", "#6f3cc3", "#0759b0", "#176b2c"], other="#6e7781"),
}

def api(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": USER,
               "X-GitHub-Api-Version": "2022-11-28"}
    if os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    for attempt in range(3):
        try:
            req = urllib.request.Request("https://api.github.com" + path, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            limited = e.code == 429 or (e.code == 403 and e.headers.get("x-ratelimit-remaining") == "0")
            if not (limited or e.code >= 500) or attempt == 2:
                raise
            reset = int(e.headers.get("x-ratelimit-reset") or 0) - time.time()
            wait = int(e.headers.get("retry-after") or max(reset, 5 * (attempt + 1)))
            if wait > 120:
                sys.exit("Rate limit: прежние файлы оставлены без изменений.")
            time.sleep(wait)

def collect():
    repos, page = [], 1
    while True:
        batch = api(f"/users/{USER}/repos?per_page=100&page={page}&type=owner")
        repos += batch
        if len(batch) < 100:
            break
        page += 1
    if not repos:
        sys.exit("API вернул пустой список: ничего не меняю.")
    repos = [r for r in repos if not r["private"] and not r["fork"]]
    shown = [r for r in repos if r["name"] not in CFG["exclude"] and not r["archived"]]
    langs = {}
    for r in shown:
        for k, v in api(f"/repos/{USER}/{r['name']}/languages").items():
            langs[k] = langs.get(k, 0) + v
    return repos, shown, langs

def text(x, y, s, fill, size=14, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}">{escape(str(s))}</text>')

def svg(t, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="820" height="{h}" viewBox="0 0 820 {h}" role="img">'
            f'<title>{escape(title)}</title><g font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">'
            f'<rect x="0.5" y="0.5" width="819" height="{h-1}" rx="10" fill="{t["bg"]}" stroke="{t["line"]}"/>'
            + "".join(body) + "</g></svg>\n")

def overview(t, repos, shown, langs):
    b = [text(28, 40, "Сводка по публичным репозиториям", t["text"], 18, 600)]
    stats = [(len(repos), "репозиториев"), (sum(r["stargazers_count"] for r in repos), "звёзд"),
             (sum(r["forks_count"] for r in repos), "форков"),
             (max((r["pushed_at"] or "")[:10] for r in repos) or "нет данных", "последний push")]
    for i, (v, label) in enumerate(stats):
        x = 28 + i * 196
        b += [text(x, 92, v, t["text"], 28, 600), text(x, 114, label, t["muted"], 13)]
    total = sum(langs.values())
    b.append(text(28, 154, f"Код по байтам, {len(shown)} избранных репозиториев", t["muted"], 13))
    if not total:
        b.append(text(28, 190, "Нет данных о языках", t["text"]))
    else:
        top = sorted(langs.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
        rest = total - sum(v for _, v in top)
        items = top + ([("Другие", rest)] if rest else [])
        x = 28.0
        for i, (name, v) in enumerate(items):
            color = t["c"][i] if i < 5 else t["other"]
            w = 764 * v / total
            b.append(f'<rect x="{x:.1f}" y="168" width="{w:.1f}" height="14" fill="{color}"/>')
            x += w
            lx, ly = 28 + (i % 3) * 255, 212 + (i // 3) * 26
            b += [f'<rect x="{lx}" y="{ly-10}" width="10" height="10" rx="2" fill="{color}"/>',
                  text(lx + 18, ly, f"{name}  {100*v/total:.1f}%", t["text"], 13)]
    return svg(t, 258, "Сводка GitHub-профиля", b)

def stack(t):
    b = [text(28, 40, "Стек по слоям", t["text"], 18, 600)]
    for i, (layer, tech, where) in enumerate(CFG["stack"]):
        y = 60 + i * 68
        b += [f'<rect x="28" y="{y}" width="764" height="58" rx="6" fill="{t["panel"]}"/>',
              f'<rect x="28" y="{y}" width="5" height="58" fill="{t["c"][i]}"/>',
              text(50, y + 34, layer, t["text"], 15, 600),
              text(230, y + 25, tech, t["text"], 14),
              text(230, y + 46, where, t["muted"], 12)]
    return svg(t, 412, "Карта стека", b)

def highlights(t):
    b = [text(28, 40, "Как связаны главные проекты", t["text"], 18, 600)]
    def node(x, y, name, sub, i):
        b.extend([f'<rect x="{x}" y="{y}" width="260" height="60" rx="8" fill="{t["panel"]}" stroke="{t["c"][i]}" stroke-width="1.5"/>',
                  text(x + 130, y + 26, name, t["text"], 15, 600, "middle"),
                  text(x + 130, y + 46, sub, t["muted"], 12, 400, "middle")])
    def link(y, label, dashed=False):
        d = ' stroke-dasharray="6 5"' if dashed else ""
        b.extend([f'<path d="M288 {y}H532" stroke="{t["muted"]}" stroke-width="1.5" fill="none"{d}/>',
                  text(410, y - 8, label, t["muted"], 12, 400, "middle")])
    node(28, 64, "Kestrel", "arduino-web-compiler", 0)
    node(532, 64, "gif-to-oled", "конвертер GIF в массивы", 3)
    link(94, "общая тема: SSD1306", True)
    node(28, 142, "Nemesis bot", "модератор Telegram", 2)
    node(532, 142, "Документация", "GitHub Pages", 3)
    link(172, "описывает команды")
    node(28, 220, "RustRam", "Rust и Tauri 2", 1)
    node(532, 220, "Немуся", "Python и PySide6", 2)
    link(250, "общий подход: ПК под Windows", True)
    b.append(text(28, 310, "Сплошная линия: прямая связь. Пунктир: общая тема, общего кода не заявлено.", t["muted"], 12))
    return svg(t, 330, "Связи проектов", b)

def matrix(repos):
    by = {r["name"]: r for r in repos}
    out, group = [], None
    for g, repo, name, tech, status, about in CFG["projects"]:
        r = by.get(repo)
        if not r or r["archived"]:
            continue
        if g != group:
            out += ["", f"### {g}", "", "| Проект | Суть | Стек | Статус | Push |", "|---|---|---|---|---|"]
            group = g
        out.append(f"| [{name}]({r['html_url']}) | {about} | {tech} | {status} | {(r['pushed_at'] or '')[:7]} |")
    return "\n".join(out).strip()

def main():
    repos, shown, langs = collect()
    files = {}
    for mode, t in THEMES.items():
        files[f"overview-{mode}.svg"] = overview(t, repos, shown, langs)
        files[f"stack-matrix-{mode}.svg"] = stack(t)
        files[f"repo-highlights-{mode}.svg"] = highlights(t)
    readme = ROOT / "README.md"
    head, rest = readme.read_text("utf-8").split("<!-- projects:start -->")
    tail = rest.split("<!-- projects:end -->")[1]
    new = f"{head}<!-- projects:start -->\n{matrix(repos)}\n<!-- projects:end -->{tail}"
    (ROOT / "assets").mkdir(exist_ok=True)
    for name, content in files.items():
        (ROOT / "assets" / name).write_text(content, "utf-8")
    readme.write_text(new, "utf-8")

if __name__ == "__main__":
    main()
