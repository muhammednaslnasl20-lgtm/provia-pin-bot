import base64
import csv
import hashlib
import io
import json
import os
import random
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

import requests
from PIL import Image, ImageDraw, ImageFont, ImageOps

PRODUCT_BASE = "https://peerseek.io/provia/products/Bfcvh7/the-7-day-scroll-reset--break-your-scrolling"
BRAND = {"navy": "#0B1D3A", "blue": "#2E6BFF", "ice": "#EEF3FB", "white": "#FFFFFF"}
# One locked Pinterest canvas for every generated pin.
CANVAS_WIDTH = 1000
CANVAS_HEIGHT = 1500
CANVAS_ASPECT_RATIO = "2:3"
CONTENT_SAFE_BOTTOM = 0.90
FLUX_MODEL_ID = "@cf/black-forest-labs/flux-2-klein-4b"  # Keep the bottom 10% clear for a fixed footer / attribution area.
BOARDS = [
    "Digital Detox & Screen Time Reset",
    "Dopamine Detox & Focus Habits",
    "Mindful Productivity & Self Care",
]
# Topic bank is a fallback and a guardrail; Gemini may propose fresh, relevant angles.
IDEAS = [
    ("Stop scrolling in bed", "how to stop mindless scrolling at night", "night scrolling habits"),
    ("A 7-day reset for screen time", "7 day digital detox challenge without deleting apps", "7-day digital reset"),
    ("Make your phone less distracting", "how to make your phone less distracting without deleting apps", "phone distraction"),
    ("Break the just-five-minutes loop", "how to stop picking up your phone every few minutes", "automatic phone checking"),
    ("Build better phone boundaries", "simple phone boundaries for a more focused day", "healthy phone boundaries"),
    ("Reduce screen time realistically", "realistic ways to reduce daily screen time gradually", "reduce screen time"),
    ("Understand your scrolling triggers", "how to identify what triggers endless scrolling", "scrolling triggers"),
    ("Create a calmer home screen", "how to redesign your phone home screen to avoid distractions", "less distracting home screen"),
    ("Use Android Digital Wellbeing", "how to use Android Digital Wellbeing to manage screen time", "Android Digital Wellbeing"),
    ("Set up iPhone Screen Time", "how to use iPhone Screen Time and Focus for better habits", "iPhone Screen Time Focus"),
    ("Replace the scroll with a pause", "simple alternatives to scrolling when bored at home", "alternatives to mindless scrolling"),
    ("Plan a phone-free morning", "how to create a phone-free morning routine that lasts", "phone-free morning routine"),
    ("Make focus easier", "small phone habit changes to improve focus while studying", "phone habits for focus"),
    ("Take control of app habits", "how to review app usage and set healthier app limits", "app usage audit"),
    ("Reset your weekend scrolling", "weekend digital detox ideas without switching off your phone", "weekend digital detox"),
    ("Stop checking notifications constantly", "how to stop checking phone notifications all the time", "notification boundaries"),
    ("Build a weekly phone reset", "weekly phone reset checklist for mindful technology use", "weekly phone reset"),
    ("Make screen time more intentional", "how to use your phone more intentionally every day", "intentional phone use"),
    ("Find a better evening routine", "evening routine ideas to spend less time on your phone", "evening screen time"),
    ("Create space for deep work", "phone settings and habits for fewer distractions during deep work", "phone habits for deep work"),
    ("A digital reset for busy people", "simple digital detox routine for busy students and adults", "simple digital detox routine"),
    ("Notice where your time goes", "how to understand your screen time report and change habits", "understand screen time report"),
    ("Make social apps less automatic", "how to reduce automatic social media checking", "reduce social media checking"),
    ("Try a mindful phone check-in", "mindful phone use exercises to pause before opening apps", "mindful phone use"),
    ("Create a personal pause card", "simple pause prompts to stop automatic phone scrolling", "pause before scrolling"),
    ("Set boundaries that fit real life", "realistic digital wellbeing habits that fit a busy routine", "realistic digital wellbeing habits"),
    ("Use your phone with more purpose", "how to build healthier smartphone habits step by step", "healthier smartphone habits"),
    ("Review your screen habits in 7 days", "7 day phone habit tracker and screen time review", "7-day phone habit tracker"),
    ("Make a plan to scroll less", "practical plan to spend less time scrolling on your phone", "spend less time scrolling"),
    ("Build a balanced phone routine", "how to build a balanced relationship with your smartphone", "balanced smartphone habits"),
    ("Reduce late-night notifications", "how to manage late night phone notifications and scrolling", "late night notification habits"),
    ("Create a study focus setup", "phone setup tips for distraction free study sessions", "phone setup for studying"),
    ("Take a mindful social media break", "how to take a short social media break without quitting", "short social media break"),
    ("Make your lock screen intentional", "phone lock screen ideas that support mindful phone habits", "mindful phone lock screen"),
    ("Use app limits thoughtfully", "how to set realistic app time limits that you can maintain", "realistic app time limits"),
    ("Build a no-scroll lunch break", "simple ways to spend lunch break away from scrolling", "phone free lunch break"),
    ("Create a Sunday reset ritual", "weekly Sunday digital reset routine for a calmer week", "Sunday digital reset"),
    ("Reduce notification noise", "how to reduce unnecessary phone notifications step by step", "reduce phone notifications"),
    ("Make boredom less scrollable", "what to do instead of scrolling when you feel bored", "things to do instead of scrolling"),
    ("Set a calmer bedtime phone routine", "bedtime phone routine to reduce late night scrolling", "bedtime phone routine"),
    ("Review apps that take your time", "simple app audit checklist to review phone usage", "phone app audit checklist"),
    ("Build intentional checking habits", "how to check messages intentionally instead of constantly", "intentional message checking"),
    ("Create a focus-friendly phone", "phone settings that make it easier to concentrate", "focus friendly phone settings"),
    ("Try a 10-minute phone reset", "10 minute phone reset routine to reduce distractions", "10 minute phone reset"),
    ("Make weekends more present", "weekend habits to spend less time on your smartphone", "less phone time on weekends"),
    ("Keep useful apps within reach", "how to organize phone apps for fewer distractions", "organize phone apps"),
    ("Build a simple screen time review", "weekly screen time review questions and checklist", "screen time review checklist"),
    ("Pause before opening an app", "simple pause technique before opening social media apps", "pause before opening apps"),
    ("Make your morning less reactive", "morning phone habits for a more intentional start", "intentional morning phone habits"),
    ("Create a personal digital boundary", "how to choose phone boundaries that fit your daily life", "personal digital boundaries"),
    ("Spend more time offline", "small offline activity ideas to replace automatic scrolling", "offline activities instead of scrolling"),
    ("Set up Focus mode", "how to use focus mode to reduce phone distractions", "use focus mode for distractions"),
    ("Understand your app patterns", "how to spot patterns in your daily app usage", "daily app usage patterns"),
    ("Build a better notification routine", "simple notification schedule for healthier phone habits", "notification schedule"),
    ("Make scrolling a conscious choice", "ways to become more intentional about social media scrolling", "intentional social media scrolling"),
    ("Try a 7-day phone habit tracker", "7 day smartphone habit tracker for mindful screen time", "smartphone habit tracker"),
    ("Create a simple evening wind-down", "evening wind down routine without endless phone scrolling", "evening wind down routine"),
    ("Make space for offline hobbies", "easy offline hobbies to replace mindless phone scrolling", "offline hobbies instead of scrolling"),
    ("Set up a distraction-light home screen", "home screen organization for fewer phone distractions", "home screen organization"),
    ("Review your digital habits monthly", "monthly digital wellbeing review checklist and prompts", "monthly digital wellbeing review"),
]


