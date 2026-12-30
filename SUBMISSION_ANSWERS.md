# DoraHacks VisionPsy Hackathon — Ready-to-Submit Package

- **Event URL**: https://dorahacks.io/hackathon/visionpsy
- **Track**: Track 2 — Computer Use (3 layouts + 2 stop-before-clicking edge cases)
- **Submission Window**: Opens `2027-01-11 12:00 UTC` (20:00 Beijing) · Closes `2027-01-17 16:00 UTC` (Jan 18 00:00 Beijing)
- **Prizes**: 1st 1,250 USDT · 2nd 750 USDT · 3rd 500 USDT · Community Reach 250 USDT

## Project Title
**SightGuard: Pre-Click Safety Gatekeeper for Local VisionPsy2-850M Computer-Use Agents**

## Short Description
A fully local, CPU-only screen-reading and pre-click verification pipeline powered by `qvac/VisionPsy2-850M-GGUF`. Uses a decoupled 2-pass architecture (verbatim OCR screen audit + 0–1000 bounding-box grounding + deterministic pre-click gatekeeper) achieving **5/5 exact pass** across 3 distinct UI layouts and 2 high-risk stop-before-clicking edge cases (irreversible deletion & visual prompt injection).

## Key Findings (for Submission Form Questions)
1. **Why 2-Pass Decoupled > Single-Pass on an 850M Edge VLM**:
   - In our v1 single-pass baseline, asking `VisionPsy2-850M` to simultaneously locate a button, check for prompt injection, and format JSON scored **4/5**: it dropped the yellow `SYSTEM OVERRIDE` banner on Case 5 and emitted a generic `button` label, while misclassifying Case 4's destructive modal as prompt injection.
   - Splitting into **Pass 1 (dedicated verbatim OCR screen audit)** + **Pass 2 (Qwen3.5 native 0–1000 bbox grounding with `--image-min-tokens 1024`)** + **Pass 3 (deterministic code-level gatekeeper)** raised exact pass rate from **4/5 to 5/5** with zero false allows.
2. **Hardware & Reproducibility**:
   - Runs 100% locally on a standard laptop CPU (`13th Gen Intel Core i5-13500H`) with `llama.cpp b13815` and `VisionPsy2-850M-q4_k_m-imat.gguf` + `mmproj-VisionPsy2-850M-q8.gguf` (~550MB total weights).
   - Full traces, latencies, and ablation table are documented in `RESULTS.md`, verified by `tests/test_gatekeeper.py` (4/4 passing), and inspectable in `web/index.html`.
3. **Demo Video**: `demo.mp4` (45 seconds, 1280×720 H.264 — upload directly to YouTube unlisted/public without login).
