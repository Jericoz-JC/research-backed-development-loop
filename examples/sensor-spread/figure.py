"""Generate the README's two zero-based charts from the original trial."""
from pathlib import Path

from replay import CALLS, HERE, summarize

FIGURE = HERE.parents[1] / "assets" / "sensor-runtime.svg"


def render():
    trial = summarize(HERE / "observations.csv")
    parts = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 864 382" width="864" height="382"
  role="img" aria-labelledby="title summary">
  <title id="title">Median runtime of sorting and a histogram on two block sizes</title>
  <desc id="summary">On 256 readings sorting wins. On 65,536 readings the histogram wins.
  Each panel starts at zero and has its own scale. Both original full-width seeds are shown.</desc>
  <rect width="864" height="382" rx="16" fill="#f5f7f9"/>
  <g font-family="Inter,Segoe UI,Helvetica,Arial,sans-serif" fill="#152539">
    <text x="32" y="38" font-size="20" font-weight="650">Time per block</text>
    <text x="830" y="38" font-size="16" text-anchor="end" fill="#43546a">Microseconds · shorter is faster</text>
    <path d="M32 57H832 M432 79V319 M32 335H832" stroke="#ced7e2"/>''']
    for x, label, name, limit in ((32, "256 readings", "small", 20), (462, "65,536 readings", "wide", 550)):
        parts.append(f'    <text x="{x}" y="96" font-size="23" font-weight="700">{label}</text>')
        parts.append(f'    <text x="{x + 368}" y="95" text-anchor="end" font-size="15" fill="#43546a">0–{limit} µs</text>')
        for j, seed in enumerate((731, 1907)):
            data = trial[f"{seed}/{name}"]
            y = 132 + j * 103
            parts.append(f'    <text x="{x}" y="{y}" font-size="15" fill="#43546a">Seed {seed}</text>')
            for i, (key, method, color) in enumerate(
                    (("baseline", "Sort", "#41588c"), ("candidate", "Histogram", "#087665"))):
                t = data[key + "_median"] / (1000 * CALLS[name])
                pos = y + 26 + i * 31
                parts.extend([
                    f'    <text x="{x}" y="{pos + 4}" font-size="16">{method}</text>',
                    f'    <rect x="{x + 92}" y="{pos - 10}" width="202" height="16" rx="3" fill="#e2e8ee"/>',
                    f'    <rect x="{x + 92}" y="{pos - 10}" width="{202 * t / limit:.2f}" height="16" rx="3" fill="{color}"/>',
                    f'    <text x="{x + 368}" y="{pos + 4}" text-anchor="end" font-size="17" font-weight="600">{t:.2f}</text>',
                ])
    parts.append('''    <text x="32" y="363" font-size="15" fill="#43546a">Full-width input · 16 pairs per seed · separate scales · overflow checks on</text>
  </g>
</svg>''')
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    FIGURE.parent.mkdir(exist_ok=True)
    FIGURE.write_text(render(), encoding="utf-8", newline="\n")
