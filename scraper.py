import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, quote
import csv
import sys


BASE_URL = "https://mdcomputers.in/"


def scrape_products(search_term):
    url = f"{BASE_URL}?route=product/search&search={quote(search_term)}"

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        )
    }

    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Error while requesting website: {e}")
        return []

    soup = BeautifulSoup(response.text, "html.parser")

    products = []

    # MDComputers product cards
    product_cards = soup.select(".product-thumb")

    for card in product_cards:
        # Product name and URL
        name_tag = card.select_one(".name a")

        if not name_tag:
            name_tag = card.select_one("h4 a")

        if not name_tag:
            continue

        name = name_tag.get_text(" ", strip=True)
        product_url = urljoin(BASE_URL, name_tag.get("href", ""))

        # Price
        price_tag = card.select_one(".price")

        price = ""
        if price_tag:
            price = price_tag.get_text(" ", strip=True)

        # Image
        image_tag = card.select_one("img")

        image_url = ""
        if image_tag:
            image_url = image_tag.get("data-src") or image_tag.get("src") or ""
            image_url = urljoin(BASE_URL, image_url)

        products.append({
            "name": name,
            "price": price,
            "product_url": product_url,
            "image_url": image_url
        })

    return products


def save_to_csv(products, filename="products.csv"):
    if not products:
        print("No products found.")
        return

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["name", "price", "product_url", "image_url"]
        )

        writer.writeheader()
        writer.writerows(products)

    print(f"\nSaved {len(products)} products to {filename}")


def main():
    if len(sys.argv) > 1:
        search_term = " ".join(sys.argv[1:])
    else:
        search_term = input("Enter product search term: ").strip()

    if not search_term:
        print("Please enter a search term.")
        return

    print(f"\nSearching MDComputers for: {search_term}")

    products = scrape_products(search_term)

    if not products:
        print("No products found.")
        return

    print(f"\nFound {len(products)} products:\n")

    for i, product in enumerate(products, start=1):
        print(f"{i}. {product['name']}")
        print(f"   Price: {product['price']}")
        print(f"   URL: {product['product_url']}")
        print()

    save_to_csv(products)


if __name__ == "__main__":
    main()
    