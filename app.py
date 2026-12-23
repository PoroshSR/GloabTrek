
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
    "sajek-rangamati": {
        "country": "Bangladesh",
        "district": "Rangamati",
        "type": "Mountain and nature",
        "best_time": "October to April",
        "budget": "Budget",
        "aliases": ["sajek valley"]
    },
    "cox's bazar-cox's bazar": {
        "country": "Bangladesh",
        "district": "Cox's Bazar",
        "type": "Sea beach",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["cox bazar", "cox's"]
    },
    "sylhet-sylhet": {
        "country": "Bangladesh",
        "district": "Sylhet",
        "type": "Tea gardens and waterfalls",
        "best_time": "November to March",
        "budget": "Budget",
        "aliases": ["sylhet division"]
    },
    "bandarban-bandarban": {
        "country": "Bangladesh",
        "district": "Bandarban",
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
    "dhaka-dhaka": {
        "country": "Bangladesh",
        "district": "Dhaka",
        "type": "City and culture",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["dhaka city"]
    },
    "kuakata-patuakhali": {
        "country": "Bangladesh",
        "district": "Patuakhali",
        "type": "Sea beach",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["kuakata beach"]
    },
    "ratargul-sylhet": {
        "country": "Bangladesh",
        "district": "Sylhet",
        "type": "Swamp forest and nature",
        "best_time": "June to September",
        "budget": "Budget",
        "aliases": ["ratargul swamp forest", "ratargul forest"]
    },
    "jaflong-sylhet": {
        "country": "Bangladesh",
        "district": "Sylhet",
        "type": "Hill and river",
        "best_time": "October to March",
        "budget": "Budget",
        "aliases": ["jaflong sylhet"]
    },
    "lalakhal-sylhet": {
        "country": "Bangladesh",
        "district": "Sylhet",
        "type": "River and scenic landscape",
        "best_time": "October to March",
        "budget": "Budget",
        "aliases": ["lalakhal river"]
    },
    "bisnakandi-sylhet": {
        "country": "Bangladesh",
        "district": "Sylhet",
        "type": "River and stone landscape",
        "best_time": "October to March",
        "budget": "Budget",
        "aliases": ["bichanakandi", "bisnakandi sylhet"]
    },
    "tanguar haor-sunamganj": {
        "country": "Bangladesh",
        "district": "Sunamganj",
        "type": "Wetland and nature",
        "best_time": "July to October",
        "budget": "Budget",
        "aliases": ["tanguar", "tanguar haor sunamganj"]
    },
    "niladri lake-sunamganj": {
        "country": "Bangladesh",
        "district": "Sunamganj",
        "type": "Lake and hills",
        "best_time": "October to March",
        "budget": "Budget",
        "aliases": ["niladri", "niladri lake sunamganj"]
    },
    "boga lake-bandarban": {
        "country": "Bangladesh",
        "district": "Bandarban",
        "type": "Mountain lake and adventure",
        "best_time": "November to March",
        "budget": "Budget",
        "aliases": ["bogalake", "boga lake bandarban"]
    },
    "nilgiri-bandarban": {
        "country": "Bangladesh",
        "district": "Bandarban",
        "type": "Mountain and scenic landscape",
        "best_time": "November to March",
        "budget": "Budget",
        "aliases": ["nilgiri bandarban"]
    },
    "nafakhum-bandarban": {
        "country": "Bangladesh",
        "district": "Bandarban",
        "type": "Waterfall and adventure",
        "best_time": "October to March",
        "budget": "Budget",
        "aliases": ["nafakhum waterfall", "nafakhum falls"]
    },
    "kaptai lake-rangamati": {
        "country": "Bangladesh",
        "district": "Rangamati",
        "type": "Lake and scenic landscape",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["kaptai", "kaptai lake rangamati"]
    },
    "sundarbans-bagerhat": {
        "country": "Bangladesh",
        "district": "Bagerhat",
        "type": "Mangrove forest and wildlife",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["sundarban", "sundarbans mangrove forest"]
    },
    "sixty dome mosque-bagerhat": {
        "country": "Bangladesh",
        "district": "Bagerhat",
        "type": "History and heritage",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["shat gambuj mosque", "sixty dome"]
    },
    "mahasthangarh-bogura": {
        "country": "Bangladesh",
        "district": "Bogura",
        "type": "History and archaeology",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["mahasthan", "mahasthangarh bogura"]
    },
    "paharpur-naogaon": {
        "country": "Bangladesh",
        "district": "Naogaon",
        "type": "History and archaeology",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["paharpur buddhist vihara", "somapura mahavihara"]
    },
    "kantajew temple-dinajpur": {
        "country": "Bangladesh",
        "district": "Dinajpur",
        "type": "History and architecture",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["kantanagar temple", "kantajew"]
    },
    "puthia-rajshahi": {
        "country": "Bangladesh",
        "district": "Rajshahi",
        "type": "Temple and heritage",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["puthia temple complex", "puthia rajshahi"]
    },
    "rabindra kachharibari-kushtia": {
        "country": "Bangladesh",
        "district": "Kushtia",
        "type": "Culture and heritage",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["rabindra kachharibari kushtia", "rabindranath house"]
    },
    "lalon shrine-kushtia": {
        "country": "Bangladesh",
        "district": "Kushtia",
        "type": "Culture and spirituality",
        "best_time": "October to March",
        "budget": "Budget",
        "aliases": ["lalon shah shrine", "lalon akhra"]
    },
    "saint martin's island-cox's bazar": {
        "country": "Bangladesh",
        "district": "Cox's Bazar",
        "type": "Island and sea beach",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["st martin island", "saint martin"]
    },
    "nijhum dwip-noakhali": {
        "country": "Bangladesh",
        "district": "Noakhali",
        "type": "Island and mangrove",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["nijhum island", "nijhum dwip noakhali"]
    },
    "sonargaon-narayanganj": {
        "country": "Bangladesh",
        "district": "Narayanganj",
        "type": "History and folk culture",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["sonargaon museum", "panam city"]
    },
    "mainamati-cumilla": {
        "country": "Bangladesh",
        "district": "Cumilla",
        "type": "History and archaeology",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["mainamati cumilla", "shalban bihara"]
    },
    "madhupur national park-tangail": {
        "country": "Bangladesh",
        "district": "Tangail",
        "type": "Forest and nature",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["madhupur forest", "madhupur national park tangail"]
    },
    "banglabandha-panchagarh": {
        "country": "Bangladesh",
        "district": "Panchagarh",
        "type": "Border and scenic landscape",
        "best_time": "November to February",
        "budget": "Budget",
        "aliases": ["banglabandha panchagarh", "tetulia"]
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


def format_destination_name(name):
    return name.title().replace("'S", "'s")


bangladesh_districts = {
    "dhaka": {
        "name": "Dhaka",
        "aliases": ["dhaka district"],
        "spots": ["Lalbagh Fort", "Ahsan Manzil", "National Parliament House",
                  "Dhakeshwari Temple", "Hatirjheel", "Shaheed Minar"]
    },
    "gazipur": {
        "name": "Gazipur",
        "aliases": ["gazipur district"],
        "spots": ["Bhawal National Park", "Bangabandhu Sheikh Mujib Safari Park",
                  "Nuhash Polli", "Bhawal Rajbari"]
    },
    "narayanganj": {
        "name": "Narayanganj",
        "aliases": ["narayangonj", "narayanganj district"],
        "spots": ["Sonargaon", "Panam City", "Goaldi Mosque",
                  "Bangladesh Folk Arts and Crafts Foundation"]
    },
    "manikganj": {
        "name": "Manikganj",
        "aliases": ["manikgonj", "manikganj district"],
        "spots": ["Baliati Palace", "Teota Zamindar Bari",
                  "Machhain River", "Manikganj Riverfront"]
    },
    "munshiganj": {
        "name": "Munshiganj",
        "aliases": ["munshigonj", "munshiganj district"],
        "spots": ["Idrakpur Fort", "Sonakanda Fort", "Bikrampur",
                  "Baba Adam Mosque"]
    },
    "narsingdi": {
        "name": "Narsingdi",
        "aliases": ["norshingdi", "narsingdi district"],
        "spots": ["Wari-Bateshwar", "Meghna River", "Dream Holiday Park",
                  "Belabo Riverfront"]
    },
    "tangail": {
        "name": "Tangail",
        "aliases": ["tangail district"],
        "spots": ["Mohera Zamindar Bari", "Madhupur National Park",
                  "Jamuna Bridge", "Jamuna Resort"]
    },
    "kishoreganj": {
        "name": "Kishoreganj",
        "aliases": ["kishoregonj", "kishoreganj district"],
        "spots": ["Nikli Haor", "Mithamain Haor", "Sholakia Eidgah",
                  "Itna Haor"]
    },
    "faridpur": {
        "name": "Faridpur",
        "aliases": ["faridpur district"],
        "spots": ["Faridpur Rajbari", "Kanaipur Mosque", "Faridpur Museum",
                  "Padma River"]
    },
    "madaripur": {
        "name": "Madaripur",
        "aliases": ["madaripur district"],
        "spots": ["Madaripur Museum", "Madaripur Rajbari",
                  "Shibchar Riverfront", "Padma River"]
    },
    "rajbari": {
        "name": "Rajbari",
        "aliases": ["rajbari district"],
        "spots": ["Rajbari Palace", "Pangsha Rajbari",
                  "Rajbari Riverfront", "Padma River"]
    },
    "shariatpur": {
        "name": "Shariatpur",
        "aliases": ["shariatpur district"],
        "spots": ["Shariatpur Rajbari", "Naria Riverfront",
                  "Shariatpur Museum", "Padma River"]
    },
    "gopalganj": {
        "name": "Gopalganj",
        "aliases": ["gopalganj district"],
        "spots": ["Bangabandhu Sheikh Mujibur Rahman Memorial Museum",
                  "Madhumati River", "Gopalganj Rajbari", "Bhatpara"]
    },
    "mymensingh": {
        "name": "Mymensingh",
        "aliases": ["mymensing", "mymensingh district"],
        "spots": ["Shashi Lodge", "Zainul Abedin Museum",
                  "Muktagacha Zamindar Bari", "Brahmaputra River"]
    },
    "jamalpur": {
        "name": "Jamalpur",
        "aliases": ["jamalpur district"],
        "spots": ["Shah Jamal Dargah", "Jamalpur Fort",
                  "Jamalpur Riverfront", "Old Jamalpur Palace"]
    },
    "sherpur": {
        "name": "Sherpur",
        "aliases": ["sherpur district"],
        "spots": ["Gajni Obokash Centre", "Madhutila Eco Park",
                  "Sherpur Riverfront", "Nokhla"]
    },
    "netrokona": {
        "name": "Netrokona",
        "aliases": ["netrokona district"],
        "spots": ["Birishiri", "Susang Durgapur", "China Clay Hill",
                  "Kongsho River"]
    },
    "chattogram": {
        "name": "Chattogram",
        "aliases": ["chittagong", "chattogram district"],
        "spots": ["Patenga Beach", "Foy's Lake", "Karnaphuli River",
                  "Chattogram Ethnological Museum", "Chandranath Hill"]
    },
    "cox's bazar": {
        "name": "Cox's Bazar",
        "aliases": ["cox bazar", "cox's bazar district"],
        "spots": ["Cox's Bazar Beach", "Himchari National Park",
                  "Inani Beach", "Maheshkhali Island", "Saint Martin's Island"]
    },
    "rangamati": {
        "name": "Rangamati",
        "aliases": ["rangamati district"],
        "spots": ["Kaptai Lake", "Hanging Bridge", "Shuvolong Falls",
                  "Sajek Valley", "Peda Ting Ting"]
    },
    "bandarban": {
        "name": "Bandarban",
        "aliases": ["bandarban district"],
        "spots": ["Nilgiri", "Nafakhum Falls", "Boga Lake",
                  "Sangu River", "Milanchhari"]
    },
    "khagrachhari": {
        "name": "Khagrachhari",
        "aliases": ["khagrachari", "khagrachhari district"],
        "spots": ["Alutila Cave", "Richang Falls", "Dighinala",
                  "Mahalchhari"]
    },
    "cumilla": {
        "name": "Cumilla",
        "aliases": ["comilla", "cumilla district"],
        "spots": ["Mainamati", "Shalban Bihar", "Lalmai Hills",
                  "Dharmasagar"]
    },
    "chandpur": {
        "name": "Chandpur",
        "aliases": ["chandpur district"],
        "spots": ["Chandpur River Port", "Meghna River",
                  "Hajiganj Fort", "Brihaspati"]
    },
    "feni": {
        "name": "Feni",
        "aliases": ["feni district"],
        "spots": ["Feni River", "Feni Museum", "Mirsarai Hills",
                  "Chhagalnaiya"]
    },
    "lakshmipur": {
        "name": "Lakshmipur",
        "aliases": ["lakshmipur district"],
        "spots": ["Lakshmipur Riverfront", "Ramganj", "Dattapara",
                  "Kamalnagar"]
    },
    "noakhali": {
        "name": "Noakhali",
        "aliases": ["noakhali district"],
        "spots": ["Nijhum Dwip", "Gandhi Ashram", "Noakhali Museum",
                  "Sonadia Island"]
    },
    "brahmanbaria": {
        "name": "Brahmanbaria",
        "aliases": ["brahmanbaria district"],
        "spots": ["Titas River", "Kasba", "Brahmanbaria Museum",
                  "Shahbazpur"]
    },
    "sylhet": {
        "name": "Sylhet",
        "aliases": ["sylhet district"],
        "spots": ["Ratargul Swamp Forest", "Jaflong", "Lalakhal",
                  "Bisnakandi", "Shah Jalal Mazar"]
    },
    "moulvibazar": {
        "name": "Moulvibazar",
        "aliases": ["moulvibazar district"],
        "spots": ["Madhabpur Lake", "Lawachara National Park",
                  "Hakaluki Haor", "Hamham Falls"]
    },
    "habiganj": {
        "name": "Habiganj",
        "aliases": ["habiganj district"],
        "spots": ["Baikka Beel", "Khowai River", "Habiganj Tea Gardens",
                  "Rema-Kalenga Wildlife Sanctuary"]
    },
    "sunamganj": {
        "name": "Sunamganj",
        "aliases": ["sunamgonj", "sunamganj district"],
        "spots": ["Tanguar Haor", "Jadukata River", "Shimul Bagan",
                  "Niladri Lake"]
    },
    "rajshahi": {
        "name": "Rajshahi",
        "aliases": ["rajshahi district"],
        "spots": ["Varendra Research Museum", "Puthia Temple Complex",
                  "Bagha Mosque", "Padma River"]
    },
    "chapainawabganj": {
        "name": "Chapainawabganj",
        "aliases": ["chapai nawabganj", "chapainawabganj district"],
        "spots": ["Choto Sona Mosque", "Darasbari Mosque",
                  "Gomostapur Mosque", "Paglapir"]
    },
    "naogaon": {
        "name": "Naogaon",
        "aliases": ["naogaon district"],
        "spots": ["Paharpur Buddhist Vihara", "Kusumba Mosque",
                  "Balihar Rajbari", "Dibyar Dighi"]
    },
    "natore": {
        "name": "Natore",
        "aliases": ["natore district"],
        "spots": ["Uttara Ganabhaban", "Natore Rajbari",
                  "Chalan Beel", "Dighapatia Palace"]
    },
    "bogura": {
        "name": "Bogura",
        "aliases": ["bogra", "bogura district"],
        "spots": ["Mahasthangarh", "Behula Lakshindar Basor Ghar",
                  "Bogura Museum", "Karamcha"]
    },
    "joypurhat": {
        "name": "Joypurhat",
        "aliases": ["joypurhat district"],
        "spots": ["Joypurhat Museum", "Rani Bhaban", "Joypurhat Sugar Mill",
                  "Hinda-Kashimpur"]
    },
    "pabna": {
        "name": "Pabna",
        "aliases": ["pabna district"],
        "spots": ["Hardinge Bridge", "Pabna Rajbari", "Pabna Museum",
                  "Chalan Beel"]
    },
    "sirajganj": {
        "name": "Sirajganj",
        "aliases": ["sirajgonj", "sirajganj district"],
        "spots": ["Bangabandhu Bridge", "Shahjadpur Dargah",
                  "Chalan Beel", "Jamuna River"]
    },
    "rangpur": {
        "name": "Rangpur",
        "aliases": ["rangpur district"],
        "spots": ["Tajhat Palace", "Carmichael College",
                  "Begum Rokeya Museum", "Rangpur Zoo"]
    },
    "dinajpur": {
        "name": "Dinajpur",
        "aliases": ["dinajpur district"],
        "spots": ["Kantajew Temple", "Ramsagar National Park",
                  "Nayabad Mosque", "Dinajpur Rajbari"]
    },
    "gaibandha": {
        "name": "Gaibandha",
        "aliases": ["gaibandha district"],
        "spots": ["Gaibandha Museum", "Shah Sultan Dargah",
                  "Teesta River", "Fulchhari"]
    },
    "kurigram": {
        "name": "Kurigram",
        "aliases": ["kurigram district"],
        "spots": ["Chilmari", "Brahmaputra River", "Kurigram Museum",
                  "Nageshwari"]
    },
    "lalmonirhat": {
        "name": "Lalmonirhat",
        "aliases": ["lalmonirhat district"],
        "spots": ["Tin Bigha Corridor", "Burimari", "Teesta River",
                  "Lalmonirhat Museum"]
    },
    "nilphamari": {
        "name": "Nilphamari",
        "aliases": ["nilphamari district"],
        "spots": ["Dimla", "Teesta River", "Nilphamari Museum",
                  "Kishoreganj"]
    },
    "panchagarh": {
        "name": "Panchagarh",
        "aliases": ["panchagar", "panchagarh district"],
        "spots": ["Banglabandha", "Tetulia Tea Garden",
                  "Panchagarh Rock Garden", "Boda"]
    },
    "thakurgaon": {
        "name": "Thakurgaon",
        "aliases": ["thakurgaon district"],
        "spots": ["Thakurgaon Rajbari", "Ranisankail Palace",
                  "Jamalpur", "Karatoya River"]
    },
    "khulna": {
        "name": "Khulna",
        "aliases": ["khulna district"],
        "spots": ["Sundarbans", "Rupsha Bridge", "Khulna Museum",
                  "Khan Jahan Ali's Shrine"]
    },
    "bagerhat": {
        "name": "Bagerhat",
        "aliases": ["bagerhat district"],
        "spots": ["Sixty Dome Mosque", "Khan Jahan Ali Shrine",
                  "Nine Dome Mosque", "Sundarbans"]
    },
    "satkhira": {
        "name": "Satkhira",
        "aliases": ["satkhira district"],
        "spots": ["Sundarbans", "Shyamnagar", "Jamtola",
                  "Dhangmari"]
    },
    "jessore": {
        "name": "Jessore",
        "aliases": ["jashore", "jessore district"],
        "spots": ["Jessore Museum", "Michael Madhusudan Dutta Memorial",
                  "Chanchra Shiva Temple", "Benapole"]
    },
    "narail": {
        "name": "Narail",
        "aliases": ["narail district"],
        "spots": ["Narail Museum", "Chitra River", "Kalia",
                  "Bir Sreshtho Hamidur Rahman Memorial"]
    },
    "magura": {
        "name": "Magura",
        "aliases": ["magura district"],
        "spots": ["Magura Museum", "Magura Rajbari",
                  "Nabaganga River", "Shalikha"]
    },
    "jhenaidah": {
        "name": "Jhenaidah",
        "aliases": ["jhenaidah district"],
        "spots": ["Shah Jalal Dargah", "Jhenaidah Museum",
                  "Kaliganj", "Mithapukur"]
    },
    "chuadanga": {
        "name": "Chuadanga",
        "aliases": ["chuadanga district"],
        "spots": ["Chuadanga Museum", "Alamdanga", "Chandana River",
                  "Darshana"]
    },
    "kushtia": {
        "name": "Kushtia",
        "aliases": ["kushtia district"],
        "spots": ["Rabindra Kachharibari", "Lalon Shah Shrine",
                  "Shilaidaha Kuthibari", "Hardinge Bridge"]
    },
    "meherpur": {
        "name": "Meherpur",
        "aliases": ["meherpur district"],
        "spots": ["Mujibnagar Memorial Complex", "Amjhupi Neelkuthi",
                  "Bhairab River", "Meherpur Museum"]
    },
    "barisal": {
        "name": "Barisal",
        "aliases": ["barishal", "barisal district"],
        "spots": ["Oxford Mission Church", "Durga Sagor",
                  "Baitul Aman Jame Mosque", "Barisal River"]
    },
    "bhola": {
        "name": "Bhola",
        "aliases": ["bhola district"],
        "spots": ["Manpura Island", "Char Fashion", "Bhasan Char",
                  "Bhola River"]
    },
    "patuakhali": {
        "name": "Patuakhali",
        "aliases": ["patuakhali district"],
        "spots": ["Kuakata Beach", "Lebur Char", "Gangamatir Char",
                  "Patuakhali Museum"]
    },
    "barguna": {
        "name": "Barguna",
        "aliases": ["barguna district"],
        "spots": ["Barguna Museum", "Bishkhali River", "Sonakata",
                  "Payra River"]
    },
    "jhalokati": {
        "name": "Jhalokati",
        "aliases": ["jhalokathi", "jhalokati district"],
        "spots": ["Jhalokati Museum", "Kirtipasha Zamindar Bari",
                  "Bishkhali River", "Nabinagar"]
    },
    "pirojpur": {
        "name": "Pirojpur",
        "aliases": ["pirojpur district"],
        "spots": ["Pirojpur Museum", "Mathbaria", "Mominpur",
                  "Sundarbans"]
    }
}


hidden_gems = [
    {
        "name": "Hum Hum Falls",
        "district": "moulvibazar",
        "type": "Waterfall and forest",
        "description": "A remote waterfall reached through a lush forest trail."
    },
    {
        "name": "Madhabpur Lake",
        "district": "moulvibazar",
        "type": "Lake and tea landscape",
        "description": "A quiet lake surrounded by tea gardens and green hills."
    },
    {
        "name": "Satchari National Park",
        "district": "habiganj",
        "type": "Forest and wildlife",
        "description": "A peaceful forest with walking trails and diverse wildlife."
    },
    {
        "name": "Rema-Kalenga Wildlife Sanctuary",
        "district": "habiganj",
        "type": "Forest and wildlife",
        "description": "A lesser-visited sanctuary with hills, streams and forest."
    },
    {
        "name": "Shimul Bagan",
        "district": "sunamganj",
        "type": "Seasonal flower garden",
        "description": "A striking red shimul flower landscape in the dry season."
    },
    {
        "name": "Jadukata River",
        "district": "sunamganj",
        "type": "River and mountain views",
        "description": "Clear river water with a dramatic mountain backdrop."
    },
    {
        "name": "Birishiri",
        "district": "netrokona",
        "type": "River and clay hills",
        "description": "Colorful clay hills and a calm river landscape."
    },
    {
        "name": "Susang Durgapur",
        "district": "netrokona",
        "type": "Hill and river",
        "description": "A scenic Garo hill area with rivers and local villages."
    },
    {
        "name": "Gajni Obokash Centre",
        "district": "sherpur",
        "type": "Lake and hills",
        "description": "A quiet lake, small hills and forest-like surroundings."
    },
    {
        "name": "Madhutila Eco Park",
        "district": "sherpur",
        "type": "Eco park and hills",
        "description": "A calm hill park with forest trails and valley views."
    },
    {
        "name": "Debotakhum",
        "district": "bandarban",
        "type": "Canyon and stream",
        "description": "A narrow canyon with clear water and impressive rock walls."
    },
    {
        "name": "Amiakhum",
        "district": "bandarban",
        "type": "Remote waterfall",
        "description": "A remote multi-tier waterfall in a beautiful forest valley."
    },
    {
        "name": "Dim Pahar",
        "district": "rangamati",
        "type": "Hill and lake view",
        "description": "A peaceful hill viewpoint overlooking Kaptai Lake."
    },
    {
        "name": "Peda Ting Ting",
        "district": "rangamati",
        "type": "Island and lake",
        "description": "A small lake island with a quiet, scenic atmosphere."
    },
    {
        "name": "Hazarikhil",
        "district": "chattogram",
        "type": "Forest and wildlife",
        "description": "A green forest area with wildlife and calm walking paths."
    },
    {
        "name": "Sonadia Island",
        "district": "cox's bazar",
        "type": "Island and coastal nature",
        "description": "A quiet island with beaches, dunes and migratory birds."
    },
    {
        "name": "Nijhum Dwip",
        "district": "noakhali",
        "type": "Island and mangrove",
        "description": "A serene island of mangroves, grasslands and deer."
    },
    {
        "name": "Wari-Bateshwar",
        "district": "narsingdi",
        "type": "Ancient archaeology",
        "description": "An ancient settlement with archaeological remains and history."
    },
    {
        "name": "Teota Zamindar Bari",
        "district": "manikganj",
        "type": "Historic palace",
        "description": "A beautiful old zamindar estate away from crowded routes."
    },
    {
        "name": "Kirtipasha Zamindar Bari",
        "district": "jhalokati",
        "type": "Historic palace",
        "description": "A heritage estate with old architecture and riverside scenery."
    },
    {
        "name": "Dighapatia Palace",
        "district": "natore",
        "type": "Historic palace",
        "description": "An elegant royal palace with gardens and classic architecture."
    },
    {
        "name": "Kusumba Mosque",
        "district": "naogaon",
        "type": "Historic mosque",
        "description": "A remarkable terracotta mosque in a quiet rural setting."
    }
]


district_extra_spots = {
    "dhaka": ["Bangabandhu Military Museum", "Suhrawardy Udyan"],
    "gazipur": ["Gazipur City Park", "Tongi Riverfront"],
    "narayanganj": ["Madan Mohan Temple", "Narayanganj Riverfront"],
    "manikganj": ["Gorai River", "Manikganj Central Park"],
    "munshiganj": ["Muktarpur Bridge", "Sirajdikhan"],
    "narsingdi": ["Narsingdi Riverfront", "Palash"],
    "tangail": ["Dhanbari Nawab Palace", "Bhuapur"],
    "kishoreganj": ["Pakundia", "Katiadi"],
    "faridpur": ["Faridpur Zila School", "Boalmari"],
    "madaripur": ["Shibchar", "Rajoir"],
    "rajbari": ["Baliakandi", "Goalanda"],
    "shariatpur": ["Damudya", "Zajira"],
    "gopalganj": ["Tungipara", "Kotalipara"],
    "mymensingh": ["Bhaluka", "Trishal"],
    "jamalpur": ["Islampur", "Sarishabari"],
    "sherpur": ["Nokla", "Jhenaigati"],
    "netrokona": ["Atpara", "Kalmakanda"],
    "chattogram": ["Chattogram Circuit House", "Batali Hill"],
    "cox's bazar": ["Teknaf", "Ramu"],
    "rangamati": ["Rangamati Lake", "Chakma Rajbari"],
    "bandarban": ["Ruma", "Thanchi"],
    "khagrachhari": ["Panichari", "Sajek Road"],
    "cumilla": ["Bardakhan", "Cumilla Cantonment"],
    "chandpur": ["Haimchar", "Shahbazpur"],
    "feni": ["Daganbhuiyan", "Feni Government College"],
    "lakshmipur": ["Ramgati", "Raipur"],
    "noakhali": ["Kabirhat", "Hatiya"],
    "brahmanbaria": ["Ashuganj", "Sarail"],
    "sylhet": ["Malnichora Tea Garden", "Khadimnagar National Park"],
    "moulvibazar": ["Srimangal Tea Garden", "Kamalganj"],
    "habiganj": ["Chunarughat", "Shayestaganj"],
    "sunamganj": ["Shantiganj", "Tahirpur"],
    "rajshahi": ["Rajshahi Zoo", "Durgapur"],
    "chapainawabganj": ["Shibganj", "Bholahat"],
    "naogaon": ["Atrai", "Raninagar"],
    "natore": ["Gurdaspur", "Singra"],
    "bogura": ["Sherpur", "Shibganj"],
    "joypurhat": ["Kalai", "Akkelpur"],
    "pabna": ["Ishwardi", "Bera"],
    "sirajganj": ["Belkuchi", "Kamarkhand"],
    "rangpur": ["Rangpur City Park", "Kawnia"],
    "dinajpur": ["Birampur", "Ghoraghat"],
    "gaibandha": ["Gobindaganj", "Palashbari"],
    "kurigram": ["Ulipur", "Bhurungamari"],
    "lalmonirhat": ["Hatibandha", "Patgram"],
    "nilphamari": ["Saidpur", "Jaldhaka"],
    "panchagarh": ["Debiganj", "Atwari"],
    "thakurgaon": ["Pirganj", "Baliadangi"],
    "khulna": ["Jahanabad", "Khalishpur"],
    "bagerhat": ["Chitalmari", "Morrelganj"],
    "satkhira": ["Kaliganj", "Debhata"],
    "jessore": ["Abhaynagar", "Keshabpur"],
    "narail": ["Lohagara", "Narail City Park"],
    "magura": ["Mohammadpur", "Magura Riverfront"],
    "jhenaidah": ["Maheshpur", "Harinakundu"],
    "chuadanga": ["Damurhuda", "Jiban Nagar"],
    "kushtia": ["Kumarkhali", "Kushtia Riverfront"],
    "meherpur": ["Gangni", "Meherpur Riverfront"],
    "barisal": ["Bakerganj", "Muladi"],
    "bhola": ["Daulatkhan", "Borhanuddin"],
    "patuakhali": ["Galachipa", "Kalapara"],
    "barguna": ["Amtali", "Patharghata"],
    "jhalokati": ["Rajapur", "Kathalia"],
    "pirojpur": ["Nazirpur", "Nesarabad"]
}


season_dataset = {
    "summer": {
        "name": "Summer",
        "months": "March to May",
        "aliases": ["summer", "গ্রীষ্ম", "গ্রীষ্মকাল"]
    },
    "monsoon": {
        "name": "Monsoon / Rainy",
        "months": "June to September",
        "aliases": ["monsoon", "rainy", "rainy season", "বর্ষা"]
    },
    "autumn": {
        "name": "Autumn",
        "months": "September to November",
        "aliases": ["autumn", "fall", "শরৎ"]
    },
    "late_autumn": {
        "name": "Late Autumn",
        "months": "October to November",
        "aliases": ["late autumn", "hemonto", "হেমন্ত"]
    },
    "winter": {
        "name": "Winter",
        "months": "November to February",
        "aliases": ["winter", "শীত", "শীতকাল"]
    },
    "spring": {
        "name": "Spring",
        "months": "February to April",
        "aliases": ["spring", "বসন্ত", "বসন্তকাল"]
    }
}


nationwide_season_places = {
    "summer": [
        {
            "place": "Sajek-Rangamati",
            "reason": "Cool hill air and wide mountain views."
        },
        {
            "place": "Nilgiri-Bandarban",
            "reason": "Cloud-covered hills and refreshing viewpoints."
        },
        {
            "place": "Cox's Bazar-Cox's Bazar",
            "reason": "Long beaches and sea breeze."
        },
        {
            "place": "Kuakata-Patuakhali",
            "reason": "Sunrise and sunset views over the Bay of Bengal."
        },
        {
            "place": "Srimangal-Moulvibazar",
            "reason": "Green tea gardens and shaded forest walks."
        },
        {
            "place": "Lalbagh Fort-Dhaka",
            "reason": "Historic architecture with indoor museum visits."
        },
        {
            "place": "Kaptai Lake-Rangamati",
            "reason": "Lake cruises and breezy hill scenery."
        },
        {
            "place": "Saint Martin's Island-Cox's Bazar",
            "reason": "Clear coastal scenery and island relaxation."
        },
        {
            "place": "Amiakhum-Bandarban",
            "reason": "A remote waterfall and forest trek in warm weather."
        },
        {
            "place": "Debotakhum-Bandarban",
            "reason": "A narrow canyon and cool stream for an adventurous day."
        },
        {
            "place": "Dim Pahar-Rangamati",
            "reason": "A hill viewpoint with lake scenery and sea-like horizons."
        },
        {
            "place": "Bhawal National Park-Gazipur",
            "reason": "Shaded forest trails close to Dhaka."
        },
        {
            "place": "Madhutila Eco Park-Sherpur",
            "reason": "Small hills, forest paths and quiet summer shade."
        },
        {
            "place": "Gajni Obokash Centre-Sherpur",
            "reason": "A calm lake and hill landscape for a relaxed summer trip."
        }
    ],
    "monsoon": [
        {
            "place": "Ratargul-Sylhet",
            "reason": "A flooded swamp forest with lush green scenery."
        },
        {
            "place": "Tanguar Haor-Sunamganj",
            "reason": "Wide wetlands, floating villages and rainy-season beauty."
        },
        {
            "place": "Bichanakandi-Sylhet",
            "reason": "Clear streams and stone landscapes after rainfall."
        },
        {
            "place": "Jaflong-Sylhet",
            "reason": "Green hills and a lively river in the rainy season."
        },
        {
            "place": "Lalakhal-Sylhet",
            "reason": "Emerald river water and surrounding hills."
        },
        {
            "place": "Madhabpur Lake-Moulvibazar",
            "reason": "A green lake framed by tea gardens."
        },
        {
            "place": "Nijhum Dwip-Noakhali",
            "reason": "Mangroves, grasslands and coastal wildlife."
        },
        {
            "place": "Sundarbans-Bagerhat",
            "reason": "Dense mangroves and river channels during the wet season."
        },
        {
            "place": "Hamham Falls-Moulvibazar",
            "reason": "A forest waterfall with strong flow after monsoon rain."
        },
        {
            "place": "Hum Hum Falls-Moulvibazar",
            "reason": "A remote waterfall reached through lush rainy-season forest."
        },
        {
            "place": "Nafa-khum-Bandarban",
            "reason": "A powerful waterfall in a green hilly landscape."
        },
        {
            "place": "Kaptai Lake-Rangamati",
            "reason": "Full lakeside scenery and misty hill views."
        },
        {
            "place": "Boga Lake-Bandarban",
            "reason": "Cloud-covered mountain lake scenery."
        },
        {
            "place": "Jadukata River-Sunamganj",
            "reason": "Clear river water with a dramatic rainy-season backdrop."
        }
    ],
    "autumn": [
        {
            "place": "Paharpur-Naogaon",
            "reason": "Comfortable weather for exploring ancient ruins."
        },
        {
            "place": "Mahasthangarh-Bogura",
            "reason": "Green archaeological landscapes and historic sites."
        },
        {
            "place": "Kantajew Temple-Dinajpur",
            "reason": "Detailed terracotta architecture under clear skies."
        },
        {
            "place": "Puthia-Rajshahi",
            "reason": "Temple architecture and quiet village scenery."
        },
        {
            "place": "Sonargaon-Narayanganj",
            "reason": "Folk heritage and old architecture in pleasant weather."
        },
        {
            "place": "Mainamati-Cumilla",
            "reason": "Ancient Buddhist remains and peaceful green grounds."
        },
        {
            "place": "Shat Gombuj Mosque-Bagerhat",
            "reason": "A UNESCO heritage mosque with calm surroundings."
        },
        {
            "place": "Kusumba Mosque-Naogaon",
            "reason": "Distinctive terracotta work in a rural setting."
        },
        {
            "place": "Dighapatia Palace-Natore",
            "reason": "Royal architecture with peaceful autumn gardens."
        },
        {
            "place": "Rabindra Kachharibari-Kushtia",
            "reason": "Literary heritage and quiet cultural surroundings."
        },
        {
            "place": "Lalon Shrine-Kushtia",
            "reason": "Folk culture and spiritual heritage in mild weather."
        },
        {
            "place": "Teota Zamindar Bari-Manikganj",
            "reason": "A historic zamindar estate with old architecture."
        },
        {
            "place": "Kirtipasha Zamindar Bari-Jhalokati",
            "reason": "A heritage palace with riverside scenery."
        },
        {
            "place": "Baliati Palace-Manikganj",
            "reason": "Large colonial-era rooms and decorative heritage details."
        }
    ],
    "late_autumn": [
        {
            "place": "Shimul Bagan-Sunamganj",
            "reason": "Red shimul flowers brighten the dry landscape."
        },
        {
            "place": "Niladri Lake-Sunamganj",
            "reason": "Clear lake water and peaceful hill scenery."
        },
        {
            "place": "Boga Lake-Bandarban",
            "reason": "A high mountain lake with cool autumn air."
        },
        {
            "place": "Dighapatia Palace-Natore",
            "reason": "Royal architecture and gardens in mild weather."
        },
        {
            "place": "Nafakhum-Bandarban",
            "reason": "A dramatic waterfall with comfortable trekking weather."
        },
        {
            "place": "Madhupur National Park-Tangail",
            "reason": "Forest trails and scenic woodland."
        },
        {
            "place": "Birishiri-Netrokona",
            "reason": "Colorful clay hills and a calm river landscape."
        },
        {
            "place": "Banglabandha-Panchagarh",
            "reason": "A northern border landscape and open horizons."
        },
        {
            "place": "Shah Jalal Mazar-Sylhet",
            "reason": "A major spiritual landmark with calm late-autumn weather."
        },
        {
            "place": "Durgapur-Netrokona",
            "reason": "Clay hills and rural landscapes near the Garo foothills."
        },
        {
            "place": "Peda Ting Ting-Rangamati",
            "reason": "A quiet lake island with scenic autumn light."
        },
        {
            "place": "Narayanganj Riverfront-Narayanganj",
            "reason": "River views and local waterfront atmosphere."
        },
        {
            "place": "Hazarikhil-Chattogram",
            "reason": "Forest paths and wildlife in a peaceful setting."
        },
        {
            "place": "Debotakhum-Bandarban",
            "reason": "A scenic canyon and clear stream in cool weather."
        }
    ],
    "winter": [
        {
            "place": "Sundarbans-Bagerhat",
            "reason": "Dry-season wildlife viewing and mangrove boat trips."
        },
        {
            "place": "Cox's Bazar-Cox's Bazar",
            "reason": "Comfortable beach weather and clear coastal views."
        },
        {
            "place": "Saint Martin's Island-Cox's Bazar",
            "reason": "Clear sea conditions and island exploration."
        },
        {
            "place": "Kuakata-Patuakhali",
            "reason": "Cool seaside weather and sunrise-sunset viewpoints."
        },
        {
            "place": "Sajek-Rangamati",
            "reason": "Cool mountain mornings and broad valley views."
        },
        {
            "place": "Paharpur-Naogaon",
            "reason": "Comfortable archaeology visits in dry weather."
        },
        {
            "place": "Boga Lake-Bandarban",
            "reason": "Crisp winter air and mountain trekking."
        },
        {
            "place": "Srimangal-Moulvibazar",
            "reason": "Tea gardens, forest walks and pleasant cool weather."
        },
        {
            "place": "Ramsagar National Park-Dinajpur",
            "reason": "A large historic lake and calm winter landscape."
        },
        {
            "place": "Tajhat Palace-Rangpur",
            "reason": "An ornate palace and museum in dry winter weather."
        },
        {
            "place": "Chalan Beel-Pabna",
            "reason": "Wide wetland scenery and seasonal birdlife."
        },
        {
            "place": "Bangabandhu Bridge-Sirajganj",
            "reason": "A major river crossing with broad Jamuna views."
        },
        {
            "place": "Nijhum Dwip-Noakhali",
            "reason": "Mangroves, deer and quiet island beaches."
        },
        {
            "place": "Mainamati-Cumilla",
            "reason": "Comfortable archaeological walks and green grounds."
        }
    ],
    "spring": [
        {
            "place": "Shimul Bagan-Sunamganj",
            "reason": "Red shimul flowers appear across the countryside."
        },
        {
            "place": "Madhupur National Park-Tangail",
            "reason": "Fresh forest greenery and easy walking trails."
        },
        {
            "place": "Sajek-Rangamati",
            "reason": "Clear mountain scenery before the monsoon."
        },
        {
            "place": "Ratargul-Sylhet",
            "reason": "Green swamp forest with calm water."
        },
        {
            "place": "Rajshahi-Rajshahi",
            "reason": "Mango orchards and historic landmarks."
        },
        {
            "place": "Lalon Shrine-Kushtia",
            "reason": "Culture and folk music in mild spring weather."
        },
        {
            "place": "Bhawal National Park-Gazipur",
            "reason": "Forest trails and greenery near Dhaka."
        },
        {
            "place": "Sonargaon-Narayanganj",
            "reason": "Historic places and folk culture in pleasant weather."
        },
        {
            "place": "Kusumba Mosque-Naogaon",
            "reason": "Terracotta architecture in a quiet rural setting."
        },
        {
            "place": "Dighapatia Palace-Natore",
            "reason": "Royal architecture and garden scenery."
        },
        {
            "place": "Lalmai Hills-Cumilla",
            "reason": "Green hill scenery and wide views in mild weather."
        },
        {
            "place": "Bichanakandi-Sylhet",
            "reason": "Clear spring streams and stone landscapes."
        },
        {
            "place": "Tanguar Haor-Sunamganj",
            "reason": "Fresh wetlands and peaceful boat journeys."
        },
        {
            "place": "Shashi Lodge-Mymensingh",
            "reason": "A historic palace surrounded by green spring scenery."
        }
    ]
}


recent_cost_profiles = {
    "budget": {
        "food_cost": 420,
        "local_transport_cost": 120,
        "accommodation_cost": 650
    },
    "standard": {
        "food_cost": 500,
        "local_transport_cost": 180,
        "accommodation_cost": 800
    },
    "tourist": {
        "food_cost": 580,
        "local_transport_cost": 240,
        "accommodation_cost": 950
    }
}

accommodation_cost_multipliers = {
    "luxury": 3.5,
    "high": 2.5,
    "mid": 1.5,
    "low": 1.0
}

travel_mode_multipliers = {
    "plane": 3.2,
    "bus": 1.0,
    "train": 0.75
}


# Estimated one-way transport from Dhaka, daily spending and overnight
# cost in BDT. These values are basic-mode planning estimates, not live fares.
district_trip_estimates = {
    "dhaka": {"transport_from_dhaka": 0, "daily_cost": 2200,
              "night_cost": 1200},
    "gazipur": {"transport_from_dhaka": 400, "daily_cost": 1800,
                "night_cost": 1000},
    "narayanganj": {"transport_from_dhaka": 250, "daily_cost": 1800,
                    "night_cost": 1000},
    "manikganj": {"transport_from_dhaka": 500, "daily_cost": 1600,
                  "night_cost": 900},
    "munshiganj": {"transport_from_dhaka": 350, "daily_cost": 1600,
                   "night_cost": 900},
    "narsingdi": {"transport_from_dhaka": 400, "daily_cost": 1600,
                  "night_cost": 900},
    "tangail": {"transport_from_dhaka": 600, "daily_cost": 1700,
                "night_cost": 950},
    "kishoreganj": {"transport_from_dhaka": 900, "daily_cost": 1600,
                    "night_cost": 900},
    "faridpur": {"transport_from_dhaka": 800, "daily_cost": 1600,
                 "night_cost": 900},
    "madaripur": {"transport_from_dhaka": 900, "daily_cost": 1600,
                  "night_cost": 900},
    "rajbari": {"transport_from_dhaka": 900, "daily_cost": 1600,
                "night_cost": 900},
    "shariatpur": {"transport_from_dhaka": 900, "daily_cost": 1600,
                   "night_cost": 900},
    "gopalganj": {"transport_from_dhaka": 1000, "daily_cost": 1600,
                  "night_cost": 900},
    "mymensingh": {"transport_from_dhaka": 1300, "daily_cost": 1700,
                   "night_cost": 950},
    "jamalpur": {"transport_from_dhaka": 1400, "daily_cost": 1600,
                 "night_cost": 900},
    "sherpur": {"transport_from_dhaka": 1500, "daily_cost": 1600,
                "night_cost": 900},
    "netrokona": {"transport_from_dhaka": 1600, "daily_cost": 1600,
                  "night_cost": 900},
    "chattogram": {"transport_from_dhaka": 700, "daily_cost": 2500,
                   "night_cost": 1400},
    "cox's bazar": {"transport_from_dhaka": 900, "daily_cost": 2800,
                    "night_cost": 1600},
    "rangamati": {"transport_from_dhaka": 1100, "daily_cost": 2400,
                  "night_cost": 1400},
    "bandarban": {"transport_from_dhaka": 1300, "daily_cost": 2400,
                  "night_cost": 1400},
    "khagrachhari": {"transport_from_dhaka": 1200, "daily_cost": 2200,
                     "night_cost": 1200},
    "cumilla": {"transport_from_dhaka": 450, "daily_cost": 1900,
                "night_cost": 1100},
    "chandpur": {"transport_from_dhaka": 450, "daily_cost": 1800,
                 "night_cost": 1000},
    "feni": {"transport_from_dhaka": 500, "daily_cost": 1800,
             "night_cost": 1000},
    "lakshmipur": {"transport_from_dhaka": 500, "daily_cost": 1800,
                   "night_cost": 1000},
    "noakhali": {"transport_from_dhaka": 550, "daily_cost": 1900,
                 "night_cost": 1100},
    "brahmanbaria": {"transport_from_dhaka": 400, "daily_cost": 1800,
                     "night_cost": 1000},
    "sylhet": {"transport_from_dhaka": 1500, "daily_cost": 2400,
               "night_cost": 1400},
    "moulvibazar": {"transport_from_dhaka": 1700, "daily_cost": 2200,
                    "night_cost": 1300},
    "habiganj": {"transport_from_dhaka": 1600, "daily_cost": 2100,
                 "night_cost": 1200},
    "sunamganj": {"transport_from_dhaka": 1800, "daily_cost": 2200,
                  "night_cost": 1300},
    "rajshahi": {"transport_from_dhaka": 1700, "daily_cost": 2200,
                 "night_cost": 1300},
    "chapainawabganj": {"transport_from_dhaka": 1900,
                        "daily_cost": 2100, "night_cost": 1200},
    "naogaon": {"transport_from_dhaka": 1600, "daily_cost": 2100,
                "night_cost": 1200},
    "natore": {"transport_from_dhaka": 1600, "daily_cost": 2100,
               "night_cost": 1200},
    "bogura": {"transport_from_dhaka": 1400, "daily_cost": 2100,
               "night_cost": 1200},
    "joypurhat": {"transport_from_dhaka": 1500, "daily_cost": 2000,
                  "night_cost": 1100},
    "pabna": {"transport_from_dhaka": 1200, "daily_cost": 2000,
              "night_cost": 1100},
    "sirajganj": {"transport_from_dhaka": 1100, "daily_cost": 2000,
                  "night_cost": 1100},
    "rangpur": {"transport_from_dhaka": 1700, "daily_cost": 2100,
                "night_cost": 1200},
    "dinajpur": {"transport_from_dhaka": 1800, "daily_cost": 2100,
                 "night_cost": 1200},
    "gaibandha": {"transport_from_dhaka": 1600, "daily_cost": 2000,
                  "night_cost": 1100},
    "kurigram": {"transport_from_dhaka": 1900, "daily_cost": 2000,
                 "night_cost": 1100},
    "lalmonirhat": {"transport_from_dhaka": 1800, "daily_cost": 2000,
                    "night_cost": 1100},
    "nilphamari": {"transport_from_dhaka": 1700, "daily_cost": 2000,
                   "night_cost": 1100},
    "panchagarh": {"transport_from_dhaka": 2100, "daily_cost": 2000,
                   "night_cost": 1100},
    "thakurgaon": {"transport_from_dhaka": 2000, "daily_cost": 2000,
                   "night_cost": 1100},
    "khulna": {"transport_from_dhaka": 1300, "daily_cost": 2200,
               "night_cost": 1300},
    "bagerhat": {"transport_from_dhaka": 1400, "daily_cost": 2200,
                 "night_cost": 1300},
    "satkhira": {"transport_from_dhaka": 1500, "daily_cost": 2100,
                 "night_cost": 1200},
    "jessore": {"transport_from_dhaka": 1100, "daily_cost": 2100,
                "night_cost": 1200},
    "narail": {"transport_from_dhaka": 1200, "daily_cost": 2000,
               "night_cost": 1100},
    "magura": {"transport_from_dhaka": 1100, "daily_cost": 2000,
               "night_cost": 1100},
    "jhenaidah": {"transport_from_dhaka": 1100, "daily_cost": 2000,
                  "night_cost": 1100},
    "chuadanga": {"transport_from_dhaka": 1200, "daily_cost": 2000,
                  "night_cost": 1100},
    "kushtia": {"transport_from_dhaka": 1000, "daily_cost": 2000,
                "night_cost": 1100},
    "meherpur": {"transport_from_dhaka": 1200, "daily_cost": 2000,
                 "night_cost": 1100},
    "barisal": {"transport_from_dhaka": 1000, "daily_cost": 2100,
                "night_cost": 1200},
    "bhola": {"transport_from_dhaka": 1200, "daily_cost": 2100,
              "night_cost": 1200},
    "patuakhali": {"transport_from_dhaka": 1100, "daily_cost": 2100,
                   "night_cost": 1200},
    "barguna": {"transport_from_dhaka": 1200, "daily_cost": 2100,
                "night_cost": 1200},
    "jhalokati": {"transport_from_dhaka": 1050, "daily_cost": 2100,
                  "night_cost": 1200},
    "pirojpur": {"transport_from_dhaka": 1100, "daily_cost": 2100,
                 "night_cost": 1200}
}


def get_district_data(message):
    msg = message.lower()

    for district_key, district in bangladesh_districts.items():
        search_names = [district_key] + district["aliases"]
        if any(name in msg for name in search_names):
            return district

    return None


def get_district_spots(district_key, district=None):
    district = district or bangladesh_districts[district_key]
    return district["spots"] + district_extra_spots.get(district_key, [])


def get_season_request(message):
    msg = message.lower()

    if any(keyword in msg for keyword in
           ["all seasons", "every season", "season wise", "season-wise",
            "সব ঋতু", "সব मौसम"]):
        return "all"

    season_matches = []
    for season_key, season in season_dataset.items():
        for alias in season["aliases"]:
            if alias in msg:
                season_matches.append((len(alias), season_key))

    if season_matches:
        _, season_key = max(season_matches)
        return season_key

    return None


def get_district_season_spots(district_key, season_key):
    district_spots = get_district_spots(district_key)
    season_keys = list(season_dataset)
    district_offset = sum(ord(char) for char in district_key) % len(season_keys)
    season_index = season_keys.index(season_key)

    return [
        spot for index, spot in enumerate(district_spots)
        if (index + district_offset) % len(season_keys) == season_index
    ]


def get_district_season_catalog(district_key):
    return {
        season_key: get_district_season_spots(district_key, season_key)
        for season_key in season_dataset
    }


def get_trip_estimate(district_key):
    return district_trip_estimates[district_key]


def get_recent_cost_profile(district_key):
    estimate = get_trip_estimate(district_key)

    if estimate["night_cost"] >= 1400 or estimate["daily_cost"] >= 2400:
        profile_name = "tourist"
    elif estimate["night_cost"] >= 1200 or estimate["daily_cost"] >= 2100:
        profile_name = "standard"
    else:
        profile_name = "budget"

    return recent_cost_profiles[profile_name]


def get_recent_travel_fare(district_key, travel_mode="bus"):
    transport_from_dhaka = get_trip_estimate(
        district_key
    )["transport_from_dhaka"]

    if transport_from_dhaka == 0:
        return 0

    if travel_mode not in travel_mode_multipliers:
        raise ValueError("Unsupported travel mode")

    base_fare = max(120, round(transport_from_dhaka * 0.55))
    return round(base_fare * travel_mode_multipliers[travel_mode])


def estimate_route_cost(from_key, to_key, travel_mode="bus"):
    if from_key == to_key:
        return 0

    from_cost = get_recent_travel_fare(from_key, travel_mode)
    to_cost = get_recent_travel_fare(to_key, travel_mode)

    if from_key == "dhaka":
        return to_cost
    if to_key == "dhaka":
        return from_cost

    return round((from_cost + to_cost) * 0.45)


def allocate_spots_to_days(spots, days):
    day_spots = [[] for _ in range(days)]

    for index, spot in enumerate(spots):
        day_spots[index % days].append(spot)

    return day_spots


def get_trip_plan_reply(trip_plan):
    if not isinstance(trip_plan, dict):
        return "Please select a starting district and destination district."

    from_key = str(trip_plan.get("from", "")).lower().strip()
    to_key = str(trip_plan.get("to", "")).lower().strip()

    if from_key not in bangladesh_districts:
        return "Please select a valid starting district."
    if to_key not in bangladesh_districts:
        return "Please select a valid destination district."

    try:
        days = int(trip_plan.get("days"))
        nights = int(trip_plan.get("nights"))
    except (TypeError, ValueError):
        return "Days and nights must be whole numbers."

    if days < 1 or days > 30:
        return "Please choose between 1 and 30 travel days."
    if nights < 0 or nights > 30:
        return "Please choose between 0 and 30 nights."
    if nights > days:
        return "Nights cannot be greater than the number of travel days."

    accommodation_level = str(
        trip_plan.get("accommodation_level", "low")
    ).lower().strip()
    travel_mode = str(
        trip_plan.get("travel_mode", "bus")
    ).lower().strip()

    if accommodation_level not in accommodation_cost_multipliers:
        return "Please choose a valid accommodation level."
    if travel_mode not in travel_mode_multipliers:
        return "Please choose a valid travel mode."

    origin = bangladesh_districts[from_key]
    destination = bangladesh_districts[to_key]
    destination_estimate = get_recent_cost_profile(to_key)
    route_cost = estimate_route_cost(
        from_key, to_key, travel_mode
    )
    food_cost = destination_estimate["food_cost"] * days
    local_transport_cost = (
        destination_estimate["local_transport_cost"] * days
    )
    accommodation_cost = round(
        destination_estimate["accommodation_cost"] *
        accommodation_cost_multipliers[accommodation_level] * nights
    )
    total_cost = (
        route_cost + food_cost + local_transport_cost +
        accommodation_cost
    )

    spots = get_district_spots(to_key, destination)
    day_spots = allocate_spots_to_days(spots, days)
    day_plan = []

    for index, assigned_spots in enumerate(day_spots, start=1):
        if assigned_spots:
            places = ", ".join(assigned_spots)
        else:
            places = "Flexible local exploration or rest"
        day_plan.append(f"Day {index}: {places}")

    night_plan = [
        f"Night {index}: Overnight stay in {destination['name']}"
        for index in range(1, nights + 1)
    ]

    all_spots = "\n".join(
        f"{index}. {spot}"
        for index, spot in enumerate(spots, start=1)
    )

    return (
        f"🗺️ Basic Trip Plan: {origin['name']} → "
        f"{destination['name']}\n\n"
        f"Duration: {days} day(s), {nights} night(s)\n\n"
        f"Accommodation: {accommodation_level.title()}\n"
        f"Travel mode: {travel_mode.title()}\n\n"
        "Tourist destinations in this place:\n"
        f"{all_spots}\n\n"
        "Day-wise spending plan:\n"
        f"{chr(10).join(day_plan)}\n\n"
        "Night-wise stay plan:\n"
        f"{chr(10).join(night_plan) if night_plan else 'No overnight stay'}\n\n"
        "Estimated cost (BDT):\n"
        f"- Recent {travel_mode} fare from {origin['name']}: "
        f"৳{route_cost:,}\n"
        f"- Food ({days} day(s)): ৳{food_cost:,}\n"
        f"- Local transport ({days} day(s)): "
        f"৳{local_transport_cost:,}\n"
        f"- Accommodation ({nights} night(s)): "
        f"৳{accommodation_cost:,}\n"
        f"- Estimated trip total: ৳{total_cost:,}\n\n"
        "Costs use recent mode-adjusted fares for travel, food, "
        "local transport and accommodation. "
        "Live fares and hotel prices may change."
    )


def district_spots_reply(message):
    district = get_district_data(message)
    if not district:
        return None

    district_spots = get_district_spots(
        next(
            key for key, data in bangladesh_districts.items()
            if data["name"] == district["name"]
        ),
        district
    )
    spots = "\n".join(
        f"{index}. {spot}"
        for index, spot in enumerate(district_spots, start=1)
    )

    return (
        f"📍 Tourist spots in {district['name']} District:\n\n"
        f"{spots}\n\n"
        "These places are from the GlobeTrek Bangladesh basic-mode dataset."
    )


def season_spots_reply(message):
    season_key = get_season_request(message)
    if not season_key:
        return None

    district = get_district_data(message)
    if not district:
        if season_key == "all":
            sections = []
            for key, season in season_dataset.items():
                place_lines = "\n".join(
                    f"- {item['place']} — {item['reason']}"
                    for item in nationwide_season_places[key]
                )
                sections.append(
                    f"{season['name']} ({season['months']}):\n"
                    f"{place_lines}"
                )

            return (
                "🌦️ Season-wise places to travel across Bangladesh:\n\n"
                f"{chr(10).join(sections)}\n\n"
                "These destinations are from the GlobeTrek basic-mode "
                "nationwide season dataset."
            )

        season = season_dataset[season_key]
        place_lines = "\n".join(
            f"{index}. {item['place']} — {item['reason']}"
            for index, item in enumerate(
                nationwide_season_places[season_key], start=1
            )
        )

        return (
            f"🌦️ {season['name']} places to travel across Bangladesh\n"
            f"Season: {season['months']}\n\n"
            f"{place_lines}\n\n"
            "These destinations are from the GlobeTrek basic-mode "
            "nationwide season dataset."
        )

    district_key = next(
        key for key, data in bangladesh_districts.items()
        if data["name"] == district["name"]
    )

    if season_key == "all":
        season_sections = []
        for key, season in season_dataset.items():
            spots = get_district_season_spots(district_key, key)
            spot_lines = "\n".join(
                f"- {spot}" for spot in spots
            )
            season_sections.append(
                f"{season['name']} ({season['months']}):\n{spot_lines}"
            )

        return (
            f"🌦️ Season-wise tourist spots in {district['name']} District:\n\n"
            f"{chr(10).join(season_sections)}\n\n"
            "These recommendations are from the GlobeTrek basic-mode "
            "season dataset."
        )

    season = season_dataset[season_key]
    spots = get_district_season_spots(district_key, season_key)
    spot_lines = "\n".join(
        f"{index}. {spot}"
        for index, spot in enumerate(spots, start=1)
    )

    return (
        f"🌦️ {season['name']} tourist spots in "
        f"{district['name']} District\n"
        f"Season: {season['months']}\n\n"
        f"{spot_lines}\n\n"
        "These recommendations are from the GlobeTrek basic-mode "
        "season dataset."
    )


def hidden_gems_reply(message):
    msg = message.lower()
    hidden_keywords = ["hidden", "unknown", "secret", "কম পরিচিত",
                       "less-hyped", "less hyped"]

    if not any(keyword in msg for keyword in hidden_keywords):
        return None

    district = get_district_data(message)
    gems = hidden_gems

    if district:
        district_key = next(
            key for key, data in bangladesh_districts.items()
            if data["name"] == district["name"]
        )
        gems = [
            gem for gem in hidden_gems
            if gem["district"] == district_key
        ]

    if not gems:
        return (
            f"💎 No hidden-gem dataset entries were found for "
            f"{district['name']} District yet.\n\n"
            "Try another district or ask for all Bangladesh hidden gems."
        )

    gem_lines = []
    for gem in gems:
        district_name = bangladesh_districts[gem["district"]]["name"]
        gem_lines.append(
            f"- {gem['name']} ({district_name}) — "
            f"{gem['type']}: {gem['description']}"
        )

    heading = (
        f"💎 Beautiful, less-hyped places in {district['name']} District:"
        if district else
        "💎 Beautiful, less-hyped places in Bangladesh:"
    )

    return (
        f"{heading}\n\n"
        f"{chr(10).join(gem_lines)}\n\n"
        "These places are selected from the GlobeTrek basic-mode "
        "hidden-gem dataset."
    )


def basic_bot(message, filters=None):

    msg = message.lower()
    filters = filters or {}

    for faq in faq_dataset:
        if any(keyword in msg for keyword in faq["keywords"]):
            return faq["answer"]

    # Bangladesh hidden gems
    hidden_gems_result = hidden_gems_reply(message)
    if hidden_gems_result:
        return hidden_gems_result

    # Bangladesh season-wise tourist spots
    season_reply = season_spots_reply(message)
    if season_reply:
        return season_reply

    # Greetings
    if any(word in msg for word in
           ["hello", "hi", "হ্যালো", "হাই", "আসসালামু"]):
        return (
            "Hello! Welcome to GlobeTrek AI! 🌍\n\n"
            "আমি তোমার Personal Travel Assistant। "
            "তুমি কোথায় ঘুরতে যেতে চাও?"
        )

    # Bangladesh district tourist spots
    district_reply = district_spots_reply(message)
    if district_reply:
        return district_reply

    # Destination search
    if any(word in msg for word in
           ["destination", "কোথায়", "ঘুরতে", "place", "suggest"]):

        filtered_destinations = destinations
        country = filters.get("country", "bangladesh").lower()
        travel_type = filters.get("type", "any").lower()
        budget = filters.get("budget", "any").lower()

        filtered_destinations = {
            name: data for name, data in destinations.items()
            if (country == "any" or data["country"].lower() == country)
            and (travel_type == "any" or travel_type in data["type"].lower())
            and (budget == "any" or data["budget"].lower() == budget)
        }

        places = "\n".join(
            f"📍 {format_destination_name(name)}"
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
        place_name = name.split("-", 1)[0]
        search_names = [name, place_name] + data.get("aliases", [])
        if any(search_name in msg for search_name in search_names):
            return (
                f"📍 {format_destination_name(name)}\n\n"
                f"Country: {data['country']}\n"
                f"Travel Type: {data['type']}\n"
                f"Best Time: {data['best_time']}\n\n"
                "তুমি কি এই জায়গার জন্য সম্পূর্ণ "
                "Travel Plan চাও?"
            )

    return (
        "আমি Bangladesh Basic Mode-এ তোমাকে District-wise tourist spots, "
        "Travel Planning, Budget, Solo Travel এবং Route সম্পর্কে "
        "সাহায্য করতে পারি।\n\n"
        "District-এর নাম লিখে Tourist Spots জিজ্ঞেস করো, "
        "যেমন: Tourist spots in Dhaka."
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


def get_bangladesh_district_catalog():
    return [
        {
            "key": district_key,
            "name": district["name"],
            "sample_question": (
                f"Tourist spots in {district['name']} District"
            ),
            "spots": get_district_spots(district_key, district),
            "trip_estimate": {
                "travel_fare": get_recent_travel_fare(district_key),
                **get_recent_cost_profile(district_key)
            }
        }
        for district_key, district in bangladesh_districts.items()
    ]


def get_bangladesh_season_catalog():
    return {
        "seasons": [
            {
                "key": season_key,
                "name": season["name"],
                "months": season["months"],
                "aliases": season["aliases"]
            }
            for season_key, season in season_dataset.items()
        ],
        "districts": {
            district_key: get_district_season_catalog(district_key)
            for district_key in bangladesh_districts
        },
        "bangladesh_places": nationwide_season_places
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/bangladesh/districts")
def bangladesh_districts_catalog():
    return jsonify({
        "districts": get_bangladesh_district_catalog()
    })


@app.route("/bangladesh/seasons")
def bangladesh_seasons_catalog():
    return jsonify(get_bangladesh_season_catalog())


@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json()

    message = data.get("message", "").strip()
    mode = data.get("mode", "basic")
    history = data.get("history", [])
    filters = data.get("filters")
    trip_plan = data.get("trip_plan")
    if not isinstance(filters, dict):
        filters = {}

    if not message:
        return jsonify({"reply": "Please enter a message."}), 400

    try:
        if mode == "basic" and isinstance(trip_plan, dict):
            reply = get_trip_plan_reply(trip_plan)
        elif mode == "ai" and ai_client:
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
