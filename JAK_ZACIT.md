> **Poznámka ke stavu projektu (13. 12. 2026):** Tento návod popisuje původní/legacy generátor (`build.py`, `trip.json`, `docs/`). Nový Master Trip Engine 1.0 je popsán v [README.md](README.md) a jeho průběh v [docs/ENGINE_IMPLEMENTATION_PLAN.md](docs/ENGINE_IMPLEMENTATION_PLAN.md). Dokud nebude migrovaný kandidát výslovně schválen, neměň podle tohoto legacy návodu publikovaný web ani nepřepisuj zdrojová data. Legacy postup je zde ponechán pro zachování stávajícího workflow.

# Jak začít s novým itinerářem

Hlavní výstup je **`docs/itinerar.html`**: tmavý interaktivní dashboard podle japonského itineráře, s rozbalovacími kartami dnů, kalendářem, hledáním, filtry a mobilním menu. Magazínový `pruvodce.html` je jen doplněk pro tisk, otevřeš ho tlačítkem **PDF**. Oba soubory se generují ze stejných dat, stačí **Python 3.10+** bez dalších balíčků. Rozhraní, výchozí texty a ukázka jsou anglicky. Pro anglickou verzi piš také vlastní názvy a popisy v `trip.json` anglicky — generátor je nepřekládá.

## 1. Zkopíruj šablonu a vyzkoušej ukázku

1. Zkopíruj celou složku `PRAZDNA_SABLONY_NOVY_ITINERAR` **mimo repozitář Japonska** a přejmenuj kopii podle nové cesty. Originál si nech pro příště.
2. V terminálu otevřeném ve zkopírované složce spusť `python build.py --demo`.
3. Otevři `preview/itinerar.html` dvojklikem a vyzkoušej rozbalení dne, kalendář nebo menu. Ukázka je fiktivní a nepřepíše `trip.json` ani `docs/`. Na Windows můžeš místo `python` použít `py -3`.

## 2. Uprav jen `trip.json`

Buď začni s prázdným souborem, nebo do něj zkopíruj vyplněnou ukázku z `trip.example.json` a přepiš ji. Minimální vlastní itinerář může vypadat takto:

```json
{
  "title": "Alps 2027",
  "short_name": "Alps",
  "id": "alps-2027",
  "chapters": [
    {
      "title": "Arrival",
      "days": [
        {"date": "2027-06-12", "title": "Travel to the valley"}
      ]
    }
  ]
}
```

| Pole | K čemu slouží |
| --- | --- |
| `title`, `short_name`, `id` | Název cesty, krátké jméno v hlavičce a na ploše, stabilní ID pro uložené úkoly. Po zveřejnění `id` neměň, pokud chceš zachovat odškrtnuté úkoly. |
| `chapters` | Etapy pro horní lištu a přehled. Etapa má `title`, volitelně krátký `label`, vlastní `color` (`#RRGGBB`), `intro` a alespoň jeden den v `days`. |
| `days` | Povinné jsou `date` (`YYYY-MM-DD`) a `title`. Dále např. `location`, `subtitle`, `notes` (seznam textů) a `schedule` (objekty s `text` a volitelně `time`, `note`, `type`). |
| `tags` | Štítky dne: `ho`, `car`, `bike`, `onsen`, `meet`, `flight`. Filtry podle značek jsou na počítači v horní liště, na telefonu v menu ☰. |
| `hotel`, `places`, `links` | Ubytování může být samotný název nebo objekt s `name`, `price`, `note`, `url` a dalšími poli z ukázky. Místa mají `name` a volitelně `url` nebo `coords`. Odkazy mají `label` a `url`. |
| `tasks`, `transport`, `contacts` | Seznamy pro stejnojmenná okna. Úkol může mít `id`, `text`, termín `date` a `priority` (`high` nebo `med`). Úkoly uvnitř dne patří do `days[].tasks`. Zaškrtnutí je uložené jen v daném prohlížeči. |
| `clocks`, `weather` | Volitelné hodiny s `label` a `time_zone` (např. `Europe/Prague`). Počasí je vypnuté, dokud nenastavíš `weather: true` a u jednotlivých dnů `coords: [šířka, délka]`. Open-Meteo pak dostává souřadnice a nabízí nejvýš 16 dní dopředu. |
| `accent`, `subtitle`, `highlights`, `features` | `accent` určuje barvu výchozí ikony a obálky (tmavší hex barva); další tři položky jsou doplňky pro tiskovou verzi. Celocestovní `links` se zobrazují i v dashboardu. |

