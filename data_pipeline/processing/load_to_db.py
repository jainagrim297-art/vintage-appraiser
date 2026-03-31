import os
import json
import glob
from app.db.database import SessionLocal, Brand, TagImage
from app.main import app  # Ensure tables are created

def load_data(raw_dir="data/raw/tags"):
    if not os.path.exists(raw_dir):
        print(f"Directory {raw_dir} does not exist. Run the scraper first.")
        return

    json_files = glob.glob(os.path.join(raw_dir, "metadata_*.json"))
    if not json_files:
        print("No metadata json files found to load.")
        return

    session = SessionLocal()
    brands_added = 0
    images_added = 0

    try:
        for file in json_files:
            print(f"Processing {file}...")
            with open(file, "r") as f:
                data = json.load(f)
            
            for item in data:
                # Check if brand already exists
                existing = session.query(Brand).filter_by(name=item["name"]).first()
                if existing:
                    print(f"Brand {item['name']} already exists, skipping...")
                    continue
                
                new_brand = Brand(
                    name=item["name"],
                    url=item.get("url", ""),
                    description=item.get("description", "")
                )
                session.add(new_brand)
                session.flush() # get id for new_brand
                
                brands_added += 1
                
                # Add images
                images = item.get("images", [])
                for img in images:
                    new_image = TagImage(
                        brand_id=new_brand.id,
                        image_url=img.get("src", ""),
                        local_path=img.get("local_path", ""),
                        alt_text=img.get("alt", "")
                    )
                    session.add(new_image)
                    images_added += 1
        
        session.commit()
        print(f"Successfully added {brands_added} brands and {images_added} images.")
    
    except Exception as e:
        session.rollback()
        print(f"An error occurred: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    load_data()
