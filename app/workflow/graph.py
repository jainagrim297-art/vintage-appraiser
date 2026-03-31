from langgraph.graph import StateGraph, END
from app.workflow.state import WorkflowState
from data_pipeline.scrapers.tag_scraper import VintageTagScraper
from app.db.database import SessionLocal, Brand, TagImage
import logging

logger = logging.getLogger(__name__)

def scrape_node(state: WorkflowState):
    """
    Node that coordinates scraping from the Vintage Fashion Guild.
    """
    letter = state.get("letter_to_scrape", "a")
    limit = state.get("limit", 2)
    
    logger.info(f"Starting scrape for letter {letter} with limit {limit}")
    
    scraper = VintageTagScraper(output_dir="data/raw/tags")
    # scraper.run returns a list of dictionaries containing brands and images
    results = scraper.run(letter=letter, limit=limit)
    
    return {"scraped_brands": results}

def load_node(state: WorkflowState):
    """
    Node that loads the scraped data from memory into Postgres.
    """
    brands_data = state.get("scraped_brands", [])
    if not brands_data:
        logger.warning("No brands found in state. Skipping DB insertion.")
        return {"db_insert_count": 0}
        
    session = SessionLocal()
    brands_added = 0
    
    try:
        for item in brands_data:
            existing = session.query(Brand).filter_by(name=item["name"]).first()
            if existing:
                continue
            
            new_brand = Brand(
                name=item["name"],
                url=item.get("url", ""),
                description=item.get("description", "")
            )
            session.add(new_brand)
            session.flush() # get ID
            brands_added += 1
            
            # Insert images
            images = item.get("images", [])
            for img in images:
                new_image = TagImage(
                    brand_id=new_brand.id,
                    image_url=img.get("src", ""),
                    local_path=img.get("local_path", ""),
                    alt_text=img.get("alt", "")
                )
                session.add(new_image)
                
        session.commit()
        logger.info(f"Successfully added {brands_added} new brands to DB.")
    except Exception as e:
        session.rollback()
        logger.error(f"Failed DB insertion: {e}")
    finally:
        session.close()

    return {"db_insert_count": brands_added}


# --- Build Graph ---
builder = StateGraph(WorkflowState)

# Add Nodes
builder.add_node("scrape", scrape_node)
builder.add_node("load", load_node)

# Define Edges
builder.set_entry_point("scrape")
builder.add_edge("scrape", "load")
builder.add_edge("load", END)

# Compile
workflow = builder.compile()
