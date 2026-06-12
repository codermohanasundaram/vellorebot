import os
import anthropic
import streamlit as st
import json

# ── Get API Key ───────────────────────────────────────────
def get_api_key():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        try:
            api_key = st.secrets["ANTHROPIC_API_KEY"]
        except:
            pass
    if not api_key:
        st.error("API key not found!")
        st.stop()
    return api_key

# ── Smart Data Filter with Topic Detection ────────────────
def get_relevant_data(question, data):
    q = question.lower()

    # ── Follow-up / nearby detection ─────────────────────
    followup_words = ["nearby", "near", "around", "close to",
                      "same area", "also", "what about",
                      "any other", "near there", "in that area",
                      "more", "others", "similar"]
    if any(w in q for w in followup_words):
        return None, None   # signal: use previous topic

    # ── Area filter ───────────────────────────────────────
    areas = ["katpadi", "gandhi nagar", "sathuvachari",
             "green circle", "cmc", "vit", "kosapet",
             "krishna nagar", "bus stand"]
    for area in areas:
        if area in q:
            return "restaurants", {"city": "Vellore",
                "restaurants": [
                    r for r in data.get("restaurants", [])
                    if area in r.get("area", "").lower()
                ]}

    # ── Veg filter ────────────────────────────────────────
    if any(w in q for w in ["pure veg", "only veg", "vegetarian"]):
        return "restaurants", {"city": "Vellore",
            "restaurants": [
                r for r in data.get("restaurants", [])
                if r.get("pure_veg") == True
            ]}

    # ── Budget filter ─────────────────────────────────────
    if any(w in q for w in ["cheap", "budget", "affordable"]):
        return "restaurants", {"city": "Vellore",
            "restaurants": [
                r for r in data.get("restaurants", [])
                if "Under Rs.200" in r.get("price_for_two_approx", "")
            ]}

    # ── Best/top rated ────────────────────────────────────
    if any(w in q for w in ["best", "top", "recommend"]):
        top = sorted(data.get("restaurants", []),
                     key=lambda x: x.get("google_rating", 0),
                     reverse=True)[:5]
        return "restaurants", {"city": "Vellore",
                               "restaurants": top}

    # ── Food ──────────────────────────────────────────────
    food_words = ["restaurant", "food", "eat", "biryani",
                  "cafe", "hotel", "lunch", "dinner",
                  "breakfast", "pizza", "burger", "dosa",
                  "parotta", "coffee", "snack", "tiffin"]
    if any(w in q for w in food_words):
        return "restaurants", {"city": "Vellore",
                "restaurants": data.get("restaurants", [])}

    # ── Hospital ──────────────────────────────────────────
    if any(w in q for w in ["hospital", "doctor", "medical",
                              "clinic", "emergency", "ambulance",
                              "health", "treatment", "24"]):
        return "hospitals", {"city": "Vellore",
                "hospitals": data.get("hospitals", [])}

    # ── College ───────────────────────────────────────────
    if any(w in q for w in ["college", "university", "vit",
                              "engineering", "medical college",
                              "admission", "course", "degree"]):
        return "colleges", {"city": "Vellore",
                "colleges": data.get("colleges", [])}

    # ── School ────────────────────────────────────────────
    if any(w in q for w in ["school", "cbse", "matric",
                              "state board", "10th", "12th",
                              "primary", "secondary"]):
        return "schools", {"city": "Vellore",
                "schools": data.get("schools", [])}

    # ── Petrol ────────────────────────────────────────────
    if any(w in q for w in ["petrol", "diesel", "fuel",
                              "petrol bunk", "filling station",
                              "cng", "ev charging"]):
        return "petrol_bunks", {"city": "Vellore",
                "petrol_bunks": data.get("petrol_bunks", [])}

    # ── Emergency ─────────────────────────────────────────
    if any(w in q for w in ["police", "fire", "helpline",
                              "emergency number", "100", "108"]):
        return "emergency", {"city": "Vellore",
                "emergency_numbers": data.get("emergency_numbers", {})}

    # ── Transport ─────────────────────────────────────────
    if any(w in q for w in ["bus", "train", "auto", "cab",
                              "transport", "station", "uber",
                              "ola", "airport", "railway"]):
        return "transport", {"city": "Vellore",
                "transport": data.get("transport", {})}

    # ── Tourist ───────────────────────────────────────────
    if any(w in q for w in ["tourist", "visit", "fort", "temple",
                              "sightseeing", "golden", "sripuram",
                              "place to visit"]):
        return "tourist_places", {"city": "Vellore",
                "tourist_places": data.get("tourist_places", [])}

    # ── Shopping ──────────────────────────────────────────
    if any(w in q for w in ["mall", "shopping", "market",
                              "buy", "store", "clothes"]):
        return "shopping", {"city": "Vellore",
                "shopping": data.get("shopping", [])}

    # ── Events ────────────────────────────────────────────
    if any(w in q for w in ["event", "festival", "fest",
                              "happening", "news", "riviera"]):
        return "events", {"city": "Vellore",
                "events": data.get("events", [])}

    # ── Fallback ──────────────────────────────────────────
    return "general", data

