from fastapi import APIRouter, Depends, HTTPException, File, UploadFile
from app.services.vision_service import analyze_tag_image
from sqlalchemy.orm import Session
from app.db.database import get_db, Brand, TagImage
from pydantic import BaseModel, ConfigDict
from typing import List, Optional

router = APIRouter()

class ImageSchema(BaseModel):
    id: int
    image_url: str
    local_path: Optional[str] = None
    alt_text: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)

class BrandSchema(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    url: Optional[str] = None
    images: List[ImageSchema] = []
    
    model_config = ConfigDict(from_attributes=True)

@router.get("/brands/", response_model=List[BrandSchema])
def read_brands(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    brands = db.query(Brand).offset(skip).limit(limit).all()
    return brands

@router.get("/brands/{brand_id}", response_model=BrandSchema)
def read_brand(brand_id: int, db: Session = Depends(get_db)):
    brand = db.query(Brand).filter(Brand.id == brand_id).first()
    if brand is None:
        raise HTTPException(status_code=404, detail="Brand not found")
    return brand

@router.post("/appraise/")
async def appraise_image(file: UploadFile = File(...)):
    # Safely read full bytes directly into memory without saving to disk
    image_bytes = await file.read() 
    
    try:
        # Offload logic to Gemini 2.5 Pro
        analysis = analyze_tag_image(image_bytes)
        
        return {
            "filename": file.filename,
            "predicted_brand": analysis.get("predicted_brand", "Unknown"),
            "confidence": round(analysis.get("confidence", 0.0), 2),
            "estimated_era": analysis.get("estimated_era", "Uncertain"),
            "estimated_price": analysis.get("estimated_price", "N/A"),
            "message": "AI Analysis Complete"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
