import json

file = "keyword_volume.json"

with open(file, "r") as f:
    content = json.loads(f.read())

with open(file, "w") as w:
    w.write(json.dumps(content, indent=2))