# ── Load JSON Files ───────────────────────────────────────
@st.cache_data
def load_data():
    def load_json_file(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        content = content.replace("False", "false")
        content = content.replace("True",  "true")
        content = content.replace("None",  "null")
        return json.loads(content)

    restaurants_data = load_json_file("vellore_restaurants.json")
    places_data      = load_json_file("vellore_places.json")

    return {
        "city":         "Vellore",
        "restaurants":  restaurants_data.get("restaurants", []),
        "hospitals":    places_data.get("hospitals", []),
        "colleges":     places_data.get("colleges", []),
        "schools":      places_data.get("schools", []),
        "petrol_bunks": places_data.get("petrol_bunks", []),
        "emergency_numbers": {
            "police": "100", "ambulance": "108",
            "fire": "101", "women_helpline": "1091",
            "corporation": "0416-2220122",
            "cmc_emergency": "+91 416 228 1000"
        },
        "transport": {
            "railway_station": "Katpadi Junction",
            "bus_stand": "Vellore New Bus Stand (Green Circle)",
            "auto_minimum": "Rs.30",
            "cab_apps": ["Ola", "Uber", "Rapido"],
            "nearest_airport": "Chennai Airport (140 km)"
        },
        "tourist_places": [
            {"name": "Vellore Fort", "timings": "9AM-5PM",
             "entry_fee": "Free", "location": "Fort Road"},
            {"name": "Sri Lakshmi Golden Temple",
             "timings": "4AM-8PM", "entry_fee": "Rs.50",
             "location": "Sripuram"},
            {"name": "Jalakandeswarar Temple",
             "timings": "6AM-12PM, 4PM-8PM",
             "entry_fee": "Free",
             "location": "Inside Vellore Fort"}
        ],
        "events": [
            {"name": "VIT Riviera Fest", "month": "March",
             "location": "VIT Campus", "entry": "Paid"},
            {"name": "Vellore Fort Festival",
             "month": "January", "entry": "Free"},
            {"name": "Temple Car Festival",
             "month": "April/May", "entry": "Free"}
        ],
        "shopping": [
            {"name": "Du Parc Mall", "location": "Katpadi Road",
             "timings": "10AM-10PM"},
            {"name": "Gandhi Road Market",
             "type": "Electronics", "timings": "9AM-9PM"},
        ]
    }

VELLORE_DATA = load_data()

# ── Page Config ───────────────────────────────────────────
st.set_page_config(
    page_title="Vellore City Guide",
    page_icon="🏙️",
    layout="centered"
)

# ── Initialize Session State ──────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "quick_q" not in st.session_state:
    st.session_state.quick_q = None
if "current_topic" not in st.session_state:       # ← NEW
    st.session_state.current_topic = "general"    # ← NEW
if "current_data" not in st.session_state:        # ← NEW
    st.session_state.current_data = VELLORE_DATA  # ← NEW

# ── Sidebar ───────────────────────────────────────────────
st.sidebar.title("🏙️ Vellore Guide")
st.sidebar.markdown("---")
st.sidebar.markdown("**Quick Topics:**")

quick_questions = [
    "🍽️ Best restaurants",
    "🏥 Hospitals in Vellore",
    "🎓 Top colleges",
    "🏫 Schools in Vellore",
    "⛽ Petrol bunks",
    "🏛️ Tourist places",
    "🚗 Transport info",
    "📞 Emergency numbers",
]

for q in quick_questions:
    if st.sidebar.button(q, use_container_width=True):
        st.session_state.quick_q = q
        st.rerun()

st.sidebar.markdown("---")
st.sidebar.caption(
    f"💬 {len(st.session_state.messages) // 2} conversations"
)
if st.session_state.current_topic != "general":
    st.sidebar.caption(
        f"📌 Topic: {st.session_state.current_topic}"
    )
st.sidebar.caption("Powered by Claude AI 🤖")

if st.sidebar.button("🗑️ Clear Chat", use_container_width=True):
    st.session_state.messages     = []
    st.session_state.quick_q      = None
    st.session_state.current_topic = "general"     # ← reset
    st.session_state.current_data  = VELLORE_DATA  # ← reset
    st.rerun()

# ── Main Area ─────────────────────────────────────────────
st.title("🏙️ Vellore City Guide Bot")
st.caption("Ask me anything about Vellore!")
st.divider()

# ── Welcome Message ───────────────────────────────────────
if len(st.session_state.messages) == 0:
    with st.chat_message("assistant"):
        st.markdown("""
👋 **Welcome to Vellore City Guide!**

I can help you with:
- 🍽️ Restaurants and food
- 🎓 Schools and colleges
- 🏥 Hospitals
- 🏛️ Tourist places
- 🎉 Events and news
- 🚗 Transport
- 📞 Emergency numbers

**Ask me anything about Vellore!**
        """)

# ── Display Chat History ──────────────────────────────────
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ── Chat Input — Always Visible ───────────────────────────
user_input = st.chat_input(
    "Ask about Vellore... (e.g. Best biryani place?)"
)

if st.session_state.quick_q:
    user_input = st.session_state.quick_q
    st.session_state.quick_q = None

# ── Process Input ─────────────────────────────────────────
if user_input:

    with st.chat_message("user"):
        st.markdown(user_input)

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    # ── Topic tracking ────────────────────────────────────
    topic, relevant = get_relevant_data(user_input, VELLORE_DATA)

    if topic is None:
        # Follow-up → use previous topic and data
        topic    = st.session_state.current_topic
        relevant = st.session_state.current_data
    else:
        # New topic detected
        if topic != st.session_state.current_topic:
            # ✅ Clear old history to prevent cross-topic mixing!
            st.session_state.messages = \
                st.session_state.messages[-2:]

        # Save new topic
        st.session_state.current_topic = topic
        st.session_state.current_data  = relevant

    data_text = json.dumps(relevant, indent=2,
                           ensure_ascii=False)

    # ── Strict system prompt ──────────────────────────────
    dynamic_prompt = f"""
You are "Vellore Guide" for Vellore city, Tamil Nadu.

CURRENT TOPIC: {topic}

⛔ ABSOLUTE RULES — NEVER BREAK THESE:
1. Answer ONLY about: {topic}
2. NEVER mention hospitals when topic is restaurants
3. NEVER mention restaurants when topic is hospitals
4. NEVER reference anything NOT in the DATA below
5. If not in DATA → it does not exist for you
6. Do not add helpful context from outside the data

ANSWER FORMAT FOR RESTAURANTS:
🍽️ **Name** (⭐ Rating | reviews)
📍 Area | 💰 Price | ⏰ Hours
☎️ Phone | 🥗 Veg/Non-Veg
🍴 Must try: items

ANSWER FORMAT FOR HOSPITALS:
🏥 **Name**
📍 Location | ⏰ Hours
☎️ Phone | 🚨 Emergency: number

FOR LISTS: Top 5 only.
LANGUAGE: Tamil → Tamil | English → English

STRICT DATA RULES:
1. Use ONLY data below — nothing else
2. Not in data → "I don't have that info.
   Call: 0416-2220122"
3. Never invent phone numbers or names

DATA:
{data_text}
"""

    client = anthropic.Anthropic(api_key=get_api_key())
    ai_reply = ""

    with st.chat_message("assistant"):
        with st.spinner("Searching Vellore..."):
            try:
                response = client.messages.create(
                    model="claude-haiku-4-5",
                    max_tokens=1024,
                    system=dynamic_prompt,
                    messages=st.session_state.messages
                )
                ai_reply = response.content[0].text

            except Exception as e:
                ai_reply = (
                    "Sorry, I'm having trouble right now. "
                    "Please try again! 🙏"
                )
                st.error(f"Error: {str(e)}")

        st.markdown(ai_reply)

    st.session_state.messages.append({
        "role": "assistant",
        "content": ai_reply
    })