PALETTES = [
    {"background":"#0B1D3A","ink":"#FFFFFF","accent":"#2E6BFF","surface":"#17345F","muted":"#BFD0EA"},
    {"background":"#EEF3FB","ink":"#0B1D3A","accent":"#2E6BFF","surface":"#FFFFFF","muted":"#526783"},
    {"background":"#102A43","ink":"#F7FAFF","accent":"#31B7A5","surface":"#1D4663","muted":"#B8D5DF"},
    {"background":"#F4EFE7","ink":"#1E2A36","accent":"#D65A45","surface":"#FFFFFF","muted":"#66727D"},
    {"background":"#19243A","ink":"#F8FAFF","accent":"#E9B949","surface":"#293A59","muted":"#D0D8E5"},
    {"background":"#EAF4F4","ink":"#173B3A","accent":"#278B83","surface":"#FFFFFF","muted":"#587C79"},
]


def font(size, bold=False):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def wrap_lines(draw, text, fnt, max_width):
    lines, line = [], ""
    for word in str(text).split():
        candidate = (line + " " + word).strip()
        if draw.textbbox((0, 0), candidate, font=fnt)[2] <= max_width:
            line = candidate
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines

def draw_wrapped(draw, text, x, y, fnt, fill, width, limit=5, leading=1.22):
    lines = wrap_lines(draw, text, fnt, width)[:limit]
    step = int(fnt.size * leading)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += step
    return y


def clean_hex(value, default):
    value = str(value or "").strip()
    return value if re.fullmatch(r"#[0-9a-fA-F]{6}", value) else default

