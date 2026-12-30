# Inkling-2-Mini Uncensored Chat — llama.cpp + Open WebUI (RunPod Pod template)

**[▶ Deploy on RunPod](https://console.runpod.io/deploy?template=a32lfsf1gt)** · template `a32lfsf1gt` · public Pod template

Zero-config private vision + chat: deploy the template, wait for the model to download, open the chat and attach images. Nothing to configure, no Hugging Face token needed.

## What you get

- **A private chat in the browser that understands images.** Open WebUI is pre-wired to Inkling-2-Mini Uncensored with its vision projector; sign up (the first account becomes admin), attach an image and ask about it.
- **An OpenAI-compatible API** on port 8000 (`/v1/chat/completions`, text and `image_url` parts, base64 data URLs supported).
- **64k context**, one chat slot, all model layers on the GPU, KV cache quantized to `q8_0`, flash attention.
- **Measured on 1x RTX 3090 24 GB (COMMUNITY, 2026-12-30):** first boot (image pull + ~17.2 GB download + load) reached llama-server `/health` 200 about **2 min 42 s** after pod rental; Open WebUI answered HTTP 200 at about the same time. Text generation **~90.9 tok/s** (465-token answer, `reasoning_effort: low`). Vision test: a 512×512 image with a red circle on white and the blue text "HELLO 42" was described correctly (red circular disk, white background, dark blue bold "HELLO 42").
- Needs one **24 GB GPU** (RTX 3090, RTX 4090, RTX A5000, L4, RTX PRO 4000 Blackwell) or bigger. Use at least 16 GB of system RAM.

- **Model:** [AtomicChat/Inkling-2-Mini-Uncensored-GGUF](https://huggingface.co/AtomicChat/Inkling-2-Mini-Uncensored-GGUF), an uncensored (lower-refusal) build of [thinkingmachines/Inkling-2-Mini](https://huggingface.co/thinkingmachines/Inkling-2-Mini) by AtomicChat, a 26.4B mixture-of-experts model (3.4B active, looped core). Apache 2.0.
  - `Inkling-2-Mini-Uncensored-AD-Q4_K.gguf`: 16.53 GB, main model with the uncensored edit already merged.
  - `mmproj-Inkling-2-Mini-Uncensored-F16.gguf`: 0.64 GB, vision projector.
  - Total download: about 17.2 GB. The separate LoRA adapter is not needed because these weights already contain the edit.
- **Inference:** [llama.cpp](https://github.com/ggml-org/llama.cpp) `llama-server` b13728 (CUDA; architecture `inkling2_loop`), `--jinja` with the chat template embedded in the GGUF.
- **UI:** [Open WebUI](https://github.com/open-webui/open-webui) 0.14.0, named **Inkling-2-Mini Uncensored Chat**, pre-wired to the local model.
- **Image:** `ghcr.io/prilojject/runpod-inkling-2-mini-uncensored-webui:latest` (built by GitHub Actions from this repo).

## Quick start on RunPod

**Deploy:** https://console.runpod.io/deploy?template=a32lfsf1gt

1. Deploy the template on a **24 GB GPU** or bigger.
2. Open **Connect → HTTP 8080**. The chat UI loads within a few minutes; the model appears in the model list after the first-boot download (~17.2 GB) and load. Restarts reuse the files in `/workspace`.
3. The first account you create becomes the **admin**. Sign up right away — later sign-ups need admin approval.

OpenAI-compatible API: **HTTP 8000**, `https://<POD_ID>-8000.proxy.runpod.net/v1`, model name `inkling-2-mini-uncensored`. Set `LLAMA_API_KEY` to protect it.

```bash
curl https://<POD_ID>-8000.proxy.runpod.net/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"inkling-2-mini-uncensored","messages":[{"role":"user","content":"Hello!"}],"chat_template_kwargs":{"reasoning_effort":"low"}}'
```

Image input (OpenAI format):

```bash
B64=$(base64 -w0 photo.jpg)
curl https://<POD_ID>-8000.proxy.runpod.net/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d "{\"model\":\"inkling-2-mini-uncensored\",\"chat_template_kwargs\":{\"reasoning_effort\":\"low\"},\"messages\":[{\"role\":\"user\",\"content\":[{\"type\":\"text\",\"text\":\"What is in this image?\"},{\"type\":\"image_url\",\"image_url\":{\"url\":\"data:image/jpeg;base64,$B64\"}}]}]}"
```

Progress and logs: `/workspace/logs/status.txt`, `download.log`, `llama-server.log`, `open-webui.log` (web terminal or SSH).

## Environment variables

| Variable | Default | Meaning |
|---|---|---|
| `MODEL_REPO` | `AtomicChat/Inkling-2-Mini-Uncensored-GGUF` | Any Hugging Face GGUF repo of this model |
| `MODEL_REVISION` | `main` | Branch / tag / commit |
| `MODEL_INCLUDE` | `Inkling-2-Mini-Uncensored-AD-Q4_K.gguf` | Path or glob of the GGUF files. Other tiers: `Inkling-2-Mini-Uncensored-AD-IQ3_S.gguf` (13.34 GB), `Inkling-2-Mini-Uncensored-AD-IQ4_XS.gguf` (15.08 GB), `Inkling-2-Mini-Uncensored-AD-Q5_K.gguf` (19.16 GB, 48 GB GPU recommended) |
| `MODEL_FILE` | empty | Exact file path inside the repo (or glob); overrides `MODEL_INCLUDE` when set |
| `MMPROJ_FILE` | `mmproj-Inkling-2-Mini-Uncensored-F16.gguf` | Vision projector from the same repo; empty = text-only |
| `IMAGE_MAX_TOKENS` | `4096` | Max visual tokens per image (`--image-max-tokens`) |
| `CTX_SIZE` | `65536` | Context per chat slot |
| `PARALLEL` | `1` | Concurrent requests (slots) |
| `GPU_LAYERS` | `999` | Layers offloaded to the GPU (`-ngl`) |
| `CACHE_TYPE_K` / `CACHE_TYPE_V` | `q8_0` / `q8_0` | KV cache type (`f16` for full precision) |
| `LAZY_MODE` | `auto` | On-demand reading of very large tensors (> 4 GiB) |
| `REASONING_EFFORT` | empty | `none`, `minimal`, `low`, `medium`, `high`, `xhigh` or `max`; empty = model default (`high`). Override per request with `chat_template_kwargs` |
| `SAMPLING_ARGS` | `--temp 1.0` | Default sampling |
| `CHAT_TEMPLATE_FILE` | empty | Optional external chat template; empty = template embedded in the GGUF |
| `LLAMA_API_KEY` | empty | Bearer key for port 8000 (Open WebUI is wired automatically) |
| `LLAMA_EXTRA_ARGS` | empty | Extra `llama-server` flags |
| `HF_TOKEN` | empty | Only needed for gated/private repos |
| `WEBUI_AUTH` | Open WebUI default (on) | `False` = single-user mode without login (only for private use!) |

## Notes

- Reasoning model: it thinks before answering; the reasoning is returned separately (`reasoning_content`). Use `"chat_template_kwargs": {"reasoning_effort": "low"}` for faster replies. `none` reduces reasoning but does not switch it off completely.
- Uncensored model: you are responsible for how you use it and for complying with laws and the RunPod terms of service.
- Storage: put `/workspace` on the pod volume (template default 40 GB) so the model is downloaded only once.
- Build: `.github/workflows/build.yml` builds the image on GitHub Actions (no GPU needed).

License: MIT (this repo). Model and software keep their own licenses (model: Apache 2.0).

Source and issues: https://github.com/prilojject/runpod-inkling-2-mini-uncensored-webui
