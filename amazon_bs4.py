import requests
from bs4 import BeautifulSoup
import time
import random
import json
import os
import re
from urllib.parse import urljoin


class AmazonScraper:
    def __init__(self):
        self.session = requests.Session()
        self.setup_session()

    def setup_session(self):
        """Setup session pake headers dan cookies"""
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Cache-Control': 'max-age=0',
            'DNT': '1',
        })

        # Cookies buat amazon sg
        self.session.cookies.update({
            'i18n-prefs': 'SGD',
            'ubid-acbsg': '260-1234567-1234567',
            'session-id': '260-1234567-1234567',
            'session-id-time': '2082787201l',
        })

    def scrape_keyword(self, keyword, max_products=10):
        """Scrape produk dr keyword"""

        print(f"\n Searching: {keyword}")

        # URLnya
        url = f"https://www.amazon.sg/s?k={keyword.replace(' ', '+')}"
        print(f"URL: {url}")

        # tambahin delay bbrp detik
        delay = random.uniform(5, 8)
        print(f"Waiting {delay:.1f}s...")
        time.sleep(delay)

        try:
            # Request
            print("Sending request...")
            response = self.session.get(url, timeout=20)

            print(f"Status: {response.status_code}")
            print(f"Length: {len(response.text):,} chars")

            # Simpan HTML untuk debug
            debug_file = f"debug/amazon_{keyword.replace(' ', '_')}.html"
            os.makedirs('debug', exist_ok=True)
            with open(debug_file, 'w', encoding='utf-8') as f:
                f.write(response.text[:15000])
            print(f"Saved to: {debug_file}")

            if response.status_code != 200:
                print(f"Error: {response.status_code}")
                return []

            # Parse
            soup = BeautifulSoup(response.text, 'html.parser')

            # Cari produk
            products = self.find_products(soup, max_products)

            print(f"Found {len(products)} products")
            return products

        except Exception as e:
            print(f"Error: {e}")
            return []

    def find_products(self, soup, max_products):
        """Cari produk di halaman"""
        products = []

        # Method 1: Cari semua div dengan data-asin yang valid
        all_divs = soup.find_all('div', {'data-asin': True})

        for div in all_divs:
            if len(products) >= max_products:
                break

            product = self.extract_product(div, soup)
            if product and self.is_valid_product(product):
                # Cek duplikat
                if not any(p['product_id'] == product['product_id'] for p in products):
                    products.append(product)

        return products

    def extract_product(self, div, soup):
        """Ekstrak data dari satu product div"""

        # 1. ASIN (Product ID)
        asin = div.get('data-asin', '').strip()
        if not asin or len(asin) != 10:
            return None

        # 2. Nama Produk
        name = self.extract_name(div)
        if not name or len(name) < 10:
            return None

        # 3. Harga
        price = self.extract_price(div)

        # 4. URL
        url = self.extract_url(div)

        # 5. Gambar
        image = self.extract_image(div)

        # 6. Rating
        rating = self.extract_rating(div)

        # 7. Review Count
        reviews = self.extract_reviews(div)

        return {
            'platform': 'Amazon Singapore',
            'product_id': asin,
            'name': name[:200],
            'price': price,
            'product_url': url,
            'image_url': image,
            'rating': rating,
            'review_count': reviews,
            'scraped_at': time.strftime('%Y-%m-%d %H:%M:%S')
        }

    def extract_name(self, div):
        """Ekstrak nama produk"""
        # Cari h2 dengan span
        h2 = div.find('h2')
        if h2:
            # Ambil semua span di dalam h2
            spans = h2.find_all('span')
            if spans:
                parts = []
                for span in spans:
                    text = span.get_text(strip=True)
                    if text and text.lower() not in ['', 'add to cart', 'buy now']:
                        parts.append(text)

                if parts:
                    return ' '.join(parts)

            # Jika tidak ada span, ambil teks langsung
            return h2.get_text(strip=True)

        return None

    def extract_price(self, div):
        """Ekstrak harga produk"""
        # Cari container harga
        price_div = div.find('div', {'class': 'a-row a-size-base a-color-base'})
        if price_div:
            price_span = price_div.find('span', {'class': 'a-offscreen'})
            if price_span:
                price_text = price_span.get_text(strip=True)
                # Bersihkan
                price_text = price_text.replace('S$', '').replace('$', '').strip()
                return price_text

        # Alternatif: cari di berbagai tempat
        price_selectors = [
            'span.a-price-whole',
            'span.a-offscreen',
            '[data-a-color="price"]',
        ]

        for selector in price_selectors:
            elem = div.select_one(selector)
            if elem:
                price_text = elem.get_text(strip=True)
                if any(c.isdigit() for c in price_text):
                    # Ekstrak angka
                    match = re.search(r'[\d,.]+', price_text)
                    if match:
                        return match.group()

        return 'N/A'

    def extract_url(self, div):
        """Ekstrak URL produk"""
        # Cari link yang mengandung /dp/
        link = div.find('a', href=lambda x: x and '/dp/' in x)
        if link:
            href = link['href']
            if href.startswith('/'):
                return f"https://www.amazon.sg{href}"
            return href

        return 'N/A'

    def extract_image(self, div):
        """Ekstrak URL gambar"""
        img = div.find('img', {'class': 's-image'})
        if img:
            return img.get('src') or img.get('data-src')
        return 'N/A'

    def extract_rating(self, div):
        """Ekstrak rating"""
        rating_span = div.find('span', {'class': 'a-icon-alt'})
        if rating_span:
            rating_text = rating_span.get_text(strip=True)
            # Ambil angka rating saja
            match = re.search(r'(\d+\.?\d*)', rating_text)
            if match:
                return match.group(1)
        return 'N/A'

    def extract_reviews(self, div):
        """Ekstrak jumlah review"""
        # Cari span dengan angka review
        reviews_span = div.find('span', {'class': 'a-size-base s-underline-text'})
        if reviews_span:
            reviews_text = reviews_span.get_text(strip=True)
            # Ekstrak angka
            numbers = re.findall(r'\d+', reviews_text)
            if numbers:
                return numbers[0]

        # Cari di tempat lain
        for elem in div.find_all('span', {'class': 'a-size-base'}):
            text = elem.get_text(strip=True)
            if any(word in text.lower() for word in ['review', 'rating']):
                numbers = re.findall(r'\d+', text)
                if numbers:
                    return numbers[0]

        return 'N/A'

    def is_valid_product(self, product):
        """Validasi produk"""
        # Skip jika nama mengandung kata-kata tidak diinginkan
        skip_words = ['add to cart', 'buy now', 'see options', 'sponsored']
        name_lower = product['name'].lower()

        if any(word in name_lower for word in skip_words):
            return False

        # Skip jika nama terlalu pendek
        if len(product['name']) < 15:
            return False

        # Skip jika tidak ada ASIN valid
        if not product['product_id'] or len(product['product_id']) != 10:
            return False

        return True


