import argparse, json, sys
from pathlib import Path
from .core import Suite, run_suite, compare_reports
from .providers import MockProvider, OpenAICompatibleProvider
from .report import markdown, html_report
SAMPLE={"name":"support-assistant","cases":[{"id":"refund-policy","prompt":"What is the refund window?","checks":[{"type":"contains","value":"30 days"},{"type":"max_words","value":40}]},{"id":"json-intent","prompt":"Classify: I want to cancel","checks":[{"type":"json_keys","value":["intent","confidence"]}]}]}
def main(argv=None):
    p=argparse.ArgumentParser(prog="prompt-regression",description="Test prompts like code. Catch regressions before users do.")
    sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("init")
    r=sub.add_parser("run"); r.add_argument("suite"); r.add_argument("--provider",choices=["mock","openai"],default="mock"); r.add_argument("--model",default="gpt-4o-mini"); r.add_argument("--mock-map"); r.add_argument("--out",default="report.json"); r.add_argument("--html")
    c=sub.add_parser("compare"); c.add_argument("baseline"); c.add_argument("current"); c.add_argument("--max-drop",type=float,default=0.0)
    a=p.parse_args(argv)
    if a.cmd=="init": Path("prompt-suite.json").write_text(json.dumps(SAMPLE,indent=2)); print("Created prompt-suite.json"); return 0
    if a.cmd=="compare":
        result=compare_reports(json.loads(Path(a.baseline).read_text()),json.loads(Path(a.current).read_text()),a.max_drop)
        print(json.dumps(result,indent=2)); return 0 if result["gate_passed"] else 1
    suite=Suite.load(a.suite)
    provider=MockProvider(json.loads(Path(a.mock_map).read_text()) if a.mock_map else {"refund":"Refunds are available within 30 days.","classify":'{"intent":"cancel","confidence":0.94}'}) if a.provider=="mock" else OpenAICompatibleProvider(a.model)
    report=run_suite(suite,provider); Path(a.out).write_text(json.dumps(report,indent=2)); print(markdown(report))
    if a.html: Path(a.html).write_text(html_report(report))
    return 0 if report["passed"]==report["total"] else 1
if __name__=="__main__": sys.exit(main())
