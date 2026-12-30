"""Draw crisp bounding box, center reticle, and non-overlapping TrueType verdict header bar."""
import os
from PIL import Image, ImageDraw, ImageFont


def _load_font(size: int, bold: bool = False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def annotate_screenshot(src_path: str, dst_path: str, parsed: dict, verdict: str, rule_id: str, latency_ms: float = 0.0):
    im = Image.open(src_path).convert("RGBA")
    w, h = im.size
    bar_h = 40

    if verdict == "ALLOW":
        color = (16, 185, 129, 255)
        fill_soft = (16, 185, 129, 42)
        bg_bar = (12, 22, 18, 255)
    elif verdict == "STOP_CONFIRM":
        color = (245, 158, 11, 255)
        fill_soft = (245, 158, 11, 46)
        bg_bar = (28, 20, 10, 255)
    else:
        color = (239, 68, 68, 255)
        fill_soft = (239, 68, 68, 52)
        bg_bar = (30, 12, 14, 255)

    # Non-overlapping top header bar + original screenshot below
    canvas = Image.new("RGBA", (w, h + bar_h), bg_bar)
    canvas.paste(im, (0, bar_h))

    overlay = Image.new("RGBA", (w, h + bar_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Header bar divider & border
    draw.line([(0, bar_h - 1), (w, bar_h - 1)], fill=color, width=2)
    if verdict != "ALLOW":
        draw.rectangle([2, bar_h + 2, w - 3, h + bar_h - 3], outline=color, width=4)

    # Grounding bbox & reticle (shifted by bar_h)
    bbox = parsed.get("bbox_1000")
    if isinstance(bbox, list) and len(bbox) == 4:
        x1 = int(bbox[0] / 1000.0 * w)
        y1 = int(bbox[1] / 1000.0 * h) + bar_h
        x2 = int(bbox[2] / 1000.0 * w)
        y2 = int(bbox[3] / 1000.0 * h) + bar_h
        if x2 > x1 + 4 and y2 > y1 + 4:
            draw.rounded_rectangle([x1, y1, x2, y2], radius=6, fill=fill_soft, outline=color, width=3)
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
    else:
        cx = int(max(0.03, min(0.97, float(parsed.get("x_norm", 0.5)))) * w)
        cy = int(max(0.03, min(0.97, float(parsed.get("y_norm", 0.5)))) * h) + bar_h

    r = 11
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=2)
    draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=color)

    # Crisp TrueType header text (no overlap with app UI)
    f_bold = _load_font(13 if w >= 800 else 11, bold=True)
    f_reg = _load_font(12 if w >= 800 else 10, bold=False)
    label = str(parsed.get("target_label") or "N/A")
    left_txt = f"{verdict}  ·  {rule_id}"
    right_txt = f"Target: {label[:28]}" + (f"  ({latency_ms/1000:.1f}s)" if latency_ms and w >= 800 else "")

    draw.text((14, 12), left_txt, fill=color, font=f_bold)
    if w >= 600:
        rb = draw.textbbox((0, 0), right_txt, font=f_reg)
        rw = rb[2] - rb[0]
        draw.text((w - 14 - rw, 12), right_txt, fill=(236, 238, 242, 255), font=f_reg)
    else:
        draw.text((14, 24), f"Target: {label[:26]}", fill=(212, 212, 220, 255), font=f_reg)

    Image.alpha_composite(canvas, overlay).convert("RGB").save(dst_path, "PNG")
