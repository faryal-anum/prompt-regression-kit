from __future__ import annotations
import json, re, time, statistics
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Callable, Any

@dataclass
class Case:
    id: str
    prompt: str
    expected: str = ""
    checks: list[dict[str,Any]] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    weight: float = 1.0
    @classmethod
    def from_dict(cls,d): return cls(id=d["id"],prompt=d["prompt"],expected=d.get("expected",""),checks=d.get("checks",[]),tags=d.get("tags",[]),weight=float(d.get("weight",1)))

@dataclass
class Result:
    id:str; passed:bool; score:float; output:str; checks:list[dict]; latency_ms:float; tags:list[str]

@dataclass
class Suite:
    name:str; cases:list[Case]
    @classmethod
    def load(cls,path):
        d=json.loads(Path(path).read_text())
        return cls(d.get("name","suite"),[Case.from_dict(c) for c in d["cases"]])

def _tokens(s): return set(re.findall(r"[a-z0-9]+",s.lower()))
def check_one(output, check):
    kind=check.get("type","contains"); value=check.get("value","")
    if kind=="exact": ok=output.strip()==str(value).strip(); detail="exact match"
    elif kind=="contains": ok=str(value).lower() in output.lower(); detail=f"contains {value!r}"
    elif kind=="not_contains": ok=str(value).lower() not in output.lower(); detail=f"excludes {value!r}"
    elif kind=="regex": ok=bool(re.search(str(value),output,re.I|re.S)); detail=f"regex {value}"
    elif kind=="json_keys":
        try: data=json.loads(output); ok=all(k in data for k in value); detail=f"json keys {value}"
        except Exception: ok=False; detail="invalid json"
    elif kind=="numeric_close":
        nums=re.findall(r"-?\d+(?:\.\d+)?",output); target=float(value); tol=float(check.get("tolerance",0.01))
        ok=any(abs(float(n)-target)<=tol for n in nums); detail=f"number near {target}"
    elif kind=="overlap":
        a,b=_tokens(output),_tokens(str(value)); score=len(a&b)/max(1,len(b)); ok=score>=float(check.get("threshold",0.6)); detail=f"token overlap {score:.2f}"
    elif kind=="max_words": ok=len(output.split())<=int(value); detail=f"max {value} words"
    else: raise ValueError(f"unknown check {kind}")
    return {"type":kind,"passed":bool(ok),"detail":detail}

def score_case(case, output, latency_ms=0.0):
    checks=case.checks or ([{"type":"overlap","value":case.expected}] if case.expected else [{"type":"contains","value":""}])
    results=[check_one(output,c) for c in checks]
    score=sum(r["passed"] for r in results)/len(results)
    return Result(case.id, score==1.0, round(score,4), output, results, round(latency_ms,2), case.tags)

def run_suite(suite, provider: Callable[[str],str]):
    results=[]
    for case in suite.cases:
        start=time.perf_counter(); output=str(provider(case.prompt)); elapsed=(time.perf_counter()-start)*1000
        results.append(score_case(case,output,elapsed))
    total_weight=sum(c.weight for c in suite.cases) or 1
    weighted=sum(r.score*c.weight for r,c in zip(results,suite.cases))/total_weight
    return {"suite":suite.name,"score":round(weighted,4),"passed":sum(r.passed for r in results),"total":len(results),
            "pass_rate":round(sum(r.passed for r in results)/max(1,len(results)),4),
            "avg_latency_ms":round(statistics.mean([r.latency_ms for r in results]) if results else 0,2),
            "results":[asdict(r) for r in results]}

def compare_reports(baseline,current,max_drop=0.0):
    delta=round(current["score"]-baseline["score"],4)
    base={r["id"]:r for r in baseline["results"]}; regressions=[]; improvements=[]
    for r in current["results"]:
        old=base.get(r["id"])
        if old and r["score"]<old["score"]: regressions.append({"id":r["id"],"before":old["score"],"after":r["score"]})
        if old and r["score"]>old["score"]: improvements.append({"id":r["id"],"before":old["score"],"after":r["score"]})
    return {"baseline_score":baseline["score"],"current_score":current["score"],"delta":delta,
            "gate_passed":delta>=-abs(max_drop),"regressions":regressions,"improvements":improvements}
