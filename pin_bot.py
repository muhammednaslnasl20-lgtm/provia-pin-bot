import json
import os
import random
import re
from datetime import datetime, timezone
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont

PRODUCT_URL = "https://peerseek.io/provia/products/Bfcvh7/the-7-day-scroll-reset--break-your-scrolling"
BRAND = {"navy": "#0B1D3A", "blue": "#2E6BFF", "ice": "#EEF3FB", "white": "#FFFFFF"}
BOARDS = [
    ("Digital Detox & Screen Time Reset", "1082904741591953343"),
    ("Dopamine Detox & Focus Habits", "1082904741591953345"),
    ("Mindful Productivity & Self Care", "1082904741591953346"),
]
ANGLES = [
    "Why 'just five minutes' turns into an hour",
    "A practical 7-day phone-use reset",
    "How to make your phone less distracting",
    "Small boundaries for more focused days",
    "A gentle digital reset without deleting apps",
    "Notice your scrolling triggers and redesign your habits",
]
FALLBACKS = [
    ("A 7-Day Scroll Reset That Starts With One Small Change",
     "Caught in the 'just five minutes' scroll? PROVIA is a practical 7-day guide to notice your habits, reduce mindless scrolling and build phone boundaries without deleting your favourite apps. Includes guided worksheets and simple phone-setting walkthroughs. Explore the reset. #DigitalDetox #ScreenTime #HealthyHabits"),
    ("Stop the Endless Scroll Without Deleting Your Apps",
     "You don't need to delete every app to use your phone more intentionally. Follow a guided 7-day reset to map your triggers, redesign your screen and practise small, realistic changes. Explore PROVIA's worksheets and bonus tools. #ScrollReset #MindfulTechnology #FocusHabits"),
    ("Make Space for Focus With a 7-Day Digital Reset",
     "Want a calmer relationship with your phone? PROVIA helps you review your screen habits, create simple boundaries and make a plan that fits real life. A guided 7-day process with printable worksheets and practical phone-setting steps. #DigitalWellbeing #MindfulProductivity #SelfCare"),
]

def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def gemini_copy(angle):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return None
    endpoint = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
    prompt = f"""Create Pinterest SEO copy for this English digital guide:
PROVIA — The 7-Day Scroll Reset: Stop the 'Just 5 Minutes' Scroll Without Deleting Your Apps.
It has 10 chapters, a 7-day guided process, 7 worksheets, 5 bonus tools, and iPhone Screen Time/Focus plus Android Digital Wellbeing walkthroughs.
Angle for this pin: {angle}
Return ONLY valid JSON with keys title and description. Title <= 100 characters. Description <= 490 characters, natural search phrases, clear benefit, up to 3 relevant hashtags. No price, no guarantees, no invented claims, no medical claims. Do not claim the guide blocks apps or deletes apps."""
    try:
        response = requests.post(
            endpoint,
            params={"key": key},
            json={"contents": [{"parts": [{"text": prompt}]}],
                  "generationConfig": {"temperature": 0.7, "responseMimeType": "application/json"}},
            timeout=35,
        )
        response.raise_for_status()
        raw = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        match = re.search(r"\{.*\}", raw, re.S)
        data = json.loads(match.group(0) if match else raw)
        title = str(data.get("title", "")).strip()[:100]
        description = str(data.get("description", "")).strip()[:490]
        if title and description:
            return title, description
    except Exception as exc:
        print(f"Gemini copy unavailable; using built-in copy ({type(exc).__name__}).")
    return None

def wrap_lines(draw, text, fnt, max_width):
    words, lines, line = text.split(), [], ""
    for word in words:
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

def make_pin(path, title, angle, serial):
    width, height = 1000, 1500
    im = Image.new("RGB", (width, height), BRAND["navy"])
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((55, 55, 945, 1445), radius=48, fill=BRAND["ice"])
    d.rounded_rectangle((95, 95, 905, 1405), radius=36, fill=BRAND["navy"])
    d.ellipse((690, 110, 1040, 460), fill=BRAND["blue"])
    d.ellipse((-130, 1040, 250, 1420), fill="#183766")
    d.rounded_rectangle((120, 150, 430, 220), radius=28, fill=BRAND["blue"])
    d.text((150, 166), "PROVIA  /  7-DAY RESET", font=font(25, True), fill=BRAND["white"])
    d.text((120, 330), "THE SCROLL", font=font(68, True), fill=BRAND["ice"])
    d.text((120, 415), "RESET", font=font(112, True), fill=BRAND["white"])
    d.rounded_rectangle((120, 570, 880, 585), radius=7, fill=BRAND["blue"])
    headline = title if len(title) <= 58 else title[:55].rsplit(" ", 1)[0] + "…"
    lines = wrap_lines(d, headline, font(47, True), 730)
    y = 650
    for line in lines[:4]:
        d.text((120, y), line, font=font(47, True), fill=BRAND["ice"])
        y += 65
    d.text((120, 1010), "WITHOUT DELETING YOUR APPS", font=font(27, True), fill="#AFC8FF")
    d.rounded_rectangle((120, 1110, 520, 1200), radius=28, fill=BRAND["blue"])
    d.text((158, 1135), "EXPLORE THE GUIDE", font=font(25, True), fill=BRAND["white"])
    d.text((120, 1295), "Small steps. More intentional screen time.", font=font(25), fill=BRAND["ice"])
    im.save(path, "JPEG", quality=92, optimize=True)

def main():
    now = datetime.now(timezone.utc)
    angle_index = (now.timetuple().tm_yday + now.hour // 6) % len(ANGLES)
    angle = ANGLES[angle_index]
    board_index = (now.timetuple().tm_yday + now.hour // 6) % len(BOARDS)
    board_name, _ = BOARDS[board_index]
    copy = gemini_copy(angle)
    if not copy:
        copy = FALLBACKS[board_index]
    title, description = copy
    run_no = os.environ.get("GITHUB_RUN_NUMBER", "local")
    filename = f"provia-{now.strftime('%Y%m%d-%H%M')}-{run_no}.jpg"
    out = Path("pins") / filename
    out.parent.mkdir(parents=True, exist_ok=True)
    make_pin(out, title, angle, run_no)
    repo = os.environ.get("GITHUB_REPOSITORY", "muhammednaslnasl20-lgtm/provia-pin-bot")
    payload = {
        "title": title,
        "description": description,
        "link": PRODUCT_URL,
        "image_url": f"https://raw.githubusercontent.com/{repo}/main/pins/{filename}",
        "board": board_name,
    }
    Path("pin_payload.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Prepared {filename} for board: {board_name}")

if __name__ == "__main__":
    main()
