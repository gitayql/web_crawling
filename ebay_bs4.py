import requests
from bs4 import BeautifulSoup

url = "https://www.ebay.com/sch/i.html?_nkw=wireless+mouse"

headers = {
    "User-Agent": "Mozilla/5.0"
}

r = requests.get(url, headers=headers)
soup = BeautifulSoup(r.text, "html.parser")

products = []

for item in soup.select(".s-item"):
    title = item.select_one(".s-item__title")
    price = item.select_one(".s-item__price")
    link = item.select_one("a.s-item__link")
    rating = item.select_one(".x-star-rating span")
    reviews = item.select_one(".s-item__reviews-count span")

    if title and price and link:
        products.append({
            "platform": "eBay",
            "name": title.text,
            "price": price.text,
            "rating": rating.text if rating else "N/A",
            "reviews": reviews.text if reviews else "N/A",
            "url": link["href"]
        })

print("Total:", len(products))

