from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional, List
import jwt
import datetime
import httpx
import json
import os
import re

app = FastAPI(title="Real Estate AI Chatbot API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── CONFIG ────────────────────────────────────────────────────────────────────
SECRET_KEY  = os.getenv("JWT_SECRET", "estate-secret-key-2025")
ALGORITHM   = "HS256"
TOKEN_EXPIRE_HOURS = 24

# Read key from env OR from a local .env file if present
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
if not GEMINI_API_KEY:
    try:
        with open(".env") as f:
            for line in f:
                line = line.strip()
                if line.startswith("GEMINI_API_KEY="):
                    GEMINI_API_KEY = line.split("=", 1)[1].strip().strip('"').strip("'")
    except FileNotFoundError:
        pass

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"

security = HTTPBearer()

# ── LISTINGS DB ───────────────────────────────────────────────────────────────
FAKE_USERS = {
    "demo@estate.com":  {"password": "demo123",  "name": "Demo User",   "id": 1},
    "agent@estate.com": {"password": "agent123", "name": "Agent Smith", "id": 2},
}

LISTINGS = [
    # ── MUMBAI ────────────────────────────────────────────────────────────────
    {"id":1, "title":"Luxury 3BHK Apartment",    "type":"apartment", "bhk":3,"price":8500000, "location":"Bandra West, Mumbai",   "area":1450,"amenities":["gym","pool","parking"],                    "furnished":True, "for_sale":True},
    {"id":2, "title":"Cozy 1BHK Studio",         "type":"apartment", "bhk":1,"price":2200000, "location":"Andheri East, Mumbai",  "area":550, "amenities":["parking"],                                "furnished":False,"for_sale":True},
    {"id":3, "title":"Spacious 4BHK Villa",       "type":"villa",     "bhk":4,"price":25000000,"location":"Juhu, Mumbai",          "area":3200,"amenities":["pool","garden","gym","parking"],           "furnished":True, "for_sale":True},
    {"id":4, "title":"Modern 2BHK Flat",          "type":"apartment", "bhk":2,"price":4500000, "location":"Powai, Mumbai",         "area":980, "amenities":["gym","parking"],                          "furnished":True, "for_sale":False},
    {"id":5, "title":"Budget 2BHK",               "type":"apartment", "bhk":2,"price":3200000, "location":"Thane, Mumbai",         "area":850, "amenities":["parking"],                                "furnished":False,"for_sale":True},
    {"id":6, "title":"Premium Penthouse",          "type":"penthouse", "bhk":5,"price":55000000,"location":"Worli, Mumbai",         "area":5000,"amenities":["pool","gym","garden","parking","terrace"],"furnished":True, "for_sale":True},
    {"id":7, "title":"Independent House 3BHK",    "type":"house",     "bhk":3,"price":12000000,"location":"Navi Mumbai",            "area":1800,"amenities":["garden","parking"],                       "furnished":False,"for_sale":True},
    {"id":8, "title":"Affordable 1BHK",           "type":"apartment", "bhk":1,"price":1800000, "location":"Borivali, Mumbai",      "area":480, "amenities":[],                                         "furnished":False,"for_sale":True},

    # ── DELHI ─────────────────────────────────────────────────────────────────
    {"id":9, "title":"Elegant 3BHK Builder Floor","type":"apartment", "bhk":3,"price":9500000, "location":"South Extension, Delhi","area":1600,"amenities":["parking","gym"],                          "furnished":True, "for_sale":True},
    {"id":10,"title":"Affordable 2BHK DDA Flat",  "type":"apartment", "bhk":2,"price":4200000, "location":"Rohini, Delhi",         "area":900, "amenities":["parking"],                                "furnished":False,"for_sale":True},
    {"id":11,"title":"Spacious 4BHK Bungalow",    "type":"house",     "bhk":4,"price":38000000,"location":"Vasant Vihar, Delhi",   "area":4000,"amenities":["garden","parking","gym"],                 "furnished":True, "for_sale":True},
    {"id":12,"title":"Studio Apartment for Rent", "type":"apartment", "bhk":1,"price":1500000, "location":"Lajpat Nagar, Delhi",   "area":400, "amenities":["parking"],                                "furnished":True, "for_sale":False},
    {"id":13,"title":"Luxury 5BHK Penthouse",     "type":"penthouse", "bhk":5,"price":75000000,"location":"Defence Colony, Delhi", "area":5500,"amenities":["pool","gym","terrace","parking","garden"],"furnished":True, "for_sale":True},
    {"id":14,"title":"Budget 1BHK Near Metro",    "type":"apartment", "bhk":1,"price":2800000, "location":"Dwarka, Delhi",         "area":500, "amenities":["parking"],                                "furnished":False,"for_sale":True},
    {"id":15,"title":"3BHK Independent Floor",    "type":"house",     "bhk":3,"price":13500000,"location":"Pitampura, Delhi",      "area":1700,"amenities":["parking","garden"],                       "furnished":False,"for_sale":True},
    {"id":16,"title":"Premium 2BHK Flat",         "type":"apartment", "bhk":2,"price":6800000, "location":"Saket, Delhi",          "area":1100,"amenities":["gym","pool","parking"],                   "furnished":True, "for_sale":True},

    # ── NOIDA (NCR) ───────────────────────────────────────────────────────────
    {"id":17,"title":"Modern 3BHK High-Rise",     "type":"apartment", "bhk":3,"price":7200000, "location":"Sector 137, Noida",    "area":1550,"amenities":["gym","pool","parking"],                    "furnished":True, "for_sale":True},
    {"id":18,"title":"Budget 2BHK Apartment",     "type":"apartment", "bhk":2,"price":3800000, "location":"Sector 62, Noida",     "area":950, "amenities":["parking"],                                "furnished":False,"for_sale":True},
    {"id":19,"title":"Luxury 4BHK Penthouse",     "type":"penthouse", "bhk":4,"price":22000000,"location":"Sector 150, Noida",    "area":3800,"amenities":["pool","gym","terrace","parking","garden"],"furnished":True, "for_sale":True},
    {"id":20,"title":"1BHK Flat for Rent",        "type":"apartment", "bhk":1,"price":1200000, "location":"Sector 18, Noida",     "area":480, "amenities":["parking"],                                "furnished":True, "for_sale":False},
    {"id":21,"title":"Villa with Private Garden",  "type":"villa",     "bhk":4,"price":18500000,"location":"Greater Noida West",   "area":2800,"amenities":["garden","parking","gym"],                 "furnished":True, "for_sale":True},
    {"id":22,"title":"Affordable 3BHK Society Flat","type":"apartment","bhk":3,"price":5500000, "location":"Sector 78, Noida",     "area":1350,"amenities":["gym","parking"],                          "furnished":False,"for_sale":True},

    # ── GURGAON (NCR) ─────────────────────────────────────────────────────────
    {"id":23,"title":"Ultra Luxury 3BHK Condo",   "type":"apartment", "bhk":3,"price":15000000,"location":"DLF Cyber City, Gurgaon","area":2000,"amenities":["pool","gym","parking","terrace"],        "furnished":True, "for_sale":True},
    {"id":24,"title":"2BHK Smart Home",           "type":"apartment", "bhk":2,"price":6500000, "location":"Sohna Road, Gurgaon",  "area":1050,"amenities":["gym","parking"],                          "furnished":True, "for_sale":True},
    {"id":25,"title":"4BHK Independent Villa",    "type":"villa",     "bhk":4,"price":32000000,"location":"Golf Course Road, Gurgaon","area":3500,"amenities":["pool","garden","gym","parking"],      "furnished":True, "for_sale":True},
    {"id":26,"title":"Budget 1BHK Studio",        "type":"apartment", "bhk":1,"price":2900000, "location":"Sector 49, Gurgaon",   "area":520, "amenities":["parking"],                                "furnished":False,"for_sale":True},
    {"id":27,"title":"2BHK Furnished Rental",     "type":"apartment", "bhk":2,"price":3500000, "location":"MG Road, Gurgaon",     "area":900, "amenities":["gym","parking"],                          "furnished":True, "for_sale":False},
    {"id":28,"title":"Penthouse with City View",  "type":"penthouse", "bhk":5,"price":65000000,"location":"DLF Phase 5, Gurgaon", "area":6000,"amenities":["pool","gym","terrace","garden","parking"],"furnished":True, "for_sale":True},

    # ── FARIDABAD (NCR) ───────────────────────────────────────────────────────
    {"id":29,"title":"3BHK Society Apartment",    "type":"apartment", "bhk":3,"price":5800000, "location":"Sector 82, Faridabad",  "area":1300,"amenities":["gym","parking","garden"],                 "furnished":False,"for_sale":True},
    {"id":30,"title":"Budget 2BHK Flat",          "type":"apartment", "bhk":2,"price":2900000, "location":"NIT, Faridabad",        "area":800, "amenities":["parking"],                                "furnished":False,"for_sale":True},

    # ── GHAZIABAD (NCR) ───────────────────────────────────────────────────────
    {"id":31,"title":"2BHK Vastu-Compliant Flat", "type":"apartment", "bhk":2,"price":3400000, "location":"Indirapuram, Ghaziabad","area":875, "amenities":["gym","parking"],                         "furnished":True, "for_sale":True},
    {"id":32,"title":"3BHK Corner Apartment",     "type":"apartment", "bhk":3,"price":6200000, "location":"Raj Nagar Extension, Ghaziabad","area":1450,"amenities":["pool","gym","parking"],          "furnished":False,"for_sale":True},

    # ── CHANDIGARH ────────────────────────────────────────────────────────────
    {"id":33,"title":"Luxury 3BHK in Sector 17",  "type":"apartment", "bhk":3,"price":11000000,"location":"Sector 17, Chandigarh", "area":1700,"amenities":["gym","parking","garden"],                "furnished":True, "for_sale":True},
    {"id":34,"title":"2BHK Modern Flat",           "type":"apartment", "bhk":2,"price":5500000, "location":"Sector 22, Chandigarh", "area":1050,"amenities":["parking"],                              "furnished":True, "for_sale":True},
    {"id":35,"title":"4BHK Kothi (Bungalow)",      "type":"house",     "bhk":4,"price":28000000,"location":"Sector 8, Chandigarh",  "area":3600,"amenities":["garden","parking","gym"],               "furnished":True, "for_sale":True},
    {"id":36,"title":"Budget 1BHK for Rent",       "type":"apartment", "bhk":1,"price":900000,  "location":"Sector 34, Chandigarh", "area":450, "amenities":[],                                       "furnished":False,"for_sale":False},
    {"id":37,"title":"3BHK Independent House",     "type":"house",     "bhk":3,"price":16000000,"location":"Panchkula, Chandigarh", "area":2100,"amenities":["garden","parking"],                     "furnished":False,"for_sale":True},
    {"id":38,"title":"Premium 2BHK with Balcony",  "type":"apartment", "bhk":2,"price":7200000, "location":"Zirakpur, Chandigarh",  "area":1100,"amenities":["gym","parking","pool"],                 "furnished":True, "for_sale":True},
    {"id":39,"title":"Penthouse Sector 9",         "type":"penthouse", "bhk":4,"price":35000000,"location":"Sector 9, Chandigarh",  "area":4200,"amenities":["terrace","parking","gym","pool"],       "furnished":True, "for_sale":True},
    {"id":40,"title":"Affordable 3BHK Society",    "type":"apartment", "bhk":3,"price":6800000, "location":"Mohali, Chandigarh",    "area":1350,"amenities":["gym","parking"],                        "furnished":False,"for_sale":True},
]

# ── MODELS ────────────────────────────────────────────────────────────────────
class LoginRequest(BaseModel):
    email: str
    password: str

class RegisterRequest(BaseModel):
    email: str
    password: str
    name: str

class ChatRequest(BaseModel):
    message: str
    conversation_history: Optional[List[dict]] = None

    class Config:
        smart_union = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user_name: str

# ── AUTH ──────────────────────────────────────────────────────────────────────
def create_token(user_id: int, email: str) -> str:
    payload = {
        "sub": str(user_id), "email": email,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=TOKEN_EXPIRE_HOURS),
        "iat": datetime.datetime.utcnow(),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        return jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# ── HELPERS ───────────────────────────────────────────────────────────────────
def fmt_price(p: int) -> str:
    if p >= 10000000: return f"Rs.{p/10000000:.1f} Cr"
    return f"Rs.{p/100000:.0f} L"

def parse_price_from_text(text: str) -> Optional[int]:
    """
    Pure-Python price parser as fallback when AI fails.
    Handles: '1 lakh', '50 lakhs', '1 crore', '1.5 crore', '85L', '1Cr' etc.
    """
    text = text.lower().replace(",", "")
    # crore patterns
    m = re.search(r'(\d+(?:\.\d+)?)\s*(?:crore|cr)', text)
    if m: return int(float(m.group(1)) * 10_000_000)
    # lakh patterns
    m = re.search(r'(\d+(?:\.\d+)?)\s*(?:lakh|lac|l\b)', text)
    if m: return int(float(m.group(1)) * 100_000)
    return None

def parse_bhk_from_text(text: str) -> Optional[int]:
    m = re.search(r'(\d)\s*bhk', text.lower())
    return int(m.group(1)) if m else None

def parse_type_from_text(text: str) -> Optional[str]:
    t = text.lower()
    for pt in ["penthouse", "villa", "house", "apartment", "flat", "studio"]:
        if pt in t:
            return "apartment" if pt in ("flat", "studio") else pt
    return None

def parse_amenity_from_text(text: str) -> Optional[str]:
    t = text.lower()
    for a in ["pool", "gym", "parking", "garden", "terrace"]:
        if a in t: return a
    return None

def parse_location_from_text(text: str) -> Optional[str]:
    t = text.lower()
    known = [
        # Mumbai
        "bandra", "andheri", "juhu", "powai", "thane", "worli", "borivali", "navi mumbai", "mumbai",
        # Delhi
        "south extension", "rohini", "vasant vihar", "lajpat nagar", "defence colony",
        "dwarka", "pitampura", "saket", "delhi",
        # NCR
        "noida", "greater noida", "gurgaon", "gurugram", "faridabad", "ghaziabad",
        "indirapuram", "raj nagar", "sohna road", "mg road", "dlf", "cyber city",
        # Chandigarh
        "chandigarh", "panchkula", "zirakpur", "mohali", "sector 17", "sector 22",
        "sector 8", "sector 9", "sector 34",
    ]
    for loc in known:
        if loc in t: return loc
    return None

def fallback_parse(user_message: str) -> dict:
    """
    Rule-based parser — used when Gemini is unavailable or returns bad JSON.
    """
    text = user_message.lower()

    # Determine if this is a search query at all
    search_keywords = ["bhk", "flat", "apartment", "villa", "house", "penthouse",
                       "property", "properties", "show", "find", "looking", "want",
                       "need", "budget", "lakh", "crore", "furnished", "rent", "buy"]
    is_search = any(kw in text for kw in search_keywords)

    if not is_search:
        return {"message": "Hello! Tell me what property you're looking for.", "filters": {}, "show_listings": False}

    filters = {}

    # BHK
    bhk = parse_bhk_from_text(text)
    if bhk: filters["bhk"] = bhk

    # Price — look for "under", "below", "less than", "upto"
    if any(kw in text for kw in ["under", "below", "less than", "upto", "up to", "within", "max", "budget"]):
        price = parse_price_from_text(text)
        if price: filters["max_price"] = price
    elif any(kw in text for kw in ["above", "more than", "atleast", "at least", "min"]):
        price = parse_price_from_text(text)
        if price: filters["min_price"] = price
    else:
        # No direction keyword — still try to extract a price as max
        price = parse_price_from_text(text)
        if price: filters["max_price"] = price

    # Type
    ptype = parse_type_from_text(text)
    if ptype: filters["type"] = ptype

    # Location
    loc = parse_location_from_text(text)
    if loc: filters["location"] = loc

    # Furnished
    if "unfurnished" in text or "un-furnished" in text:
        filters["furnished"] = False
    elif "furnished" in text:
        filters["furnished"] = True

    # Amenity
    amenity = parse_amenity_from_text(text)
    if amenity: filters["amenity"] = amenity

    # For sale / rent
    if any(kw in text for kw in ["rent", "rental", "lease"]):
        filters["for_sale"] = False
    elif any(kw in text for kw in ["buy", "purchase", "sale", "sell"]):
        filters["for_sale"] = True

    return {"message": "Let me find that for you!", "filters": filters, "show_listings": True}

# ── FILTER ENGINE ─────────────────────────────────────────────────────────────
def filter_listings(filters: dict) -> List[dict]:
    results = LISTINGS.copy()
    if filters.get("max_price") is not None:
        results = [l for l in results if l["price"] <= filters["max_price"]]
    if filters.get("min_price") is not None:
        results = [l for l in results if l["price"] >= filters["min_price"]]
    if filters.get("bhk") is not None:
        results = [l for l in results if l["bhk"] == int(filters["bhk"])]
    if filters.get("type"):
        results = [l for l in results if filters["type"].lower() in l["type"].lower()]
    if filters.get("location"):
        loc = filters["location"].lower()
        results = [l for l in results if loc in l["location"].lower()]
    if filters.get("furnished") is not None:
        results = [l for l in results if l["furnished"] == filters["furnished"]]
    if filters.get("amenity"):
        amenity = filters["amenity"].lower()
        results = [l for l in results if any(amenity in a.lower() for a in l["amenities"])]
    if filters.get("for_sale") is not None:
        results = [l for l in results if l["for_sale"] == filters["for_sale"]]
    return results

def not_available_message(filters: dict) -> str:
    parts = []
    if filters.get("bhk") is not None:        parts.append(f"{int(filters['bhk'])} BHK")
    if filters.get("type"):                    parts.append(filters["type"])
    if filters.get("location"):               parts.append(f"in {filters['location']}")
    if filters.get("max_price") is not None:  parts.append(f"under {fmt_price(filters['max_price'])}")
    if filters.get("min_price") is not None:  parts.append(f"above {fmt_price(filters['min_price'])}")
    if filters.get("furnished") is True:      parts.append("furnished")
    if filters.get("amenity"):                parts.append(f"with {filters['amenity']}")
    if filters.get("for_sale") is False:      parts.append("for rent")

    criteria = " ".join(parts) if parts else "those criteria"
    msg = f"Sorry, no properties are currently available for {criteria}."

    if filters.get("bhk") is not None:
        same_bhk = [l for l in LISTINGS if l["bhk"] == int(filters["bhk"])]
        if same_bhk:
            cheapest = min(same_bhk, key=lambda x: x["price"])
            msg += f" Our most affordable {int(filters['bhk'])} BHK starts at {fmt_price(cheapest['price'])} ({cheapest['location']})."
    else:
        cheapest = min(LISTINGS, key=lambda x: x["price"])
        msg += f" Our most affordable listing starts at {fmt_price(cheapest['price'])}."

    msg += " Would you like to adjust your search?"
    return msg

# ── GEMINI AI ─────────────────────────────────────────────────────────────────
async def call_gemini_raw(prompt: str) -> str:
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY not set")
    headers = {"Content-Type": "application/json"}
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.1, "maxOutputTokens": 512}
    }
    async with httpx.AsyncClient(timeout=20) as client:
        resp = await client.post(f"{GEMINI_URL}?key={GEMINI_API_KEY}", headers=headers, json=body)
        resp.raise_for_status()
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]