def main():
    """Main function"""
    print("=" * 60)
    print("🛒 AMAZON SINGAPORE SCRAPER")
    print("=" * 60)

    # Buat scraper
    scraper = AmazonScraper()

    # Keywords
    keywords = ["usb cable", "wireless mouse", "phone case"]

    all_products = []

    for keyword in keywords:
        print(f"\n Processing: '{keyword}'")
        products = scraper.scrape_keyword(keyword, max_products=5)
        all_products.extend(products)

        # Delay antar keyword
        if keyword != keywords[-1]:
            delay = random.uniform(10, 15)
            print(f" Waiting {delay:.1f}s...")
            time.sleep(delay)

    # Simpan hasil
    if all_products:
        output_file = 'amazon_products.json'

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_products, f, ensure_ascii=False, indent=2)

        print(f"\n{'=' * 60}")
        print(f"SUCCESS!")
        print(f"Total products: {len(all_products)}")
        print(f"Saved to: {output_file}")
        print(f"{'=' * 60}")

        # Tampilkan sample
        print("\nSAMPLE PRODUCTS:")
        for i, product in enumerate(all_products[:3]):
            print(f"\n{i + 1}. {product['name'][:60]}...")
            print(f"Price: {product['price']}")
            print(f"Rating: {product['rating']}/5")
            print(f"Reviews: {product['review_count']}")
            print(f"ASIN: {product['product_id']}")

    else:
        print("\nNo products found!")
        print("Check debug/ folder for HTML files")


if __name__ == "__main__":
    main()