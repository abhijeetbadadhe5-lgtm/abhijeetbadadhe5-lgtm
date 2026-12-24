"""Draws the profile artwork (stdlib only). Run `python make_art.py` to refresh the contribution heatmap."""
import datetime as dt
import re
import urllib.request
from html import escape
from pathlib import Path

USER = "abhijeetbadadhe5-lgtm"
HERE = Path(__file__).parent
BG, EDGE, TEXT, DIM, CYAN, GREEN = "#0d1117", "#30363d", "#e6edf3", "#8b949e", "#39c5cf", "#3fb950"
MONO = "font-family:Consolas,'Cascadia Mono',Menlo,monospace"

GLYPHS = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
}


def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{escape(label)}"><style>@keyframes on{{from{{opacity:0}}to{{opacity:1}}}}'
            f'.a{{opacity:0;animation:on .35s ease forwards}}@keyframes blink{{50%{{opacity:0}}}}'
            f'.cur{{animation:blink 1s step-end infinite}}text{{{MONO}}}</style>'
            f'<rect width="{w - 1}" height="{h - 1}" x=".5" y=".5" rx="10" fill="{BG}" stroke="{EDGE}"/>{body}</svg>')


def dots():
    return "".join(f'<circle cx="{18 + i * 18}" cy="18" r="5.5" fill="{c}"/>'
                   for i, c in enumerate(("#ff5f56", "#ffbd2e", "#27c93f")))


def banner():
    cell, out = 12, [dots(), f'<text x="185" y="22" text-anchor="middle" font-size="12" fill="{DIM}">~/abhijeet</text>']
    for row, word in enumerate(("ABHI", "JEET")):
        width = len(word) * 6 * cell - cell
        x0, y0 = (370 - width) // 2, 62 + row * 118
        for li, ch in enumerate(word):
            for r, line in enumerate(GLYPHS[ch]):
                for c, bit in enumerate(line):
                    if bit == "1":
                        col = li * 6 + c
                        out.append(f'<rect class="a" style="animation-delay:{row * .5 + col * .04:.2f}s" '
                                   f'x="{x0 + col * cell}" y="{y0 + r * cell}" width="{cell - 2}" height="{cell - 2}" '
                                   f'rx="2" fill="{CYAN if row == 0 else GREEN}"/>')
    out.append(f'<text class="a" style="animation-delay:2s" x="185" y="330" text-anchor="middle" font-size="14" '
               f'fill="{TEXT}">&gt; monitor. detect. verify.<tspan class="cur" fill="{GREEN}"> _</tspan></text>'
               f'<text class="a" style="animation-delay:2.3s" x="185" y="356" text-anchor="middle" font-size="12" '
               f'fill="{DIM}">Cybersecurity student and developer</text>')
    return svg(370, 384, "".join(out), "ABHIJEET terminal banner")


def card():
    rows = [("$ whoami", None), ("name", "Abhijeet Badadhe"), ("study", "Computer Science"),
            ("focus", "Cybersecurity · Network Security"), ("", "Threat Hunting · OT Security"),
            ("tools", "Burp Suite · SIEM · Zeek · Suricata"), ("", "Elastic · Kibana · Wireshark"),
            ("code", "Python · FastAPI · Streamlit"), ("", "React · SQLite · Docker"),
            ("$ ls ./flagship", None), ("", "QuantumShield-AI  ot-ics-lab"), ("", "AgentFence  Sentinel-AI")]
    out = [dots(), f'<text x="245" y="22" text-anchor="middle" font-size="12" fill="{DIM}">info.sh</text>']
    y = 60
    for i, (key, value) in enumerate(rows):
        delay = f'class="a" style="animation-delay:{.2 + i * .18:.2f}s"'
        if value is None:
            out.append(f'<text {delay} x="24" y="{y}" font-size="14" fill="{GREEN}">{escape(key)}</text>')
        else:
            out.append(f'<g {delay}><text x="24" y="{y}" font-size="14" fill="{CYAN}">{escape(key)}</text>'
                       f'<text x="104" y="{y}" font-size="14" fill="{TEXT}">{escape(value)}</text></g>')
        y += 26
    return svg(490, 384, "".join(out), "Profile card: cybersecurity, threat hunting, OT security")


def heatmap():
    html = urllib.request.urlopen(f"https://github.com/users/{USER}/contributions", timeout=30).read().decode()
    days = sorted(re.findall(r'data-date="([0-9-]+)"[^>]*data-level="(\d)"', html))
    if not days:
        raise SystemExit("could not read contribution data; keeping the previous image")
    total = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)
    shades = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
    first = dt.date.fromisoformat(days[0][0])
    start = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    out = [f'<text x="24" y="26" font-size="13" fill="{TEXT}">$ git log --since="1 year"'
           f'<tspan fill="{DIM}">   {total.group(1) if total else "?"} contributions</tspan></text>']
    month, last_label_x = None, -100
    for date, level in days:
        d = dt.date.fromisoformat(date)
        week, dow = (d - start).days // 7, (d.weekday() + 1) % 7
        x, y = 26 + week * 15.3, 56 + dow * 15
        if d.month != month and dow == 0 and x - last_label_x > 40:
            month, last_label_x = d.month, x
            out.append(f'<text x="{x:.1f}" y="48" font-size="10" fill="{DIM}">{d:%b}</text>')
        out.append(f'<rect class="a" style="animation-delay:{week * .02:.2f}s" x="{x:.1f}" y="{y}" width="12" '
                   f'height="12" rx="2.5" fill="{shades[int(level)]}"><title>{date}</title></rect>')
    return svg(860, 176, "".join(out), "GitHub contribution graph for the last year")


if __name__ == "__main__":
    for name, fn in (("banner.svg", banner), ("info-card.svg", card), ("contrib-heatmap.svg", heatmap)):
        (HERE / name).write_text(fn(), encoding="utf-8")
        print("wrote", name)
