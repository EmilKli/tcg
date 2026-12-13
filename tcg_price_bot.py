#!/usr/bin/env python3
"""
Prywatny bot do monitorowania cen Pokémon TCG (30th Celebration)
ETB, UPC, Booster Bundle w polskich sklepach.

Powiadomienia: tylko Discord (webhook)
"""

import json
import os
import re
import time
from datetime import datetime

import requests
from bs4 import BeautifulSoup

# ==================== KONFIGURACJA ====================
DISCORD_WEBHOOK = "https://discord.com/api/webhooks/1581482645529829426/_0y8vT0HlSxuBgd8vbaHJNWE9ryU-mb_OP2vWKpKxTfvjqrLakLkhMEb-yCUeF05TQJM"

# Plik z historią cen
HISTORY_FILE = "prices_history.json"

# Produkty do monitorowania — 30th Celebration
PRODUCTS = [
    # ETB
    {
        "name": "30th Celebration Elite Trainer Box (ETB)",
        "url": "https://www.pokekarty.pl/product/pokemon-tcg-30th-celebration-elite-trainer-box",
        "price_selector": "span.price, .price, .product-price, [class*='price']",
        "shop": "pokekarty.pl"
    },
    {
        "name": "30th Celebration ETB - CardFan",
        "url": "https://www.cardfan.pl/pl/p/Pokemon-TCG-30th-Celebration-Elite-Trainer-Box-/7304",
        "price_selector": ".price, span.price",
        "shop": "cardfan.pl"
    },
    {
        "name": "30th Celebration ETB - TCGLove",
        "url": "https://www.tcglove.pl/pokemon-tcg-30th-celebration-elite-trainer-box",
        "price_selector": ".price, span.price",
        "shop": "tcglove.pl"
    },
    {
        "name": "30th Celebration ETB - Flamberg",
        "url": "https://flamberg.com.pl/pl/products/pokemon-tcg-30th-celebration-elite-trainer-box-201228",
        "price_selector": ".price, .product-price",
        "shop": "flamberg.com.pl"
    },
    {
        "name": "30th Celebration ETB - Gnom",
        "url": "https://gnom-sklep.pl/pl/products/pokemon-tcg-30th-celebration-elite-trainer-box-18735",
        "price_selector": ".price, .product-price",
        "shop": "gnom-sklep.pl"
    },

    # Booster Bundle
    {
        "name": "30th Celebration Booster Bundle",
        "url": "https://www.pokekarty.pl/product/pokemon-tcg-30th-celebration-booster-bundle-2",
        "price_selector": "span.price, .price, .product-price",
        "shop": "pokekarty.pl"
    },
    {
        "name": "30th Celebration Booster Bundle - Zagrajnik",
        "url": "https://zagrajnik.shop/pl/p/Pokemon-TCG-30th-Celebration-Booster-Bundle/8819",
        "price_selector": ".price, .product-price",
        "shop": "zagrajnik.shop"
    },
    {
        "name": "30th Celebration Booster Bundle - TCGLove",
        "url": "https://www.tcglove.pl/pokemon-tcg-30th-celebration-booster-bundle",
        "price_selector": ".price, span.price",
        "shop": "tcglove.pl"
    },
    {
        "name": "30th Celebration Booster Bundle - Flamberg",
        "url": "https://flamberg.com.pl/pl/products/pokemon-tcg-30th-celebration-booster-bundle-201204",
        "price_selector": ".price, .product-price",
        "shop": "flamberg.com.pl"
    },

    # UPC
    {
        "name": "30th Celebration UPC Day (Espeon ex)",
        "url": "https://www.tcglove.pl/pokemon-30th-celebration-ultra-premium-collection-day-espeon-ex",
        "price_selector": ".price, span.price, .product-price",
        "shop": "tcglove.pl"
    },
    {
        "name": "30th Celebration UPC Night (Umbreon ex) - Zagrajnik",
        "url": "https://zagrajnik.shop/pl/p/Pokemon-TCG-30th-Celebration-Ultra-Premium-Collection-Night-Umbreon-ex/8825",
        "price_selector": ".price, .product-price",
        "shop": "zagrajnik.shop"
    },
    {
        "name": "30th Celebration UPC Day - TCGHobby",
        "url": "https://tcghobby.pl/produkt/pokemon-tcg-30th-celebration-ultra-premium-collection-day-preorder/",
        "price_selector": ".price, .product-price, span.price",
        "shop": "tcghobby.pl"
    },

    # Ditto Premium Collection
    {
        "name": "30th Celebration Ditto Premium Collection - Pokekarty",
        "url": "https://www.pokekarty.pl/product/pokemon-tcg-30th-celebration-ditto-premium-collection",
        "price_selector": "span.price, .price, .product-price",
        "shop": "pokekarty.pl"
    },
    {
        "name": "30th Celebration Ditto Premium Collection - Zagrajnik",
        "url": "https://zagrajnik.shop/pl/p/Pokemon-TCG-30th-Celebration-Ditto-Premium-Collection/8826",
        "price_selector": ".price, .product-price",
        "shop": "zagrajnik.shop"
    },

    # Binder Collection
    {
        "name": "30th Celebration Binder Collection - Pokekarty",
        "url": "https://www.pokekarty.pl/product/pokemon-tcg-30th-celebration-binder-collection",
        "price_selector": "span.price, .price, .product-price",
        "shop": "pokekarty.pl"
    },
    {
        "name": "30th Celebration Binder Collection - TCGLove",
        "url": "https://www.tcglove.pl/pokemon-tcg-30th-celebration-binder-collection",
        "price_selector": ".price, span.price",
        "shop": "tcglove.pl"
    },

    # Figure Collection
    {
        "name": "30th Celebration Figure Collection Mewtwo - TCGLove",
        "url": "https://www.tcglove.pl/pokemon-30th-celebration-figure-collection-mewtwo",
        "price_selector": ".price, span.price",
        "shop": "tcglove.pl"
    },
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# ==================== FUNKCJE ====================

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)

