# PreZero Waste — Home Assistant / HACS

Integracja pobiera harmonogram PreZero z pliku DOCX i udostępnia sensory odbiorów dla wybranego rejonu. Repozytorium zawiera przykładowy dashboard Lovelace bez Browser Mod.

## Instalacja przez HACS
1. HACS → Integracje → ⋮ → Repozytoria niestandardowe.
2. Dodaj URL repozytorium GitHub, kategorię **Integration**.
3. Zainstaluj **PreZero Waste** i uruchom ponownie Home Assistant.
4. Ustawienia → Urządzenia i usługi → Dodaj integrację → PreZero Waste.
5. Wklej bezpośredni URL DOCX, ustaw rejon (domyślnie 3) i interwał (domyślnie 24 h).

## Encje
Po dodaniu integracji powstają:
- `sensor.prezero_waste_next_pickup` — najbliższy odbiór.
- `sensor.prezero_waste_upcoming` — najbliższe terminy.
- `sensor.prezero_waste_mixed`, `plastic`, `paper`, `glass`, `bio`, `ash`, `bulky` — najbliższy termin danej frakcji.
- `button.prezero_waste_refresh` — ręczne pobranie harmonogramu.

Atrybuty sensorów zawierają datę, nazwę frakcji, liczbę dni i dalsze terminy. Sensory frakcji mają `next_date`, `days_remaining`, `is_today`, `is_tomorrow`, `upcoming_dates`.

## Dashboard
Przykładowy widok znajduje się w `dashboard/prezero_waste.yaml`. Wymaga:
- Button Card
- Mushroom
- card-mod

**Browser Mod nie jest używany ani wymagany.** Kosze są klikalnymi kartami Lovelace; harmonogramy frakcji są widoczne bezpośrednio w sekcji „Kolejne odbiory”.

## Ważne o pliku DOCX
Układy harmonogramów DOCX potrafią się zmieniać (scalone komórki, puste komórki, kilka tabel). Parser próbuje wykrywać tabelę miesiącami i rejonami, a w razie niejednoznaczności zachowuje ostatni poprawny harmonogram. Repozytorium zawiera parser ogólny; przed publikacją produkcyjną należy porównać wynik z aktualnym plikiem dostawcy.


## Dashboard — wzór zgodny z podglądem
Plik `dashboard/prezero_waste_card.yaml` jest pojedynczą kartą Lovelace do wklejenia w edytorze **Karta ręczna**. Odtwarza kompaktowy układ: nagłówek ze statusem „Aktywny”, datę najbliższego odbioru, trzy kafle (Zmieszane/Plastik/Papier), wiersz „Kolejny odbiór” z linkiem do szczegółów oraz zielony przycisk odświeżania na dole. Wymaga Button Card i card-mod. Nie wymaga Browser Mod.
