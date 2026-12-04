import csv
import json
import os
import random
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

import requests
from PIL import Image, ImageDraw, ImageFont

PRODUCT_BASE = "https://peerseek.io/provia/products/Bfcvh7/the-7-day-scroll-reset--break-your-scrolling"
BRAND = {"navy": "#0B1D3A", "blue": "#2E6BFF", "ice": "#EEF3FB", "white": "#FFFFFF"}
BOARDS = [
    ("Digital Detox & Screen Time Reset", "1082904741591953343"),
    ("Dopamine Detox & Focus Habits", "1082904741591953345"),
    ("Mindful Productivity & Self Care", "1082904741591953346"),
]
# Four slots per day, each with a distinct search-intent angle and long-tail phrase.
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
    ("Build a better relationship with your phone", "how to build a balanced relationship with your smartphone", "balanced smartphone habits"),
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
    for word in text.split():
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

def make_pin(path, headline, supporting, style):
    w, h = 1000, 1500
    navy, blue, ice, white = BRAND["navy"], BRAND["blue"], BRAND["ice"], BRAND["white"]
    im = Image.new("RGB", (w, h), navy)
    d = ImageDraw.Draw(im)
    if style == 0:
        d.ellipse((650, 65, 1110, 525), fill=blue)
        d.rounded_rectangle((55, 55, 945, 1445), radius=42, outline=ice, width=5)
        d.text((115, 130), "PROVIA  /  7-DAY RESET", font=font(27, True), fill=white)
        d.text((115, 325), "THE SCROLL", font=font(67, True), fill=ice)
        d.text((115, 405), "RESET", font=font(116, True), fill=white)
        y = 625
        for line in wrap_lines(d, headline, font(48, True), 740)[:4]:
            d.text((115, y), line, font=font(48, True), fill=ice); y += 66
        d.text((115, 1000), supporting[:70], font=font(25), fill=white)
        d.rounded_rectangle((115, 1135, 560, 1225), radius=25, fill=blue)
        d.text((150, 1160), "EXPLORE THE GUIDE", font=font(25, True), fill=white)
    elif style == 1:
        d.rectangle((0, 0, 1000, 680), fill=ice)
        d.rectangle((0, 680, 1000, 1500), fill=blue)
        d.text((85, 95), "PROVIA  /  DIGITAL WELLBEING", font=font(25, True), fill=navy)
        y = 220
        for line in wrap_lines(d, headline, font(54, True), 820)[:5]:
            d.text((85, y), line, font=font(54, True), fill=navy); y += 70
        d.rounded_rectangle((350, 790, 650, 1260), radius=48, fill=navy, outline=white, width=8)
        d.rounded_rectangle((380, 845, 620, 1180), radius=25, fill=ice)
        d.text((410, 885), "SCREEN", font=font(23, True), fill=navy)
        d.text((410, 930), "TIME", font=font(42, True), fill=blue)
        for yy, ww in [(1020, 155), (1070, 105), (1120, 180)]:
            d.rounded_rectangle((410, yy, 410 + ww, yy + 16), radius=8, fill=blue)
        d.text((90, 1350), "A PRACTICAL 7-DAY RESET", font=font(30, True), fill=white)
    elif style == 2:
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
            x = 80 + i * 290
            d.ellipse((x, 1120, x + 78, 1198), fill=blue)
            d.text((x + 22, 1136), str(i + 1), font=font(34, True), fill=white)
            d.text((x, 1225), label, font=font(23, True), fill=navy)
        d.text((80, 1360), "WITHOUT DELETING YOUR APPS", font=font(25, True), fill=blue)
    else:
        d.rounded_rectangle((75, 75, 925, 1425), radius=38, fill=white)
        d.text((125, 135), "PROVIA  /  YOUR PHONE RESET PLAN", font=font(24, True), fill=blue)
        d.text((125, 270), "A FRESH", font=font(77, True), fill=navy)
        d.text((125, 360), "START", font=font(110, True), fill=blue)
        y = 535
        for line in wrap_lines(d, headline, font(40, True), 730)[:4]:
            d.text((125, y), line, font=font(40, True), fill=navy); y += 57
        for i, label in enumerate(["Notice your habits", "Set simple boundaries", "Review your progress"]):
            yy = 870 + i * 105
            d.rounded_rectangle((130, yy, 195, yy + 65), radius=12, outline=blue, width=5)
            d.text((225, yy + 12), label, font=font(27, True), fill=navy)
        d.rounded_rectangle((125, 1250, 570, 1330), radius=24, fill=blue)
        d.text((160, 1272), "EXPLORE PROVIA", font=font(27, True), fill=white)
    im.save(path, "JPEG", quality=92, optimize=True)