async def ai_chat(user_message: str, history: List[dict]) -> dict:
    listings_info = json.dumps(
        [{"bhk": l["bhk"], "type": l["type"], "price": l["price"],
          "price_label": fmt_price(l["price"]), "location": l["location"]}
         for l in LISTINGS], separators=(',', ':')
    )

    prompt = (
        "You are a real estate assistant. Return ONLY a JSON object, no extra text.\n\n"
        f"LISTINGS: {listings_info}\n\n"
        "PRICE RANGE: Rs.18 L to Rs.5.5 Cr\n\n"
        "PRICE CONVERSION: 1 lakh=100000, 1 crore=10000000. "
        "Multiply accordingly: '50 lakhs'=5000000, '1.5 crore'=15000000.\n\n"
        "Return this JSON structure:\n"
        '{"message":"<one sentence>","filters":{"min_price":null,"max_price":null,'
        '"bhk":null,"type":null,"location":null,"furnished":null,"amenity":null,"for_sale":null},'
        '"show_listings":true}\n\n'
        "RULES:\n"
        "- show_listings=true only for property searches\n"
        "- Keep filters EXACTLY as user said, never widen them\n"
        "- for_sale=false for rent queries, true for buy, null if unspecified\n"
        "- type must be one of: apartment, villa, house, penthouse\n"
        "- amenity must be one of: gym, pool, parking, garden, terrace\n"
        "- Output ONLY the JSON object, nothing else\n\n"
        f"History: {json.dumps(history[-3:])}\n"
        f"User: {user_message}"
    )

    try:
        raw = await call_gemini_raw(prompt)
        raw = raw.strip()
        # Strip markdown
        for fence in ["```json", "```"]:
            if fence in raw:
                raw = raw.split(fence)[1].split("```")[0].strip()
                break
        # Extract JSON object
        start, end = raw.find("{"), raw.rfind("}") + 1
        if start != -1 and end > start:
            raw = raw[start:end]
        parsed = json.loads(raw)
        # Validate it has required keys
        if "filters" not in parsed or "show_listings" not in parsed:
            raise ValueError("Missing required keys")
        print(f"[AI] Parsed OK: {parsed}")
        return parsed
    except Exception as e:
        print(f"[AI] Gemini failed ({e}), using fallback parser")
        return fallback_parse(user_message)