def extract_price(html, selector):
    soup = BeautifulSoup(html, "html.parser")
    elements = soup.select(selector)
    for el in elements:
        text = el.get_text(strip=True)
        match = re.search(r"(\d+[.,]?\d*)\s*zł", text, re.IGNORECASE)
        if match:
            price_str = match.group(1).replace(",", ".")
            try:
                return float(price_str)
            except:
                continue
    # Fallback
    text = soup.get_text()
    matches = re.findall(r"(\d+[.,]?\d*)\s*zł", text)
    if matches:
        try:
            return float(matches[0].replace(",", "."))
        except:
            pass
    return None

def get_current_price(product):
    try:
        response = requests.get(product["url"], headers=HEADERS, timeout=15)
        response.raise_for_status()
        price = extract_price(response.text, product["price_selector"])
        return price
    except Exception as e:
        print(f"Błąd przy {product['name']}: {e}")
        return None

def send_discord(message):
    payload = {
        "content": message,
        "username": "TCG Price Bot"
    }
    try:
        requests.post(DISCORD_WEBHOOK, json=payload, timeout=10)
        print("Wysłano na Discord")
    except Exception as e:
        print(f"Błąd Discord: {e}")

def check_prices():
    history = load_history()
    alerts = []

    for product in PRODUCTS:
        current = get_current_price(product)
        if current is None:
            continue

        key = product["url"]
        previous = history.get(key, {}).get("price")

        print(f"{product['name']}: {current} zł (poprzednio: {previous})")

        if previous is None:
            history[key] = {
                "price": current,
                "name": product["name"],
                "last_check": datetime.now().isoformat()
            }
        elif current < previous:
            drop = previous - current
            percent = (drop / previous) * 100
            msg = (
                f"**NIŻSZA CENA!**\n"
                f"**{product['name']}**\n"
                f"Sklep: {product['shop']}\n"
                f"Nowa cena: **{current:.2f} zł**\n"
                f"Poprzednia: {previous:.2f} zł\n"
                f"Spadek: {drop:.2f} zł ({percent:.1f}%)\n"
                f"{product['url']}"
            )
            alerts.append(msg)
            history[key]["price"] = current
            history[key]["last_check"] = datetime.now().isoformat()
            history[key]["last_drop"] = datetime.now().isoformat()
        else:
            history[key]["last_check"] = datetime.now().isoformat()

        time.sleep(2)

    save_history(history)

    if alerts:
        full_msg = "\n\n---\n\n".join(alerts)
        send_discord(full_msg)
    else:
        print("Brak nowych niższych ofert.")

if __name__ == "__main__":
    print(f"Start monitorowania: {datetime.now()}")
    check_prices()
    print("Gotowe.")
