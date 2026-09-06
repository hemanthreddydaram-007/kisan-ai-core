import os
import time
import json
from typing import List, Optional
from dotenv import load_dotenv
from fastapi import FastAPI, File, UploadFile, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from google.genai.errors import APIError

from services.weather_service import fetch_weather_and_generate_advisory
from schemas.weather import WeatherAdvisoryResponse

# 1. Load environment variables
load_dotenv()

# 2. Initialize FastAPI App
app = FastAPI(
    title="AI Kisan Multi-Crop Diagnostic & Weather Advisory Engine",
    description="Multi-crop disease diagnosis and real-time weather-driven crop risk advisory system.",
    version="3.3"
)

# 3. Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 4. Initialize Gemini Client
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

# 5. Diagnostic Schemas with Trilingual Fields (EN, TE, HI)
class Treatment(BaseModel):
    chemical_spray_en: str = Field(description="Exact ICAR/University chemical recommendation with dosage in English.")
    chemical_spray_te: str = Field(description="Exact chemical recommendation with dosage in Telugu.")
    chemical_spray_hi: str = Field(description="Exact chemical recommendation with dosage in Hindi.")
    organic_solution_en: str = Field(description="Organic, biological, or cultural remedies in English.")
    organic_solution_te: str = Field(description="Organic, biological, or cultural remedies in Telugu.")
    organic_solution_hi: str = Field(description="Organic, biological, or cultural remedies in Hindi.")

class RankedPossibility(BaseModel):
    disease_or_pest_en: str = Field(description="Alternative condition or pest in English.")
    disease_or_pest_te: str = Field(description="Alternative condition or pest in Telugu.")
    disease_or_pest_hi: str = Field(description="Alternative condition or pest in Hindi.")
    confidence: str = Field(description="Confidence percentage (e.g. '95.0%').")

class CropDiagnosticResponse(BaseModel):
    success: bool
    crop_identified_en: str = Field(description="Identified crop name in English.")
    crop_identified_te: str = Field(description="Identified crop name in Telugu.")
    crop_identified_hi: str = Field(description="Identified crop name in Hindi.")
    is_plant_or_crop: bool = Field(description="True if image contains crops/plants. False if non-agricultural.")
    diagnosis_en: str = Field(description="Diagnosis in English.")
    diagnosis_te: str = Field(description="Diagnosis in Telugu.")
    diagnosis_hi: str = Field(description="Diagnosis in Hindi.")
    confidence_score: str = Field(description="Primary confidence percentage (e.g. '96.5%').")
    certainty_level: str = Field(description="'HIGH', 'MEDIUM', or 'LOW'.")
    visual_symptoms: str = Field(description="Morphological diagnostic observations.")
    treatment: Treatment
    ranked_possibilities: List[RankedPossibility]

PROMPT = """
You are the Chief Agricultural Scientist and Crop Pathologist for ICAR, ANGRAU, and Indian State Agricultural Universities.

Your task is to analyze agricultural images across major Indian crops (Paddy, Cotton, Chilli, Tomato, Groundnut, Maize, Pulses, Sugarcane, Millets, Vegetables, Spices, Plantation, and Fruits).

Diagnostic Rules:
1. Crop Verification:
   - Check if the image contains crop leaves, stems, fruits, or agricultural pests.
   - If non-agricultural (buildings, vehicles, humans, animals), set `is_plant_or_crop` to false, and indicate non-crop status in all three languages.
2. Anomaly Detection:
   - Identify fungal/bacterial/viral diseases, insect pests (sucking/chewing), or nutrient deficiencies.
3. Remedies & Dosages:
   - Provide standard ICAR/ANGRAU dosages (e.g., ml/L, g/L, or per acre) and organic bio-control practices.
4. Trilingual Translations:
   - Deliver clear, accurate technical descriptions in English, Telugu (తెలుగు), and Hindi (हिंदी).
5. Output must strictly conform to the JSON schema provided.
"""

@app.get("/")
def home():
    return {
        "status": "online",
        "engine": "AI Kisan Pan-India Multi-Crop Diagnostic & Weather System",
        "version": "3.3"
    }

# ==================== FEATURE 1: AI DISEASE DIAGNOSIS ====================
@app.post("/predict", response_model=CropDiagnosticResponse)
async def predict_crop_condition(file: UploadFile = File(...)):
    if not client:
        raise HTTPException(
            status_code=500,
            detail="GEMINI_API_KEY environment variable is missing. Check your .env file."
        )

    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty image uploaded.")

    image_part = types.Part.from_bytes(
        data=image_bytes,
        mime_type=file.content_type or "image/jpeg"
    )

    # Sequence of models to fallback through if high demand / 503 errors occur
    models_to_try = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]
    last_error = None

    for model_name in models_to_try:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=[image_part, PROMPT],
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=CropDiagnosticResponse,
                        temperature=0.1,
                    )
                )
                return json.loads(response.text)

            except APIError as e:
                last_error = str(e)
                if "503" in last_error or "UNAVAILABLE" in last_error or "429" in last_error:
                    time.sleep(1.5)
                    continue
                else:
                    raise HTTPException(status_code=500, detail=f"Gemini API Error: {last_error}")
            except Exception as e:
                last_error = str(e)
                time.sleep(1.0)
                continue

    raise HTTPException(
        status_code=503,
        detail="AI diagnosis engine is currently experiencing high load. Please try again in a moment."
    )

# ==================== FEATURE 2: WEATHER-AWARE ADVISORY ====================
@app.get("/weather-advisory", response_model=WeatherAdvisoryResponse)
async def get_weather_advisory(
    request: Request,
    lat: Optional[float] = Query(None, description="Latitude (auto-detected via IP if omitted)"),
    lon: Optional[float] = Query(None, description="Longitude (auto-detected via IP if omitted)")
):
    """
    Fetches real-time microclimate metrics and delivers crop risk advisories in Telugu, Hindi, and English.
    If coordinates are omitted, the location is automatically detected from the client IP address.
    """
    try:
        client_ip = request.client.host if request.client else None
        return await fetch_weather_and_generate_advisory(
            latitude=lat,
            longitude=lon,
            client_ip=client_ip
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Weather advisory error: {str(e)}")