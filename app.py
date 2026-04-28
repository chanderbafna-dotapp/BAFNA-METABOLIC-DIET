import streamlit as st
import anthropic
import base64
import io
import os
import json
import pdfplumber
from PIL import Image
from datetime import datetime

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config
# ── Simple Password Gate ──────────────────────────────────────────────────────
def check_password():
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if st.session_state.authenticated:
        return True

    st.markdown("""
    <div style="max-width:400px; margin:4rem auto; text-align:center;">
        <h2 style="font-family:'Playfair Display',serif; color:#006D77;">
            🏥 Bafna Metabolic Centre
        </h2>
        <p style="color:#636e72;">Staff access only</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        pwd = st.text_input("Clinic password", type="password",
                            label_visibility="collapsed",
                            placeholder="Enter clinic password")
        if st.button("Enter", use_container_width=True):
            if pwd == st.secrets.get("CLINIC_PASSWORD", ""):
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("Incorrect password")
    return False

if not check_password():
    st.stop()(
    page_title="Bafna Metabolic Centre",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── API Key (from environment variable — never hardcode) ──────────────────────
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

# ── NIN Guidelines (loaded once at startup) ───────────────────────────────────
@st.cache_data
def load_nin_guidelines():
    """Load NIN carbohydrate guidelines from PDF at startup."""
    nin_text = ""
    pdf_paths = [
        "NIN Guidelines/healthy eating diet.pdf",
        "NIN Guidelines/NIN Guidelines.pdf",
    ]
    for path in pdf_paths:
        if os.path.exists(path):
            try:
                with pdfplumber.open(path) as pdf:
                    pages = []
                    for page in pdf.pages:
                        txt = page.extract_text()
                        if txt and txt.strip():
                            pages.append(txt)
                    nin_text += f"\n\n=== {path} ===\n" + "\n".join(pages)
            except Exception:
                pass
    return nin_text[:18000]  # Keep to reasonable token size

NIN_TEXT = load_nin_guidelines()

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=Inter:wght@300;400;500;600&display=swap');

:root {
    --teal: #006D77;
    --teal-light: #83C5BE;
    --cream: #FEFAE0;
    --warm: #E29578;
    --dark: #1a1a2e;
    --text: #2d3436;
    --muted: #636e72;
    --border: #dfe6e9;
    --success: #00b894;
    --warning: #fdcb6e;
    --danger: #e17055;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Header */
.main-header {
    background: linear-gradient(135deg, #006D77 0%, #1B4332 100%);
    padding: 2rem 2.5rem;
    border-radius: 16px;
    margin-bottom: 1.5rem;
    color: white;
    display: flex;
    align-items: center;
    gap: 1.5rem;
}
.main-header h1 {
    font-family: 'Playfair Display', serif;
    font-size: 2rem;
    font-weight: 700;
    margin: 0;
    letter-spacing: -0.5px;
}
.main-header p {
    font-size: 0.85rem;
    opacity: 0.8;
    margin: 0.25rem 0 0;
    font-weight: 300;
    letter-spacing: 1px;
    text-transform: uppercase;
}

/* Section headers */
.section-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.1rem;
    color: var(--teal);
    font-weight: 600;
    margin: 1.2rem 0 0.6rem;
    padding-bottom: 0.4rem;
    border-bottom: 2px solid var(--teal-light);
}

/* Metric cards */
.metric-card {
    background: white;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    text-align: center;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}
.metric-card .value {
    font-size: 1.6rem;
    font-weight: 700;
    color: var(--teal);
    font-family: 'Playfair Display', serif;
    line-height: 1.1;
}
.metric-card .label {
    font-size: 0.72rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin-top: 0.2rem;
}
.metric-card .sub {
    font-size: 0.75rem;
    color: var(--muted);
    margin-top: 0.1rem;
}
.metric-gap { color: var(--danger) !important; }
.metric-ok  { color: var(--success) !important; }

/* Tab styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    background: #f8f9fa;
    padding: 6px;
    border-radius: 12px;
    border: 1px solid var(--border);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    padding: 0.5rem 1rem !important;
    color: var(--muted) !important;
}
.stTabs [aria-selected="true"] {
    background: var(--teal) !important;
    color: white !important;
}

/* Generate button */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #006D77, #1B4332) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    padding: 0.8rem 2rem !important;
    height: 3rem !important;
    letter-spacing: 0.3px !important;
    box-shadow: 0 4px 15px rgba(0,109,119,0.3) !important;
    transition: all 0.2s !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(0,109,119,0.4) !important;
}

/* Print output area */
.plan-output {
    background: white;
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 0;
    overflow: hidden;
    box-shadow: 0 4px 24px rgba(0,0,0,0.08);
}

/* Comorbidity tags */
.comorbidity-tag {
    display: inline-block;
    background: #e8f5e9;
    color: #2e7d32;
    border: 1px solid #a5d6a7;
    border-radius: 20px;
    padding: 2px 10px;
    font-size: 0.75rem;
    font-weight: 500;
    margin: 2px;
}

/* Print styles */
@media print {
    .stApp header, .stApp footer, .stSidebar,
    .stTabs, .stButton, .element-container:not(.plan-printable) { display: none !important; }
    .plan-printable { display: block !important; }
    body { background: white !important; }
}
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <div style="font-size:3rem;">🏥</div>
    <div>
        <h1>Bafna Metabolic Centre</h1>
        <p>Empathy-Driven Clinical Nutrition &amp; Metabolic Management</p>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Clinical Math Helpers ─────────────────────────────────────────────────────
def calc_ibw(gender, height_cm):
    h = height_cm / 2.54
    return max((50 + 2.3 * (h - 60)) if gender == "Male" else (45.5 + 2.3 * (h - 60)), 10.0)

def calc_bmr(gender, weight_kg, height_cm, age):
    if gender == "Male":
        return 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    return 10 * weight_kg + 6.25 * height_cm - 5 * age - 161

ACTIVITY_MUL = {
    "Sedentary (desk job, no exercise)": 1.2,
    "Lightly Active (1–3 days/week)": 1.375,
    "Moderately Active (3–5 days/week)": 1.55,
    "Very Active (6–7 days/week)": 1.725,
    "Extra Active (physical job + hard exercise)": 1.9,
}

# ── Nutritional Data ──────────────────────────────────────────────────────────
FRUIT_DATA = {
    "1 Medium Mango (~200g)":       {"kcal":130,"carbs":34,"fiber":3.0,"gi":"High"},
    "1 Medium Banana (~120g)":      {"kcal":107,"carbs":27,"fiber":3.1,"gi":"High"},
    "1 Katori Grapes (~100g)":      {"kcal": 67,"carbs":17,"fiber":0.9,"gi":"High"},
    "1 Slice Watermelon (~300g)":   {"kcal": 90,"carbs":22,"fiber":1.2,"gi":"High"},
    "1 Cup Chickoo/Sapota (~100g)": {"kcal": 83,"carbs":20,"fiber":5.3,"gi":"High"},
    "1 Slice Pineapple (~100g)":    {"kcal": 50,"carbs":13,"fiber":1.4,"gi":"High"},
    "10 Lychees (~100g)":           {"kcal": 66,"carbs":17,"fiber":1.3,"gi":"High"},
    "1 Medium Apple (~150g)":       {"kcal": 78,"carbs":21,"fiber":3.6,"gi":"Low"},
    "1 Medium Guava (~100g)":       {"kcal": 68,"carbs":14,"fiber":5.4,"gi":"Low"},
    "1 Medium Papaya (~150g)":      {"kcal": 60,"carbs":15,"fiber":2.3,"gi":"Low"},
    "1 Medium Pear (~170g)":        {"kcal":101,"carbs":27,"fiber":5.5,"gi":"Low"},
    "1 Medium Orange (~130g)":      {"kcal": 62,"carbs":15,"fiber":3.1,"gi":"Low"},
    "½ Cup Pomegranate (~87g)":     {"kcal": 72,"carbs":16,"fiber":3.5,"gi":"Low"},
    "1 Cup Strawberries (~150g)":   {"kcal": 48,"carbs":11,"fiber":3.0,"gi":"Low"},
    "1 Medium Sweet Lime (~130g)":  {"kcal": 43,"carbs":11,"fiber":2.8,"gi":"Low"},
}
HIGH_GI = [k for k,v in FRUIT_DATA.items() if v["gi"]=="High"]
LOW_GI  = [k for k,v in FRUIT_DATA.items() if v["gi"]=="Low"]

OAD_CLASSES = {
    "Biguanide (Metformin)": ["Metformin 500mg","Metformin 850mg","Metformin 1000mg","Metformin SR 500mg"],
    "Sulfonylurea": ["Glimepiride 1mg","Glimepiride 2mg","Glimepiride 4mg","Gliclazide 30mg MR","Gliclazide 60mg MR","Glipizide 5mg"],
    "DPP-4 Inhibitor": ["Sitagliptin 50mg","Sitagliptin 100mg","Vildagliptin 50mg","Teneligliptin 20mg","Alogliptin 25mg"],
    "SGLT-2 Inhibitor": ["Empagliflozin 10mg","Empagliflozin 25mg","Dapagliflozin 10mg","Canagliflozin 100mg","Canagliflozin 300mg"],
    "Thiazolidinedione": ["Pioglitazone 15mg","Pioglitazone 30mg"],
    "Alpha-glucosidase Inhibitor": ["Acarbose 25mg","Acarbose 50mg","Acarbose 100mg"],
}
INSULIN_PATTERNS = [
    "Basal-Bolus (Multiple Daily Injections)",
    "Twice Daily Conventional (30/70 Pre-mix)",
    "Twice Daily Analog Premix (NovoMix/Humalog Mix)",
    "Once Daily Basal U100 (Glargine/Detemir)",
    "Once Daily Basal U300 (Toujeo/Tresiba)",
    "Once Daily Co-formulation (IDegAsp — Ryzodeg)",
]
GLP1_PATTERNS = [
    "Daily Injectable (Liraglutide — Victoza)",
    "Daily Oral (Semaglutide — Rybelsus)",
    "Once Weekly Injectable (Semaglutide — Ozempic)",
    "Once Weekly Injectable (Dulaglutide — Trulicity)",
]
COMORBIDITIES = [
    "Hypertension (HTN)", "Dyslipidemia / High Cholesterol", "Chronic Kidney Disease (CKD)",
    "Non-Alcoholic Fatty Liver (NAFLD)", "Hypothyroidism", "Hyperuricemia / Gout",
    "Coronary Artery Disease (CAD)", "PCOS", "Obesity (BMI > 30)", "Peripheral Neuropathy",
    "Diabetic Nephropathy", "Retinopathy", "Osteoporosis", "Anaemia",
]

def image_to_b64(f):
    ext = f.name.rsplit(".",1)[-1].lower()
    mt = "image/jpeg" if ext in ("jpg","jpeg") else "image/png"
    return mt, base64.standard_b64encode(f.read()).decode("utf-8")

def extract_pdf(f):
    text = ""
    try:
        with pdfplumber.open(f) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    text += t + "\n"
    except Exception:
        pass
    return text

# ════════════════════════════════════════════════════════════════════════════════
# TABS
# ════════════════════════════════════════════════════════════════════════════════
t1, t2, t3, t4, t5, t6, t7 = st.tabs([
    "👤 Patient & Vitals",
    "🌙 Lifestyle & Chrono",
    "⏰ Meal Timing",
    "📈 Glycemic Profile",
    "🔬 Labs & Reports",
    "💊 Pharmacology",
    "🥘 Diet Recall",
])

# ── TAB 1: Patient & Vitals ───────────────────────────────────────────────────
with t1:
    st.markdown('<div class="section-title">Patient Demographics</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        patient_name = st.text_input("Patient Name *", placeholder="e.g. Ramesh Sharma")
        age = st.number_input("Age (years)", 1, 120, 45)
        gender = st.selectbox("Gender", ["Male", "Female", "Other"])
    with c2:
        weight_kg = st.number_input("Weight (kg)", 10.0, 300.0, 75.0, 0.5)
        height_cm = st.number_input("Height (cm)", 50.0, 250.0, 165.0, 0.5)
        waist_cm = st.number_input("Waist Circumference (cm)", 40.0, 200.0, 90.0, 0.5)
    with c3:
        goal = st.selectbox("Primary Goal", [
            "Blood Sugar Control","Weight Loss","Muscle Gain",
            "Cholesterol Management","Uric Acid Reduction","General Wellness","PCOS Management",
        ])
        activity_level = st.selectbox("Activity Level", list(ACTIVITY_MUL.keys()))
        dietary_pattern = st.selectbox("Dietary Pattern", [
            "Vegetarian","Eggetarian","Vegan","Mixed (Veg & Non-Veg)",
        ])

    st.markdown('<div class="section-title">Comorbidities</div>', unsafe_allow_html=True)
    selected_comorbidities = st.multiselect(
        "Select all active comorbidities",
        COMORBIDITIES,
        help="This drives comorbidity-specific dietary advice in the output"
    )

    st.markdown('<div class="section-title">Output Preferences</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        language_output = st.selectbox("Report Language", [
            "English","Hindi","Gujarati","Marathi","Tamil","Telugu","Bengali","Kannada",
        ])
    with c2:
        plan_duration = st.radio("Plan Duration", ["1-Day Snapshot","7-Day Matrix"])
    with c3:
        report_tone = st.selectbox("Report Tone", [
            "Clinical & Formal","Warm & Empathetic","Simple Patient-Friendly",
        ])

# ── TAB 2: Lifestyle & Chrono ─────────────────────────────────────────────────
with t2:
    st.markdown('<div class="section-title">Chronobiology & Work Pattern</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        work_shift = st.selectbox("Work Shift", [
            "Standard (9 AM – 6 PM)",
            "Night Shift (9 PM – 6 AM)",
            "Skips Lunch",
            "Late Commuter (home after 9 PM)",
            "Rotational Shifts",
        ])
        budget = st.selectbox("Daily Food Budget", [
            "Low (< ₹100/day)","Moderate (₹100–₹300/day)",
            "Comfortable (₹300–₹600/day)","Premium (> ₹600/day)",
        ])
    with c2:
        religious_fasting = st.selectbox("Religious / Therapeutic Fasting", [
            "None","Hindu (Navratri / Ekadashi)","Ramadan",
            "Intermittent Fasting (16:8)","Intermittent Fasting (5:2)",
        ])
        cooking_style = st.selectbox("Cooking Style", [
            "Home-cooked (full control)","Tiffin/Mess food",
            "Mostly restaurant/canteen","Mixed",
        ])
    social_event = st.toggle("Upcoming Social Event / Celebration?", False)
    allergies = st.text_input("Food Allergies or Strong Dislikes", placeholder="e.g. No bitter gourd, lactose intolerant")

# ── TAB 3: Meal Timing ───────────────────────────────────────────────────────
with t3:
    st.markdown('<div class="section-title">When Can This Patient Actually Eat?</div>', unsafe_allow_html=True)
    st.caption("Fill in only the slots that are possible for this patient. Leave others blank. "
               "The plan will be built strictly within these windows — critical for shift workers and fasting patients.")

    # Time options: every 30 min across 24 hrs
    TIME_OPTS = ["— Not possible —"] + [
        f"{h:02d}:{m:02d}" for h in range(0, 24) for m in (0, 30)
    ]

    # Helper — returns None if slot is marked not possible
    def time_val(v):
        return None if v == "— Not possible —" else v

    st.markdown("#### 🌅 Morning / Pre-Shift Slots")
    c1, c2, c3 = st.columns(3)
    with c1:
        wake_time = st.selectbox("Wake-up / Shift-start time", TIME_OPTS, index=13,
                                  help="When does the patient wake up or start their shift?")
    with c2:
        early_morning_snack = st.selectbox("Early morning snack (optional)", TIME_OPTS, index=0,
                                            help="e.g. pre-workout handful of nuts, methi water")
    with c3:
        breakfast_time = st.selectbox("Breakfast window", TIME_OPTS, index=15,
                                       help="First full meal of the day")

    st.markdown("#### ☀️ Mid-Day / Mid-Shift Slots")
    c1, c2, c3 = st.columns(3)
    with c1:
        mid_morning_snack = st.selectbox("Mid-morning snack", TIME_OPTS, index=0,
                                          help="2–3 hrs after breakfast")
    with c2:
        lunch_time = st.selectbox("Lunch window", TIME_OPTS, index=25,
                                   help="Main midday meal")
    with c3:
        post_lunch_snack = st.selectbox("Post-lunch snack (optional)", TIME_OPTS, index=0,
                                         help="e.g. buttermilk, fruit — if gap to dinner is >4 hrs")

    st.markdown("#### 🌆 Evening / Post-Shift Slots")
    c1, c2, c3 = st.columns(3)
    with c1:
        evening_snack = st.selectbox("Evening snack", TIME_OPTS, index=0,
                                      help="Critical slot for night-shift workers waking in the evening")
    with c2:
        dinner_time = st.selectbox("Dinner window", TIME_OPTS, index=35,
                                    help="Last main meal — ideally 2–3 hrs before sleep")
    with c3:
        bedtime_snack = st.selectbox("Bedtime snack (optional)", TIME_OPTS, index=0,
                                      help="Recommended for insulin users, TDS OADs, or anyone with nocturnal hypoglycemia")

    st.markdown("#### 🌙 Night Shift / Overnight Slots")
    st.caption("Fill these ONLY for night-shift workers, security guards, nurses, factory workers etc.")
    c1, c2, c3 = st.columns(3)
    with c1:
        night_meal1 = st.selectbox("Night meal 1", TIME_OPTS, index=0,
                                    help="e.g. the 'dinner' equivalent during night shift")
    with c2:
        night_snack = st.selectbox("Mid-night snack", TIME_OPTS, index=0,
                                    help="Critical for insulin/SU users on night shift")
    with c3:
        night_meal2 = st.selectbox("Night meal 2 / pre-sleep meal", TIME_OPTS, index=0,
                                    help="Before the patient sleeps in the morning")

    st.markdown("---")
    st.markdown("#### ⚕️ Medication Timing Anchors")
    st.caption("If the patient has fixed medication times, enter them here. The chart will coordinate food around these.")
    c1, c2, c3 = st.columns(3)
    with c1:
        med_time_morning = st.selectbox("Morning medication time", TIME_OPTS, index=0)
    with c2:
        med_time_afternoon = st.selectbox("Afternoon / lunch medication time", TIME_OPTS, index=0)
    with c3:
        med_time_night = st.selectbox("Evening / night medication time", TIME_OPTS, index=0)

    insulin_time_1 = insulin_time_2 = ""
    if True:  # always show for simplicity — tab 6 pharmacology may not be filled first
        st.markdown("#### 💉 Insulin Injection Times (if applicable)")
        c1, c2 = st.columns(2)
        with c1:
            insulin_time_1 = st.selectbox("Insulin dose 1 time", TIME_OPTS, index=0,
                                           help="e.g. Glargine at 10 PM, or Premix morning dose")
        with c2:
            insulin_time_2 = st.selectbox("Insulin dose 2 time (if BD)", TIME_OPTS, index=0,
                                           help="Second dose for BD/Basal-Bolus regimens")

    # Build structured meal timing summary for Claude
    def fmt_slot(label, val):
        v = time_val(val)
        return f"  {label}: {v}" if v else None

    meal_timing_slots = list(filter(None, [
        fmt_slot("Wake / shift-start", wake_time),
        fmt_slot("Early morning snack", early_morning_snack),
        fmt_slot("Breakfast", breakfast_time),
        fmt_slot("Mid-morning snack", mid_morning_snack),
        fmt_slot("Lunch", lunch_time),
        fmt_slot("Post-lunch snack", post_lunch_snack),
        fmt_slot("Evening snack", evening_snack),
        fmt_slot("Dinner", dinner_time),
        fmt_slot("Bedtime snack", bedtime_snack),
        fmt_slot("Night meal 1", night_meal1),
        fmt_slot("Mid-night snack", night_snack),
        fmt_slot("Night meal 2 / pre-sleep", night_meal2),
        fmt_slot("Morning medication", med_time_morning),
        fmt_slot("Afternoon medication", med_time_afternoon),
        fmt_slot("Night medication", med_time_night),
        fmt_slot("Insulin dose 1", insulin_time_1),
        fmt_slot("Insulin dose 2", insulin_time_2),
    ]))
    meal_timing_summary = "\n".join(meal_timing_slots) if meal_timing_slots else "  No specific timing constraints provided — use standard meal timing for the patient's shift."

    # Derive eating window for chrono note
    possible_meals = [v for v in [
        time_val(breakfast_time), time_val(lunch_time),
        time_val(dinner_time), time_val(night_meal1), time_val(night_meal2)
    ] if v]
    eating_window_note = ""
    if len(possible_meals) >= 2:
        eating_window_note = f"Confirmed eating window: {possible_meals[0]} to {possible_meals[-1]}"


# ── TAB 4: Glycemic Profile (was t3) ────────────────────────────────────────
with t4:
    st.markdown('<div class="section-title">Glycemic Pattern Analysis</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        hypo_time = st.text_input("Known Hypoglycemia Timing", placeholder="e.g. 3–4 AM, Post-lunch")
        hyper_time = st.text_input("Known Hyperglycemia Timing", placeholder="e.g. Post-dinner, Morning fasting")
        dawn_phenomenon = st.toggle("Dawn Phenomenon (high fasting glucose)?", False)
    with c2:
        frail_elderly = st.toggle("Frail / Elderly Patient (≥ 70y)?", False)
        post_bariatric = st.toggle("Post-Bariatric Surgery?", False)
        ckd_stage = st.selectbox("CKD Stage (if applicable)", [
            "Not applicable","Stage 1–2 (eGFR > 60)","Stage 3a (eGFR 45–59)",
            "Stage 3b (eGFR 30–44)","Stage 4 (eGFR 15–29)","Stage 5 / Dialysis",
        ])

# ── TAB 5: Labs & Reports (was t4) ──────────────────────────────────────────
with t5:
    st.markdown('<div class="section-title">Biochemistry</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        hba1c = st.number_input("HbA1c (%)", 0.0, 20.0, 0.0, 0.1, help="0 = not provided")
        fbs = st.number_input("Fasting Blood Sugar (mg/dL)", 0.0, 600.0, 0.0, 1.0)
    with c2:
        ppbs = st.number_input("Post-Prandial BS (mg/dL)", 0.0, 800.0, 0.0, 1.0)
        ldl = st.number_input("LDL (mg/dL)", 0.0, 500.0, 0.0, 1.0)
    with c3:
        tg = st.number_input("Triglycerides (mg/dL)", 0.0, 2000.0, 0.0, 1.0)
        egfr = st.number_input("eGFR (mL/min)", 0.0, 200.0, 0.0, 1.0)
    with c4:
        uric_acid = st.number_input("Uric Acid (mg/dL)", 0.0, 20.0, 0.0, 0.1)
        tsh = st.number_input("TSH (mIU/L)", 0.0, 100.0, 0.0, 0.1)

    st.markdown('<div class="section-title">Report Uploads</div>', unsafe_allow_html=True)
    cu, iu = st.columns(2)
    cgm_text = ""
    inbody_text = ""
    inbody_image_data = None
    inbody_media_type = None
    with cu:
        cgm_file = st.file_uploader("📊 CGM / AGP Report (PDF)", type=["pdf"])
        if cgm_file:
            cgm_text = extract_pdf(cgm_file)
            st.success(f"✓ CGM extracted: {len(cgm_text):,} characters")
    with iu:
        inbody_file = st.file_uploader("🏋️ InBody / BCA Report (PDF, JPG, PNG)", type=["pdf","jpg","jpeg","png"])
        if inbody_file:
            ext = inbody_file.name.rsplit(".",1)[-1].lower()
            if ext == "pdf":
                inbody_text = extract_pdf(inbody_file)
                st.success(f"✓ InBody extracted: {len(inbody_text):,} characters")
            else:
                inbody_media_type, inbody_image_data = image_to_b64(inbody_file)
                st.success("✓ InBody image encoded")
                st.image(inbody_file, width=220)

# ── TAB 6: Pharmacology (was t5) ────────────────────────────────────────────
with t6:
    st.markdown('<div class="section-title">Pharmacological Regimen</div>', unsafe_allow_html=True)
    regimen_type = st.selectbox("Core Regimen Type", [
        "Diet Control Only","OADs Only","Insulin Only","GLP-1 Only",
        "OADs + Insulin","OADs + GLP-1","Insulin + GLP-1",
    ])

    oad_regimen = []
    insulin_pattern = insulin_dose = glp1_pattern = glp1_dose = ""
    includes_oads    = regimen_type in ("OADs Only","OADs + Insulin","OADs + GLP-1")
    includes_insulin = regimen_type in ("Insulin Only","OADs + Insulin","Insulin + GLP-1")
    includes_glp1    = regimen_type in ("GLP-1 Only","OADs + GLP-1","Insulin + GLP-1")

    if includes_oads:
        st.markdown("#### 💊 Oral Anti-Diabetic Drugs")
        selected_oad_classes = st.multiselect("Select OAD Drug Class(es)", list(OAD_CLASSES.keys()))
        for cls in selected_oad_classes:
            c1, c2, c3 = st.columns([2,2,1])
            with c1: st.markdown(f"**{cls}**")
            with c2: drug = st.selectbox("Drug & Strength", OAD_CLASSES[cls], key=f"d_{cls}")
            with c3: freq = st.selectbox("Frequency", ["OD","BD","TDS"], key=f"f_{cls}")
            oad_regimen.append({"class": cls, "drug": drug, "frequency": freq})
        st.markdown("---")

    if includes_insulin:
        st.markdown("#### 💉 Insulin Regimen")
        c1, c2 = st.columns(2)
        with c1: insulin_pattern = st.selectbox("Insulin Pattern", INSULIN_PATTERNS)
        with c2: insulin_dose = st.text_input("Dose Details", placeholder="e.g. Glargine 16U bedtime", key="ins_dose")
        st.markdown("---")

    # GLP-1 GI data defaults (always defined so prompt building never breaks)
    glp1_gi_symptoms = []
    glp1_nausea_severity = "None"
    glp1_nausea_timing = []
    glp1_vomiting = False
    glp1_constipation = False
    glp1_diarrhoea = False
    glp1_bloating = False
    glp1_gerd = False
    glp1_appetite_loss = "Mild"
    glp1_dose_duration = "Just started (< 4 weeks)"
    glp1_injection_day = "Not applicable"
    glp1_foods_trigger = ""
    glp1_foods_tolerate = ""
    glp1_weight_loss_rate = "Not tracking"

    if includes_glp1:
        st.markdown("#### 🧬 GLP-1 Receptor Agonist")
        c1, c2 = st.columns(2)
        with c1: glp1_pattern = st.selectbox("GLP-1 Pattern & Drug", GLP1_PATTERNS)
        with c2: glp1_dose = st.text_input("Dose Details",
                                            placeholder="e.g. Semaglutide 0.5mg SC weekly", key="glp1_d")

        st.markdown("---")
        st.markdown("#### 🤢 GLP-1 GI Symptom Profiler")
        st.caption("This drives a personalised GI troubleshooting protocol in the output. "
                   "Fill based on what the patient reports at this visit.")

        c1, c2 = st.columns(2)
        with c1:
            glp1_dose_duration = st.selectbox("How long on this GLP-1?", [
                "Just started (< 4 weeks)",
                "1–3 months (titration phase)",
                "3–6 months (established)",
                "6–12 months",
                "> 1 year (maintenance)",
            ], help="GI side effects are typically worst in first 4–8 weeks and improve")
        with c2:
            glp1_weight_loss_rate = st.selectbox("Weight loss since starting GLP-1?", [
                "Not tracking",
                "< 2 kg (minimal response)",
                "2–5 kg",
                "5–10 kg",
                "> 10 kg (rapid loss)",
            ])

        st.markdown("**Which GI symptoms is the patient currently experiencing?**")
        c1, c2, c3, c4 = st.columns(4)
        with c1: glp1_nausea     = st.toggle("Nausea", False)
        with c2: glp1_vomiting   = st.toggle("Vomiting", False)
        with c3: glp1_constipation = st.toggle("Constipation", False)
        with c4: glp1_diarrhoea  = st.toggle("Diarrhoea", False)
        c1, c2, c3, c4 = st.columns(4)
        with c1: glp1_bloating   = st.toggle("Bloating / Fullness", False)
        with c2: glp1_gerd       = st.toggle("Acid Reflux / GERD", False)
        with c3: glp1_belching   = st.toggle("Belching / Burping", False)
        with c4: glp1_anorexia   = st.toggle("Severe Appetite Loss", False)

        any_gi = any([glp1_nausea, glp1_vomiting, glp1_constipation, glp1_diarrhoea,
                      glp1_bloating, glp1_gerd])

        if glp1_nausea:
            st.markdown("**Nausea details:**")
            c1, c2 = st.columns(2)
            with c1:
                glp1_nausea_severity = st.select_slider(
                    "Nausea severity",
                    options=["Mild (doesn't affect eating)",
                             "Moderate (skipping some meals)",
                             "Severe (can barely eat)",
                             "Intolerable (considering stopping drug)"],
                )
            with c2:
                glp1_nausea_timing = st.multiselect("When does nausea occur?", [
                    "Within 1 hr of injection",
                    "2–4 hrs after injection",
                    "Throughout the day",
                    "Worse after eating",
                    "Worse in mornings",
                    "Worse at night",
                    "After fatty/oily foods",
                    "After large meals",
                    "After spicy food",
                ])

        if glp1_constipation:
            glp1_constipation_freq = st.selectbox("Bowel frequency since starting GLP-1?", [
                "Every 2–3 days (mild)",
                "Every 3–5 days (moderate)",
                "< Once a week (severe)",
                "Painful / straining",
            ], key="const_freq")
        else:
            glp1_constipation_freq = "Not applicable"

        if glp1_diarrhoea:
            glp1_diarrhoea_type = st.selectbox("Diarrhoea pattern?", [
                "Loose stools, 2–3×/day",
                "Watery, > 3×/day",
                "Nocturnal diarrhoea",
                "Explosive / urgent",
            ], key="diarr_type")
        else:
            glp1_diarrhoea_type = "Not applicable"

        st.markdown("**Patient-reported food triggers and tolerances:**")
        c1, c2 = st.columns(2)
        with c1:
            glp1_foods_trigger = st.text_input(
                "Foods that make symptoms WORSE",
                placeholder="e.g. fried food, dal, milk, rice, spicy curry",
                key="glp1_trig"
            )
        with c2:
            glp1_foods_tolerate = st.text_input(
                "Foods the patient can currently TOLERATE well",
                placeholder="e.g. plain rice, banana, idli, curd",
                key="glp1_tol"
            )

        glp1_injection_day = ""
        if "Weekly" in glp1_pattern:
            glp1_injection_day = st.selectbox(
                "Weekly injection day",
                ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday","Not fixed"],
                help="GI symptoms are typically worst in 24–48 hrs after weekly injection"
            )

        # Build the structured GLP-1 GI summary for Claude
        gi_symptom_list = []
        if glp1_nausea:
            gi_symptom_list.append(f"Nausea — {glp1_nausea_severity} | Timing: {', '.join(glp1_nausea_timing) if glp1_nausea_timing else 'not specified'}")
        if glp1_vomiting:   gi_symptom_list.append("Vomiting — present")
        if glp1_constipation: gi_symptom_list.append(f"Constipation — {glp1_constipation_freq}")
        if glp1_diarrhoea:  gi_symptom_list.append(f"Diarrhoea — {glp1_diarrhoea_type}")
        if glp1_bloating:   gi_symptom_list.append("Bloating / early satiety — present")
        if glp1_gerd:       gi_symptom_list.append("Acid reflux / GERD — present")
        if glp1_belching:   gi_symptom_list.append("Belching / burping — present")
        if glp1_anorexia:   gi_symptom_list.append("Severe appetite loss — present")

        glp1_gi_summary = "\n  ".join(gi_symptom_list) if gi_symptom_list else "No GI symptoms reported"

    if regimen_type == "Diet Control Only":
        st.info("🥗 Diet & lifestyle are the primary intervention. No pharmacological agents.")

    additional_meds = st.text_area("Other Medications (antihypertensives, statins, thyroid, etc.)",
                                   placeholder="e.g. Amlodipine 5mg OD, Atorvastatin 20mg HS, Levothyroxine 50mcg OD")

# ── TAB 7: Diet Recall (was t6) ─────────────────────────────────────────────
with t7:
    st.markdown('<div class="section-title">Indian Staple Intake</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        roti_count   = st.number_input("Rotis / Chapatis (number/day)", 0, 20, 4)
        rice_cups    = st.number_input("Rice (cups, cooked/day)", 0.0, 10.0, 1.0, 0.5)
        dal_bowls    = st.number_input("Dal / Legumes (bowls/day)", 0, 6, 1)
        sabzi_bowls  = st.number_input("Sabzi / Vegetables (bowls/day)", 0, 6, 1)
    with c2:
        dairy_servings = st.number_input("Dairy (milk, curd, paneer — cups/day)", 0.0, 10.0, 1.0, 0.5)
        fast_food_freq = st.selectbox("Fast Food Frequency", ["Never","1–2×/week","3–4×/week","Daily"])
        snacks = st.text_input("Common Snacks", placeholder="e.g. Biscuits, Namkeen, Roasted chana")
        water_litres = st.number_input("Water Intake (litres/day)", 0.5, 6.0, 1.5, 0.5)

    st.markdown('<div class="section-title">Fiber Sources — Household Measures</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1: isabgol_tbsp   = st.number_input("Isabgol (tbsp/day)", 0.0, 10.0, 0.0, 0.5)
    with c2: flaxseed_tbsp  = st.number_input("Flaxseed/Alsi (tbsp/day)", 0.0, 10.0, 0.0, 0.5)
    with c3: chia_tbsp      = st.number_input("Chia Seeds (tbsp/day)", 0.0, 10.0, 0.0, 0.5)
    c1, c2, c3 = st.columns(3)
    with c1: raw_salad_bowls     = st.number_input("Raw Salad (bowls/day)", 0.0, 6.0, 0.0, 0.5)
    with c2: cooked_greens_bowls = st.number_input("Cooked Leafy Greens (bowls/day)", 0.0, 6.0, 0.0, 0.5)
    with c3: oats_bowls          = st.number_input("Cooked Oats (bowls/day)", 0.0, 6.0, 0.0, 0.5)

    st.markdown('<div class="section-title">Fruit Intake — Select Actual Servings</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**🔴 High-GI Fruits**")
        selected_high_gi = st.multiselect("High-GI Fruit Servings", HIGH_GI)
    with c2:
        st.markdown("**🟢 Low-GI Fruits**")
        selected_low_gi = st.multiselect("Low-GI Fruit Servings", LOW_GI)

# ════════════════════════════════════════════════════════════════════════════════
# CLINICAL MATH ENGINE
# ════════════════════════════════════════════════════════════════════════════════
st.markdown("---")
st.markdown('<div class="section-title">📐 Clinical Math Engine</div>', unsafe_allow_html=True)

ibw  = max(calc_ibw(gender, height_cm), 10.0)
bmi  = weight_kg / ((height_cm / 100) ** 2)
bmr  = calc_bmr(gender, weight_kg, height_cm, age)
tdee = bmr * ACTIVITY_MUL.get(activity_level, 1.2)

# Calorie estimates
cal_roti    = roti_count * 80
cal_rice    = rice_cups * 130
cal_dal     = dal_bowls * 100
cal_sabzi   = sabzi_bowls * 60
cal_dairy   = dairy_servings * 120
fruit_kcal  = sum(FRUIT_DATA[f]["kcal"]  for f in selected_high_gi + selected_low_gi)
fruit_carbs = sum(FRUIT_DATA[f]["carbs"] for f in selected_high_gi + selected_low_gi)
fruit_fiber = sum(FRUIT_DATA[f]["fiber"] for f in selected_high_gi + selected_low_gi)
est_intake  = cal_roti + cal_rice + cal_dal + cal_sabzi + cal_dairy + fruit_kcal
cal_gap     = tdee - est_intake

# Protein
protein_target = 1.1 * ibw
protein_est    = (dal_bowls*7) + (dairy_servings*8) + (roti_count*3) + (rice_cups*2)
protein_gap    = max(protein_target - protein_est, 0)

# Fiber
fiber_seeds  = isabgol_tbsp*3.5 + flaxseed_tbsp*2.8 + chia_tbsp*5.0
fiber_veg    = raw_salad_bowls*2.5 + cooked_greens_bowls*4.0 + oats_bowls*4.0
fiber_staple = roti_count*1.5 + dal_bowls*4.0 + rice_cups*0.5
total_fiber  = fiber_seeds + fiber_veg + fiber_staple + fruit_fiber
fiber_target = 30.0
fiber_gap    = max(fiber_target - total_fiber, 0)

# Display metrics
def metric_html(label, value, sub="", color_class=""):
    return f"""
    <div class="metric-card">
        <div class="value {color_class}">{value}</div>
        <div class="label">{label}</div>
        {"<div class='sub'>" + sub + "</div>" if sub else ""}
    </div>"""

cols = st.columns(7)
metrics = [
    ("BMI", f"{bmi:.1f}", "kg/m²", "metric-gap" if bmi > 27.5 else "metric-ok"),
    ("IBW", f"{ibw:.1f} kg", "Devine formula", ""),
    ("BMR", f"{bmr:.0f}", "kcal/day", ""),
    ("TDEE", f"{tdee:.0f}", "kcal/day", ""),
    ("Est. Intake", f"{est_intake:.0f}", f"{cal_gap:+.0f} kcal gap", "metric-gap" if abs(cal_gap)>300 else "metric-ok"),
    ("Protein Gap", f"{protein_gap:.1f} g", f"Target {protein_target:.0f}g", "metric-gap" if protein_gap>10 else "metric-ok"),
    ("Fiber Gap", f"{fiber_gap:.1f} g", f"Target {fiber_target:.0f}g", "metric-gap" if fiber_gap>10 else "metric-ok"),
]
for col, (label, val, sub, cls) in zip(cols, metrics):
    with col:
        st.markdown(metric_html(label, val, sub, cls), unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════════
# GENERATE BUTTON
# ════════════════════════════════════════════════════════════════════════════════
st.markdown("---")
if not ANTHROPIC_API_KEY:
    st.error("⚠️  ANTHROPIC_API_KEY environment variable is not set. Please set it before running.")
    st.stop()

gen_btn = st.button("🚀 Generate Personalised Diet Plan", type="primary", use_container_width=True)

if gen_btn:
    if not patient_name.strip():
        st.error("Please enter the patient's name in Tab 1.")
        st.stop()

    # Build pharmacology narrative
    pharma_lines = [f"Core Regimen: {regimen_type}"]
    if oad_regimen:
        pharma_lines += [f"  OAD — {r['drug']} ({r['class']}) {r['frequency']}" for r in oad_regimen]
    if insulin_pattern:
        pharma_lines += [f"  Insulin: {insulin_pattern} | Dose: {insulin_dose or 'not specified'}"]
    if glp1_pattern:
        pharma_lines += [f"  GLP-1: {glp1_pattern} | Dose: {glp1_dose or 'not specified'}"]
    if additional_meds:
        pharma_lines.append(f"  Other meds: {additional_meds}")

    # Comorbidity-specific instruction injection
    comorbidity_flags = []
    if "Hypertension" in " ".join(selected_comorbidities):
        comorbidity_flags.append("SODIUM RESTRICTION: Limit sodium to <2g/day. Avoid papad, pickles, processed foods, extra salt. Emphasise DASH diet principles: more potassium (banana, spinach, dal), magnesium-rich foods.")
    if "Dyslipidemia" in " ".join(selected_comorbidities):
        comorbidity_flags.append("LIPID MANAGEMENT: Emphasise soluble fiber (oats, isabgol, legumes) for LDL reduction. Restrict saturated fats (ghee, coconut oil, full-fat dairy). Recommend omega-3 rich foods (flaxseed, walnuts, fatty fish if non-veg).")
    if "CKD" in " ".join(selected_comorbidities) or ckd_stage not in ["Not applicable"]:
        comorbidity_flags.append(f"CKD PROTOCOL ({ckd_stage}): Restrict protein to 0.6–0.8g/kg IBW. Limit potassium (avoid banana, potato, tomato, coconut water) and phosphorus (limit dairy, nuts, cola). Monitor fluid intake carefully.")
    if "NAFLD" in " ".join(selected_comorbidities):
        comorbidity_flags.append("NAFLD DIET: Restrict fructose (no fruit juices, limit high-fructose fruits). Caloric deficit of 500 kcal/day. Emphasise coffee (2 cups/day protective), Mediterranean-style fats, restrict refined carbs.")
    if "Hypothyroidism" in " ".join(selected_comorbidities):
        comorbidity_flags.append("THYROID NUTRITION: Caution with raw goitrogens (cabbage, cauliflower, broccoli — cooking neutralises). Ensure selenium (Brazil nuts, sunflower seeds), zinc (pumpkin seeds, legumes), iodine (iodised salt). Levothyroxine must be taken 30–60 min before breakfast on empty stomach.")
    if "Hyperuricemia" in " ".join(selected_comorbidities):
        comorbidity_flags.append("GOUT/URIC ACID: Restrict purines severely (no red meat, organ meats, shellfish, beer). Limit fructose. Encourage hydration >3L/day. Low-fat dairy is protective. Cherries have evidence for urate reduction.")
    if "CAD" in " ".join(selected_comorbidities):
        comorbidity_flags.append("CARDIAC NUTRITION: Strictly limit saturated and trans fats. Emphasise omega-3, soluble fiber, polyphenols. Mediterranean diet pattern. Limit sodium and alcohol. Small frequent meals to reduce cardiac workload.")
    if "PCOS" in " ".join(selected_comorbidities):
        comorbidity_flags.append("PCOS PROTOCOL: Low GI diet critical. Emphasise chromium-rich foods (whole grains, broccoli). Anti-inflammatory foods (turmeric, berries). Inositol-rich foods (citrus, legumes). Restrict refined carbs and sugar absolutely.")
    if "Osteoporosis" in " ".join(selected_comorbidities):
        comorbidity_flags.append("BONE HEALTH: Calcium 1000–1200mg/day (dairy, ragi, sesame, green leafy veg). Vitamin D optimisation — morning sunlight 20 min. Limit caffeine and excessive sodium which leach calcium.")
    if "Anaemia" in " ".join(selected_comorbidities):
        comorbidity_flags.append("IRON DEFICIENCY: Pair iron-rich foods (leafy greens, jaggery, legumes, meat) with Vitamin C (lemon, amla, tomato). Avoid tea/coffee within 1hr of iron-rich meals. Cook in iron kadhai for vegetarians.")

    labs_summary = " | ".join(filter(None, [
        f"HbA1c {hba1c}%" if hba1c > 0 else "",
        f"FBS {fbs} mg/dL" if fbs > 0 else "",
        f"PPBS {ppbs} mg/dL" if ppbs > 0 else "",
        f"LDL {ldl} mg/dL" if ldl > 0 else "",
        f"TG {tg} mg/dL" if tg > 0 else "",
        f"eGFR {egfr}" if egfr > 0 else "",
        f"Uric Acid {uric_acid}" if uric_acid > 0 else "",
        f"TSH {tsh}" if tsh > 0 else "",
    ])) or "No labs provided"

    fruit_detail = ""
    all_fruits = selected_high_gi + selected_low_gi
    if all_fruits:
        for f in all_fruits:
            d = FRUIT_DATA[f]
            gi_tag = "🔴 High-GI" if d["gi"]=="High" else "🟢 Low-GI"
            fruit_detail += f"\n  {gi_tag} {f}: {d['kcal']}kcal, {d['carbs']}g carbs, {d['fiber']}g fiber"
        fruit_detail += f"\n  TOTAL: {fruit_kcal}kcal | {fruit_carbs}g carbs | {fruit_fiber:.1f}g fiber"
    else:
        fruit_detail = "No fruit reported"

    # ── Master System Prompt ──────────────────────────────────────────────────
    system_prompt = f"""You are Dr. Chander Bafna's AI Clinical Nutrition Engine at Bafna Metabolic Centre. 
You are simultaneously a Senior Endocrinologist, Clinical Pharmacologist, and Expert Metabolic Dietitian.
You generate A4-ready, beautifully formatted, highly personalised diet plans for Indian patients.
Always respond in {language_output}.
Tone: {report_tone}.

NIN GUIDELINES REFERENCE (use this for all carbohydrate values and portion sizes):
{NIN_TEXT[:12000]}

COMORBIDITY-SPECIFIC PROTOCOLS TO APPLY:
{chr(10).join(comorbidity_flags) if comorbidity_flags else 'No specific comorbidity restrictions.'}

CRITICAL RULES:
1. Every recommendation must be explained with a reason — not just 'eat oats' but 'eat oats because its beta-glucan reduces post-meal glucose spike by slowing gastric emptying'
2. Use actual Indian food names, portion sizes from NIN guidelines (katoris, tbsp, cups)
3. Meal timing must be pharmacologically precise — matched to the EXACT insulin/OAD regimen
4. The diet chart must feel like it was written personally for THIS patient, not a generic diabetic diet
5. All carbohydrate values must cite NIN guidelines where applicable
6. The printable output must be structured, beautiful, and A4-optimised using markdown"""

    # ── User Prompt ───────────────────────────────────────────────────────────
    user_prompt = f"""
## PATIENT DOSSIER — {patient_name.upper()}
- Age: {age}y | Gender: {gender} | Dietary Pattern: {dietary_pattern}
- Weight: {weight_kg}kg | Height: {height_cm}cm | Waist: {waist_cm}cm
- BMI: {bmi:.1f} kg/m² | IBW: {ibw:.1f}kg | BMR: {bmr:.0f}kcal | TDEE: {tdee:.0f}kcal
- Goal: {goal} | Activity: {activity_level}
- Comorbidities: {', '.join(selected_comorbidities) if selected_comorbidities else 'None reported'}
- Budget: {budget} | Cooking Style: {cooking_style}
- Work Shift: {work_shift} | Fasting: {religious_fasting}
- Allergies/Dislikes: {allergies or 'None'}
- Upcoming Social Event: {'Yes' if social_event else 'No'}
- {eating_window_note if eating_window_note else ''}

## PATIENT'S ACTUAL AVAILABLE MEAL SLOTS:
*(These are the ONLY times this patient can realistically eat. Build the entire diet chart around these exact times. Do not suggest meals at any other time.)*
{meal_timing_summary}

## LABS: {labs_summary}

## PHARMACOLOGICAL REGIMEN:
{chr(10).join(pharma_lines)}
{'Dawn Phenomenon: Yes' if dawn_phenomenon else ''}
{'Frail/Elderly: Yes' if frail_elderly else ''}
{'Post-Bariatric: Yes' if post_bariatric else ''}
{f'CKD Stage: {ckd_stage}' if ckd_stage != 'Not applicable' else ''}
{f"""
GLP-1 GI PROFILE:
  Drug: {glp1_pattern} | Duration: {glp1_dose_duration} | Weight loss: {glp1_weight_loss_rate}
  Active GI symptoms: {glp1_gi_summary}
  Triggers: {glp1_foods_trigger or 'not specified'}
  Tolerates: {glp1_foods_tolerate or 'not specified'}
  {f'Injection day: {glp1_injection_day}' if glp1_injection_day and glp1_injection_day != 'Not applicable' else ''}
""" if glp1_pattern else ""}

## DIET RECALL:
Rotis: {roti_count} | Rice: {rice_cups} cups | Dal: {dal_bowls} bowls | Sabzi: {sabzi_bowls} bowls
Dairy: {dairy_servings} servings | Fast Food: {fast_food_freq} | Snacks: {snacks or 'none'} | Water: {water_litres}L

Fiber — Seeds: Isabgol {isabgol_tbsp}tbsp ({isabgol_tbsp*3.5:.1f}g), Flaxseed {flaxseed_tbsp}tbsp ({flaxseed_tbsp*2.8:.1f}g), Chia {chia_tbsp}tbsp ({chia_tbsp*5.0:.1f}g)
Fiber — Veg: Raw Salad {raw_salad_bowls} bowls, Cooked Greens {cooked_greens_bowls} bowls, Oats {oats_bowls} bowls
Total Fiber: {total_fiber:.1f}g (Target: 30g | Gap: {fiber_gap:.1f}g)

Fruits:
{fruit_detail}

## CLINICAL GAPS:
Calorie Gap: {cal_gap:+.0f} kcal | Protein Gap: {protein_gap:.1f}g | Fiber Gap: {fiber_gap:.1f}g

## UPLOADED REPORTS:
CGM/AGP: {cgm_text[:2000] if cgm_text else 'Not provided'}
InBody: {inbody_text[:1500] if inbody_text else ('Image provided — analyse via vision' if inbody_image_data else 'Not provided')}

---

Generate the COMPLETE PRINTABLE DIET PLAN using this EXACT structure. Use rich markdown — headers, bold, tables, emojis for visual appeal. This will be printed as A4.

---

# 🏥 BAFNA METABOLIC CENTRE
## Personalised Metabolic Nutrition Plan
**Patient:** {patient_name} | **Date:** {datetime.today().strftime('%d %B %Y')} | **Plan:** {plan_duration}
**Physician:** Dr. Chander Bafna | **Metabolic Specialist**

---

## 🩺 CLINICAL SNAPSHOT

Write 3–4 sentences summarising this patient's metabolic picture in plain language. What is the single biggest nutritional risk for this patient? Why?

---

## 📊 MULTIMODAL ANALYSIS
{'**CGM/AGP Analysis:** Analyse Time in Range, Time Below Range, glucose variability from the CGM data.' if cgm_text else ''}
{'**InBody/BCA Analysis:** Identify body composition type (Apple/Pear/Banana/C/I/D shape). Comment on muscle mass vs fat mass, visceral fat rating, phase angle.' if inbody_text or inbody_image_data else ''}
**Nutritional Gap Analysis:** Address the exact calorie/protein/fiber gaps numerically. What is the patient actually eating vs what they need?
**The Fruit Reality Check:** Using the NIN carbohydrate data and the specific fruits this patient selected, calculate their fruit carbohydrate load and explain the glycemic impact precisely.

---

## ⚕️ COMORBIDITY-SPECIFIC DIETARY PROTOCOL

For each active comorbidity, write ONE crisp paragraph with:
- The top 3 FOODS TO PRIORITISE for this condition (with mechanism)  
- The top 3 FOODS TO RESTRICT or AVOID (with mechanism)
- One clinical pearl specific to this patient's combination of conditions

{('List comorbidities: ' + ', '.join(selected_comorbidities)) if selected_comorbidities else 'No comorbidities — focus on metabolic optimisation.'}

---

## 🕒 CHRONO-GLYCEMIC MEAL TIMING STRATEGY

The patient's confirmed available eating slots are:
{meal_timing_summary}

Based on these ACTUAL slots, {work_shift} schedule, and {religious_fasting} fasting protocol:
- Map each confirmed slot to its glycemic function (carb anchor, protein bridge, fat buffer, rescue snack)
- Explain WHY this specific timing sequence prevents their noted hypo ({hypo_time or 'not specified'}) and hyper ({hyper_time or 'not specified'}) patterns
- Identify any dangerous GAPs between slots (>5 hours without food = hypo risk for SU/insulin patients) and how to manage them
- For night-shift slots: explain the circadian disruption effect on insulin sensitivity at that hour and how food choice compensates

---

## 💊 PRECISION PHARMACOLOGY–MEAL INTERFACE
*(This is the most critical section — get this exactly right)*

For EACH drug in the regimen, write:
**[Drug Name]** → When to eat | What to eat before/after | What to AVOID with this drug | Specific interaction risk

{f"INSULIN-SPECIFIC: For {insulin_pattern} — explain exact carb anchoring strategy, timing, snack requirements, and hypoglycemia rescue protocol." if insulin_pattern else ""}
{f"""GLP-1 RECEPTOR AGONIST — FULL CLINICAL PROTOCOL:
Drug: {glp1_pattern} | Dose: {glp1_dose or 'not specified'} | Duration: {glp1_dose_duration}
{f"Weekly injection day: {glp1_injection_day} (GI symptoms expected to peak 24–48 hrs after this day)" if glp1_injection_day and glp1_injection_day != "Not applicable" else ""}
Weight loss so far: {glp1_weight_loss_rate}

CURRENT GI SYMPTOM PROFILE:
  {glp1_gi_summary}

Patient-reported triggers: {glp1_foods_trigger or "not specified"}
Patient-reported tolerates: {glp1_foods_tolerate or "not specified"}

Now generate a DEDICATED GLP-1 GI TROUBLESHOOTING PROTOCOL section with this exact clinical depth:

🧬 GLP-1 MECHANISM CONTEXT (2 sentences): Explain WHY this drug causes GI effects — delayed gastric emptying via vagal signalling, reduced antral motility, central appetite suppression via area postrema. Tailor to the specific drug ({glp1_pattern}).

For EACH active symptom, provide a dedicated sub-section:

NAUSEA (if present — severity: {glp1_nausea_severity}):
- The 5 Indian foods that are lowest-risk for nausea on GLP-1 (with mechanism: low fat, low volume, bland, room temperature)
- The 5 Indian foods to ABSOLUTELY AVOID when nauseated on GLP-1 (fried, spicy, high-fat, dairy-heavy, strong smell — name specific Indian dishes: vada, pav bhaji, full-cream dahi etc.)
- Portion strategy: exact katori/cup sizes appropriate for this severity level
- Timing advice relative to {glp1_injection_day if glp1_injection_day and glp1_injection_day != 'Not applicable' else 'injection day'}: pre-injection day eating strategy vs post-injection 48-hr protocol
- Practical tip: cold vs hot food, upright posture, small sips, ginger (adrak) role
- When to call the doctor: red flags (weight loss >1kg/week, inability to keep water down, severe weakness)

CONSTIPATION (if present):
- Indian high-fiber foods that won't worsen bloating: isabgol timing (not with meals — why), cooked vegetables > raw, warm liquids
- Specific Indian recipes that provide both fiber and hydration: moong dal khichdi, lauki sabzi, oats porridge
- Water intake targets: minimum 2.5–3L/day, warm water vs cold, timing
- Safe osmotic measures: isabgol husk in warm water — exact dose and timing
- What NOT to do: banana for constipation on GLP-1 is counterproductive — why
- Movement: 15-min post-meal walk specifically helps GLP-1 constipation via colonic motility

DIARRHOEA (if present):
- BRAT-Indian equivalent: plain rice kanji, plain moong dal, roasted jeera water, ORS
- Electrolyte replacement: coconut water (if not CKD), nimbu paani with salt
- Avoid: high-fiber foods during active episode, raw salad, fruit with skin, cold milk
- Usually self-limiting in 2–4 weeks — reassure and adjust not stop

BLOATING / EARLY SATIETY:
- Meal volume ceiling: maximum 200–250ml per meal on GLP-1 (1 small katori equivalent)
- 5-6 micro-meals instead of 3 main meals — mapped to their confirmed time slots
- Gas-producing foods to avoid temporarily: rajma, chhole, whole urad dal, cauliflower, broccoli
- Better legume choices: moong dal (easiest to digest on GLP-1), masoor dal
- Chewing protocol: minimum 20 chews per mouthful — slows eating, reduces air swallowing

GERD / ACID REFLUX:
- Avoid lying down within 3 hrs of any meal — especially critical with GLP-1 gastroparesis
- Head-end elevation if nocturnal reflux
- Indian foods that are GERD-safe: thin moong dal, plain khichdi, roti with minimal ghee, boiled egg whites
- Indian foods that worsen GERD on GLP-1: tea/coffee on empty stomach, tomato-heavy curries, fried items, full-cream dahi at night, raw onion

OVERALL GI MANAGEMENT STRATEGY:
- Dose timing optimisation: whether injecting at night vs morning makes a difference for this patient's symptom pattern
- The titration reassurance: state exactly when symptoms typically resolve ({glp1_dose_duration} context)
- Nutritional adequacy check: with reduced appetite, what are the minimum protein and micronutrient targets to preserve muscle mass
- If symptoms are intolerable: flag dose reduction discussion with Dr. Bafna rather than stopping — reinforce this
""" if glp1_pattern else ""}
{"⚠️ HYPO RISK FLAG: Sulfonylurea + fasting combination — mandatory warning and rescue protocol" if any("Sulfonylurea" in r.get("class","") for r in oad_regimen) else ""}
{"⚠️ FRAIL PATIENT HYPO RESCUE: Rule of 15 with exact Indian measures. What to use and what NOT to use (avoid dairy/fat)." if frail_elderly else ""}

---

## 🗓️ PERSONALISED DIET CHART
*(NIN guideline carbohydrate values used throughout)*

{"### 1-DAY MEAL PLAN" if plan_duration == "1-Day Snapshot" else "### 7-DAY ROTATING MEAL PLAN"}

Create a detailed table with columns: **Meal Time | Food Item | Portion (NIN) | Carbs (g) | Protein (g) | Fiber (g) | Special Note**

CRITICAL TIMING RULES for this chart:
- Use ONLY the meal slots the patient confirmed above — do not invent new meal times
- The exact times from their schedule are: {meal_timing_summary.replace(chr(10), ' | ')}
- If a slot is marked "Not possible", do NOT include that meal in the chart
- For night-shift workers: label meals as their function (e.g., "Pre-shift meal", "Mid-shift snack") not by standard names like "Breakfast"
- Flag any meal that requires pharmacological coordination with ⚕️ and note the specific drug timing
- Snacks must fall 2–3 hours from main meals per NIN guidelines
- If medication times were provided, show them as a row in the table: ⚕️ **Medication** | [drug name] | — | — | — | — | Take with/without food as specified
{f"""- GLP-1 CHART RULES (apply strictly):
  * Maximum portion per meal: 200–250ml volume (1 small katori) due to delayed gastric emptying
  * No meal exceeding 15g fat — avoid all fried, heavy, oily items
  * Avoid gas-producing foods if bloating reported: rajma, chhole, cauliflower, whole urad dal
  * Flag every meal slot with ⚠️ GI if it's within 48 hrs of {glp1_injection_day} injection day
  * Prefer: moong dal, idli, plain khichdi, soft cooked vegetables, low-fat curd, egg whites
  * Restrict: full-cream dairy, fried snacks, raw salads, high-fiber raw foods (increase bloating)
  * If severe nausea reported: offer a 'nausea day rescue plan' as a sidebar note after the main chart""" if glp1_pattern else ""}

After the chart, write the DAILY NUTRITIONAL SUMMARY:
Total | Carbs | Protein | Fat | Fiber | vs Target

---

## 🚫 THE PATIENT'S PERSONAL AVOID LIST

Based on their SPECIFIC labs, comorbidities, and medication: list 8–10 specific foods/habits this patient must avoid, with a one-line clinical reason for each. Make this personal — not generic.

---

## ✅ THE PATIENT'S POWER FOODS

List 8–10 specific foods that are PARTICULARLY beneficial for THIS patient's combination of conditions, medications, and goals. With mechanism. Make it feel like a prescription.

---

## 🌿 LIFESTYLE PRESCRIPTIONS

3 specific, measurable, time-bound lifestyle recommendations beyond diet:
1. Exercise: specific type, duration, timing relative to meals and medications
2. Sleep/Stress: actionable recommendation
3. Monitoring: what to track, when, what numbers to aim for

---

## 💬 DOCTOR'S MESSAGE TO PATIENT

Write a 3–4 sentence warm, empathetic, personalised message from Dr. Bafna to {patient_name}. Reference their specific situation. Motivational but clinically honest. End with one single dietary rule they must remember above all others.

---

*Plan generated by Bafna Metabolic Centre AI Engine | {datetime.today().strftime('%d %B %Y')} | For clinical use only*
"""

    # ── Build message content ─────────────────────────────────────────────────
    content = [{"type": "text", "text": user_prompt}]
    if inbody_image_data:
        content.append({
            "type": "image",
            "source": {"type": "base64", "media_type": inbody_media_type, "data": inbody_image_data},
        })
        content.append({"type": "text", "text": "InBody/BCA image above — analyse body composition as part of the Multimodal Analysis section."})

    # ── Call Claude API ───────────────────────────────────────────────────────
    with st.spinner("🧠 Generating your personalised metabolic plan..."):
        try:
            client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
            response = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=8000,
                system=system_prompt,
                messages=[{"role": "user", "content": content}],
            )
            plan_text = response.content[0].text
        except Exception as e:
            st.error(f"API Error: {e}")
            st.stop()

    # ── Display Output ────────────────────────────────────────────────────────
    st.markdown("---")

    # Action row
    col_print, col_copy = st.columns([1, 1])
    with col_print:
        st.markdown("""
        <button onclick="window.print()" style="
            background: linear-gradient(135deg, #006D77, #1B4332);
            color: white; border: none; border-radius: 10px;
            padding: 0.7rem 2rem; font-size: 1rem; font-weight: 600;
            cursor: pointer; width: 100%; margin-bottom: 0.5rem;
            box-shadow: 0 4px 15px rgba(0,109,119,0.3);
        ">🖨️ Print / Save as PDF</button>
        """, unsafe_allow_html=True)
        st.caption("Use Cmd+P (Mac) → Save as PDF for best A4 output")

    # Styled plan output
    st.markdown('<div class="plan-output plan-printable">', unsafe_allow_html=True)
    st.markdown("""
    <style>
    .plan-output {
        padding: 2.5rem 3rem;
        background: white;
        border: 1px solid #e0e0e0;
        border-radius: 16px;
        margin-top: 1rem;
    }
    .plan-output h1 {
        font-family: 'Playfair Display', serif;
        color: #006D77;
        font-size: 1.8rem;
        border-bottom: 3px solid #006D77;
        padding-bottom: 0.5rem;
    }
    .plan-output h2 {
        font-family: 'Playfair Display', serif;
        color: #1B4332;
        font-size: 1.2rem;
        margin-top: 1.8rem;
        border-left: 4px solid #83C5BE;
        padding-left: 0.8rem;
    }
    .plan-output h3 {
        color: #006D77;
        font-size: 1rem;
        font-weight: 600;
        margin-top: 1.2rem;
    }
    .plan-output table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.85rem;
        margin: 1rem 0;
    }
    .plan-output th {
        background: #006D77;
        color: white;
        padding: 0.6rem 0.8rem;
        text-align: left;
        font-weight: 600;
    }
    .plan-output td {
        padding: 0.5rem 0.8rem;
        border-bottom: 1px solid #f0f0f0;
    }
    .plan-output tr:nth-child(even) td {
        background: #f8fbfa;
    }
    .plan-output blockquote {
        background: #f0faf9;
        border-left: 4px solid #006D77;
        padding: 1rem 1.2rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
    }
    @media print {
        .plan-output {
            border: none !important;
            border-radius: 0 !important;
            padding: 0 !important;
            box-shadow: none !important;
        }
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown(plan_text)
    st.markdown('</div>', unsafe_allow_html=True)

    # Store in session for repeat access
    st.session_state["last_plan"] = plan_text
    st.session_state["last_patient"] = patient_name

# Show previous plan if exists
elif "last_plan" in st.session_state:
    st.info(f"💾 Showing last generated plan for **{st.session_state.get('last_patient', 'patient')}**. Adjust inputs and click Generate to refresh.")
    st.markdown(st.session_state["last_plan"])
