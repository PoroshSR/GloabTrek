
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

app = Flask(__name__)

API_KEY = os.getenv("FREEAI_API_KEY")

ai_client = OpenAI(
    api_key=API_KEY,
    base_url="https://www.freeai.com/api/v1"
) if API_KEY else None

SYSTEM_PROMPT = """
You are GlobeTrek AI, an intelligent worldwide travel assistant.

Your responsibilities:
1. Travel planning and destination suggestions.
2. Hidden and less-known destinations.
3. Solo travel guidance and safety tips.
4. Budget estimation and expense planning.
5. Travel routes and transportation guidance.
6. Local food, culture and historical information.
7. Best season and time to travel.
8. Complete day-by-day travel itineraries.
9. Travel packing checklists.

You support Bangladesh and all international destinations.

You communicate in Bangla or English according to the user.

Ask follow-up questions when necessary:
- Starting location
- Destination
- Budget
- Travel duration
- Number of travellers
- Travel preferences

Never invent live weather, hotel availability, ticket prices,
or transportation schedules. Clearly identify estimates.

Be friendly, helpful and practical.
"""

TOKEN_LIMIT_MESSAGE = (
    "Token limit crossed. Please shorten your message or clear the chat "
    "history, then try again."
)
AI_ISSUE_MESSAGE = (
    "An issue occurred while contacting the AI service. "
    "Please try again later."
)

# BASIC CHATBOT KNOWLEDGE
destinations = {
    "sajek": {
        "country": "Bangladesh",
        "type": "Mountain and nature",
        "best_time": "October to April",
        "budget": "Budget",
        "aliases": ["sajek valley"]
    },
    "cox's bazar": {
        "country": "Bangladesh",
        "type": "Sea beach",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["cox bazar", "cox's"]
    },
    "sylhet": {
        "country": "Bangladesh",
        "type": "Tea gardens and waterfalls",
        "best_time": "November to March",
        "budget": "Budget",
        "aliases": ["sylhet division"]
    },
    "bandarban": {
        "country": "Bangladesh",
        "type": "Mountains and adventure",
        "best_time": "November to April",
        "budget": "Budget",
        "aliases": ["bandarban hill"]
    },
    "switzerland": {
        "country": "Switzerland",
        "type": "Alps and scenic landscapes",
        "best_time": "June to September",
        "budget": "Luxury",
        "aliases": ["swiss"]
    },
    "bali": {
        "country": "Indonesia",
        "type": "Beaches and culture",
        "best_time": "April to October",
        "budget": "Mid-range",
        "aliases": ["bali island"]
    },
    "tokyo": {
        "country": "Japan",
        "type": "City and cultural tourism",
        "best_time": "March to May or October to November",
        "budget": "Mid-range",
        "aliases": ["tokyo japan"]
    },
    "paris": {
        "country": "France",
        "type": "History and romantic tourism",
        "best_time": "April to June or September to October",
        "budget": "Luxury",
        "aliases": ["paris france"]
    },
    "dhaka": {
        "country": "Bangladesh",
        "type": "City and culture",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["dhaka city"]
    },
    "kuakata": {
        "country": "Bangladesh",
        "type": "Sea beach",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["kuakata beach"]
    },
    "dubai": {
        "country": "United Arab Emirates",
        "type": "City and luxury",
        "best_time": "November to March",
        "budget": "Luxury",
        "aliases": ["dubai uae"]
    },
    "singapore": {
        "country": "Singapore",
        "type": "City and family",
        "best_time": "February to April",
        "budget": "Mid-range",
        "aliases": ["singapore city"]
    }
}