# ── ROUTES ────────────────────────────────────────────────────────────────────
@app.get("/")
async def root():
    return {
        "message": "Real Estate AI Chatbot API",
        "gemini_configured": bool(GEMINI_API_KEY),
    }

@app.post("/auth/login", response_model=TokenResponse)
async def login(req: LoginRequest):
    user = FAKE_USERS.get(req.email)
    if not user or user["password"] != req.password:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"access_token": create_token(user["id"], req.email),
            "token_type": "bearer", "user_name": user["name"]}

@app.post("/auth/register")
async def register(req: RegisterRequest):
    if req.email in FAKE_USERS:
        raise HTTPException(status_code=400, detail="Email already registered")
    new_id = len(FAKE_USERS) + 1
    FAKE_USERS[req.email] = {"password": req.password, "name": req.name, "id": new_id}
    return {"access_token": create_token(new_id, req.email),
            "token_type": "bearer", "user_name": req.name}

@app.post("/chat")
async def chat(req: ChatRequest, user=Depends(verify_token)):
    ai_response = await ai_chat(req.message, req.conversation_history or [])

    listings, no_results = [], False
    final_message = ai_response.get("message", "")

    if ai_response.get("show_listings", False):
        filters = {k: v for k, v in ai_response.get("filters", {}).items() if v is not None}
        listings = filter_listings(filters)
        if not listings:
            final_message = not_available_message(filters)
            no_results = True

    return {
        "message": final_message,
        "listings": listings,
        "filters_applied": ai_response.get("filters", {}),
        "show_listings": ai_response.get("show_listings", False),
        "no_results": no_results,
    }

@app.get("/listings")
async def get_all_listings(user=Depends(verify_token)):
    return {"listings": LISTINGS, "total": len(LISTINGS)}

@app.get("/listings/{listing_id}")
async def get_listing(listing_id: int, user=Depends(verify_token)):
    listing = next((l for l in LISTINGS if l["id"] == listing_id), None)
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    return listing

@app.get("/health")
async def health():
    return {"status": "ok", "gemini_configured": bool(GEMINI_API_KEY),
            "timestamp": datetime.datetime.utcnow().isoformat()}
