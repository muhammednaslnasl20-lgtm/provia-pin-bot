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

def make_pin(path, title, angle, serial, style):
    width, height = 1000, 1500
    headline = title if len(title) <= 58 else title[:55].rsplit(" ", 1)[0] + "…"
    navy, blue, ice, white = BRAND["navy"], BRAND["blue"], BRAND["ice"], BRAND["white"]
    im = Image.new("RGB", (width, height), navy)
    d = ImageDraw.Draw(im)

    if style == 0:
        # Editorial cover layout
        d.rectangle((0, 0, 1000, 1500), fill=navy)
        d.ellipse((650, 70, 1120, 540), fill=blue)
        d.rounded_rectangle((55, 55, 945, 1445), radius=42, outline=ice, width=5)
        d.text((115, 130), "PROVIA  /  7-DAY RESET", font=font(27, True), fill=white)
        d.text((115, 330), "THE SCROLL", font=font(67, True), fill=ice)
        d.text((115, 410), "RESET", font=font(116, True), fill=white)
        y, color = 630, ice
        for line in wrap_lines(d, headline, font(45, True), 740)[:4]:
            d.text((115, y), line, font=font(45, True), fill=color); y += 62
        d.rounded_rectangle((115, 1110, 540, 1200), radius=25, fill=blue)
        d.text((150, 1135), "EXPLORE THE GUIDE", font=font(25, True), fill=white)

    elif style == 1:
        # Split-panel with phone illustration
        d.rectangle((0, 0, 1000, 690), fill=ice)
        d.rectangle((0, 690, 1000, 1500), fill=blue)
        d.text((85, 95), "PROVIA  /  DIGITAL WELLBEING", font=font(25, True), fill=navy)
        y = 220
        for line in wrap_lines(d, headline, font(54, True), 820)[:5]:
            d.text((85, y), line, font=font(54, True), fill=navy); y += 70
        d.rounded_rectangle((350, 780, 650, 1260), radius=48, fill=navy, outline=white, width=8)
        d.rounded_rectangle((380, 835, 620, 1180), radius=25, fill=ice)
        d.text((410, 875), "SCREEN", font=font(23, True), fill=navy)
        d.text((410, 920), "TIME", font=font(42, True), fill=blue)
        for yy, ww in [(1010, 155), (1060, 105), (1110, 180)]:
            d.rounded_rectangle((410, yy, 410+ww, yy+16), radius=8, fill=blue)
        d.text((100, 1330), "A PRACTICAL 7-DAY RESET", font=font(30, True), fill=white)

    elif style == 2:
        # Bold typographic poster with numbered steps
        d.rectangle((0, 0, 1000, 1500), fill=ice)
        d.rectangle((0, 0, 1000, 260), fill=navy)
        d.text((85, 95), "PROVIA  /  THE 7-DAY SCROLL RESET", font=font(26, True), fill=white)
        d.text((80, 330), "LESS", font=font(112, True), fill=blue)
        d.text((80, 455), "MINDLESS", font=font(82, True), fill=navy)
        d.text((80, 555), "SCROLLING.", font=font(82, True), fill=navy)
        d.rounded_rectangle((80, 710, 920, 1030), radius=35, fill=navy)
        y = 770
        for line in wrap_lines(d, headline, font(43, True), 730)[:4]:
            d.text((125, y), line, font=font(43, True), fill=white); y += 58
        for i, label in enumerate(["NOTICE", "REDESIGN", "REVIEW"]):
            x = 80 + i*290
            d.ellipse((x, 1120, x+78, 1198), fill=blue)
            d.text((x+22, 1136), str(i+1), font=font(34, True), fill=white)
            d.text((x, 1225), label, font=font(23, True), fill=navy)
        d.text((80, 1360), "WITHOUT DELETING YOUR APPS", font=font(25, True), fill=blue)

    else:
        # Worksheet / checklist-inspired layout
        d.rectangle((0, 0, 1000, 1500), fill=navy)
        d.rounded_rectangle((75, 75, 925, 1425), radius=38, fill=white)
        d.text((125, 135), "PROVIA  /  YOUR PHONE RESET PLAN", font=font(24, True), fill=blue)
        d.text((125, 270), "A FRESH", font=font(77, True), fill=navy)
        d.text((125, 360), "START", font=font(110, True), fill=blue)
        y = 535
        for line in wrap_lines(d, headline, font(40, True), 730)[:4]:
            d.text((125, y), line, font=font(40, True), fill=navy); y += 57
        for i, label in enumerate(["Notice your habits", "Set simple boundaries", "Review your progress"]):
            yy = 870 + i*105
            d.rounded_rectangle((130, yy, 195, yy+65), radius=12, outline=blue, width=5)
            d.text((225, yy+12), label, font=font(27, True), fill=navy)
        d.rounded_rectangle((125, 1250, 570, 1330), radius=24, fill=blue)
        d.text((160, 1272), "EXPLORE PROVIA", font=font(27, True), fill=white)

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
    slot = 0 if now.hour < 12 else 1\n    style = (now.timetuple().tm_yday + slot) % 4\n    make_pin(out, title, angle, run_no, style)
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