Dny zapisuj ve formátu `YYYY-MM-DD` v časovém pořadí bez duplicit. Na kartách se zobrazí s tečkou jako v japonském originále, například `14.5`. Mezi dny mohou být mezery. Číslování, názvy dnů v týdnu, měsíce kalendáře, termíny etap a odpočet se dopočítají automaticky. Při přesunu dne uprav jeho umístění v datech, ne ručně lištu či přehled.

Příklad zadání do nového chatu: *„Zpracuj můj plán cesty do `trip.json` podle `trip.example.json`. Názvy a popisy napiš anglicky. Neměň vzhled, nevymýšlej neznámé časy ani rezervace a spusť `python build.py`.“*

## 3. Sestav dashboard a zkontroluj ho

```powershell
python build.py
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Otevři [http://127.0.0.1:8000/itinerar.html](http://127.0.0.1:8000/itinerar.html). Klikni na den v liště nebo kalendáři, vyzkoušej hledání. Pak otevři **PDF → Print / PDF** a v tiskovém dialogu zvol **Uložit jako PDF**. Pokud se v tisku vynechá pozadí, povol v dialogu tisk grafiky na pozadí. Server zastavíš `Ctrl+C`.

`docs/itinerar.html` funguje i z dvojkliku, ale instalace a offline cache vyžadují HTTPS nebo lokální server (`localhost` / `127.0.0.1`). **Neupravuj soubory v `docs/` ručně** — po změně v `trip.json` znovu spusť sestavení.

## 4. Nastav ikonu a zveřejni web na GitHub Pages

- Výchozí ikona s horami přebírá barvu `accent`. Pro vlastní obrázek vlož PNG podle [návodu k ikonám](icons/README.md) a znovu spusť `python build.py`.
- Nahraj zkopírovanou složku do **nového repozitáře**, s `docs/` přímo v jeho kořeni. `preview/` nenahrávej. V repozitáři zvol **Settings → Pages → Deploy from a branch → hlavní větev → `/docs`**.
- Adresa `https://uzivatel.github.io/moje-cesta/` otevře `itinerar.html` automaticky. Manifest, ikony a offline soubory jsou součástí `docs/`; nahrávej celou složku, ne jen HTML.
- Při aktualizaci uprav data, spusť sestavení a nahraj nový výstup. Verze offline cache se změní automaticky. Před odjezdem otevři aktualizaci online a pak vyzkoušej letový režim.

**Soukromí:** Do veřejného repozitáře ani webu nedávej rezervační kódy, osobní údaje, soukromé odkazy nebo doklady. Na veřejném repozitáři jsou vidět i zdrojové soubory. Soukromý repozitář sám o sobě nezaručuje soukromý web.

## 5. Přidej itinerář na plochu iPhonu

1. Otevři zveřejněný web v **Safari** → **Sdílet → Přidat na plochu**. Pokud Safari nabízí **Otevřít jako webovou aplikaci**, nech možnost zapnutou.
2. Spusť itinerář **z nové ikony**, ještě online. Dole na stránce počkej na hlášku „Ready to use offline.“
3. Zapni letový režim, vypni i Wi-Fi a otevři aplikaci z ikony znovu. Itinerář, uložené úkoly i podklad pro PDF mají být dostupné. Externí mapy, odkazy a nové předpovědi potřebují připojení. PDF si můžeš uložit jako zálohu.

### Soubory šablony

- `trip.json` a `trip.example.json` — prázdný itinerář a vyplněný příklad.
- `itinerary-template.html`, `itinerary.css`, `itinerary.js` — vzhled a ovládání dashboardu podle původního `itinerar.html`; `fonts/` obsahuje původní písma včetně digitálního DSEG7, dostupná i offline.
- `guide-template.html` a `guide.css` — volitelný tiskový doplněk v magazínovém stylu.
- `build.py`, `itinerary_data.py`, `sw-template.js` — sestavení, kontrola dat a offline režim; `icons/` — volitelné vlastní ikony.
