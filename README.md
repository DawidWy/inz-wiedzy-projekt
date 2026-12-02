# Rozmyty sterownik wentylatorów: demo

Interaktywne demo sterownika Sugeno

## Struktura
- `inz_wiedzy.py`: logika sterownika
- `api/fuzzy_loader.py`: ładuje notebook
- `api/index.py`: API Flask
- `public/index.html`: frontend
- `vercel.json`, `requirements.txt`, `.python-version`: konfiguracja Vercela

## Uruchomienie lokalne
```bash
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python api/index.py           # http://localhost:5000
```

## Link do strony:
https://inz-wiedzy-projekt.vercel.app/
