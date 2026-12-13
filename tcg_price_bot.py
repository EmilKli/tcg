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
    # ==================== ETB ====================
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
    {
        "name": "30th Celebration ETB - Xjoy",
        "url": "https://www.xjoy.pl/pokemon-30th-celebration/26465-pokemon-tcg-30th-celebration-elite-trainer-box.html",
        "price_selector": ".price, .current-price",
        "shop": "xjoy.pl"
    },

    # ==================== Booster Bundle ====================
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
    {
        "name": "30th Celebration Booster Bundle - Xjoy",
        "url": "https://www.xjoy.pl/pokemon-30th-celebration/26466-pokemon-tcg-30th-celebration-booster-bundle.html",
        "price_selector": ".price, .current-price",
        "shop": "xjoy.pl"
    },
    {
        "name": "30th Celebration Booster Bundle - PokeTrader",
        "url": "https://poketrader.eu/pokemon-tcg-30th-celebration-booster-bundle-p-761.html",
        "price_selector": ".price, .product-price",
        "shop": "poketrader.eu"
    },

    # ==================== UPC ====================
    {
        "name": "30th Celebration UPC Day (Espeon ex) - TCGLove",
        "url": "https://www.tcglove.pl/pokemon-30th-celebration-ultra-premium-collection-day-espeon-ex",
        "price_selector": ".price, span.price, .product-price",
        "shop": "tcglove.pl"
    },
    {
        "name": "30th Celebration UPC Day (Espeon ex) - Zagrajnik",
        "url": "https://zagrajnik.shop/pl/p/Pokemon-TCG-30th-Celebration-Ultra-Premium-Collection-Day-Espeon-ex/8824",
        "price_selector": ".price, .product-price",
        "shop": "zagrajnik.shop"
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
    {
        "name": "30th Celebration UPC Day - Stajnia Gier",
        "url": "https://stajnia-gier.pl/produkt/pokemon-tcg-30th-celebration-espeon-ex-ultra-premium-collection",
        "price_selector": ".price, .product-price",
        "shop": "stajnia-gier.pl"
    },
    {
        "name": "30th Celebration UPC Day - PokeTrader",
        "url": "https://poketrader.eu/pokemon-tcg-30th-celebration-ultra-premium-collection-day-espeon-ex-p-738.html",
        "price_selector": ".price, .product-price",
        "shop": "poketrader.eu"
    },
    {
        "name": "30th Celebration UPC Night - LetsGoTry",
        "url": "https://letsgotry.pl/en/przedsprzedaz/17491--preorder-pokemon-tcg-30th-celebration-ultra-premium-collection-night-umbreon-ex.html",
        "price_selector": ".price, .product-price",
        "shop": "letsgotry.pl"
    },

    # ==================== Ditto Premium Collection ====================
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
    {
        "name": "30th Celebration Ditto Premium Collection - Xjoy",
        "url": "https://www.xjoy.pl/pokemon-30th-celebration/26555-pokemon-tcg-30th-celebration-ditto-premium-collection.html",
        "price_selector": ".price, .current-price",
        "shop": "xjoy.pl"
    },
    {
        "name": "30th Celebration Ditto Premium Collection - Stajnia Gier",
        "url": "https://stajnia-gier.pl/produkt/pokemon-tcg-30th-celebration-ditto-premium-collection",
        "price_selector": ".price, .product-price",
        "shop": "stajnia-gier.pl"
    },
    {
        "name": "30th Celebration Ditto Premium Collection - PikaShop",
        "url": "https://pikashop.pl/produkt/pokemon-30th-celebration-ditto-premium-collection/",
        "price_selector": ".price, .product-price",
        "shop": "pikashop.pl"
    },

    # ==================== Binder Collection ====================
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
    {
        "name": "30th Celebration Binder Collection - Xjoy",
        "url": "https://www.xjoy.pl/pokemon-30th-celebration/26470-pokemon-tcg-30th-celebration-binder-collection.html",
        "price_selector": ".price, .current-price",
        "shop": "xjoy.pl"
    },

    # ==================== Figure Collection ====================
    {
        "name": "30th Celebration Figure Collection Mewtwo - TCGLove",
        "url": "https://www.tcglove.pl/pokemon-30th-celebration-figure-collection-mewtwo",
        "price_selector": ".price, span.price",
        "shop": "tcglove.pl"
    },
    {
        "name": "30th Celebration Figure Collection Mew - Xjoy",
        "url": "https://www.xjoy.pl/pokemon-30th-celebration/26556-pokemon-tcg-30th-celebration-figure-collection-mew.html",
        "price_selector": ".price, .current-price",
        "shop": "xjoy.pl"
    },

    # ==================== Poster Collection ====================
    {
        "name": "30th Celebration Poster Collection - PikaShop",
        "url": "https://pikashop.pl/produkt/pokemon-30th-celebration-poster-collection/",
        "price_selector": ".price, .product-price",
        "shop": "pikashop.pl"
    },
    {
        "name": "30th Celebration Poster Collection - Xjoy",
        "url": "https://www.xjoy.pl/pokemon-30th-celebration/26467-pokemon-tcg-30th-celebration-poster-collection.html",
        "price_selector": ".price, .current-price",
        "shop": "xjoy.pl"
    },

    # ==================== Allegro (wyszukiwania) ====================
    {
        "name": "30th Celebration ETB - Allegro",
        "url": "https://allegro.pl/listing?string=pokemon%2030th%20celebration%20elite%20trainer%20box&order=p",
        "price_selector": "span[aria-label*='zł'], .price, [class*='price']",
        "shop": "allegro.pl"
    },
    {
        "name": "30th Celebration Booster Bundle - Allegro",
        "url": "https://allegro.pl/listing?string=pokemon%2030th%20celebration%20booster%20bundle&order=p",
        "price_selector": "span[aria-label*='zł'], .price, [class*='price']",
        "shop": "allegro.pl"
    },
    {
        "name": "30th Celebration UPC - Allegro",
        "url": "https://allegro.pl/listing?string=pokemon%2030th%20celebration%20ultra-premium%20collection&order=p",
        "price_selector": "span[aria-label*='zł'], .price, [class*='price']",
        "shop": "allegro.pl"
    },
    {
        "name": "30th Celebration Ditto - Allegro",
        "url": "https://allegro.pl/listing?string=pokemon%2030th%20celebration%20ditto%20premium&order=p",
        "price_selector": "span[aria-label*='zł'], .price, [class*='price']",
        "shop": "allegro.pl"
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
