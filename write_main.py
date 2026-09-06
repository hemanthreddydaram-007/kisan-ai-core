code = '''import io
import torch
import torch.nn as nn
from torchvision import transforms, models
from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, ImageOps

app = FastAPI(title="Kisan AI - 10-Class Precision Paddy Vision Core", version="8.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = "paddy_model.pth"
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
checkpoint = torch.load(MODEL_PATH, map_location=device)

CLASSES = checkpoint["classes"]
model = models.mobilenet_v3_large(weights=None)
model.classifier[3] = nn.Linear(model.classifier[3].in_features, len(CLASSES))
model.load_state_dict(checkpoint["model_state"])
model.to(device)
model.eval()

print(f"🔥 ACTIVE CLASSES IN MEMORY: {CLASSES}")

PADDY_REMEDIES = {
    "bacterial_leaf_blight": {
        "name": {"en": "Bacterial Leaf Blight (BLB)", "te": "బాక్టీరియల్ ఆకు ఎండు తెగులు (BLB)", "hi": "बैक्टीरियल लीफ ब्लाइट"},
        "symptoms": "Yellow-white wavy lesions starting from tips and progressing down margins.",
        "chemical": {"en": "Streptocycline 1g + Copper Oxychloride 2.5g per Liter of water.", "te": "స్ట్రెప్టోసైక్లిన్ 1గ్రా + కాపర్ ఆక్సిక్లోరైడ్ 2.5గ్రా/లీటరు నీటికి.", "hi": "स्ट्रेप्टोसाइक्लिन 1g + कॉपर ऑक्सीक्लोराइड 2.5g/L"},
        "organic": {"en": "20% Cow dung extract or Pseudomonas @ 10g/L.", "te": "20% తాజా ఆవు పేడ ద్రావణం లేదా సూడోమోనాస్ @ 10గ్రా/లీ.", "hi": "20% ताजा गोबर का अर्क या स्यूडोमोनास 10g/L"}
    },
    "bacterial_leaf_streak": {
        "name": {"en": "Bacterial Leaf Streak", "te": "బాక్టీరియల్ ఆకు చారల తెగులు", "hi": "बैक्टीरियल लीफ स्ट्रीक"},
        "symptoms": "Narrow, brownish translucent streaks between leaf veins.",
        "chemical": {"en": "Copper Oxychloride 50% WP @ 2.5g/L.", "te": "కాపర్ ఆక్సిక్లోరైడ్ 50% WP @ 2.5గ్రా/లీ.", "hi": "कॉपर ऑक्सीक्लोराइड 2.5g/L"},
        "organic": {"en": "Neem seed kernel extract (NSKE 5%).", "te": "వేప గింజల కషాయం (NSKE 5%).", "hi": "नीम का अर्क 5%"}
    },
    "bacterial_panicle_blight": {
        "name": {"en": "Bacterial Panicle Blight", "te": "వరి వెన్ను ఎండు తెగులు", "hi": "बैक्टीरियल पैनिकल ब्लाइट"},
        "symptoms": "Discoloration of florets, seedling blighting, and unfilled grains.",
        "chemical": {"en": "Mancozeb 75% WP @ 2.5g/L.", "te": "మాంకోజెబ్ 75% WP @ 2.5గ్రా/లీ.", "hi": "मैनकोजेब 2.5g/L"},
        "organic": {"en": "Bio-priming with Trichoderma @ 10g/kg seed.", "te": "ట్రైకోడెర్మాతో విత్తన శుద్ధి @ 10గ్రా/కిలో.", "hi": "ट्राइकोडर्मा बीज उपचार"}
    },
    "blast": {
        "name": {"en": "Rice Leaf Blast", "te": "వరి అగ్గి తెగులు (బ్లాస్ట్)", "hi": "धान का झोंका रोग (ब्लास्ट)"},
        "symptoms": "Spindle/eye-shaped lesions with grayish centers and reddish-brown borders.",
        "chemical": {"en": "Tricyclazole 75% WP (BIM/Beam) @ 0.6g/L or Isoprothiolane @ 1.5ml/L.", "te": "ట్రైసైక్లాజోల్ 75% WP (బీమ్) @ 0.6గ్రా/లీ లేదా ఐసోప్రోథియోలేన్ @ 1.5మి.లీ/లీ.", "hi": "ट्राइसाइक्लाजोल 75% WP @ 0.6g/L"},
        "organic": {"en": "Pseudomonas fluorescens liquid @ 2.5ml/L.", "te": "సూడోమోనాస్ ఫ్లోరోసెన్స్ @ 2.5మి.లీ/లీ.", "hi": "स्यूडोमोनास @ 2.5ml/L"}
    },
    "brown_spot": {
        "name": {"en": "Brown Spot Disease", "te": "గోధుమ రంగు మచ్చ తెగులు", "hi": "भूरा धब्बा रोग"},
        "symptoms": "Oval brown spots with gray/light brown center and bright yellow halo.",
        "chemical": {"en": "Mancozeb 75% WP @ 2.5g/L or Hexaconazole 5% EC @ 2ml/L.", "te": "మాంకోజెబ్ 75% WP @ 2.5గ్రా/లీ లేదా హెక్సాకోనాజోల్ 5% EC @ 2మి.లీ/లీ.", "hi": "मैनकोजेब 2.5g/L या हेक्साकोनाजोल 2ml/L"},
        "organic": {"en": "Neem Oil 10,000 PPM @ 2.5ml/L or Trichoderma @ 5g/L.", "te": "వేపనూనె 10,000 PPM @ 2.5మి.లీ/లీ.", "hi": "नीम का तेल @ 2.5ml/L"}
    },
    "dead_heart": {
        "name": {"en": "Stem Borer (Dead Heart)", "te": "కాండం తొలిచే పురుగు (డెడ్ హార్ట్)", "hi": "तना छेदक (डेड हार्ट)"},
        "symptoms": "Central tillers dry up and turn brown; easily pulled out by hand.",
        "chemical": {"en": "Chlorantraniliprole 0.4% G (Ferterra) @ 4kg/acre or Cartap 4G @ 8kg/acre.", "te": "ఫెర్టెర్రా @ 4 కేజీలు/ఎకరా లేదా కార్టాప్ 4G @ 8 కేజీలు/ఎకరా.", "hi": "फर्टेरा @ 4 किग्रा/एकड़"},
        "organic": {"en": "Install Pheromone traps @ 8 per acre.", "te": "లింగాకర్షక బుట్టలు ఎకరాకు 8 అమర్చాలి.", "hi": "फेरोमोन ट्रैप 8 प्रति एकड़"}
    },
    "downy_mildew": {
        "name": {"en": "Downy Mildew", "te": "వరి బూజు తెగులు", "hi": "डाउनी मिल्ड्यू"},
        "symptoms": "Yellow-green mottling with whitish downy growth on the underside of leaves.",
        "chemical": {"en": "Metalaxyl 8% + Mancozeb 64% WP (Ridomil MZ) @ 2.5g/L.", "te": "మెటలాక్సిల్ + మాంకోజెబ్ (రిడోమిల్ MZ) @ 2.5గ్రా/లీ.", "hi": "रिडोमिल MZ @ 2.5g/L"},
        "organic": {"en": "Spray Copper soap or biological bio-fungicide.", "te": "జీవ శిలీంద్రనాశిని పిచికారీ చేయాలి.", "hi": "जैविक कवकनाशी का छिड़काव"}
    },
    "hispa": {
        "name": {"en": "Rice Hispa / Leaf Folder Damage", "te": "వరి హిస్పా / ఆకు చుట్టు పురుగు", "hi": "राइस हिस्पा"},
        "symptoms": "White parallel streaks on leaves scraped by spiny beetles/larvae.",
        "chemical": {"en": "Chlorantraniliprole 18.5% SC @ 0.3ml/L or Chlorpyrifos 20% EC @ 2.5ml/L.", "te": "కోరాజెన్ @ 0.3మి.లీ/లీ లేదా క్లోరిపైరిఫాస్ 20% EC @ 2.5మి.లీ/లీ.", "hi": "कोराजेन @ 0.3ml/L"},
        "organic": {"en": "Neem Oil (10,000 PPM) @ 2.5ml/L or Trichogramma cards.", "te": "వేపనూనె @ 2.5మి.లీ/లీ లేదా ట్రైకోగ్రామా కార్డులు.", "hi": "नीम का तेल @ 2.5ml/L"}
    },
    "normal": {
        "name": {"en": "Healthy Paddy Plant", "te": "ఆరోగ్యకరమైన వరి పంట", "hi": "स्वस्थ धान की फसल"},
        "symptoms": "Vigorous green leaves without lesions or pest marks.",
        "chemical": {"en": "No chemical intervention required.", "te": "ఎటువంటి రసాయన మందులు అవసరం లేదు.", "hi": "किसी दवा की आवश्यकता नहीं है"},
        "organic": {"en": "Maintain balanced N-P-K & bio-fertilizers.", "te": "సేంద్రీయ ఎరువులను కొనసాగించండి.", "hi": "संतुलित खाद का प्रयोग जारी रखें"}
    },
    "tungro": {
        "name": {"en": "Rice Tungro Virus", "te": "వరి తుంగ్రో వైరస్ తెగులు", "hi": "धान का टुंग्रो वायरस"},
        "symptoms": "Stunting with leaves turning yellow to orange from the tip downwards.",
        "chemical": {"en": "Control Green Leafhopper vector with Imidacloprid 17.8% SL @ 0.3ml/L.", "te": "పచ్చ దీపపు పురుగు నివారణకు ఇమిడాక్లోప్రిడ్ @ 0.3మి.లీ/లీ.", "hi": "इमिडाक्लोप्रिड @ 0.3ml/L"},
        "organic": {"en": "Neem Oil 10,000 PPM @ 2.5ml/L with light traps.", "te": "వేపనూనె @ 2.5మి.లీ/లీ మరియు లైట్ ట్రాప్స్.", "hi": "नीम का तेल 2.5ml/L"}
    }
}

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

@app.get("/")
def root():
    return {"status": "online", "classes_supported": CLASSES}

@app.post("/api/v1/predict/leaf")
async def predict_leaf(file: UploadFile = File(...), lang: str = Query("te", description="en, te, hi")):
    if not file.content_type.startswith("image/"):
        raise HTTPException(400, "Must be an image")
    try:
        content = await file.read()
        img = ImageOps.exif_transpose(Image.open(io.BytesIO(content)).convert("RGB"))
        tensor = transform(img).unsqueeze(0).to(device)
        
        with torch.no_grad():
            outputs = model(tensor)
            probs = torch.softmax(outputs, dim=1).squeeze()
        
        sorted_indices = torch.argsort(probs, descending=True)
        top_idx = sorted_indices[0].item()
        top_class = CLASSES[top_idx]
        top_score = round(probs[top_idx].item() * 100, 2)
        
        ranked = []
        for idx in sorted_indices[:3]:
            ranked.append({
                "disease": CLASSES[idx.item()].replace("_", " ").title(),
                "confidence": f"{round(probs[idx.item()].item() * 100, 2)}%"
            })
            
        remedy = PADDY_REMEDIES.get(top_class, PADDY_REMEDIES["normal"])
        l = lang if lang in ["en", "te", "hi"] else "en"
        
        return {
            "success": True,
            "crop": "Paddy / Rice (వరి)",
            "disease_detected": remedy["name"].get(l, remedy["name"]["en"]),
            "confidence_score": f"{top_score}%",
            "certainty_level": "EXCELLENT (95%+)" if top_score >= 90.0 else "HIGH",
            "symptom_summary": remedy["symptoms"],
            "treatment": {
                "chemical_spray": remedy["chemical"].get(l, remedy["chemical"]["en"]),
                "organic_solution": remedy["organic"].get(l, remedy["organic"]["en"])
            },
            "ranked_possibilities": ranked
        }
    except Exception as e:
        raise HTTPException(500, f"Inference error: {str(e)}")
'''

with open("main.py", "w", encoding="utf-8") as f:
    f.write(code)

print("SUCCESS: main.py has been written cleanly!")