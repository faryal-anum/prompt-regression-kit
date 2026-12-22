import sys, unittest, json, tempfile, pathlib
sys.path.insert(0,"src")
from prompt_regression import Case, Suite, run_suite, score_case, compare_reports
from prompt_regression.providers import MockProvider
from prompt_regression.report import markdown, html_report
from prompt_regression.cli import main
class CoreTests(unittest.TestCase):
 def test_contains_pass(self): self.assertTrue(score_case(Case("a","p",checks=[{"type":"contains","value":"30 days"}]),"Within 30 days").passed)
 def test_contains_fail(self): self.assertFalse(score_case(Case("a","p",checks=[{"type":"contains","value":"x"}]),"hello").passed)
 def test_exact(self): self.assertTrue(score_case(Case("a","p",checks=[{"type":"exact","value":"yes"}])," yes ").passed)
 def test_regex(self): self.assertTrue(score_case(Case("a","p",checks=[{"type":"regex","value":r"order #\d+"}]),"Order #42").passed)
 def test_json_keys(self): self.assertTrue(score_case(Case("a","p",checks=[{"type":"json_keys","value":["intent"]}]),'{"intent":"cancel"}').passed)
 def test_json_invalid(self): self.assertFalse(score_case(Case("a","p",checks=[{"type":"json_keys","value":["x"]}]),"no").passed)
 def test_numeric(self): self.assertTrue(score_case(Case("a","p",checks=[{"type":"numeric_close","value":57}]),"Total 57").passed)
 def test_overlap(self): self.assertTrue(score_case(Case("a","p",expected="refund within thirty days"),"refund within thirty days").passed)
 def test_max_words(self): self.assertFalse(score_case(Case("a","p",checks=[{"type":"max_words","value":2}]),"one two three").passed)
 def test_not_contains(self): self.assertTrue(score_case(Case("a","p",checks=[{"type":"not_contains","value":"secret"}]),"safe").passed)
 def test_run_suite(self):
  r=run_suite(Suite("s",[Case("a","refund",checks=[{"type":"contains","value":"30"}])]),MockProvider({"refund":"30 days"})); self.assertEqual(r["score"],1.0)
 def test_compare_regression(self):
  a={"score":1,"results":[{"id":"a","score":1}]}; b={"score":.5,"results":[{"id":"a","score":.5}]}
  c=compare_reports(a,b); self.assertFalse(c["gate_passed"]); self.assertEqual(len(c["regressions"]),1)
 def test_compare_allowed_drop(self):
  a={"score":1,"results":[]}; b={"score":.95,"results":[]}; self.assertTrue(compare_reports(a,b,.1)["gate_passed"])
 def test_markdown(self): self.assertIn("PASS",markdown(run_suite(Suite("s",[Case("a","x",expected="x")]),lambda p:"x")))
 def test_html(self): self.assertIn("<html",html_report(run_suite(Suite("s",[Case("a","x",expected="x")]),lambda p:"x")))
 def test_cli_init_run(self):
  import os
  with tempfile.TemporaryDirectory() as d:
   old=os.getcwd(); os.chdir(d)
   try:
    self.assertEqual(main(["init"]),0); self.assertEqual(main(["run","prompt-suite.json","--out","r.json"]),0)
   finally: os.chdir(old)
if __name__=="__main__": unittest.main()
