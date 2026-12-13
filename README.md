# TCG Price Bot – GitHub Actions

Bot monitoruje ceny Pokémon TCG (30th Celebration) w polskich sklepach i wysyła powiadomienia na Discord przy każdej niższej ofercie.

## Jak uruchomić na GitHubie (co 5 minut)

1. Stwórz nowe **publiczne** repozytorium na GitHubie (np. `tcg-price-bot`).

2. Wgraj te pliki do repozytorium:
   - `tcg_price_bot.py`
   - `.github/workflows/tcg-monitor.yml` (stwórz folder `.github/workflows/`)

3. (Opcjonalnie) W pliku `tcg_price_bot.py` webhook Discord jest już wpisany.  
   Jak chcesz bezpieczniej – przenieś go do **Secrets** i zmień kod.

4. Wejdź w zakładkę **Actions** w repozytorium → włącz workflow.

5. Od teraz GitHub będzie uruchamiał bota **co 5 minut**.

## Ręczne uruchomienie
W zakładce Actions → TCG Price Monitor → Run workflow.

## Uwagi
- Darmowe konto GitHub ma limit ~2000 minut/miesiąc. Co 5 minut to ok. 8640 uruchomień/miesiąc, ale każde trwa kilka sekund, więc powinno się zmieścić.
- Przy bardzo częstym odpalaniu GitHub może delikatnie ograniczać, ale zazwyczaj działa.