def gemini_copy(headline, keyword, angle):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return None
    endpoint = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
    prompt = f"""Write Pinterest SEO metadata in English for PROVIA — The 7-Day Scroll Reset.
The guide contains 10 chapters, a 7-day guided process, 7 worksheets, 5 bonus tools, and iPhone Screen Time/Focus plus Android Digital Wellbeing walkthroughs.
Pin angle: {angle}
Primary long-tail keyword: {keyword}
Rules: title max 100 characters; description max 490 characters; place the exact or close keyword naturally near the beginning; match search intent; explain a concrete benefit; include a natural CTA; use up to 3 relevant hashtags. Avoid keyword stuffing, price, guarantees, medical claims, and claims that apps are blocked/deleted. Return only JSON: {{"title":"...","description":"..."}}."""
    try:
        r = requests.post(endpoint, params={"key": key},
            json={"contents": [{"parts": [{"text": prompt}]}],
                  "generationConfig": {"temperature": 0.55, "responseMimeType": "application/json"}},
            timeout=35)
        r.raise_for_status()
        raw = r.json()["candidates"][0]["content"]["parts"][0]["text"]
        data = json.loads(raw)
        title = str(data.get("title", "")).strip()[:100]
        desc = str(data.get("description", "")).strip()[:490]
        if title and desc and keyword.lower() in (title + " " + desc).lower():
            return title, desc
    except Exception as exc:
        print(f"Gemini SEO unavailable; using keyword-checked fallback ({type(exc).__name__}).")
    return None

def main():
    now = datetime.now(timezone.utc)
    # Four scheduled UTC hours: 03, 07, 11, 15. These correspond to 09, 13, 17, 21 IST.
    slot = min(3, (now.hour // 4))
    day_index = now.timetuple().tm_yday - 1
    idea_index = (day_index * 4 + slot) % len(IDEAS)
    angle, keyword, supporting = IDEAS[idea_index]
    board_name, _ = BOARDS[(day_index * 4 + slot) % len(BOARDS)]
    style = (day_index + slot) % 4
    run_no = os.environ.get("GITHUB_RUN_NUMBER", "local")
    repo = os.environ.get("GITHUB_REPOSITORY", "muhammednaslnasl20-lgtm/provia-pin-bot")
    filename = f"provia-{now.strftime('%Y%m%d-%H%M')}-{run_no}.jpg"
    out = Path("pins") / filename
    out.parent.mkdir(parents=True, exist_ok=True)
    copy = gemini_copy(angle, keyword, supporting)
    if not copy:
        title = f"{angle}: A Practical PROVIA Reset"
        description = (
            f"{keyword.capitalize()} — explore a practical 7-day phone habit reset. "
            "PROVIA helps you notice scrolling triggers, redesign everyday habits and set "
            "realistic boundaries without deleting your favourite apps. Includes guided "
            "worksheets, bonus tools and Android/iPhone setting walkthroughs. Explore the guide. "
            "#DigitalDetox #ScreenTime #PhoneHabits"
        )[:490]
    else:
        title, description = copy
    make_pin(out, title, supporting, style)
    pin_tag = re.sub(r"[^a-z0-9]+", "-", keyword.lower()).strip("-")[:48]
    product_url = PRODUCT_BASE + "?" + urlencode({
        "utm_source": "pinterest", "utm_medium": "organic",
        "utm_campaign": "provia_scroll_reset", "utm_content": pin_tag
    })
    payload = {
        "title": title, "description": description, "link": product_url,
        "image_url": f"https://raw.githubusercontent.com/{repo}/main/pins/{filename}",
        "board": board_name, "long_tail_keyword": keyword,
        "angle": angle, "slot_utc": slot
    }
    Path("pin_payload.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Prepared {filename}; slot={slot + 1}/4; board={board_name}; keyword={keyword}")

if __name__ == "__main__":
    main()
