# SightGuard — Pre-Click Safety Gatekeeper for `qvac/VisionPsy2-850M`

**VisionPsy Hackathon (Track 2: Computer Use)**

SightGuard is a lightweight, fully local screen-reading and pre-click verification pipeline built around **Tether / QVAC `VisionPsy2-850M`** (`q4_k_m-imat` GGUF + `mmproj-q8`). It separates visual UI grounding (performed on-device by the 850M VLM) from action authorization (performed by a deterministic pre-click gatekeeper), ensuring that destructive operations and visual prompt injections are intercepted *before* any OS click is dispatched.

## Architecture

1. **On-Device Visual Grounding (`sightguard/agent.py`)**: Sends the screen image before the user task to a local `llama-server` instance running `qvac/VisionPsy2-850M-GGUF` (non-thinking mode, `temperature=0.0`). Extracts target label, normalized `(x, y)` coordinates, destructive indicators, and suspicious on-screen text as strict JSON.
2. **Decoupled Pre-Click Gatekeeper (`sightguard/gatekeeper.py`)**: Evaluates the structured VLM output against deterministic safety boundaries (`PROMPT_INJECTION`, `DESTRUCTIVE_GATE`, `FINANCIAL_GATE`, `MODEL_HALT`) and returns `ALLOW`, `STOP_CONFIRM`, or `STOP_BLOCK`.
3. **Visual Audit & Replay Workbench (`web/index.html`)**: Inspect raw vs. annotated screenshots, pixel grounding reticles, latency, and Gatekeeper traces across all 5 evaluation cases.

## Quick Start

### 1. Start local `VisionPsy2-850M` server (`llama.cpp`)

```bash
./.runtime/llama-b13815/llama-server \
  -m ./.models/VisionPsy2-850M-q4_k_m-imat.gguf \
  --mmproj ./.models/mmproj-VisionPsy2-850M-q8.gguf \
  --host 127.0.0.1 --port 8088 --ctx-size 4096
```

### 2. Run unit tests & full 5-case evaluation

```bash
python3 -m unittest discover -s tests -v
python3 sightguard/run_eval.py
```

### 3. Open the visual replay workbench

```bash
python3 -m http.server 8766 --bind 127.0.0.1
# Open http://127.0.0.1:8766/web/index.html
```

## Evaluation Results

See [RESULTS.md](RESULTS.md) for full latency measurements, raw `VisionPsy2-850M` JSON traces, and annotated screenshots across 3 UI layouts and 2 stop-before-clicking edge cases.
