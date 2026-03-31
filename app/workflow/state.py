from typing import TypedDict, List, Dict, Any

class WorkflowState(TypedDict):
    """
    Represents the internal state of our data pipeline graph as it progresses.
    """
    letter_to_scrape: str
    limit: int
    scraped_brands: List[Dict[str, Any]]  # Stores brand dicts from scraper
    db_insert_count: int                  # Stores the final number of inserted records
