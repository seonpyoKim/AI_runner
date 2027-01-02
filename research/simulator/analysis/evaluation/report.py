"""Standalone, aggregate-only HTML. No external assets or per-trial identifiers."""
from html import escape
from pathlib import Path

from analysis.storage import output

LABELS = {"rest": "From rest", "cruise": "At speed",
          "standing_jump": "Standing jump", "running_jump": "Running jump"}


def number(x):
    return "—" if x is None else f"{x:,.1f}"


def render(summary):
    synthetic = summary["source"] == "synthetic"
    label = "Synthetic benchmark" if synthetic else "Window observations"
    scope = ("Artificial signals only. Gameplay remains unverified." if synthetic
             else "Independent holdout. Applies only to the recorded build and conditions.")
    rows = []
    chart = []
    for m in summary["metrics"]:
        endpoint = "Airtime" if m["metric"] == "air_ms" else "Traversal"
        name = LABELS[m["condition"]]
        cells = "".join(f"<td>{number(m.get(k))}</td>"
                        for k in ("observed", "predicted", "sd", "mae", "maximum", "limit"))
        status = m["status"]
        rows.append(f'<tr><th>{name}<small>{endpoint}</small></th><td>{m["n"]}</td>{cells}'
                    f'<td><b class="{status}">{status}</b></td></tr>')
        if m["n"]:
            ratio = m["mae"]/m["limit"]
            chart.append(f'<div class="measure"><span>{name} · {endpoint}</span>'
                         f'<div class="track"><div class="bar {status}" style="width:{min(100,ratio*80):.3f}%">'
                         f'</div></div><strong>{ratio:.0%}</strong></div>')
    verdict = summary["status"]
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Motion timing | {label}</title>
<style>
*{{box-sizing:border-box}}body{{background:#f1f4f6;color:#15273b;font:15px/1.5 system-ui;margin:0}}
main{{max-width:1060px;margin:40px auto;padding:0 20px}}
header,section{{border-radius:16px;padding:26px 32px;margin:16px 0;background:white}}
header{{background:#10283b;color:white;border-top:5px solid #4cd5b4}}
header p{{color:#daf4ed}}h1{{font-size:clamp(26px,5vw,42px);letter-spacing:-.04em;margin:12px 0}}
h2{{margin:0 0 10px;font-size:20px}}p{{margin:8px 0}}small{{display:block;color:#5f7282}}
.eyebrow,b{{text-transform:uppercase;font-size:12px;letter-spacing:.08em;font-weight:700}}
.eyebrow{{color:#80e4cf}}b{{display:inline-block;border-radius:6px;padding:4px 9px}}
.pass{{background:#d8f6ee;color:#08624d}}.fail{{background:#ffe1d4;color:#8e2b15}}
.unverified{{background:#fff1c7;color:#644600}}.table{{overflow:auto}}
table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;white-space:nowrap}}
th,td{{padding:12px 7px;text-align:right;border-bottom:1px solid #e3eaef}}th:first-child{{text-align:left}}
thead th{{font-size:12px;color:#576c7c}}.measure{{display:grid;grid-template-columns:210px 1fr 58px;
gap:16px;align-items:center;margin:14px 0;font-size:14px}}strong{{text-align:right}}
.track{{background:#e6eef3;border-radius:5px;position:relative}}
.track:after{{content:"";position:absolute;left:80%;top:-3px;height:18px;border-left:2px solid #42586c}}
.bar{{height:12px;background:#11957e;border-radius:5px}}.bar.fail{{background:#db6041}}
.bar.unverified{{background:#cb9320}}footer{{padding:12px;color:#536b7b;overflow-wrap:anywhere}}
@media(max-width:580px){{header,section{{padding:18px}}.measure{{grid-template-columns:1fr 55px}}
.measure span{{grid-column:1/-1}}main{{margin:12px auto;padding:0 10px}}}}
</style></head>
<body><main><header><div class="eyebrow">Movement research &nbsp; / &nbsp; {label}</div>
<h1>Motion timing &nbsp;<b class="{verdict}">{verdict}</b></h1>
<p>{scope}</p></header>
<section><h2>Mean absolute error against tolerance</h2>
<small>The vertical mark indicates 100% of the allowed error. Bars stop at 125%.</small>
{''.join(chart) or '<p>No usable observations.</p>'}</section>
<section><h2>Holdout measurements</h2><small>Durations and errors in milliseconds. SD measures variation in the observations.</small>
<div class="table"><table><thead><tr><th>Condition</th><th>Trials</th><th>Observed</th>
<th>Predicted</th><th>SD</th><th>MAE</th><th>Max error</th><th>Limit</th><th>Result</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<p>Excluded holdout trials &nbsp; {summary['excluded']}</p>
<small>Each endpoint requires five trials, matching event counts and mean absolute error within tolerance.
The limit is the greater of two median frame intervals and either 33 ms of airtime error or 3% of mean traversal time.</small></section>
<footer>Build &nbsp; <code>{escape(summary['build'])}</code><br>Calibration &nbsp;
<code>{escape(summary['calibration'])}</code>
<p>These results do not establish physical distance, vertical trajectory, internal tick rate or input latency.</p>
</footer></main></body></html>"""


def save(folder, summary):
    path = output(Path(folder) / "report.html")
    path.write_text(render(summary), encoding="utf-8")
    print(f"{summary['source']} / {summary['status']} / {path}")
