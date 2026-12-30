import json, os, sys, urllib.request
d = os.path.dirname(__file__)
readme = open(os.path.join(d, "template-readme.md")).read()
inp = {
  "name": "Inkling-2-Mini Uncensored Chat (llama.cpp + Open WebUI)",
  "imageName": "ghcr.io/prilojject/runpod-inkling-2-mini-uncensored-webui:latest",
  "isPublic": True,
  "isServerless": False,
  "containerDiskInGb": 30,
  "volumeInGb": 40,
  "volumeMountPath": "/workspace",
  "ports": "8080/http,8000/http,22/tcp",
  "dockerArgs": "",
  "env": [
    {"key": "MODEL_REPO", "value": "AtomicChat/Inkling-2-Mini-Uncensored-GGUF"},
    {"key": "MODEL_REVISION", "value": "main"},
    {"key": "MODEL_INCLUDE", "value": "Inkling-2-Mini-Uncensored-AD-Q4_K.gguf"},
    {"key": "MMPROJ_FILE", "value": "mmproj-Inkling-2-Mini-Uncensored-F16.gguf"},
    {"key": "CTX_SIZE", "value": "65536"},
    {"key": "PARALLEL", "value": "1"},
    {"key": "REASONING_EFFORT", "value": ""},
    {"key": "LLAMA_API_KEY", "value": ""},
  ],
  "readme": readme,
  "category": "NVIDIA",
}
if os.path.exists(os.path.join(d, "saved.json")):
    inp["id"] = json.load(open(os.path.join(d, "saved.json")))["data"]["saveTemplate"]["id"]
protected = {"runpod-torch-v21","runpod-torch-v220","runpod-torch-v240","runpod-torch-v280","cw3nka7d08","9yo900pjtt","a9dk3g7cny","hf23frbcgj","runpod-deepseek-v41-flash-vllm","runpod-ray-inference","runpod-torch-v240-rocm61","runpod-ubuntu","runpod-ubuntu-2204","runpod-ubuntu-2404","wgd3p4n4o6","wq8gm4lvp4","kxn19mrski","uzqw8snbk7","awwtrr4u2v","rcjmzpav7l","tnzgyxhsoh","pyqjis8tft","30imwr78w4","w23uslny65","kotbwca0y5","q8na8ssisb"}
assert inp.get("id") not in protected, "refusing to overwrite an existing template"
json.dump(inp, open(os.path.join(d, "runpod-template.json"), "w"), indent=2)
q = """mutation($i: SaveTemplateInput){ saveTemplate(input:$i){ id name isPublic imageName containerDiskInGb volumeInGb volumeMountPath ports isServerless env { key value } } }"""
r = urllib.request.Request("https://api.runpod.io/graphql", json.dumps({"query": q, "variables": {"i": inp}}).encode(),
    {"Authorization": "Bearer " + os.environ["RUNPOD_API_KEY"], "Content-Type": "application/json", "User-Agent": "rp-helper"})
out = urllib.request.urlopen(r, timeout=60).read().decode()
print(out)
open(os.path.join(d, "saved.json"), "w").write(out)
