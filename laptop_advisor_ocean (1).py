"""
LapMatch — Ocean Edition (Streamlit)
A working Python prototype: Streamlit UI + a real Python rule-based
AI advisor. The featured carousel is rendered via an isolated HTML/CSS/JS
component (components.v1.html) so its sliding animation isn't limited by
Streamlit's own widget styling.

Run with:
    pip install streamlit
    streamlit run laptop_advisor_ocean.py
Then open the local URL Streamlit prints (usually http://localhost:8501)

NOTE: Streamlit's built-in widgets (sliders, dropdowns, buttons) keep some
of their own default chrome no matter what CSS is injected — that's a
real limitation of the framework, not a bug in this file. The card grid,
carousel, and chat bubbles are custom HTML/CSS so those match the ocean
theme exactly; native controls (expanders, sliders, selects) are themed
as closely as Streamlit allows.
"""

import re
import json
import random
import streamlit as st
import streamlit.components.v1 as components

# ============================================================
# PAGE CONFIG + OCEAN THEME
# ============================================================
st.set_page_config(page_title="LapMatch — Dive Into Your Perfect Laptop", page_icon="🌊", layout="wide")

CUSTOM_CSS = """
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root{
  --abyss:#003135; --deep:#024950; --deep2:#035E67; --surface:#0A4A52; --surface2:#0E5761;
  --border:rgba(175,221,229,0.16); --text:#EAF6FB; --muted:#9FC7CE; --faint:#5E8B92;
  --aqua:#0FA4AF; --seafoam:#AFDDE5; --coral:#964734; --sand:#C97A5C;
}
.stApp{
  background:
    radial-gradient(1100px 550px at 10% -10%, #0A4A52 0%, transparent 55%),
    radial-gradient(900px 500px at 100% 10%, #024950 0%, transparent 55%),
    linear-gradient(180deg, var(--abyss), var(--deep) 40%, var(--deep2));
  color:var(--text); font-family:'Inter',sans-serif;
}
h1,h2,h3{font-family:'Poppins',sans-serif;}
.big-title{font-size:34px; font-weight:800; letter-spacing:-.01em; margin:2px 0 2px;
  background:linear-gradient(90deg,#fff,var(--seafoam)); -webkit-background-clip:text; background-clip:text; color:transparent;}
.sub-title{color:var(--muted); font-size:14.5px; margin-bottom:10px;}
.ticker{background:linear-gradient(90deg,#0c2e40,#0f3a4f,#0c2e40); border:1px solid var(--border); border-radius:10px;
  padding:9px 18px; font-size:12.5px; color:var(--muted); margin-bottom:10px;}
.ticker b{color:var(--seafoam);}
.result-badge{background:var(--surface); border:1px solid var(--border); border-radius:20px; padding:6px 14px;
  display:inline-block; font-size:12.5px; color:var(--muted);}
.result-badge b{color:var(--seafoam);}
.card{background:var(--surface); border:1px solid var(--border); border-radius:16px; padding:12px; margin-bottom:14px;}
.thumb{height:88px; border-radius:12px; display:flex; align-items:center; justify-content:center; margin-bottom:8px; position:relative;}
.thumb .badge{position:absolute; top:6px; left:6px; font-size:9.5px; font-weight:700; background:rgba(7,27,38,.55);
  padding:3px 8px; border-radius:9px; color:var(--seafoam);}
.name{font-weight:700; font-size:14px;} .brandtag{color:var(--faint); font-size:11px; margin-bottom:6px;}
.tagpill{display:inline-block; font-size:9.5px; color:var(--muted); border:1px solid var(--border); padding:2px 7px;
  border-radius:8px; margin:2px 3px 2px 0;}
.specrow{font-size:11.5px; color:var(--muted); border-top:1px dashed var(--border); margin-top:8px; padding-top:8px; line-height:1.7;}
.specrow b{color:var(--text);}
.price{font-size:17px; font-weight:800; color:#fff; font-family:'Poppins',sans-serif;}
.signal{font-size:10.5px; padding:3px 8px; border-radius:8px; display:inline-block; margin-top:6px;}
.signal.drop{background:rgba(126,232,200,.14); color:var(--seafoam);}
.signal.hot{background:rgba(255,140,105,.16); color:var(--coral);}
.signal.stable{background:rgba(143,180,196,.12); color:var(--muted);}
.hint{background:var(--surface); border:1px solid var(--border); border-radius:12px; padding:12px 14px;
  font-size:11.5px; color:var(--muted); line-height:1.6; margin-top:8px;}
.concierge{background:linear-gradient(135deg,var(--surface),var(--surface2)); border:1px solid var(--border); border-radius:14px;
  padding:14px 16px; margin-bottom:6px;}
.concierge .kicker{color:var(--seafoam); font-size:10px; letter-spacing:.13em; font-weight:700;}
.concierge .title{font-size:15px; font-weight:700; margin:3px 0 2px;}
.concierge .sub2{color:var(--faint); font-size:11px;}
div[data-baseweb="tag"]{background-color:var(--surface2) !important; border:1px solid var(--aqua) !important;}
.stButton>button{background:var(--surface); color:var(--text); border:1px solid var(--border); border-radius:18px;}
.stButton>button:hover{border-color:var(--seafoam); color:#fff;}
[data-testid="stChatMessage"]{background:var(--surface); border:1px solid var(--border); border-radius:12px;}
[data-testid="stExpander"]{background:var(--surface); border:1px solid var(--border); border-radius:12px;}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ============================================================
# DATA GENERATION (200 laptops, seeded, realistic budget spread)
# ============================================================
BRAND_SERIES = {
    "Dell": ["XPS", "Inspiron", "Alienware", "Latitude", "Vostro"],
    "HP": ["Pavilion", "Envy", "Omen", "EliteBook", "Spectre"],
    "Lenovo": ["ThinkPad", "Legion", "IdeaPad", "Yoga Slim"],
    "Asus": ["ROG Strix", "Zenbook", "Vivobook", "TUF Gaming"],
    "Acer": ["Predator Helios", "Swift", "Aspire", "Nitro"],
    "Apple": ["MacBook Air", "MacBook Pro"],
    "MSI": ["Stealth", "Katana", "Titan", "Modern"],
    "Razer": ["Blade 14", "Blade 15", "Blade 16"],
    "Samsung": ["Galaxy Book4", "Galaxy Book4 Pro"],
    "LG": ["Gram", "Gram Pro"],
    "Microsoft": ["Surface Laptop", "Surface Laptop Studio"],
    "Gigabyte": ["Aorus", "Aero"],
}
CPU = {
    "Intel": ["Core i5 (13th Gen)", "Core i7 (13th Gen)", "Core i9 (13th Gen)", "Core i5 (14th Gen)", "Core i7 (14th Gen)"],
    "AMD": ["Ryzen 5 7000", "Ryzen 7 7000", "Ryzen 9 7000", "Ryzen 7 8000", "Ryzen 9 8000"],
    "Apple": ["M2", "M3", "M3 Pro", "M3 Max", "M4"],
}
GPUS = [
    {"name": "Integrated Graphics", "tier": 0, "bucket": "Integrated"},
    {"name": "RTX 3050", "tier": 3, "bucket": "RTX 30xx"}, {"name": "RTX 3060", "tier": 3.5, "bucket": "RTX 30xx"},
    {"name": "RTX 3070", "tier": 4, "bucket": "RTX 30xx"}, {"name": "RTX 3080", "tier": 4.5, "bucket": "RTX 30xx"},
    {"name": "RTX 4050", "tier": 4, "bucket": "RTX 40xx"}, {"name": "RTX 4060", "tier": 4.5, "bucket": "RTX 40xx"},
    {"name": "RTX 4070", "tier": 5, "bucket": "RTX 40xx"}, {"name": "RTX 4080", "tier": 5.5, "bucket": "RTX 40xx"},
    {"name": "RTX 4090", "tier": 6, "bucket": "RTX 40xx"},
    {"name": "RTX 5060", "tier": 5, "bucket": "RTX 50xx"}, {"name": "RTX 5070", "tier": 5.5, "bucket": "RTX 50xx"},
    {"name": "RTX 5080", "tier": 6, "bucket": "RTX 50xx"},
]
APPLE_GPU = {"name": "Apple GPU (Integrated)", "tier": 2, "bucket": "Apple GPU"}
PURPOSE_ORDER = ["Gaming", "Coding", "AI Training", "Business", "Design", "Editing"]
PURPOSE_ICON = {"Gaming": "🎮", "Coding": "💻", "AI Training": "🧠", "Business": "💼", "Design": "🎨", "Editing": "🎬"}
TAGLINES = {
    "Gaming": "Engineered for uncompromising frame rates.",
    "Coding": "Clean, capable, built for long sessions.",
    "AI Training": "Serious compute for serious models.",
    "Business": "Boardroom-ready, all-day battery.",
    "Design": "Colour-accurate power for creative work.",
    "Editing": "Timeline-smooth performance, wherever you cut.",
}
PURPOSE_GRADIENT = {
    "Gaming": ("#3A2A63", "#8B6FE0"), "AI Training": ("#152A52", "#5B7FE0"),
    "Design": ("#2A3A52", "#7ED6C9"), "Editing": ("#2E3A22", "#9BC97A"),
    "Business": ("#12324A", "#4F8FBF"), "Coding": ("#0E3A46", "#4FD1C5"),
}
PURPOSE_KEYWORDS = {
    "gaming": "Gaming", "game": "Gaming", "coding": "Coding", "programming": "Coding", "developer": "Coding",
    "ai training": "AI Training", "machine learning": "AI Training", "ml": "AI Training", "ai": "AI Training",
    "business": "Business", "office": "Business", "design": "Design",
    "editing": "Editing", "video": "Editing", "photo": "Design",
}


def fmt_inr(n):
    s = str(int(round(n)))
    if len(s) <= 3:
        return "₹" + s
    last3, rest = s[-3:], s[:-3]
    parts = []
    while len(rest) > 2:
        parts.insert(0, rest[-2:])
        rest = rest[:-2]
    if rest:
        parts.insert(0, rest)
    return "₹" + ",".join(parts + [last3])


def battery_bucket(h):
    return "<4 hrs" if h < 4 else "4–7 hrs" if h < 7 else "7–10 hrs" if h < 10 else "10+ hrs"


def weight_bucket(w):
    return "<1.5kg" if w < 1.5 else "1.5–2kg" if w < 2 else "2–2.5kg" if w < 2.5 else "2.5kg+"


def cpu_tier_label(cpu):
    if re.search(r"i9|Ryzen 9|Max", cpu):
        return "Flagship (i9 / Ryzen 9 / Max)"
    if re.search(r"i7|Ryzen 7|Pro", cpu):
        return "High (i7 / Ryzen 7 / Pro)"
    return "Mid (i5 / Ryzen 5 / base)"


@st.cache_data
def generate_laptops(n=200, seed=20260812):
    rng = random.Random(seed)
    laptops = []
    for i in range(n):
        brand = rng.choice(list(BRAND_SERIES.keys()))
        series = rng.choice(BRAND_SERIES[brand])
        cpu_brand = "Apple" if brand == "Apple" else rng.choice(["Intel", "AMD"])
        cpu = rng.choice(CPU[cpu_brand])
        gpu = APPLE_GPU if brand == "Apple" else rng.choice(GPUS)
        ram = rng.choice([8, 16, 16, 32, 32, 64])
        storage_type = "SSD" if rng.random() < 0.85 else "HDD"
        storage_gb = rng.choice([256, 512, 512, 1024, 1024, 2048])
        screen_size = rng.choice([13, 14, 14, 15, 15, 16])
        refresh_hz = rng.choice([120, 144, 165, 240]) if gpu["tier"] >= 4 else rng.choice([60, 60, 90, 120])
        weight_kg = round(1.05 + rng.random() * 2.05, 2)
        battery_hours = rng.randint(3, 16)
        os_ = "macOS" if brand == "Apple" else ("ChromeOS" if rng.random() < 0.06 else "Windows 11")
        rating = round(3.5 + rng.random() * 1.5, 1)

        # recalibrated so realistic budget queries ("gaming under 90000" etc.) return real matches
        price = 20000
        price += 5000 if cpu_brand == "Apple" else (-1000 if cpu_brand == "AMD" else 0)
        price += 24000 if re.search(r"i9|Ryzen 9|Max", cpu) else (12000 if re.search(r"i7|Ryzen 7|Pro", cpu) else 4000)
        price += gpu["tier"] * 7000
        price += ram * 550
        price += storage_gb * 6 + (2000 if storage_type == "SSD" else 0)
        price += (screen_size - 13) * 1500
        price += 3000 if refresh_hz >= 120 else 0
        price += 8000 if brand in ("Apple", "Razer", "MSI") else 0
        price += rng.randint(-2500, 4000)
        price = max(25999, round(price / 499) * 499)

        purposes = []
        if gpu["tier"] >= 3.5 and refresh_hz >= 120:
            purposes.append("Gaming")
        if ram >= 32 and gpu["tier"] >= 4.5:
            purposes.append("AI Training")
        if screen_size >= 14 and ram >= 16 and gpu["tier"] >= 2:
            purposes.append("Design")
        if screen_size >= 14 and ram >= 16 and battery_hours >= 6:
            purposes.append("Editing")
        if weight_kg < 1.8 and battery_hours >= 8:
            purposes.append("Business")
        if not purposes or ram >= 16:
            purposes.append("Coding")
        purposes = list(dict.fromkeys(purposes))
        primary = purposes[0]
        seed10 = (i * 17) % 10
        if seed10 < 3:
            sig_icon, sig_cls, sig_text = "📉", "drop", f"Easing ~{5+seed10}% in {2+(seed10 % 3)}w"
        elif seed10 < 5:
            sig_icon, sig_cls, sig_text = "🔥", "hot", "Recently discounted"
        else:
            sig_icon, sig_cls, sig_text = "📈", "stable", "Price stable"

        laptops.append({
            "id": i, "name": f"{brand} {series} {rng.randint(13, 16)}", "brand": brand,
            "cpu_brand": cpu_brand, "cpu": cpu, "cpu_short": cpu.split(" (")[0], "cpu_tier": cpu_tier_label(cpu),
            "gpu": gpu["name"], "gpu_bucket": gpu["bucket"], "gpu_tier": gpu["tier"], "ram": ram,
            "storage_type": storage_type, "storage_gb": storage_gb,
            "storage_label": (f"{storage_gb//1024}TB" if storage_gb >= 1024 else f"{storage_gb}GB"),
            "screen_size": screen_size, "refresh_hz": refresh_hz, "refresh_bucket": ("120Hz+" if refresh_hz >= 120 else "60Hz"),
            "weight_kg": weight_kg, "weight_bucket": weight_bucket(weight_kg),
            "battery_hours": battery_hours, "battery_bucket": battery_bucket(battery_hours),
            "os": os_, "rating": rating, "price": price, "price_fmt": fmt_inr(price),
            "purposes": purposes, "primary_purpose": primary,
            "tagline": TAGLINES.get(primary, "Precision-built for your workflow."),
            "gradient": list(PURPOSE_GRADIENT.get(primary, PURPOSE_GRADIENT["Coding"])),
            "icon": PURPOSE_ICON.get(primary, "💻"),
            "signal_icon": sig_icon, "signal_cls": sig_cls, "signal_text": sig_text,
        })
    return laptops


LAPTOPS = generate_laptops()
PRICE_MIN = min(l["price"] for l in LAPTOPS)
PRICE_MAX = max(l["price"] for l in LAPTOPS)

# ============================================================
# SESSION STATE
# ============================================================
DEFAULTS = {
    "f_purpose": [], "f_price": (PRICE_MIN, PRICE_MAX), "f_cpubrand": [], "f_cputier": [],
    "f_gpu": [], "f_ram": [], "f_battery": [], "f_storagetype": [], "f_storagecap": [],
    "f_size": [], "f_refresh": [], "f_weight": [], "f_brand": [], "f_os": [], "f_rating": 0.0,
    "f_search": "", "visible_count": 12, "chat_history": [
        {"role": "assistant", "content": "Welcome aboard! Tell me what you need a laptop for and your budget — "
                                          "e.g. \"gaming laptop under 90000\" or \"business laptop, light, long battery\"."}
    ],
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v


def normalize_num(num_str):
    n = int(num_str)
    return n * 1000 if n < 1000 else n


def filter_laptops():
    lo, hi = st.session_state["f_price"]
    out = []
    for l in LAPTOPS:
        if st.session_state["f_purpose"] and not set(l["purposes"]) & set(st.session_state["f_purpose"]):
            continue
        if not (lo <= l["price"] <= hi):
            continue
        if st.session_state["f_cpubrand"] and l["cpu_brand"] not in st.session_state["f_cpubrand"]:
            continue
        if st.session_state["f_cputier"] and l["cpu_tier"] not in st.session_state["f_cputier"]:
            continue
        if st.session_state["f_gpu"] and l["gpu_bucket"] not in st.session_state["f_gpu"]:
            continue
        if st.session_state["f_ram"] and l["ram"] not in st.session_state["f_ram"]:
            continue
        if st.session_state["f_battery"] and l["battery_bucket"] not in st.session_state["f_battery"]:
            continue
        if st.session_state["f_storagetype"] and l["storage_type"] not in st.session_state["f_storagetype"]:
            continue
        if st.session_state["f_storagecap"] and l["storage_gb"] not in st.session_state["f_storagecap"]:
            continue
        if st.session_state["f_size"] and l["screen_size"] not in st.session_state["f_size"]:
            continue
        if st.session_state["f_refresh"] and l["refresh_bucket"] not in st.session_state["f_refresh"]:
            continue
        if st.session_state["f_weight"] and l["weight_bucket"] not in st.session_state["f_weight"]:
            continue
        if st.session_state["f_brand"] and l["brand"] not in st.session_state["f_brand"]:
            continue
        if st.session_state["f_os"] and l["os"] not in st.session_state["f_os"]:
            continue
        if l["rating"] < st.session_state["f_rating"]:
            continue
        if st.session_state["f_search"]:
            hay = f"{l['name']} {l['brand']} {l['cpu']} {l['gpu']}".lower()
            if st.session_state["f_search"].lower() not in hay:
                continue
        out.append(l)
    return out


def bot_reply(raw):
    m = raw.lower()
    found_purposes = set()
    for k, v in PURPOSE_KEYWORDS.items():
        if k in m:
            found_purposes.add(v)

    lo = hi = None
    between = re.search(r"(\d+)\s*k?\s*(?:-|to|and)\s*(\d+)\s*k?", m)
    under = re.search(r"under\s*₹?\s*(\d+)\s*k?", m)
    above = re.search(r"above\s*₹?\s*(\d+)\s*k?", m)
    if between:
        lo, hi = normalize_num(between.group(1)), normalize_num(between.group(2))
    elif under:
        hi = normalize_num(under.group(1))
    elif above:
        lo = normalize_num(above.group(1))

    if found_purposes:
        st.session_state["f_purpose"] = list(found_purposes)
    cur_lo, cur_hi = st.session_state["f_price"]
    new_lo = max(PRICE_MIN, lo) if lo is not None else cur_lo
    new_hi = min(PRICE_MAX, hi) if hi is not None else cur_hi
    st.session_state["f_price"] = (new_lo, new_hi)
    st.session_state["visible_count"] = 12

    results = filter_laptops()
    results = sorted(results, key=lambda l: -l["rating"])[:3]
    if not results:
        return ("I couldn't find a match for that — try a wider budget or a different purpose "
                "(gaming, coding, AI training, business, design, editing).")

    reply = f"Filtered to {', '.join(found_purposes)}" if found_purposes else "Here are top-rated matches"
    reply += f" within {fmt_inr(new_lo)}–{fmt_inr(new_hi)}:\n" if (lo or hi) else ":\n"
    for l in results:
        reply += f"• {l['name']} — {l['price_fmt']} · {l['ram']}GB RAM · {l['gpu']} · ★{l['rating']}\n"
    reply += f"\n({len(filter_laptops())} total matches — filters above have been updated too.)"
    return reply


def reset_all():
    for k, v in DEFAULTS.items():
        if k != "chat_history":
            st.session_state[k] = v


def laptop_thumb_html(l, size=98):
    """Illustrated 'glowing abstract screen' graphic — same visual language as aesthetic
    laptop stock photography, but drawn (not hotlinked), so there's no brand-logo risk
    and no dependency on external image hosting during a live demo."""
    gid = f"g{l['id']}"
    bid = f"b{l['id']}"
    return f"""<div class="thumb" style="height:{size}px; background:radial-gradient(130px 100px at 30% 25%, #0FA4AF22, transparent), radial-gradient(110px 90px at 75% 70%, #96473422, transparent), #062F35">
      <span class="badge">{l['primary_purpose']}</span>
      <svg viewBox="0 0 120 82" style="width:64%;" fill="none">
        <defs>
          <linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#0FA4AF"/>
            <stop offset="55%" stop-color="#AFDDE5"/>
            <stop offset="100%" stop-color="#964734"/>
          </linearGradient>
          <filter id="{bid}" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="3.2"/>
          </filter>
        </defs>
        <rect x="14" y="6" width="92" height="54" rx="6" stroke="#AFDDE5" stroke-width="2.5"/>
        <rect x="19" y="11" width="82" height="44" rx="3" fill="url(#{gid})" opacity="0.42"/>
        <ellipse cx="45" cy="26" rx="20" ry="12" fill="#0FA4AF" opacity="0.5" filter="url(#{bid})"/>
        <ellipse cx="78" cy="40" rx="16" ry="10" fill="#964734" opacity="0.45" filter="url(#{bid})"/>
        <path d="M2 73 L118 73 L106 81 L14 81 Z" stroke="#AFDDE5" stroke-width="2.5" stroke-linejoin="round"/>
      </svg>
    </div>"""


# ============================================================
# HEADER
# ============================================================
filtered_preview = filter_laptops()
st.markdown('<div class="big-title">🌊 LapMatch — Find Your Perfect Match</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Dive in — 200 laptops, live-filtered, plus an AI concierge that actually understands what you need.</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="ticker">⚡ <b>Flash Sale</b> — up to 22% off select RTX 4060 gaming laptops &nbsp;·&nbsp; '
    '🎓 <b>Student Offer</b> — extra 5% off Business &amp; Coding picks &nbsp;·&nbsp; '
    '📉 <b>Price Watch</b> — 34 models predicted to ease in 14 days</div>', unsafe_allow_html=True)
st.markdown(f'<div class="result-badge">Showing <b>{min(st.session_state["visible_count"], len(filtered_preview))}</b> '
            f'of <b>{len(filtered_preview)}</b> laptops (out of 200 total)</div>', unsafe_allow_html=True)

# ============================================================
# FEATURED CAROUSEL — isolated HTML/JS component for true sliding
# ============================================================
featured = []
for p in PURPOSE_ORDER:
    pool = [l for l in LAPTOPS if p in l["purposes"]]
    if pool:
        featured.append(max(pool, key=lambda l: l["rating"]))

slides_html = ""
dots_html = ""
for idx, l in enumerate(featured):
    c1, c2 = l["gradient"]
    slides_html += f"""
    <div class="car-slide">
      <div class="car-info">
        <div class="car-eyebrow">{l['primary_purpose'].upper()} · TOP RATED</div>
        <h3>{l['name']}</h3><p>{l['tagline']}</p>
        <div class="car-specs">
          <span>⚙ {l['cpu_short']}</span><span>🎮 {l['gpu']}</span><span>🧬 {l['ram']}GB RAM</span>
          <span>🔋 {l['battery_hours']}h</span><span>★ {l['rating']}</span>
        </div>
        <div class="car-price">{l['price_fmt']}</div>
      </div>
      <div class="car-visual" style="background:radial-gradient(160px 120px at 50% 40%, #0FA4AF22, transparent)">
        <svg viewBox="0 0 120 82" style="width:80%;" fill="none">
          <defs>
            <linearGradient id="cg{idx}" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="#0FA4AF"/><stop offset="55%" stop-color="#AFDDE5"/><stop offset="100%" stop-color="#964734"/>
            </linearGradient>
            <filter id="cb{idx}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3.5"/></filter>
          </defs>
          <rect x="12" y="5" width="96" height="56" rx="6" stroke="#AFDDE5" stroke-width="2.5"/>
          <rect x="17" y="10" width="86" height="46" rx="3" fill="url(#cg{idx})" opacity="0.45"/>
          <ellipse cx="45" cy="28" rx="22" ry="13" fill="#0FA4AF" opacity="0.5" filter="url(#cb{idx})"/>
          <ellipse cx="82" cy="42" rx="18" ry="11" fill="#964734" opacity="0.45" filter="url(#cb{idx})"/>
          <path d="M0 75 L120 75 L107 81 L13 81 Z" stroke="#AFDDE5" stroke-width="2.5" stroke-linejoin="round"/>
        </svg>
      </div>
    </div>"""
    dots_html += f'<button class="car-dot{" active" if idx == 0 else ""}" onclick="carGoTo({idx})"></button>'

carousel_component = f"""
<html><head><style>
*{{box-sizing:border-box; margin:0; padding:0;}}
body{{font-family:'Inter',sans-serif; background:transparent;}}
:root{{ --surface:#123246; --surface2:#173F55; --border:rgba(234,246,251,0.12); --text:#EAF6FB;
  --muted:#9FC7CE; --seafoam:#AFDDE5; }}
.carousel{{position:relative; border-radius:20px; overflow:hidden; border:1px solid var(--border);
  background:linear-gradient(135deg,var(--surface),var(--surface2)); color:var(--text);}}
.car-track{{display:flex; transition:transform .55s cubic-bezier(.65,0,.35,1);}}
.car-slide{{flex:0 0 100%; display:grid; grid-template-columns:1fr 1fr; align-items:center; gap:20px; padding:26px 32px; min-height:190px;}}
.car-eyebrow{{color:var(--seafoam); font-size:11px; letter-spacing:.12em; font-weight:700; margin-bottom:6px;}}
.car-info h3{{font-size:22px; margin:0 0 6px; font-weight:800; font-family:'Poppins',sans-serif;}}
.car-info p{{color:var(--muted); font-size:13px; margin:0 0 12px;}}
.car-specs{{display:flex; flex-wrap:wrap; gap:8px; margin-bottom:12px;}}
.car-specs span{{background:rgba(255,255,255,.06); border:1px solid var(--border); padding:5px 11px; border-radius:10px; font-size:11.5px;}}
.car-price{{font-size:21px; font-weight:800; color:#fff; font-family:'Poppins',sans-serif;}}
.car-visual{{display:flex; align-items:center; justify-content:center; height:150px;}}
.car-nav{{position:absolute; top:50%; transform:translateY(-50%); width:36px; height:36px; border-radius:50%;
  background:rgba(7,27,38,.6); border:1px solid var(--border); color:#fff; font-size:17px; cursor:pointer;}}
.car-nav.prev{{left:12px;}} .car-nav.next{{right:12px;}}
.car-dots{{display:flex; justify-content:center; gap:7px; margin-top:10px;}}
.car-dot{{width:7px; height:7px; border-radius:50%; background:var(--border); border:none; cursor:pointer;}}
.car-dot.active{{background:var(--seafoam); width:20px; border-radius:5px; transition:.3s;}}
@media(max-width:700px){{ .car-slide{{grid-template-columns:1fr;}} }}
</style></head>
<body>
<div class="carousel">
  <button class="car-nav prev" onclick="nav(-1)">‹</button>
  <div class="car-track" id="track">{slides_html}</div>
  <button class="car-nav next" onclick="nav(1)">›</button>
</div>
<div class="car-dots" id="dots">{dots_html}</div>
<script>
let idx = 0; const total = {len(featured)};
function update(){{ document.getElementById('track').style.transform = 'translateX(-' + (idx*100) + '%)';
  document.querySelectorAll('.car-dot').forEach((d,i)=>d.classList.toggle('active', i===idx)); }}
function nav(dir){{ idx=(idx+dir+total)%total; update(); restart(); }}
function carGoTo(i){{ idx=i; update(); restart(); }}
let timer = setInterval(()=>nav(1), 4200);
function restart(){{ clearInterval(timer); timer=setInterval(()=>nav(1), 4200); }}
</script>
</body></html>
"""
st.markdown("#### 🌊 Featured This Week")
components.html(carousel_component, height=270, scrolling=False)

# ============================================================
# FILTER BAR
# ============================================================
row1 = st.columns([2.2, 2, 1.5, 1.5, 1.5, 1.5, 1.5, 1])
with row1[0]:
    st.session_state["f_purpose"] = st.multiselect("Purpose", PURPOSE_ORDER, default=st.session_state["f_purpose"])
with row1[1]:
    st.session_state["f_price"] = st.slider("Price range (₹)", PRICE_MIN, PRICE_MAX, st.session_state["f_price"], step=500)
with row1[2]:
    with st.expander("⚙ Hardware"):
        st.session_state["f_cpubrand"] = st.multiselect("CPU brand", ["Intel", "AMD", "Apple"], default=st.session_state["f_cpubrand"])
        st.session_state["f_cputier"] = st.multiselect(
            "CPU tier", ["Mid (i5 / Ryzen 5 / base)", "High (i7 / Ryzen 7 / Pro)", "Flagship (i9 / Ryzen 9 / Max)"],
            default=st.session_state["f_cputier"])
        st.session_state["f_gpu"] = st.multiselect("GPU", ["Integrated", "Apple GPU", "RTX 30xx", "RTX 40xx", "RTX 50xx"], default=st.session_state["f_gpu"])
        st.session_state["f_ram"] = st.multiselect("RAM (GB)", [8, 16, 32, 64], default=st.session_state["f_ram"])
with row1[3]:
    with st.expander("🔋 Battery"):
        st.session_state["f_battery"] = st.multiselect("Battery life", ["<4 hrs", "4–7 hrs", "7–10 hrs", "10+ hrs"], default=st.session_state["f_battery"])
with row1[4]:
    with st.expander("💾 Storage"):
        st.session_state["f_storagetype"] = st.multiselect("Type", ["SSD", "HDD"], default=st.session_state["f_storagetype"])
        st.session_state["f_storagecap"] = st.multiselect("Capacity (GB)", [256, 512, 1024, 2048], default=st.session_state["f_storagecap"])
with row1[5]:
    with st.expander("🖥 Display & Weight"):
        st.session_state["f_size"] = st.multiselect("Screen size (in)", [13, 14, 15, 16], default=st.session_state["f_size"])
        st.session_state["f_refresh"] = st.multiselect("Refresh rate", ["60Hz", "120Hz+"], default=st.session_state["f_refresh"])
        st.session_state["f_weight"] = st.multiselect("Weight", ["<1.5kg", "1.5–2kg", "2–2.5kg", "2.5kg+"], default=st.session_state["f_weight"])
with row1[6]:
    with st.expander("➕ More"):
        st.session_state["f_brand"] = st.multiselect("Brand", list(BRAND_SERIES.keys()), default=st.session_state["f_brand"])
        st.session_state["f_os"] = st.multiselect("OS", ["Windows 11", "macOS", "ChromeOS"], default=st.session_state["f_os"])
        st.session_state["f_rating"] = st.select_slider("Minimum rating", options=[0.0, 4.0, 4.3, 4.6], value=st.session_state["f_rating"])
with row1[7]:
    st.write("")
    if st.button("Clear ✕"):
        reset_all()
        st.rerun()

filtered = filter_laptops()

# ============================================================
# MAIN LAYOUT
# ============================================================
main_col, side_col = st.columns([3, 1.1])

with main_col:
    sort_mode = st.selectbox("Sort by", ["Relevance", "Price: Low to High", "Price: High to Low", "Rating: High to Low"], label_visibility="collapsed")
    if sort_mode == "Price: Low to High":
        filtered = sorted(filtered, key=lambda l: l["price"])
    elif sort_mode == "Price: High to Low":
        filtered = sorted(filtered, key=lambda l: -l["price"])
    elif sort_mode == "Rating: High to Low":
        filtered = sorted(filtered, key=lambda l: -l["rating"])

    if not filtered:
        st.info("No laptops match your filters. Try widening the price range or clearing a filter.")
    else:
        visible = filtered[: st.session_state["visible_count"]]
        cols = st.columns(4)
        for idx, l in enumerate(visible):
            with cols[idx % 4]:
                st.markdown(f"""
                <div class="card">
                  {laptop_thumb_html(l)}
                  <div class="name">{l['name']}</div>
                  <div class="brandtag">{l['brand']} · {l['os']}</div>
                  <div>{''.join(f'<span class="tagpill">{p}</span>' for p in l['purposes'])}</div>
                  <div class="specrow">
                    CPU: <b>{l['cpu_short']}</b><br>
                    GPU: <b>{l['gpu']}</b> &nbsp; RAM: <b>{l['ram']}GB</b><br>
                    Storage: <b>{l['storage_label']} {l['storage_type']}</b><br>
                    Battery: <b>{l['battery_hours']}h</b> &nbsp; Weight: <b>{l['weight_kg']}kg</b><br>
                    Display: <b>{l['screen_size']}" {l['refresh_hz']}Hz</b> &nbsp; ★ {l['rating']}
                  </div>
                  <div class="price">{l['price_fmt']}</div>
                  <div class="signal {l['signal_cls']}">{l['signal_icon']} {l['signal_text']}</div>
                </div>
                """, unsafe_allow_html=True)

        if st.session_state["visible_count"] < len(filtered):
            if st.button("Load 12 more"):
                st.session_state["visible_count"] += 12
                st.rerun()

with side_col:
    st.session_state["f_search"] = st.text_input("🔍 Search model, brand, CPU, GPU…", value=st.session_state["f_search"])

    st.markdown("""
    <div class="concierge">
      <div class="kicker">AI CONCIERGE</div>
      <div class="title">Dedicated Advisor on Standby</div>
      <div class="sub2">Describe your use-case and budget — get a ranked shortlist instantly.</div>
    </div>
    """, unsafe_allow_html=True)

    chat_box = st.container(height=340)
    with chat_box:
        for msg in st.session_state["chat_history"]:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])

    user_msg = st.chat_input("e.g. business laptop under 60000…")
    if user_msg:
        st.session_state["chat_history"].append({"role": "user", "content": user_msg})
        reply = bot_reply(user_msg)
        st.session_state["chat_history"].append({"role": "assistant", "content": reply})
        st.rerun()

    st.markdown(
        '<div class="hint">The concierge is real Python: it parses purpose + budget keywords server-side and '
        'applies the exact same filters as the bar above, then ranks matches by rating.</div>',
        unsafe_allow_html=True,
    )
