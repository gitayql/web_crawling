import requests
from bs4 import BeautifulSoup
import time
import json
from urllib.parse import urljoin


class ScrapemeScraper:
    def __init__(self):
        self.base_url = "https://scrapeme.live"
        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent": "Mozilla/5.0"
        })

    def scrape_products(self, max_pages=3):
        products = []

        for page in range(1, max_pages + 1):
            url = f"{self.base_url}/shop/page/{page}/"
            print("Scraping:", url)

            r = self.session.get(url)
            soup = BeautifulSoup(r.text, "html.parser")

            items = soup.select("li.product")

            for item in items:
                products.append(self.extract_product(item))

            time.sleep(2)

        return products

    def extract_product(self, item):
        name = item.select_one("h2").text.strip()

        price = item.select_one(".price").text.strip()

        link = item.select_one("a")["href"]

        img = item.select_one("img")["src"]

        # rating dari class star-rating
        rating_tag = item.select_one(".star-rating")
        rating = rating_tag.text.strip() if rating_tag else "N/A"

        return {
            "platform": "Scrapeme.live",
            "product_id": name.replace(" ", "_")[:50],
            "name": name,
            "price": price,
            "product_url": link,
            "image_url": img,
            "rating": rating,
            "review_count": "N/A",
            "scraped_at": time.strftime("%Y-%m-%d %H:%M:%S")
        }


def main():
    scraper = ScrapemeScraper()

    products = scraper.scrape_products(3)

    with open("scrapeme_products.json", "w", encoding="utf-8") as f:
        json.dump(products, f, indent=2, ensure_ascii=False)

    print("Done:", len(products))


if __name__ == "__main__":
    main()