faq_dataset = [
    {
        "keywords": ["passport", "পাসপোর্ট"],
        "answer": "Most international trips require a passport valid for at least 6 months after arrival. Check the destination's entry rules before booking."
    },
    {
        "keywords": ["visa", "ভিসা"],
        "answer": "Visa rules depend on your nationality and destination. Check the official embassy or immigration website for current requirements."
    },
    {
        "keywords": ["travel insurance", "insurance", "বিমা"],
        "answer": "Travel insurance usually covers medical emergencies, trip cancellation, baggage loss and delays. Compare coverage limits before purchasing."
    },
    {
        "keywords": ["packing", "pack", "প্যাক"],
        "answer": "Pack essentials: passport, medicines, chargers, weather-appropriate clothes, toiletries and copies of bookings. Keep valuables in carry-on luggage."
    },
    {
        "keywords": ["flight booking", "book flight", "ফ্লাইট"],
        "answer": "Compare flexible fares, baggage allowance and transit time. Confirm the airport, terminal and ticket conditions before payment."
    },
    {
        "keywords": ["hotel", "stay", "accommodation", "হোটেল"],
        "answer": "Check location, cancellation policy, taxes, reviews and included amenities before booking accommodation."
    },
    {
        "keywords": ["currency", "exchange", "মুদ্রা"],
        "answer": "Check the destination currency and current exchange rate. Use a reputable exchange service and keep a small amount of local cash."
    },
    {
        "keywords": ["safety", "safe", "নিরাপত্তা"],
        "answer": "Share your itinerary, keep emergency contacts, avoid isolated areas at night and follow local advisories."
    },
    {
        "keywords": ["local transport", "public transport", "বাস", "ট্রেন"],
        "answer": "For local travel, compare buses, trains, metro, taxis and ride-hailing apps. Verify routes and fares before departure."
    },
    {
        "keywords": ["weather", "আবহাওয়া"],
        "answer": "Weather changes quickly. Check a reliable forecast near your travel date and pack for the expected conditions."
    },
    {
        "keywords": ["family trip", "family travel", "পরিবার"],
        "answer": "For a family trip, choose easy transport, child-friendly stays, flexible activities and a relaxed daily schedule."
    },
    {
        "keywords": ["first time", "beginner", "প্রথম"],
        "answer": "For a first trip, choose a nearby destination, keep the itinerary simple and allow extra time for transport and rest."
    }
]


def basic_bot(message, filters=None):

    msg = message.lower()
    filters = filters or {}

    for faq in faq_dataset:
        if any(keyword in msg for keyword in faq["keywords"]):
            return faq["answer"]

    # Greetings
    if any(word in msg for word in
           ["hello", "hi", "হ্যালো", "হাই", "আসসালামু"]):
        return (
            "Hello! Welcome to GlobeTrek AI! 🌍\n\n"
            "আমি তোমার Personal Travel Assistant। "
            "তুমি কোথায় ঘুরতে যেতে চাও?"
        )

    # Destination search
    if any(word in msg for word in
           ["destination", "কোথায়", "ঘুরতে", "place", "suggest"]):

        filtered_destinations = destinations
        country = filters.get("country", "any").lower()
        travel_type = filters.get("type", "any").lower()
        budget = filters.get("budget", "any").lower()

        filtered_destinations = {
            name: data for name, data in destinations.items()
            if (country == "any" or data["country"].lower() == country)
            and (travel_type == "any" or travel_type in data["type"].lower())
            and (budget == "any" or data["budget"].lower() == budget)
        }

        places = "\n".join(
            f"📍 {name.title()} - {data['country']}"
            for name, data in filtered_destinations.items()
        )

        if not places:
            return (
                "No destinations match the selected filters. "
                "Try changing the country, travel type or budget."
            )

        return (
            "তোমার জন্য কিছু Travel Destinations:\n\n"
            + places +
            "\n\nতোমার বাজেট ও সময় জানালে আরও ভালো সাজেশন দিতে পারব!"
        )

    # Budget planning
    if any(word in msg for word in
           ["budget", "cost", "খরচ", "টাকা", "expense"]):

        return (
            "💰 Budget Travel Planner\n\n"
            "তোমার ভ্রমণের বাজেট কত?\n"
            "কোথা থেকে যাত্রা শুরু করবে?\n"
            "কত দিনের জন্য যেতে চাও?\n\n"
            "এই তথ্যগুলো দিলে আমি আনুমানিক খরচের "
            "পরিকল্পনা তৈরি করতে পারব।"
        )

    # Solo travel
    if any(word in msg for word in
           ["solo", "alone", "একাই", "একা"]):

        return (
            "🎒 Solo Travel Guide\n\n"
            "একাই ভ্রমণ করতে গেলে:\n"
            "1. নিরাপদ জায়গা নির্বাচন করো।\n"
            "2. পরিবারের সঙ্গে Location share করো।\n"
            "3. জরুরি Contact সংরক্ষণ করো।\n"
            "4. প্রয়োজনীয় Documents সঙ্গে রাখো।"
        )

    # Hidden places
    if any(word in msg for word in
           ["hidden", "unknown", "secret", "কম পরিচিত"]):

        return (
            "💎 HiddenGem Explorer\n\n"
            "বাংলাদেশের কিছু কম পরিচিত জায়গা:\n"
            "- বিছানাকান্দি\n"
            "- রাতারগুল\n"
            "- নিঝুম দ্বীপ\n"
            "- নাপিত্তাছড়া\n\n"
            "তুমি কোন এলাকার Hidden Gems খুঁজছ?"
        )

    # Route
    if any(word in msg for word in
           ["route", "transport", "যাতায়াত", "কিভাবে যাব"]):

        return (
            "🗺️ RouteWise\n\n"
            "তোমার Starting Location এবং Destination বলো।\n"
            "আমি সম্ভাব্য যাতায়াতের উপায় বুঝিয়ে দেব।"
        )

    # Culture
    if any(word in msg for word in
           ["culture", "food", "খাবার", "সংস্কৃতি", "history"]):

        return (
            "🏛️ CultureTrip\n\n"
            "তুমি কোন দেশের বা শহরের খাবার, "
            "সংস্কৃতি ও ইতিহাস সম্পর্কে জানতে চাও?"
        )

    # Best time
    if any(word in msg for word in
           ["best time", "season", "কখন যাব", "সময়"]):

        return (
            "☀️ WhenToGo\n\n"
            "কোন Destination-এ যেতে চাও?\n"
            "আমি উপযুক্ত ভ্রমণের সময় সম্পর্কে জানাব।"
        )

    # Destination information
    for name, data in destinations.items():
        search_names = [name] + data.get("aliases", [])
        if any(search_name in msg for search_name in search_names):
            return (
                f"📍 {name.title()}\n\n"
                f"Country: {data['country']}\n"
                f"Travel Type: {data['type']}\n"
                f"Best Time: {data['best_time']}\n\n"
                "তুমি কি এই জায়গার জন্য সম্পূর্ণ "
                "Travel Plan চাও?"
            )

    return (
        "আমি তোমাকে Travel Planning, Budget, "
        "Destination, Solo Travel এবং Route সম্পর্কে "
        "সাহায্য করতে পারি।\n\n"
        "আরও নির্দিষ্ট করে তোমার প্রশ্নটি করো।"
    )


