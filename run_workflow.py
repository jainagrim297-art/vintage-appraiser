import argparse
import logging
from app.workflow.graph import workflow

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

def main():
    parser = argparse.ArgumentParser(description="Run Vintage Appraise Data Workflow")
    parser.add_argument("--letter", type=str, default="a", help="Alphabetical index to scrape")
    parser.add_argument("--limit", type=int, default=2, help="Number of brands to scrape")
    args = parser.parse_args()

    # Define the initial state mapped against our TypedDict
    initial_state = {
        "letter_to_scrape": args.letter,
        "limit": args.limit,
        "scraped_brands": [],
        "db_insert_count": 0
    }

    print("=== Starting LangGraph Data Pipeline ===")
    
    # Run the graph synchronously
    final_state = workflow.invoke(initial_state)
    
    print("\n=== Pipeline Execution Completed ===")
    print(f"Scraped {len(final_state.get('scraped_brands', []))} brands.")
    print(f"Inserted {final_state.get('db_insert_count', 0)} new records into database.")

if __name__ == "__main__":
    main()
