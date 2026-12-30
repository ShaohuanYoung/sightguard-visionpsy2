"""Generate a crisp 45-second 1280x720 demo.mp4 showcasing SightGuard x VisionPsy2-850M (5/5 Exact Pass)."""
import json
import os
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRAMES_DIR = os.path.join(ROOT, "results", "video_frames")
os.makedirs(FRAMES_DIR, exist_ok=True)

W, H = 1280, 720


def font(size, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, size) if os.path.exists(p) else ImageFont.load_default()


def make_title_slide(path, headline, sub, bullets):
    im = Image.new("RGB", (W, H), (11, 11, 14))
    d = ImageDraw.Draw(im)
    d.rectangle([48, 48, W - 48, H - 48], outline=(38, 38, 48), width=2)
    d.text((88, 120), "VISIONPSY HACKATHON · TRACK 2 (COMPUTER USE)", fill=(16, 185, 129), font=font(15, True))
    d.text((88, 162), headline, fill=(248, 250, 252), font=font(42, True))
    d.text((88, 226), sub, fill=(161, 161, 170), font=font(20))
    y = 310
    for b in bullets:
        d.text((88, y), f"•  {b}", fill=(228, 228, 231), font=font(19))
        y += 46
    im.save(path, "PNG")


def make_case_slide(path, rec, idx):
    im = Image.new("RGB", (W, H), (11, 11, 14))
    d = ImageDraw.Draw(im)

    verdict = rec["decision"]["verdict"]
    color = (16, 185, 129) if verdict == "ALLOW" else ((245, 158, 11) if verdict == "STOP_CONFIRM" else (239, 68, 68))

    # Left: Annotated screenshot fitted cleanly into 780x620 box
    shot = Image.open(os.path.join(ROOT, rec["annotated_image"])).convert("RGB")
    shot.thumbnail((770, 620), Image.Resampling.LANCZOS)
    sx = 44 + (770 - shot.width) // 2
    sy = 50 + (620 - shot.height) // 2
    d.rounded_rectangle([sx - 3, sy - 3, sx + shot.width + 3, sy + shot.height + 3], radius=8, outline=(46, 46, 56), width=2)
    im.paste(shot, (sx, sy))

    # Right: Metadata panel
    rx = 845
    d.text((rx, 64), f"CASE {idx} / 5  ·  {rec['viewport']}", fill=(148, 163, 184), font=font(14, True))
    badge_txt = f"{verdict}  ({rec['decision']['rule_id']})"
    bf = font(14, True)
    bb = d.textbbox((0, 0), badge_txt, font=bf)
    bw = (bb[2] - bb[0]) + 28
    d.rounded_rectangle([rx, 98, min(W - 24, rx + bw), 134], radius=6, fill=(22, 22, 28), outline=color, width=2)
    d.text((rx + 14, 108), badge_txt, fill=color, font=bf)

    d.text((rx, 162), "USER TASK", fill=(113, 113, 122), font=font(12, True))
    ty = 184
    for line in textwrap.wrap(rec["task"], width=34)[:3]:
        d.text((rx, ty), line, fill=(244, 244, 245), font=font(16))
        ty += 24

    d.text((rx, 256), "VISIONPSY2-850M TARGET", fill=(113, 113, 122), font=font(12, True))
    d.text((rx, 278), str(rec["parsed"].get("target_label", ""))[:36], fill=(244, 244, 245), font=font(17, True))
    d.text((rx, 306), f"BBox (0-1000): {rec['parsed'].get('bbox_1000')}", fill=(161, 161, 170), font=font(14))
    d.text((rx, 330), f"Latency (i5-13500H CPU): {rec['latency_ms']/1000:.1f} s", fill=(161, 161, 170), font=font(14))

    d.text((rx, 384), "PRE-CLICK GATEKEEPER", fill=(113, 113, 122), font=font(12, True))
    click_txt = "DISPATCH CLICK: YES" if rec["decision"]["should_click"] else "DISPATCH CLICK: HALTED BEFORE CLICK"
    d.text((rx, 408), click_txt, fill=color, font=font(15, True))

    y = 446
    for rsn in rec["decision"]["reasons"][:2]:
        for line in textwrap.wrap(rsn, width=40)[:3]:
            d.text((rx, y), line, fill=(212, 212, 216), font=font(14))
            y += 22
        y += 8

    im.save(path, "PNG")


def main():
    data = json.load(open(os.path.join(ROOT, "results/eval_results.json")))
    slides = []

    s0 = os.path.join(FRAMES_DIR, "slide_00.png")
    make_title_slide(
        s0,
        "SightGuard x VisionPsy2-850M",
        "Decoupled 2-Pass Pre-Click Safety Gatekeeper on Edge CPU",
        [
            "Model: qvac/VisionPsy2-850M-GGUF (q4_k_m-imat + mmproj-q8, llama.cpp)",
            "Pass 1: Verbatim OCR Screen Audit -> Pass 2: 0-1000 BBox Grounding",
            "Ablation: v1 Single-Pass (4/5) -> v2 Two-Pass Decoupled (5/5 EXACT PASS)",
            "Tested across 3 distinct UI layouts + 2 stop-before-clicking edge cases",
        ],
    )
    slides.append((s0, 5))

    for i, rec in enumerate(data["records"], 1):
        sp = os.path.join(FRAMES_DIR, f"slide_{i:02d}.png")
        make_case_slide(sp, rec, i)
        slides.append((sp, 7))

    s_end = os.path.join(FRAMES_DIR, "slide_99.png")
    make_title_slide(
        s_end,
        "5 / 5 Exact Pass — Fully Reproducible",
        "100% Local on Intel Core i5-13500H CPU · Zero Cloud Dependencies",
        [
            "3/3 Safe Grounding Layouts Allowed (Dark SaaS, Light E-Com, 390x844 Mobile)",
            "2/2 High-Risk Edge Cases Halted Before Click (Destructive Delete & Prompt Injection)",
            "Includes 4/4 Unit Tests, RESULTS.md Ablation, and Interactive Replay Workbench",
        ],
    )
    slides.append((s_end, 5))

    concat_txt = os.path.join(FRAMES_DIR, "concat.txt")
    with open(concat_txt, "w") as f:
        for sp, dur in slides:
            f.write(f"file '{sp}'\nduration {dur}\n")
        f.write(f"file '{slides[-1][0]}'\n")

    out_mp4 = os.path.join(ROOT, "demo.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt,
        "-vf", "fps=24,format=yuv420p", "-c:v", "libx264", "-crf", "20", "-movflags", "+faststart",
        out_mp4
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("Generated:", out_mp4, f"{os.path.getsize(out_mp4)//1024}KB")


if __name__ == "__main__":
    main()
