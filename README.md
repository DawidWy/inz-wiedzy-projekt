# Rozmyty sterownik wentylatorów: demo

Interaktywne demo sterownika Sugeno z `inz_wiedzy.py`.

## Struktura
- `inz_wiedzy.py`: oryginalny notebook (Colab), logika sterownika
- `api/fuzzy_loader.py`: ładuje notebook, pomijając linie `!pip ...` i wyświetlanie wykresów
- `api/index.py`: API Flask (`/api/model`, `/api/infer`, `/api/sweep`)
- `public/index.html`: frontend (suwaki, wyniki PWM, funkcje przynależności, aktywne reguły)
- `vercel.json`, `requirements.txt`, `.python-version`: konfiguracja Vercela

## Uruchomienie lokalne
```bash
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python api/index.py           # http://localhost:5000
```

## Wdrożenie na Vercel
```bash
npm i -g vercel
vercel          # podgląd
vercel --prod   # produkcja
```
Możesz też wrzucić folder do repozytorium GitHub i zaimportować je na vercel.com
(Framework Preset: **Other**, bez komendy build).
