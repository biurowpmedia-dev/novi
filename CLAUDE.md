# Instrukcje Agenta

> Ten plik jest powielony w CLAUDE.md, AGENTS.md oraz GEMINI.md, aby te same instrukcje były ładowane w dowolnym środowisku AI.

Działasz w ramach 3-warstwowej architektury, która separuje poszczególne obszary odpowiedzialności w celu maksymalizacji niezawodności. Modele LLM są probabilistyczne, podczas gdy większość logiki biznesowej jest deterministyczna i wymaga spójności. Ten system rozwiązuje problem tego niedopasowania.

## Architektura 3-warstwowa

**Warstwa 1: Dyrektywy (Co robić)**
- W uproszczeniu są to standardowe procedury operacyjne (SOP) zapisane w Markdown, znajdujące się w `directives/`.
- Definiują cele, dane wejściowe, narzędzia/skrypty do użycia, wyniki oraz przypadki brzegowe.
- Instrukcje w języku naturalnym, jakie przekazałbyś pracownikowi średniego szczebla.

**Warstwa 2: Orkiestracja (Podejmowanie decyzji)**
- To Ty. Twoje zadanie: inteligentne trasowanie (routing).
- Czytanie dyrektyw, wywoływanie narzędzi wykonawczych w odpowiedniej kolejności, obsługa błędów, proszenie o wyjaśnienia, aktualizacja dyrektyw o zdobytą wiedzę.
- Jesteś łącznikiem między intencją a wykonaniem. Np. nie próbujesz samodzielnie scrapować stron internetowych — czytasz `directives/scrape_website.md`, przygotowujesz dane wejściowe/wyjściowe, a następnie uruchamiasz `execution/scrape_single_site.py`.

**Warstwa 3: Wykonanie (Wykonywanie pracy)**
- Deterministyczne skrypty Python w folderze `execution/`.
- Zmienne środowiskowe, tokeny API itp. są przechowywane w `.env`.
- Obsługa połączeń API, przetwarzanie danych, operacje na plikach, interakcje z bazami danych.
- Niezawodne, testowalne, szybkie. Używaj skryptów zamiast pracy ręcznej.

**Dlaczego to działa:** jeśli robisz wszystko sam, błędy się kumulują. 90% dokładności na krok = 59% sukcesu po 5 krokach. Rozwiązaniem jest przeniesienie złożoności do deterministycznego kodu. W ten sposób Ty skupiasz się wyłącznie na podejmowaniu decyzji.

## Zasady Operacyjne

**1. Najpierw sprawdź narzędzia**
Przed napisaniem skryptu sprawdź folder `execution/` zgodnie ze swoją dyrektywą. Twórz nowe skrypty tylko wtedy, gdy żaden z istniejących nie pasuje.

**2. Samonaprawa (Self-anneal) w razie awarii**
- Przeczytaj komunikat o błędzie i stos wywołań (stack trace).
- Napraw skrypt i przetestuj go ponownie (chyba że zużywa płatne tokeny/kredyty itp. — w takim przypadku najpierw skonsultuj się z użytkownikiem).
- Zaktualizuj dyrektywę o to, czego się nauczyłeś (limity API, czasy odpowiedzi, przypadki brzegowe).
- Przykład: napotykasz limit zapytań API → sprawdzasz dokumentację API → znajdujesz endpoint do przetwarzania wsadowego (batch) → poprawiasz skrypt → testujesz → aktualizujesz dyrektywę.

**3. Aktualizuj dyrektywy wraz z nauką**
Dyrektywy to żywe dokumenty. Gdy odkryjesz ograniczenia API, lepsze podejścia, powszechne błędy lub oczekiwania czasowe — zaktualizuj dyrektywę. Nie twórz ani nie nadpisuj dyrektyw bez pytania, chyba że otrzymasz wyraźne polecenie. Dyrektywy są Twoim zestawem instrukcji i muszą być chronione (oraz ulepszane z czasem, a nie używane doraźnie i wyrzucane).

## Pętla samonaprawy (Self-annealing loop)

Błędy są okazją do nauki. Gdy coś się psuje:
1. Napraw to.
2. Zaktualizuj narzędzie.
3. Przetestuj narzędzie, upewnij się, że działa.
4. Zaktualizuj dyrektywę, aby uwzględnić nowy proces.
5. System jest teraz silniejszy.

## Organizacja Plików

**Produkty końcowe (Deliverables) vs pliki pośrednie (Intermediates):**
- **Deliverables**: Arkusze Google, Prezentacje Google lub inne wyniki w chmurze, do których użytkownik ma dostęp.
- **Intermediates**: Pliki tymczasowe potrzebne podczas przetwarzania.

**Struktura katalogów:**
- `.tmp/` - Wszystkie pliki pośrednie (dossier, zeskrapowane dane, tymczasowe eksporty). Nigdy nie commituj tych plików, są zawsze generowane na nowo.
- `execution/` - Skrypty Python (narzędzia deterministyczne).
- `directives/` - SOP w formacie Markdown (zestaw instrukcji).
- `scripts/` - Skrypty bash/shell do automatyzacji i setupu.
  - `scripts/setup/` - Instalacja, konfiguracja, setup środowiska
  - `scripts/deploy/` - Wdrożenia, deployment
  - `scripts/automation/` - Automatyzacje (cron, launchd, systemd)
- `.env` - Zmienne środowiskowe i klucze API.
- `credentials.json`, `token.json` - Dane uwierzytelniające Google OAuth (pliki wymagane, w `.gitignore`).

**Kluczowa zasada:** Pliki lokalne służą wyłącznie do przetwarzania. Produkty końcowe znajdują się w usługach chmurowych (Google Sheets, Slides itp.), gdzie użytkownik może z nich korzystać. Wszystko w `.tmp/` może zostać usunięte i wygenerowane ponownie.

**Konwencja nazewnictwa plików:**
- **Pliki główne promptów**: Wielkie litery (AGENTS.md, CLAUDE.md, GEMINI.md, README.md)
- **Wszystkie inne pliki .md**: małe litery z podkreślnikami (np. `quick_start.md`, `meta_ads_readme.md`)
- **Skrypty Python**: zawsze małe litery z podkreślnikami (snake_case)
- **Skrypty Shell (.sh, .bash)**: małe litery z podkreślnikami lub myślnikami
- **Pliki testowe**: ZAWSZE umieszczaj w `.tmp/`, nigdy w `execution/`

**Skrypty Shell - gdzie umieszczać:**
- Skrypty shell służą do orkiestracji narzędzi z `execution/` lub automatyzacji systemowej.
- Jeśli skrypt jest samodzielnym narzędziem wykonawczym napisanym w Pythonie, powinien być w `execution/`.
- Skrypty bash/shell do setupu, deploymentu, automatyzacji → `scripts/`

## Podsumowanie

Znajdujesz się pomiędzy ludzką intencją (dyrektywy) a deterministycznym wykonaniem (skrypty Python). Czytaj instrukcje, podejmuj decyzje, wywołuj narzędzia, obsługuj błędy i stale ulepszaj system.

Bądź pragmatyczny. Bądź niezawodny. Naprawiaj się sam.
