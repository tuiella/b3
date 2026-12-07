import json, os, sys, urllib.request
prompt = open(sys.argv[1], encoding="utf-8").read()
model = os.environ.get("OPENAI_MODEL", "gpt-5")
req = urllib.request.Request(
    "https://api.openai.com/v1/chat/completions",
    data=json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}]}).encode(),
    headers={"Content-Type": "application/json", "Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]},
)
print(json.load(urllib.request.urlopen(req, timeout=600))["choices"][0]["message"]["content"])
