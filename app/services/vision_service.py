import json
from io import BytesIO
from PIL import Image
from pydantic import BaseModel
from google import genai
from google.genai import types
from app.core.config import settings

class VintageTagAnalysis(BaseModel):
    predicted_brand: str
    confidence: float
    estimated_era: str
    estimated_price: str

def analyze_tag_image(image_bytes: bytes) -> dict:
    """
    Connects to Google GenAI using gemini-2.5-pro to accurately establish the 
    brand, pricing, and origin date of vintage tags from image bytes.
    """
    if not settings.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not configured in the application.")
        
    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    
    # Fast in-memory bytes conversion
    image = Image.open(BytesIO(image_bytes))
    
    # Prompt engineering specifically structured for appraising vintage articles
    prompt = (
        "You are an expert appraiser in high-end vintage and designer clothing. "
        "Analyze this image of a clothing tag. "
        "Predict or extract the authentic brand name (e.g. 'Balenciaga', 'Abbott, Edward'). If unknown, list 'Unknown'. "
        "Estimate the specific design era this tag originates from (e.g. '1970s', '1980s', '1990s'). "
        "Based on the brand and era, estimate a realistic, modern-day resale price value for this vintage piece (e.g. '$195'). "
        "Include your absolute confidence score parsing this tag between 0.0 and 1.0."
    )
    
    # Engage Gemini 2.5 Pro asking strictly for our JSON schema layout
    response = client.models.generate_content(
        model='gemini-2.5-pro',
        contents=[image, prompt],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=VintageTagAnalysis,
        ),
    )
    
    # Safely digest string output to dict
    return json.loads(response.text)
