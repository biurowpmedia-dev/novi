# Oferta Novi

Projekt oparty na 3-warstwowej architekturze AI: Dyrektywy → Orkiestracja → Wykonanie.

## Struktura projektu

```
Oferta Novi/
├── AGENTS.md              # Instrukcje agenta (Cursor/Windsurf)
├── CLAUDE.md              # Instrukcje agenta (Claude)
├── GEMINI.md              # Instrukcje agenta (Gemini)
├── README.md              # Ten plik
├── .env                   # Zmienne środowiskowe i klucze API (nie commituj!)
├── .gitignore             # Pliki wykluczone z repozytorium
├── directives/            # Warstwa 1: SOP w Markdown
│   └── _template.md       # Szablon dyrektywy
├── execution/             # Warstwa 3: Skrypty Python (deterministyczne)
│   └── __init__.py        # Marker pakietu Python
├── scripts/               # Skrypty bash/shell
│   ├── setup/             # Instalacja i konfiguracja
│   ├── deploy/            # Wdrożenia
│   └── automation/        # Automatyzacje (cron, launchd)
└── .tmp/                  # Pliki pośrednie (nie commituj!)
```

## Szybki start

1. Skopiuj `.env.example` do `.env` i uzupełnij klucze API
2. Zainstaluj zależności: `pip install -r requirements.txt` (jeśli istnieje)
3. Sprawdź dostępne dyrektywy w `directives/`
4. Uruchom odpowiedni skrypt z `execution/`

## Zasady

- **Dyrektywy** (`directives/`) — opisują CO robić, krok po kroku
- **Execution** (`execution/`) — deterministyczne skrypty Python, które WYKONUJĄ pracę
- **Scripts** (`scripts/`) — automatyzacja systemowa (bash/shell)
- **`.tmp/`** — pliki tymczasowe, zawsze można je usunąć i wygenerować ponownie
- Produkty końcowe trafiają do usług chmurowych (Google Sheets, Slides itp.)