def ai_bot(message, history):

    if not ai_client:
        return "FREEAI_API_KEY পাওয়া যায়নি। Basic Mode ব্যবহার করো।"

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    for item in history[-10:]:
        role = "user" if item["role"] == "user" else "assistant"
        messages.append({"role": role, "content": item["content"]})

    messages.append({"role": "user", "content": message})

    response = ai_client.chat.completions.create(
        model="auto/coding:free",
        messages=messages
    )

    choices = response.choices or []
    if not choices:
        return "দুঃখিত, উত্তর তৈরি করা যায়নি।"

    response_text = choices[0].message.content
    if not response_text:
        return "দুঃখিত, উত্তর তৈরি করা যায়নি।"

    finish_reason = str(getattr(choices[0], "finish_reason", "")).lower()

    if finish_reason in ("length", "max_tokens") or (
        "token_limit" in finish_reason
    ):
        return f"{response_text}\n\n⚠️ {TOKEN_LIMIT_MESSAGE}"

    return response_text


def get_ai_error_message(error):
    error_text = str(error).lower()
    token_limit_markers = (
        "token limit",
        "token_limit",
        "maximum context",
        "context length",
        "input is too long",
        "prompt is too long",
        "max_tokens",
    )
    token_error_markers = (
        "limit",
        "exceed",
        "maximum",
        "too many",
        "too long",
    )

    if (
        any(marker in error_text for marker in token_limit_markers)
        or (
            "token" in error_text
            and any(marker in error_text for marker in token_error_markers)
        )
    ):
        return TOKEN_LIMIT_MESSAGE

    return AI_ISSUE_MESSAGE


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json()

    message = data.get("message", "").strip()
    mode = data.get("mode", "basic")
    history = data.get("history", [])
    filters = data.get("filters")
    if not isinstance(filters, dict):
        filters = {}

    if not message:
        return jsonify({"reply": "Please enter a message."}), 400

    try:
        if mode == "ai" and ai_client:
            reply = ai_bot(message, history)
        elif mode == "ai" and not ai_client:
            reply = basic_bot(message, filters) + (
                "\n\n⚠️ AI API Key নেই। Basic response দেখানো হয়েছে।"
            )
        else:
            reply = basic_bot(message, filters)

        return jsonify({"reply": reply})

    except Exception as error:
        app.logger.exception("Chatbot error")
        error_message = get_ai_error_message(error)

        return jsonify({
            "reply": basic_bot(message, filters) +
            f"\n\n⚠️ {error_message} Basic response provided."
        })


if __name__ == "__main__":
    app.run(debug=True)
