import os
import requests
from bs4 import BeautifulSoup
import time
import json
from urllib.parse import urljoin

class VintageTagScraper:
    BASE_URL = "https://vintagefashionguild.org/"
    INDEX_URL = "https://vintagefashionguild.org/resources/vintage-label-resource/"

    def __init__(self, output_dir="data/raw/tags"):
        self.output_dir = output_dir
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        })

    def get_brands_by_letter(self, letter):
        """Fetches brand names and links for a specific letter."""
        # VFG uses ?_az=[LETTER] for its alphabetical index
        params = {"_az": letter.upper()}
        print(f"Fetching index for letter: {letter} from {self.INDEX_URL}")
        
        response = self.session.get(self.INDEX_URL, params=params)
        if response.status_code != 200:
            print(f"Failed to fetch {self.INDEX_URL} with params {params}")
            return []

        soup = BeautifulSoup(response.text, 'lxml')
        brands = []
        
        # New selectors based on research: a.title-link.more-link
        brand_links = soup.select('a.title-link.more-link')
        
        for link in brand_links:
            name = link.text.strip()
            href = link.get('href')
            if name and href:
                # Ensure the URL is absolute
                full_url = urljoin(self.BASE_URL, href)
                brands.append({'name': name, 'url': full_url})
        
        return brands

    def scrape_brand_details(self, brand_url):
        """Scrapes images and descriptions from a brand's detail page."""
        print(f"Scraping details from: {brand_url}")
        response = self.session.get(brand_url)
        if response.status_code != 200:
            return None

        soup = BeautifulSoup(response.text, 'lxml')
        details = {
            'url': brand_url,
            'images': [],
            'description': ''
        }

        # Extract description - VFG uses <p> tags in the main content area
        # We'll look for paragraphs that aren't navigation-related
        content_paragraphs = soup.select('p')
        description_parts = []
        for p in content_paragraphs:
            text = p.get_text().strip()
            if text and len(text) > 20: # Crude filter for actual content
                description_parts.append(text)
        
        details['description'] = "\n\n".join(description_parts)

        # Extract images - selector: a.gallery-grid-image-holder img
        images = soup.select('a.gallery-grid-image-holder img')
        for img in images:
            src = img.get('src')
            alt = img.get('alt', '')
            if src:
                details['images'].append({'src': urljoin(brand_url, src), 'alt': alt})

        return details

    def download_image(self, img_url, brand_name, index):
        """Downloads an image and saves it locally."""
        safe_name = "".join([c if c.isalnum() else "_" for c in brand_name])
        filename = f"{safe_name}_{index}.jpg"
        filepath = os.path.join(self.output_dir, filename)

        if os.path.exists(filepath):
            return filepath

        try:
            response = self.session.get(img_url, stream=True)
            if response.status_code == 200:
                with open(filepath, 'wb') as f:
                    for chunk in response.iter_content(1024):
                        f.write(chunk)
                return filepath
        except Exception as e:
            print(f"Error downloading {img_url}: {e}")
        
        return None

    def run(self, letter='a', limit=5):
        """Runs a sample scrape for a letter index."""
        brands = self.get_brands_by_letter(letter)
        results = []

        for i, brand in enumerate(brands[:limit]):
            print(f"Processing brand {i+1}/{limit}: {brand['name']}")
            details = self.scrape_brand_details(brand['url'])
            if details:
                brand.update(details)
                for j, img in enumerate(details['images']):
                    path = self.download_image(img['src'], brand['name'], j)
                    img['local_path'] = path
                results.append(brand)
            
            time.sleep(1) # Be respectful

        # Save metadata
        metadata_path = os.path.join(self.output_dir, f"metadata_{letter}.json")
        with open(metadata_path, 'w') as f:
            json.dump(results, f, indent=4)
        
        print(f"Scrape complete. Metadata saved to {metadata_path}")
        return results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Vintage Tag Scraper")
    parser.add_argument("--letter", type=str, default="a", help="Alphabetical index to scrape")
    parser.add_argument("--limit", type=int, default=5, help="Number of brands to scrape")
    args = parser.parse_args()

    scraper = VintageTagScraper()
    scraper.run(letter=args.letter, limit=args.limit)