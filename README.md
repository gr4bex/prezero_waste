# PreZero Waste — Home Assistant / HACS

Integracja pobiera harmonogram PreZero z pliku DOCX i udostępnia sensory odbiorów dla wybranego rejonu. Repozytorium zawiera przykładowy dashboard Lovelace bez Browser Mod.

## Instalacja przez HACS
1. HACS → Integracje → ⋮ → Repozytoria niestandardowe.
2. Dodaj URL repozytorium GitHub, kategorię **Integration**.
3. Zainstaluj **PreZero Waste** i uruchom ponownie Home Assistant.
4. Ustawienia → Urządzenia i usługi → Dodaj integrację → PreZero Waste.
5. Wklej bezpośredni URL DOCX, ustaw rejon (domyślnie 3) i interwał (domyślnie 24 h).

## Dashboard
Przykładowy widok znajduje się w `dashboard/prezero_waste.yaml`. Wymaga:
- Button Card
- Mushroom
- card-mod

## Ważne o pliku DOCX
Układy harmonogramów DOCX potrafią się zmieniać (scalone komórki, puste komórki, kilka tabel). Parser próbuje wykrywać tabelę miesiącami i rejonami, a w razie niejednoznaczności zachowuje ostatni poprawny harmonogram. Repozytorium zawiera parser ogólny; przed publikacją produkcyjną należy porównać wynik z aktualnym plikiem dostawcy.