def normalize_design(raw, headline, supporting):
    if not isinstance(raw, dict):
        raise ValueError("design must be an object")
    base = PALETTES[0]
    p = raw.get("palette") if isinstance(raw.get("palette"), dict) else {}
    palette = {
        "background": clean_hex(p.get("background"), base["background"]),
        "ink": clean_hex(p.get("ink"), base["ink"]),
        "accent": clean_hex(p.get("accent"), base["accent"]),
        "surface": clean_hex(p.get("surface"), base["surface"]),
        "muted": clean_hex(p.get("muted"), base["muted"]),
    }
    style = str(raw.get("background_style", "solid")).lower()
    if style not in {"solid", "gradient", "split"}:
        style = "solid"
    axis = "horizontal" if str(raw.get("split_axis", "vertical")).lower() == "horizontal" else "vertical"
    try:
        split_at = max(0.3, min(0.7, float(raw.get("split_at", 0.52))))
    except (TypeError, ValueError):
        split_at = 0.52

    allowed = {"text", "shape", "card", "pill"}
    elements = []
    source = raw.get("elements", [])
    if not isinstance(source, list):
        source = []
    for item in source[:16]:
        if not isinstance(item, dict) or item.get("type") not in allowed:
            continue
        try:
            x = max(0.02, min(0.94, float(item.get("x", 0.08))))
            y = max(0.02, min(CONTENT_SAFE_BOTTOM - 0.03, float(item.get("y", 0.1))))
            w = max(0.04, min(0.94 - x, float(item.get("w", 0.84))))
            h = max(0.025, min(CONTENT_SAFE_BOTTOM - y, float(item.get("h", 0.08))))
        except (TypeError, ValueError):
            continue
        el = {"type": item["type"], "x": x, "y": y, "w": w, "h": h,
              "fill": clean_hex(item.get("fill"), palette["surface"]),
              "color": clean_hex(item.get("color"), palette["ink"]),
              "radius": max(0, min(70, int(item.get("radius", 28) or 28)))}
        if el["type"] == "shape":
            shape = str(item.get("shape", "circle")).lower()
            el["shape"] = shape if shape in {"circle", "ellipse", "rect", "roundrect", "line"} else "circle"
            el["outline"] = clean_hex(item.get("outline"), el["fill"])
            el["width"] = max(1, min(30, int(item.get("width", 6) or 6)))
        else:
            el["text"] = str(item.get("text", "")).strip()[:180]
            el["role"] = str(item.get("role", "body")).lower()
            el["font_size"] = max(16, min(118, int(item.get("font_size", 34) or 34)))
            el["bold"] = bool(item.get("bold", el["role"] in {"headline", "eyebrow", "cta", "number"}))
            el["align"] = item.get("align") if item.get("align") in {"left", "center", "right"} else "left"
        elements.append(el)

    if not any(e.get("type") == "text" and e.get("role") == "eyebrow" for e in elements):
        elements.insert(0, {"type":"text","role":"eyebrow","text":"PROVIA  /  THE 7-DAY SCROLL RESET",
                            "x":0.08,"y":0.055,"w":0.84,"h":0.045,"font_size":20,
                            "bold":True,"color":palette["accent"],"fill":palette["surface"],"align":"left","radius":0})
    if not any(e.get("type") == "text" and e.get("role") == "headline" for e in elements):
        elements.append({"type":"text","role":"headline","text":headline,
                         "x":0.08,"y":0.22,"w":0.84,"h":0.27,"font_size":72,
                         "bold":True,"color":palette["ink"],"fill":palette["surface"],"align":"left","radius":0})
    if not any(e.get("type") == "text" and e.get("role") in {"cta", "subhead", "body"} for e in elements):
        elements.append({"type":"text","role":"body","text":supporting,
                         "x":0.08,"y":0.77,"w":0.84,"h":0.09,"font_size":28,
                         "bold":False,"color":palette["muted"],"fill":palette["surface"],"align":"left","radius":0})
    name = re.sub(r"\s+", " ", str(raw.get("design_name", "AI-composed editorial layout"))).strip()[:70]
    return {"palette":palette,"background_style":style,"split_axis":axis,
            "split_at":split_at,"elements":elements,"design_name":name or "AI-composed editorial layout"}

def fit_and_draw_text(draw, text, box, color, base_size, bold=False, align="left", max_lines=6):
    x, y, w, h = box
    text = re.sub(r"\s+", " ", str(text or "")).strip()
    if not text:
        return
    chosen = None
    chosen_lines = []
    for size in range(int(base_size), 15, -2):
        fnt = font(size, bold)
        lines, line = [], ""
        for word in text.split():
            candidate = (line + " " + word).strip()
            if draw.textbbox((0, 0), candidate, font=fnt)[2] <= w:
                line = candidate
            else:
                if line:
                    lines.append(line)
                if draw.textbbox((0, 0), word, font=fnt)[2] > w:
                    parts, part = [], ""
                    for ch in word:
                        trial = part + ch
                        if draw.textbbox((0, 0), trial, font=fnt)[2] <= w:
                            part = trial
                        else:
                            if part: parts.append(part)
                            part = ch
                    if part: parts.append(part)
                    lines.extend(parts[:-1])
                    line = parts[-1] if parts else ""
                else:
                    line = word
        if line:
            lines.append(line)
        line_h = int(size * 1.18)
        if len(lines) <= max_lines and len(lines) * line_h <= h:
            chosen, chosen_lines = fnt, lines
            break
    if chosen is None:
        chosen = font(16, bold)
        chosen_lines = []
        line = ""
        for word in text.split():
            trial = (line + " " + word).strip()
            if draw.textbbox((0, 0), trial, font=chosen)[2] <= w:
                line = trial
            else:
                if line: chosen_lines.append(line)
                line = word
        if line: chosen_lines.append(line)
        chosen_lines = chosen_lines[:max_lines]
    line_h = int(chosen.size * 1.18)
    yy = y
    for line in chosen_lines:
        width = draw.textbbox((0, 0), line, font=chosen)[2]
        xx = x if align == "left" else (x + (w - width) / 2 if align == "center" else x + w - width)
        draw.text((int(xx), int(yy)), line, font=chosen, fill=color)
        yy += line_h

