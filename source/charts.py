"""Chart helpers. Everything returns plain HTML (or a small inline SVG for line plots) that follows the site theme.

Every chart carries its own numbers twice: as direct labels, and as a table inside <details>.
"""
from html import escape as e


def _table(head, rows, title="chart"):
    th = "".join(f"<th{' class=n' if i else ''}>{e(h)}</th>" for i, h in enumerate(head))
    trs = "".join("<tr>" + "".join(f"<td{' class=n' if i else ''}>{e(str(c))}</td>" for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<details class="data"><summary>Show the numbers</summary><div class="tablewrap" tabindex="0" role="region" aria-label="Numbers: {e(title)}"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div></details>'


def bars(title, rows, vmax, sub=None, legend=None, head=("", "Value"), note=None):
    """rows: (label, value, shown_text, muted=False). One measure, one axis that starts at zero."""
    out = [f'<figure class="chart glass" aria-label="{e(title)}"><p class="ct">{e(title)}</p>']
    if sub:
        out.append(f'<p class="cs">{e(sub)}</p>')
    if legend:
        out.append('<div class="legend">' + "".join(f'<span><i class="{c}"></i>{e(t)}</span>' for t, c in legend) + "</div>")
    out.append('<div class="bars">')
    for r in rows:
        label, v, text = r[0], r[1], r[2]
        muted = len(r) > 3 and r[3]
        w = max(0.0, min(100.0, 100.0 * v / vmax))
        out.append(f'<div class="bar{" muted" if muted else ""}" title="{e(label)}: {e(text)}"><span class="l">{e(label)}</span><span class="val">{e(text)}</span>'
                   f'<div class="track"><div class="fill" style="width:{w:.2f}%"></div></div></div>')
    out.append("</div>")
    out.append(_table(head, [(r[0], r[2]) for r in rows], title))
    if note:
        out.append(f"<figcaption>{e(note)}</figcaption>")
    out.append("</figure>")
    return "".join(out)


def forest(title, rows, xmin, xmax, ref, ticks, sub=None, fmt="{:.3f}", head=("", "Estimate", "95% interval"), note=None):
    """rows: (label, estimate, low, high, style) with style in '', 'em', 'muted'. A dot with its 95% interval."""
    def pos(x):
        return 100.0 * (x - xmin) / (xmax - xmin)
    out = [f'<figure class="chart glass" aria-label="{e(title)}"><p class="ct">{e(title)}</p>']
    if sub:
        out.append(f'<p class="cs">{e(sub)}</p>')
    out.append('<div class="forest">')
    for label, d, lo, hi, style in rows:
        val = f'{fmt.format(d)} <small>({fmt.format(lo)} to {fmt.format(hi)})</small>'
        out.append(f'<div class="frow {style}" title="{e(label)}: {fmt.format(d)} ({fmt.format(lo)} to {fmt.format(hi)})"><span class="l">{e(label)}</span>'
                   f'<div class="plot"><i class="ref" style="left:{pos(ref):.2f}%"></i><i class="wh" style="left:{pos(lo):.2f}%;width:{pos(hi) - pos(lo):.2f}%"></i>'
                   f'<i class="pt" style="left:{pos(d):.2f}%"></i></div><span class="v">{val}</span></div>')
    out.append("</div>")
    out.append('<div class="axis" aria-hidden="true"><span></span><div class="ticks">' + "".join(
        f'<span style="left:{pos(t):.2f}%">{fmt.format(t).rstrip("0").rstrip(".") if "." in fmt.format(t) else fmt.format(t)}</span>' for t in ticks) + "</div><span></span></div>")
    out.append(_table(head, [(r[0], fmt.format(r[1]), f"{fmt.format(r[2])} to {fmt.format(r[3])}") for r in rows], title))
    if note:
        out.append(f"<figcaption>{e(note)}</figcaption>")
    out.append("</figure>")
    return "".join(out)


def lines(title, series, xlabel, ylabel=None, sub=None, w=720, h=250, note=None, yzero=False, marks=None):
    """series: (name, xs, ys, cls) with cls 'a' (accent) or 'n' (neutral). Inline SVG; two series at most; text sits outside the SVG."""
    xs_all = [x for s in series for x in s[1]]
    ys_all = [y for s in series for y in s[2]]
    x0, x1 = min(xs_all), max(xs_all)
    y0, y1 = (0 if yzero else min(ys_all)), max(ys_all)
    pad = (y1 - y0) * 0.08 or 1
    y0, y1 = (y0 if yzero else y0 - pad), y1 + pad

    def X(x): return 8 + (w - 16) * (x - x0) / (x1 - x0)
    def Y(y): return h - 8 - (h - 16) * (y - y0) / (y1 - y0)
    out = [f'<figure class="chart glass" aria-label="{e(title)}"><p class="ct">{e(title)}</p>']
    if sub:
        out.append(f'<p class="cs">{e(sub)}</p>')
    if len(series) > 1:
        out.append('<div class="legend">' + "".join(f'<span><i class="{"n" if s[3] == "n" else ""}"></i>{e(s[0])}</span>' for s in series) + "</div>")
    out.append(f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{e(title)}" preserveAspectRatio="none" style="width:100%;height:auto;aspect-ratio:{w}/{h}">')
    out.append(f'<line x1="8" x2="{w - 8}" y1="{h - 8}" y2="{h - 8}" stroke="var(--hair)" stroke-width="1"/>')
    for name, xs, ys, cls in series:
        d = " ".join(f'{"M" if i == 0 else "L"}{X(x):.1f} {Y(y):.1f}' for i, (x, y) in enumerate(zip(xs, ys)))
        col = "var(--neutral)" if cls == "n" else "var(--acc)"
        out.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke"/>')
    for m in marks or []:
        mx, my, cls = m
        col = "var(--neutral)" if cls == "n" else "var(--acc)"
        out.append(f'<circle cx="{X(mx):.1f}" cy="{Y(my):.1f}" r="4" fill="{col}" stroke="var(--bg1)" stroke-width="2"/>')
    out.append("</svg>")
    cap = "Across: " + xlabel[0].lower() + xlabel[1:] + "." + (f" Up: {ylabel}." if ylabel else "")
    out.append(f'<figcaption>{e(cap)}{(" " + e(note)) if note else ""}</figcaption></figure>')
    return "".join(out)


def mini(rows, vmax):
    """Small bar preview for cards. rows: (label, value, text, muted)."""
    out = ['<div class="bars" style="width:100%;gap:8px">']
    for label, v, text, muted in rows:
        w = max(0.0, min(100.0, 100.0 * v / vmax))
        out.append(f'<div class="bar{" muted" if muted else ""}" style="font-size:.78rem"><span class="l">{e(label)}</span><span class="val">{e(text)}</span>'
                   f'<div class="track" style="height:8px"><div class="fill" style="width:{w:.2f}%"></div></div></div>')
    out.append("</div>")
    return "".join(out)


def flow(nodes, down=False):
    """nodes: (title, text, highlighted)."""
    return f'<div class="flow{" down" if down else ""}">' + "".join(
        f'<div class="node{" on" if on else ""}"><b>{e(t)}</b>{e(s)}</div>' for t, s, on in nodes) + "</div>"
