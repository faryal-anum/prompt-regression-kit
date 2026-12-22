import sys; sys.path.insert(0,"src")
from prompt_regression import Suite, run_suite
from prompt_regression.providers import MockProvider
from prompt_regression.report import markdown
import json
suite=Suite.load("examples/suite.json")
provider=MockProvider(json.load(open("examples/mock-map.json")))
print(markdown(run_suite(suite,provider)))