def draw_provia_footer(im, accent, ink, muted):
    """Draw a small PROVIA wordmark at bottom-left; keep bottom-right clear for attribution."""
    d = ImageDraw.Draw(im)
    # A short divider anchors the footer without competing with the pin content.
    d.line((80, 1382, 590, 1382), fill=accent, width=2)
    # Simple text mark, not a replacement for any third-party attribution mark.
    d.rounded_rectangle((80, 1410, 124, 1454), radius=12, fill=accent)
    d.text((91, 1413), "P", font=font(30, True), fill="#FFFFFF")
    d.text((145, 1407), "PROVIA", font=font(28, True), fill=ink)
    d.text((147, 1440), "THE 7-DAY SCROLL RESET", font=font(12, True), fill=muted)
    # Intentionally do not draw in the lower-right corner: a future image API's
    # visible attribution/watermark must remain unobstructed.


def render_pin(path, design, artwork=None):
    """Composite AI-generated artwork with editable Python typography and PROVIA branding."""
    w, h = CANVAS_WIDTH, CANVAS_HEIGHT
    p = design["palette"]
    bg, surface = p["background"], p["surface"]
    if artwork is None:
        im = Image.new("RGB", (w, h), bg)
    else:
        im = ImageOps.fit(
            artwork.convert("RGB"),
            (w, h),
            method=Image.Resampling.LANCZOS,
        )
    d = ImageDraw.Draw(im)
    if artwork is None and design["background_style"] == "gradient":
        top = tuple(int(bg[i:i+2], 16) for i in (1, 3, 5))
        bottom = tuple(int(surface[i:i+2], 16) for i in (1, 3, 5))
        for yy in range(h):
            t = yy / max(1, h - 1)
            col = tuple(int(top[j] * (1-t) + bottom[j] * t) for j in range(3))
            d.line((0, yy, w, yy), fill=col)
    elif artwork is None and design["background_style"] == "split":
        cut = int((w if design["split_axis"] == "vertical" else h) * design["split_at"])
        if design["split_axis"] == "vertical":
            d.rectangle((cut, 0, w, h), fill=surface)
        else:
            d.rectangle((0, cut, w, h), fill=surface)

    for el in design["elements"]:
        x, y = int(el["x"]*w), int(el["y"]*h)
        ew, eh = int(el["w"]*w), int(el["h"]*h)
        box = (x, y, x+ew, y+eh)
        kind = el["type"]
        if kind == "shape":
            shape = el["shape"]
            if shape == "line":
                d.line((x, y+eh//2, x+ew, y+eh//2), fill=el["fill"], width=el["width"])
            elif shape in {"circle", "ellipse"}:
                d.ellipse(box, fill=el["fill"], outline=el.get("outline", el["fill"]), width=el.get("width", 6))
            elif shape == "roundrect":
                d.rounded_rectangle(box, radius=el.get("radius", 28), fill=el["fill"],
                                    outline=el.get("outline", el["fill"]), width=el.get("width", 6))
            else:
                d.rectangle(box, fill=el["fill"], outline=el.get("outline", el["fill"]), width=el.get("width", 6))
        elif kind in {"card", "pill"}:
            d.rounded_rectangle(box, radius=el["radius"] if kind == "card" else min(80, eh//2), fill=el["fill"])
            if el.get("text"):
                fit_and_draw_text(d, el["text"], (x+18,y+8,max(20,ew-36),max(18,eh-16)),
                                  el["color"], min(el["font_size"], 36), el["bold"], "center", 3)
        else:
            role = el.get("role", "body")
            fit_and_draw_text(d, el.get("text", ""), (x,y,ew,eh), el.get("color", p["ink"]),
                              el.get("font_size", 32), el.get("bold", False), el.get("align", "left"),
                              5 if role == "headline" else 4)
    draw_provia_footer(im, p["accent"], p["ink"], p["muted"])
    im.save(path, "JPEG", quality=94, optimize=True)

def fallback_design(headline, supporting, seed):
    rng = random.Random(seed)
    p = dict(rng.choice(PALETTES))
    style = rng.choice(["solid", "gradient", "split"])
    split_axis = rng.choice(["vertical", "horizontal"])
    left = rng.choice([True, False])
    headline_y = rng.choice([0.19, 0.23, 0.27])
    headline_x = 0.08 if left else 0.12
    accent_x = rng.choice([0.62, 0.68, 0.72])
    elements = [
        {"type":"shape","shape":rng.choice(["circle","ellipse","roundrect"]),
         "x":accent_x,"y":rng.choice([0.08,0.12,0.15]),"w":rng.choice([0.18,0.22,0.28]),
         "h":rng.choice([0.10,0.14,0.18]),"fill":p["accent"],"outline":p["accent"]},
        {"type":"text","role":"eyebrow","text":"PROVIA  /  THE 7-DAY SCROLL RESET",
         "x":0.08,"y":0.055,"w":0.84,"h":0.05,"font_size":20,"bold":True,"color":p["accent"]},
        {"type":"text","role":"headline","text":headline,
         "x":headline_x,"y":headline_y,"w":0.80,"h":0.30,"font_size":rng.choice([62,68,74,80]),
         "bold":True,"color":p["ink"]},
        {"type":"card","x":0.08,"y":0.62,"w":0.84,"h":0.20,"fill":p["surface"],"radius":36},
        {"type":"text","role":"body","text":supporting,
         "x":0.13,"y":0.67,"w":0.74,"h":0.12,"font_size":rng.choice([26,29,32]),
         "bold":False,"color":p["muted"]},
        {"type":"pill","x":0.08,"y":0.82,"w":0.46,"h":0.06,"fill":p["accent"],
         "text":"EXPLORE THE 7-DAY RESET","font_size":24,"bold":True,"color":"#FFFFFF"},
    ]
    for _ in range(2):
        elements.insert(0, {"type":"shape","shape":"line",
                            "x":rng.choice([0.07,0.70]),"y":rng.choice([0.46,0.53,0.58]),
                            "w":rng.choice([0.16,0.22,0.30]),"h":0.015,
                            "fill":p["accent"],"outline":p["accent"],"width":rng.choice([4,7,10])})
    return {"palette":p,"background_style":style,"split_axis":split_axis,
            "split_at":rng.choice([0.43,0.48,0.54,0.59]),"elements":elements,
            "design_name":"Generated composition / "+style+" / "+rng.choice(["offset type","graphic geometry","editorial cards"])}

def design_signature(design):
    raw = json.dumps(design, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def build_flux_art_prompt(angle, headline, supporting, design):
    """Create a text-free premium visual background for the pin's Python typography layer."""
    palette = design.get("palette", {})
    return f"""Create one original premium editorial artwork for a vertical Pinterest canvas in an exact 2:3 portrait composition.
Campaign theme: {str(angle)[:180]}.
Supporting idea: {str(supporting)[:100]}.
Headline context for mood only (do not render these words): {str(headline)[:100]}.
Visual direction: an elevated digital-wellbeing campaign, modern, calm, intelligent and visually memorable.
Interpret the theme with a fresh visual metaphor and a distinct arrangement of objects. Do not repeat a generic phone-on-desk scene every time. Use refined still-life photography or polished cinematic 3D product-art, with realistic materials, subtle glass details, dimensional light and restrained depth.
Brand palette guidance: deep navy {BRAND["navy"]}, electric blue {BRAND["blue"]}, ice blue {BRAND["ice"]}; harmonize with layout tones: background {palette.get("background", BRAND["navy"])}, accent {palette.get("accent", BRAND["blue"])}.
Keep the composition premium and minimal rather than busy. Leave useful quiet negative space for separately overlaid typography. Keep the bottom 10 percent low-detail and calm; keep the lower-right corner especially open and unobstructed for any model-provided attribution.
This is background artwork only: no words, letters, numbers, typography, captions, interface text, logos, badges, signatures, or decorative watermark graphics. Do not draw a poster layout or button. Do not include legible phone-screen content. No fake text.
High-quality lighting, controlled highlights, subtle electric-blue accents, clean edges, polished material realism, professional Pinterest editorial art."""


def generate_flux_artwork(prompt):
    """Generate exactly one FLUX image per call; never retries to avoid duplicate usage."""
    token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    account_id = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    if not token:
        raise RuntimeError("CLOUDFLARE_API_TOKEN secret is missing.")
    if not re.fullmatch(r"[0-9a-fA-F]{32}", account_id):
        raise RuntimeError("CLOUDFLARE_ACCOUNT_ID is missing or is not a 32-character Cloudflare Account ID.")

    endpoint = (
        f"https://api.cloudflare.com/client/v4/accounts/{account_id}"
        f"/ai/run/{FLUX_MODEL_ID}"
    )
    try:
        response = requests.post(
            endpoint,
            headers={"Authorization": f"Bearer {token}"},
            files={
                "prompt": (None, prompt),
                "width": (None, str(CANVAS_WIDTH)),
                "height": (None, str(CANVAS_HEIGHT)),
            },
            timeout=(20, 180),
        )
    except requests.RequestException as exc:
        raise RuntimeError(
            f"Cloudflare FLUX request failed ({type(exc).__name__}); it was not retried."
        ) from exc

    if not response.ok:
        detail = ""
        try:
            errors = response.json().get("errors", [])
            if errors:
                detail = str(errors[0].get("message", ""))[:220]
        except (ValueError, AttributeError, TypeError):
            pass
        suffix = f": {detail}" if detail else ""
        raise RuntimeError(
            f"Cloudflare FLUX returned HTTP {response.status_code}{suffix}. "
            "No paid fallback or automatic retry was attempted."
        )

    try:
        body = response.json()
    except ValueError as exc:
        raise RuntimeError("Cloudflare FLUX returned a non-JSON response.") from exc
    if body.get("success") is False:
        errors = body.get("errors") or []
        detail = str(errors[0].get("message", ""))[:220] if errors else "unspecified API error"
        raise RuntimeError(f"Cloudflare FLUX rejected the request: {detail}")

    image_data = (body.get("result") or {}).get("image")
    if not isinstance(image_data, str) or not image_data.strip():
        raise RuntimeError("Cloudflare FLUX response did not contain result.image.")
    image_data = image_data.strip()
    if image_data.startswith("data:") and "," in image_data:
        image_data = image_data.split(",", 1)[1]

    try:
        image_bytes = base64.b64decode(image_data)
        with Image.open(io.BytesIO(image_bytes)) as generated:
            generated.load()
            artwork = ImageOps.fit(
                generated.convert("RGB"),
                (CANVAS_WIDTH, CANVAS_HEIGHT),
                method=Image.Resampling.LANCZOS,
            )
    except Exception as exc:
        raise RuntimeError(
            f"Cloudflare FLUX returned image data that could not be decoded ({type(exc).__name__})."
        ) from exc
    return artwork


def recent_history():
    path = Path("tracking/pin_performance.csv")
    keywords, signatures = [], []
    if path.exists():
        try:
            with path.open(newline="", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    if row.get("long_tail_keyword"):
                        keywords.append(row["long_tail_keyword"].strip().lower())
                    if row.get("design_signature"):
                        signatures.append(row["design_signature"].strip())
        except Exception as exc:
            print(f"History read warning: {type(exc).__name__}: {str(exc)[:160]}")
    return {"keywords": keywords[-120:], "design_signatures": signatures[-40:]}

def choose_fallback(day_index, slot, seen):
    start = (day_index * 4 + slot) % len(IDEAS)
    for offset in range(len(IDEAS)):
        item = IDEAS[(start + offset) % len(IDEAS)]
        if item[1].lower() not in seen:
            return item
    return IDEAS[start]

def ai_director(day_index, slot, seen_keywords, seen_designs):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        print("Gemini key unavailable; using procedural design fallback.")
        return None
    endpoint = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
    prompt = f"""You are PROVIA's Pinterest creative director and SEO strategist for India.
Audience: English-reading Indian students, college students, early-career professionals and busy adults. Use practical Indian contexts where relevant, but do not force India into every keyword. Do not assume one device or income group.
Product: PROVIA — The 7-Day Scroll Reset. A practical non-medical guide with 10 chapters, seven guided days, worksheets, bonus tools, and Android/iPhone settings walkthroughs.
Make ONE fresh Pinterest concept for daily slot {slot+1}, day index {day_index}.
Board must be exactly one of: {BOARDS}.
Avoid these recent long-tail keywords and near-duplicate topics: {", ".join(seen_keywords[-80:])}
Avoid repeating these recent design signatures: {", ".join(seen_designs[-20:])}
Choose a specific useful search intent. No medical claims, guaranteed outcomes, fear claims, invented guide features or forced app deletion.
Create an original 1000x1500 poster composition (fixed 2:3 canvas), not a named reusable template. Vary visual hierarchy, asymmetric balance, typography scale, negative space, color placement, geometry, and object positions. Make today's design materially different from recent designs. Keep all main content above y=0.90. Python adds a fixed PROVIA footer at the bottom-left. Leave the lower-right corner visually clear as a reserved attribution/watermark zone; do not place text, shapes, cards, buttons, or logos there.
Return JSON only with:
angle (short), keyword (natural long-tail phrase), supporting (2-6 words), headline (max 9 words), board (exact name), title (max 100 chars), description (max 490 chars), design_name (short description), and design.
design must contain palette {{"background":"#RRGGBB","ink":"#RRGGBB","accent":"#RRGGBB","surface":"#RRGGBB","muted":"#RRGGBB"}}, background_style ("solid","gradient","split"), split_axis ("vertical" or "horizontal"), split_at (0.3 to 0.7), elements (6 to 12 items).
Each element: type ("shape","text","card","pill"), x/y/w/h as normalized 0..1 box coordinates, fill/color as hex; text items also have role ("eyebrow","headline","subhead","body","cta"), text, font_size (18..110), bold, align. Shapes also have shape ("circle","ellipse","rect","roundrect","line") and optional width/radius. Put decorative shapes first, then brand label, headline, supporting text and a small CTA. Keep all text boxes inside the content-safe area, don't overlap text, and reserve the bottom 10% for branding. Ensure there is one clear headline and legible contrast.
SEO: title and description should naturally use the long-tail keyword or close variant, explain a realistic benefit, and use a gentle CTA. Up to 3 relevant hashtags. No price."""
    try:
        response = None
        for attempt in range(3):
            try:
                response = requests.post(
                    endpoint, params={"key": key},
                    json={"contents":[{"parts":[{"text":prompt}]}],
                          "generationConfig":{"temperature":0.95,"responseMimeType":"application/json"}},
                    timeout=45,
                )
                if response.status_code in {429, 500, 502, 503, 504} and attempt < 2:
                    wait = 2 ** (attempt + 1)
                    print(f"Gemini temporary HTTP {response.status_code}; retrying in {wait}s.")
                    time.sleep(wait)
                    continue
                response.raise_for_status()
                break
            except requests.RequestException as exc:
                if isinstance(exc, requests.HTTPError) or attempt >= 2:
                    raise
                wait = 2 ** (attempt + 1)
                print(f"Gemini connection issue ({type(exc).__name__}); retrying in {wait}s.")
                time.sleep(wait)
        if response is None:
            raise RuntimeError("Gemini request did not return a response")
        raw = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        if not isinstance(raw, str):
            raise ValueError("Gemini returned no text")
        match = re.search(r"\{.*\}", raw, flags=re.S)
        if not match:
            raise ValueError("Gemini response did not contain JSON")
        data = json.loads(match.group(0))
        required = ["angle","keyword","supporting","headline","board","title","description","design"]
        missing = [k for k in required if not str(data.get(k, "")).strip()]
        if missing:
            raise ValueError("Missing fields: "+", ".join(missing))
        if data["board"] not in BOARDS:
            raise ValueError("Invalid board selected")
        data["title"] = str(data["title"]).strip()[:100]
        data["description"] = str(data["description"]).strip()[:490]
        data["keyword"] = str(data["keyword"]).strip()
        data["headline"] = str(data["headline"]).strip()[:100]
        if len(data["title"]) < 10 or len(data["description"]) < 30:
            raise ValueError("SEO title or description is too short")
        relevance = (data["keyword"]+" "+str(data["angle"])).lower()
        if not any(t in relevance for t in ["phone","scroll","screen","digital","app","notification","focus","smartphone"]):
            raise ValueError("Topic relevance check failed")
        if data["keyword"].lower() in seen_keywords[-80:]:
            raise ValueError("Recent keyword repeated")
        design = normalize_design(data["design"], data["headline"], data["supporting"])
        signature = design_signature(design)
        if signature in seen_designs[-40:]:
            raise ValueError("Recent design signature repeated")
        data["design"] = design
        data["design_name"] = design["design_name"]
        data["design_signature"] = signature
        return data
    except requests.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        try:
            detail = exc.response.json().get("error", {}).get("message", "") if exc.response is not None else ""
        except Exception:
            detail = ""
        print(f"Gemini HTTP error: status={status}; detail={str(detail)[:280]}")
        return None
    except Exception as exc:
        print(f"Gemini creative response rejected; using safe fallback ({type(exc).__name__}: {str(exc)[:240]}).")
        return None


def main(offline_preview=False):
    now = datetime.now(timezone.utc)
    slot_env = os.environ.get("PROVIA_SLOT", "").strip()
    slot = int(slot_env) if slot_env.isdigit() and int(slot_env) in range(4) else min(3, now.hour // 4)
    day_index = now.date().toordinal()
    run_no = os.environ.get("GITHUB_RUN_NUMBER", "local")
    seed = int(hashlib.sha256(f"{now.date()}:{slot}:{run_no}".encode()).hexdigest()[:12], 16)
    history = recent_history()
    concept = ai_director(day_index, slot, history["keywords"], history["design_signatures"])

    if concept:
        angle = concept["angle"]
        keyword = concept["keyword"]
        supporting = concept["supporting"]
        headline = concept["headline"]
        board_name = concept["board"]
        title = concept["title"]
        description = concept["description"]
        design = concept["design"]
        design_name = concept["design_name"]
        signature = concept["design_signature"]
        director = "gemini"
    else:
        angle, keyword, supporting = choose_fallback(day_index, slot, history["keywords"])
        headline = angle
        board_name = BOARDS[(day_index * 4 + slot) % len(BOARDS)]
        design = fallback_design(headline, supporting, seed)
        design_name = design["design_name"]
        signature = design_signature(design)
        title = f"{angle}: A Practical PROVIA Reset"
        description = (
            f"{keyword.capitalize()} — explore a practical 7-day phone habit reset. "
            "PROVIA helps you notice scrolling triggers, redesign everyday habits and set "
            "realistic boundaries without deleting your favourite apps. Includes guided "
            "worksheets, bonus tools and Android/iPhone setting walkthroughs. Explore the guide. "
            "#DigitalDetox #ScreenTime #PhoneHabits"
        )[:490]
        director = "procedural_fallback"

    repo = os.environ.get("GITHUB_REPOSITORY", "muhammednaslnasl20-lgtm/provia-pin-bot").lstrip("\\")
    filename = f"provia-v4-{now.strftime('%Y%m%d-%H%M%S')}-{slot}-{run_no}.jpg"
    out = Path("pins") / filename
    out.parent.mkdir(parents=True, exist_ok=True)
    if offline_preview:
        render_pin(out, design)
        image_generator = "offline_python_preview"
    else:
        artwork_prompt = build_flux_art_prompt(angle, headline, supporting, design)
        artwork = generate_flux_artwork(artwork_prompt)
        render_pin(out, design, artwork=artwork)
        image_generator = FLUX_MODEL_ID

    pin_tag = re.sub(r"[^a-z0-9]+", "-", keyword.lower()).strip("-")[:48]
    product_url = PRODUCT_BASE + "?" + urlencode({
        "utm_source":"pinterest","utm_medium":"organic",
        "utm_campaign":"provia_scroll_reset","utm_content":pin_tag
    })
    payload = {
        "format_version": 4,
        "title": title,
        "description": description,
        "link": product_url,
        "image_url": f"https://raw.githubusercontent.com/{repo}/main/pins/{filename}",
        "board": board_name,
        "long_tail_keyword": keyword,
        "angle": angle,
        "target_market": "India",
        "audience_language": "English (Indian audience)",
        "design_name": design_name,
        "design_signature": signature,
        "design_spec": design,
        "creative_director": director,
        "image_generator": image_generator,
        "offline_preview": bool(offline_preview),
        "slot_utc": slot,
        "canvas": {"width": CANVAS_WIDTH, "height": CANVAS_HEIGHT, "aspect_ratio": CANVAS_ASPECT_RATIO}
    }
    Path("pin_payload.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Prepared PROVIA V4: {filename}; canvas={CANVAS_WIDTH}x{CANVAS_HEIGHT} ({CANVAS_ASPECT_RATIO}); image_generator={image_generator}; footer=bottom-left; attribution-zone=bottom-right-clear; slot={slot+1}/4; design={design_name}; board={board_name}; keyword={keyword}; director={director}")

def self_test():
    out_dir = Path("test-output")
    out_dir.mkdir(exist_ok=True)
    signatures = set()
    test_artwork = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), color=BRAND["navy"])
    art_draw = ImageDraw.Draw(test_artwork)
    art_draw.ellipse((520, 250, 980, 850), fill=BRAND["blue"])
    for seed in range(8):
        design = fallback_design(f"Make one small change to your phone habits {seed+1}",
                                 "Notice the trigger. Choose a practical next step.", seed+100)
        signatures.add(design_signature(design))
        target = out_dir / f"v4-self-test-{seed+1}.jpg"
        render_pin(target, design, artwork=test_artwork)
        with Image.open(target) as im:
            assert im.size == (CANVAS_WIDTH, CANVAS_HEIGHT), im.size
            assert im.format == "JPEG", im.format
            im.verify()
    assert len(signatures) == 8, f"Expected 8 distinct compositions, got {len(signatures)}"
    print(f"PROVIA V4 self-test passed: 8 distinct layouts; locked canvas {CANVAS_WIDTH}x{CANVAS_HEIGHT} ({CANVAS_ASPECT_RATIO}); footer rendered; attribution corner left clear.")

def flux_smoke_test():
    """Generate exactly one test image; this command does not create payloads or publish Pins."""
    target_dir = Path("test-output")
    target_dir.mkdir(exist_ok=True)
    angle = "A calmer relationship with everyday phone use"
    headline = "Make room for a more mindful phone routine"
    supporting = "Pause, then choose"
    design = fallback_design(headline, supporting, seed=20261217)
    artwork = generate_flux_artwork(
        build_flux_art_prompt(angle, headline, supporting, design)
    )
    target = target_dir / "flux-smoke-test.jpg"
    render_pin(target, design, artwork=artwork)
    with Image.open(target) as image:
        assert image.size == (CANVAS_WIDTH, CANVAS_HEIGHT), image.size
        assert image.format == "JPEG", image.format
        image.verify()
    print(
        f"FLUX smoke test passed: one image generated with {FLUX_MODEL_ID}; "
        f"canvas={CANVAS_WIDTH}x{CANVAS_HEIGHT} ({CANVAS_ASPECT_RATIO}); "
        f"saved to {target}; no Pinterest payload or publish action was created."
    )


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    elif "--flux-smoke-test" in sys.argv:
        flux_smoke_test()
    elif "--offline-preview" in sys.argv:
        main(offline_preview=True)
    else:
        main()
