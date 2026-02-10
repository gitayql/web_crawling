import requests
import time
import random
import json


class ShopeeFixedScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "Accept": "application/json, text/plain, */*",
            "Referer": "https://shopee.sg/",
            "X-Requested-With": "XMLHttpRequest"
        })

    def scrape_keyword(self, keyword, limit=10):
        print(f"\nSearching: {keyword}")

        url = "https://shopee.sg/api/v4/search/search_items"

        params = {
            "keyword": keyword,
            "limit": limit,
            "newest": 0,
            "order": "desc",
            "page_type": "search"
        }

        time.sleep(random.uniform(3, 6))

        try:
            r = self.session.get(url, params=params, timeout=20)
            print("Status:", r.status_code)

            if r.status_code != 200:
                print("Blocked / error")
                return []

            data = r.json()

            products = []
            for item in data.get("items", []):
                basic = item.get("item_basic", {})

                products.append({
                    "name": basic.get("name"),
                    "price": basic.get("price") / 100000
                    if basic.get("price") else None,
                    "rating": basic.get("item_rating", {})
                             .get("rating_star"),
                    "shopid": basic.get("shopid"),
                    "itemid": basic.get("itemid")
                })

            print("Found:", len(products))
            return products

        except Exception as e:
            print("Error:", e)
            return []


def main():
    scraper = ShopeeFixedScraper()

    keywords = ["mouse", "usb cable", "keyboard"]
    all_products = []

    for kw in keywords:
        all_products += scraper.scrape_keyword(kw, 5)

    with open("shopee_fixed.json", "w") as f:
        json.dump(all_products, f, indent=2)

    print("\nDone:", len(all_products))


if __name__ == "__main__":
    main()
