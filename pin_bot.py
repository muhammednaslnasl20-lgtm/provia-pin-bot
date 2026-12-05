import csv
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

import requests
from PIL import Image, ImageDraw, ImageFont

PRODUCT_BASE = "https://peerseek.io/provia/products/Bfcvh7/the-7-day-scroll-reset--break-your-scrolling"
BRAND = {"navy": "#0B1D3A", "blue": "#2E6BFF", "ice": "#EEF3FB", "white": "#FFFFFF"}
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

DESIGNS = [
    "framed_editorial", "split_color", "oversized_type", "checklist_card",
    "number_led", "magazine_cover", "step_timeline", "quote_panel",
    "modular_cards", "spotlight", "minimal_grid", "bold_poster",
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

def make_pin(path, headline, supporting, design_id, keyword):
    w, h = 1000, 1500
    navy, blue, ice, white = BRAND["navy"], BRAND["blue"], BRAND["ice"], BRAND["white"]
    im = Image.new("RGB", (w, h), navy)
    d = ImageDraw.Draw(im)
    idx = design_id % len(DESIGNS)
    label = "PROVIA  /  THE 7-DAY SCROLL RESET"
    small = str(supporting).replace("-", " ").upper()[:68]

    if idx == 0:  # Framed editorial
        d.ellipse((650, 40, 1120, 510), fill=blue)
        d.rounded_rectangle((55, 55, 945, 1445), radius=42, outline=ice, width=5)
        d.text((110, 120), label, font=font(25, True), fill=white)
        d.text((110, 320), "A PRACTICAL", font=font(47, True), fill=blue)
        draw_wrapped(d, headline, 110, 430, font(64, True), ice, 740, 5)
        d.text((110, 1050), small, font=font(23, True), fill=white)
        d.rounded_rectangle((110, 1170, 610, 1270), radius=25, fill=blue)
        d.text((150, 1200), "EXPLORE THE GUIDE", font=font(27, True), fill=white)
    elif idx == 1:  # Split color
        d.rectangle((0, 0, 1000, 650), fill=ice)
        d.rectangle((0, 650, 1000, 1500), fill=blue)
        d.text((75, 90), label, font=font(24, True), fill=navy)
        draw_wrapped(d, headline, 75, 230, font(62, True), navy, 830, 5)
        d.rounded_rectangle((345, 800, 655, 1260), radius=50, fill=navy, outline=white, width=8)
        d.rounded_rectangle((375, 855, 625, 1185), radius=25, fill=ice)
        d.text((410, 920), "SCREEN", font=font(25, True), fill=navy)
        d.text((410, 970), "TIME", font=font(58, True), fill=blue)
        d.text((80, 1360), "A MORE INTENTIONAL PHONE ROUTINE", font=font(24, True), fill=white)
    elif idx == 2:  # Oversized type
        d.rectangle((0, 0, 1000, 1500), fill=ice)
        d.text((75, 80), label, font=font(23, True), fill=navy)
        d.text((65, 260), "LESS", font=font(145, True), fill=blue)
        d.text((65, 405), "SCROLL.", font=font(130, True), fill=navy)
        d.rounded_rectangle((70, 660, 930, 1090), radius=32, fill=navy)
        draw_wrapped(d, headline, 125, 745, font(49, True), white, 740, 5)
        d.text((75, 1240), small, font=font(23, True), fill=blue)
    elif idx == 3:  # Checklist card
        d.rectangle((0, 0, 1000, 1500), fill=ice)
        d.text((75, 80), label, font=font(23, True), fill=blue)
        d.text((75, 220), "YOUR RESET", font=font(72, True), fill=navy)
        draw_wrapped(d, headline, 75, 350, font(43, True), navy, 820, 4)
        for i, item in enumerate(["Notice the habit", "Choose one small change", "Review what works"]):
            y = 800 + i * 135
            d.rounded_rectangle((90, y, 165, y + 75), radius=15, outline=blue, width=6)
            d.text((205, y + 13), item, font=font(31, True), fill=navy)
        d.rounded_rectangle((75, 1270, 610, 1370), radius=25, fill=blue)
        d.text((115, 1300), "EXPLORE PROVIA", font=font(29, True), fill=white)
    elif idx == 4:  # Number led
        d.ellipse((570, 160, 1130, 720), fill=blue)
        d.text((70, 100), label, font=font(23, True), fill=white)
        d.text((60, 310), "7", font=font(370, True), fill=ice)
        d.text((330, 485), "DAYS", font=font(74, True), fill=white)
        draw_wrapped(d, headline, 75, 850, font(56, True), ice, 830, 4)
        d.text((75, 1250), "A STEP-BY-STEP PHONE HABIT RESET", font=font(25, True), fill=white)
    elif idx == 5:  # Magazine cover
        d.rectangle((0, 0, 1000, 1500), fill=white)
        d.rectangle((0, 0, 1000, 270), fill=navy)
        d.text((65, 85), "PROVIA", font=font(100, True), fill=white)
        d.text((70, 330), "THE DIGITAL", font=font(53, True), fill=blue)
        d.text((70, 400), "WELLBEING EDIT", font=font(59, True), fill=navy)
        d.line((70, 530, 930, 530), fill=blue, width=8)
        draw_wrapped(d, headline, 75, 640, font(51, True), navy, 810, 5)
        d.text((75, 1130), small, font=font(24, True), fill=blue)
        d.text((75, 1320), "THE 7-DAY SCROLL RESET", font=font(28, True), fill=navy)
    elif idx == 6:  # Timeline
        d.rectangle((0, 0, 1000, 1500), fill=navy)
        d.text((75, 80), label, font=font(23, True), fill=white)
        draw_wrapped(d, headline, 75, 260, font(57, True), ice, 830, 4)
        d.line((145, 850, 145, 1280), fill=blue, width=12)
        for i, txt in enumerate(["NOTICE", "REDESIGN", "REVIEW"]):
            y = 850 + i * 145
            d.ellipse((100, y, 190, y + 90), fill=blue)
            d.text((127, y + 22), str(i + 1), font=font(38, True), fill=white)
            d.text((230, y + 22), txt, font=font(34, True), fill=white)
        d.text((75, 1370), "SMALL STEPS. MORE INTENTIONAL USE.", font=font(22, True), fill=ice)
    elif idx == 7:  # Quote panel
        d.rectangle((0, 0, 1000, 1500), fill=blue)
        d.text((75, 80), label, font=font(23, True), fill=white)
        d.text((70, 270), "“", font=font(230, True), fill=ice)
        d.rounded_rectangle((75, 510, 925, 1120), radius=35, fill=ice)
        draw_wrapped(d, headline, 135, 640, font(58, True), navy, 730, 5)
        d.text((75, 1240), "A PRACTICAL GUIDE TO PHONE HABITS", font=font(25, True), fill=white)
    elif idx == 8:  # Modular cards
        d.rectangle((0, 0, 1000, 1500), fill=ice)
        d.text((70, 80), label, font=font(23, True), fill=navy)
        draw_wrapped(d, headline, 70, 260, font(57, True), navy, 850, 5)
        cards = [("01", "NOTICE"), ("02", "REDESIGN"), ("03", "REVIEW")]
        for i, (num, txt) in enumerate(cards):
            x = 70 + i * 295
            d.rounded_rectangle((x, 930, x + 260, 1220), radius=25, fill=navy if i != 1 else blue)
            d.text((x + 25, 980), num, font=font(48, True), fill=white)
            d.text((x + 25, 1090), txt, font=font(23, True), fill=white)
        d.text((70, 1330), "WITHOUT DELETING YOUR APPS", font=font(24, True), fill=blue)
    elif idx == 9:  # Spotlight
        d.rectangle((0, 0, 1000, 1500), fill=navy)
        d.ellipse((180, 270, 820, 910), outline=blue, width=18)
        d.ellipse((260, 350, 740, 830), fill=blue)
        d.text((75, 80), label, font=font(23, True), fill=white)
        d.text((335, 500), "PAUSE", font=font(68, True), fill=white)
        draw_wrapped(d, headline, 75, 1030, font(52, True), ice, 850, 4)
        d.text((75, 1370), small, font=font(22, True), fill=white)
    elif idx == 10:  # Minimal grid
        d.rectangle((0, 0, 1000, 1500), fill=white)
        d.text((75, 80), label, font=font(23, True), fill=blue)
        for x in (75, 500):
            for y in (260, 690):
                d.rounded_rectangle((x, y, x + 390, y + 360), radius=28, fill=ice)
        d.text((120, 350), "FOCUS", font=font(46, True), fill=navy)
        d.text((545, 350), "NOTICE", font=font(42, True), fill=blue)
        d.text((120, 780), "PAUSE", font=font(46, True), fill=blue)
        d.text((545, 780), "RESET", font=font(46, True), fill=navy)
        draw_wrapped(d, headline, 75, 1160, font(39, True), navy, 840, 4)
    else:  # Bold poster
        d.rectangle((0, 0, 1000, 1500), fill=blue)
        d.rectangle((40, 40, 960, 1460), outline=white, width=5)
        d.text((80, 100), "PROVIA", font=font(34, True), fill=white)
        d.text((70, 300), "SCROLL", font=font(105, True), fill=white)
        d.text((70, 410), "WITH", font=font(90, True), fill=navy)
        d.text((70, 510), "INTENTION.", font=font(82, True), fill=white)
        d.rounded_rectangle((75, 760, 925, 1160), radius=28, fill=navy)
        draw_wrapped(d, headline, 130, 850, font(47, True), ice, 740, 4)
        d.text((75, 1280), "THE 7-DAY SCROLL RESET", font=font(26, True), fill=white)

    im.save(path, "JPEG", quality=93, optimize=True)

def recent_history():
    path = Path("tracking/pin_performance.csv")
    seen = []
    if path.exists():
        try:
            with path.open(newline="", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    if row.get("long_tail_keyword"):
                        seen.append(row["long_tail_keyword"].lower())
        except Exception:
            pass
    return seen[-120:]

def choose_fallback(day_index, slot, seen):
    start = (day_index * 4 + slot) % len(IDEAS)
    for offset in range(len(IDEAS)):
        item = IDEAS[(start + offset) % len(IDEAS)]
        if item[1].lower() not in seen:
            return item
    return IDEAS[start]

def ai_director(day_index, slot, seen):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return None
    endpoint = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
    seen_text = ", ".join(seen[-80:])
    prompt = f"""Act as PROVIA's Pinterest creative director and SEO strategist for the INDIAN Pinterest market.
Target audience: people in India who use English on Pinterest, especially Indian students, college students, early-career professionals, and busy adults. Use natural Indian English, familiar Indian daily-life contexts (study sessions, exam preparation, commuting, family routines, work breaks, late-night phone use), and practical Android-first examples where relevant; include iPhone examples when appropriate. Do not assume every Indian user has the same device, income, language, or lifestyle. Avoid US-centric wording, examples, slang, seasons, and cultural references.
SEO geography: prioritize search intent relevant to India. Use "India" or "in India" in a keyword/title only when it sounds like a genuine search phrase; do not awkwardly stuff the country name into every Pin. Prefer specific long-tail phrases Indian users might search, such as screen time tips for students, reduce phone distractions while studying, Android Digital Wellbeing settings, and stop scrolling at night.
Brand/product: PROVIA — The 7-Day Scroll Reset. It is a practical, non-medical digital habit guide with 10 chapters, a 7-day guided process, 7 worksheets, 5 bonus tools, and Android Digital Wellbeing/iPhone Screen Time & Focus walkthroughs.
Create ONE new Pin concept for schedule slot {slot + 1} on day index {day_index}.
Choose exactly one design_id from 0 to 11. The designs are: 0 framed editorial, 1 split color, 2 oversized type, 3 checklist card, 4 number led, 5 magazine cover, 6 step timeline, 7 quote panel, 8 modular cards, 9 spotlight, 10 minimal grid, 11 bold poster.
Choose exactly one board from: {BOARDS}.
Avoid these previously used long-tail keywords and near-duplicate topics: {seen_text}
Choose a specific, useful Pinterest search intent with a natural long-tail keyword. You may invent a fresh angle within digital wellbeing, reducing mindless scrolling, phone boundaries, screen time habits, focus-friendly phone settings, app habits, or a 7-day reset.
Do not make medical/mental-health claims, promise outcomes, use fear, imply apps must be deleted, or invent guide features.
Return JSON only with keys: angle (short), keyword (natural long-tail phrase), supporting (2-6 words), headline (max 9 words), board (exact board name), design_id (integer 0-11), title (max 100 chars), description (max 490 chars).
SEO: title and description must naturally include the keyword or close variant, answer the Indian search intent, explain a realistic benefit, and include a gentle CTA. Use up to 3 relevant hashtags; use India-specific hashtags only when genuinely relevant. No price."""
    try:
        response = requests.post(
            endpoint, params={"key": key},
            json={"contents": [{"parts": [{"text": prompt}]}],
                  "generationConfig": {"temperature": 0.8, "responseMimeType": "application/json"}},
            timeout=40,
        )
        response.raise_for_status()
        raw = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        data = json.loads(raw)
        required = ["angle", "keyword", "supporting", "headline", "board", "design_id", "title", "description"]
        missing = [k for k in required if not str(data.get(k, "")).strip()]
        if missing:
            print(f"Gemini response missing required fields: {missing}")
            return None
        data["design_id"] = int(data["design_id"])
        if data["design_id"] not in range(12) or data["board"] not in BOARDS:
            print(f"Gemini response has invalid board/design: board={data['board']!r}, design_id={data['design_id']!r}")
            return None
        if len(data["title"]) > 100 or len(data["description"]) > 490:
            print(f"Gemini response exceeds Pinterest limits: title={len(data['title'])}, description={len(data['description'])}")
            return None
        if data["keyword"].lower() in seen[-80:]:
            print("Gemini response repeated a recent keyword.")
            return None
        if not any(term in (data["keyword"] + " " + data["angle"]).lower()
                   for term in ["phone", "scroll", "screen", "digital", "app", "notification", "focus"]):
            print("Gemini response failed the phone/focus relevance check.")
            return None
        return data
    except requests.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        try:
            detail = exc.response.json().get("error", {}).get("message", "") if exc.response is not None else ""
        except Exception:
            detail = ""
        print(f"Gemini API HTTP error: status={status}; detail={detail[:500]}")
        return None
    except Exception as exc:
        print(f"AI creative director unavailable; using safe rotation ({type(exc).__name__}: {str(exc)[:300]}).")
        return None

def main():
    now = datetime.now(timezone.utc)
    # 03:30, 07:30, 11:30, 15:30 UTC = 09:00, 13:00, 17:00, 21:00 IST.
    slot = min(3, (now.hour // 4))
    day_index = now.timetuple().tm_yday - 1
    seen = recent_history()
    concept = ai_director(day_index, slot, seen)
    if concept:
        angle = concept["angle"]
        keyword = concept["keyword"]
        supporting = concept["supporting"]
        headline = concept["headline"]
        board_name = concept["board"]
        design_id = concept["design_id"]
        title = concept["title"]
        description = concept["description"]
        director = "gemini"
    else:
        angle, keyword, supporting = choose_fallback(day_index, slot, seen)
        headline = angle
        board_name = BOARDS[(day_index * 4 + slot) % len(BOARDS)]
        design_id = (day_index * 4 + slot) % len(DESIGNS)
        title = f"{angle}: A Practical PROVIA Reset"
        description = (
            f"{keyword.capitalize()} — explore a practical 7-day phone habit reset. "
            "PROVIA helps you notice scrolling triggers, redesign everyday habits and set "
            "realistic boundaries without deleting your favourite apps. Includes guided "
            "worksheets, bonus tools and Android/iPhone setting walkthroughs. Explore the guide. "
            "#DigitalDetox #ScreenTime #PhoneHabits"
        )[:490]
        director = "fallback"
    run_no = os.environ.get("GITHUB_RUN_NUMBER", "local")
    repo = os.environ.get("GITHUB_REPOSITORY", "muhammednaslnasl20-lgtm/provia-pin-bot")
    filename = f"provia-{now.strftime('%Y%m%d-%H%M')}-{run_no}.jpg"
    out = Path("pins") / filename
    out.parent.mkdir(parents=True, exist_ok=True)
    make_pin(out, headline, supporting, design_id, keyword)
    pin_tag = re.sub(r"[^a-z0-9]+", "-", keyword.lower()).strip("-")[:48]
    product_url = PRODUCT_BASE + "?" + urlencode({
        "utm_source": "pinterest", "utm_medium": "organic",
        "utm_campaign": "provia_scroll_reset", "utm_content": pin_tag
    })
    payload = {
        "title": title, "description": description, "link": product_url,
        "image_url": f"https://raw.githubusercontent.com/{repo}/main/pins/{filename}",
        "board": board_name, "long_tail_keyword": keyword, "angle": angle,
        "target_market": "India", "audience_language": "English (Indian audience)",
        "design_id": design_id, "design_name": DESIGNS[design_id],
        "creative_director": director, "slot_utc": slot
    }
    Path("pin_payload.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Prepared {filename}; slot={slot + 1}/4; design={DESIGNS[design_id]}; board={board_name}; keyword={keyword}; director={director}")

if __name__ == "__main__":
    main()
