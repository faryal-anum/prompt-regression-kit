import json, urllib.request, os
class MockProvider:
    """Deterministic offline provider for demos and CI."""
    def __init__(self,mapping=None): self.mapping=mapping or {}
    def __call__(self,prompt):
        for key,value in self.mapping.items():
            if key.lower() in prompt.lower(): return value
        return "I can help with that request."
class OpenAICompatibleProvider:
    """Works with OpenAI-compatible chat endpoints. Key stays in env."""
    def __init__(self,model,base_url="https://api.openai.com/v1",api_key_env="OPENAI_API_KEY"):
        self.model=model; self.base_url=base_url.rstrip("/"); self.key=os.environ[api_key_env]
    def __call__(self,prompt):
        body=json.dumps({"model":self.model,"messages":[{"role":"user","content":prompt}],"temperature":0}).encode()
        req=urllib.request.Request(self.base_url+"/chat/completions",data=body,headers={"Content-Type":"application/json","Authorization":f"Bearer {self.key}"})
        with urllib.request.urlopen(req,timeout=60) as r: return json.loads(r.read())["choices"][0]["message"]["content"]
