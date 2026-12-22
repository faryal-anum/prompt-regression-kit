import html, json
def markdown(report):
    lines=[f"# Prompt Regression Report: {report['suite']}","",f"Score **{report['score']:.1%}** | Passed {report['passed']}/{report['total']} | Avg latency {report['avg_latency_ms']} ms","","| Case | Result | Score | Failed checks |","|---|---|---:|---|"]
    for r in report["results"]:
        failed=", ".join(c["detail"] for c in r["checks"] if not c["passed"]) or "-"
        lines.append(f"| {r['id']} | {'PASS' if r['passed'] else 'FAIL'} | {r['score']:.0%} | {failed} |")
    return "\n".join(lines)+"\n"
def html_report(report):
    rows="".join(f"<tr><td>{html.escape(r['id'])}</td><td>{'PASS' if r['passed'] else 'FAIL'}</td><td>{r['score']:.0%}</td><td>{html.escape(r['output'][:160])}</td></tr>" for r in report["results"])
    return f"<!doctype html><html><head><meta charset='utf-8'><title>Prompt Regression</title><style>body{{font-family:system-ui;margin:40px;background:#0f172a;color:#e2e8f0}}table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #334155;padding:10px}}.score{{font-size:48px;color:#5eead4}}</style></head><body><h1>{html.escape(report['suite'])}</h1><div class='score'>{report['score']:.1%}</div><p>{report['passed']}/{report['total']} passed</p><table><tr><th>Case</th><th>Result</th><th>Score</th><th>Output</th></tr>{rows}</table></body></html>"
