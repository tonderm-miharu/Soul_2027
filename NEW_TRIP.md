# NEW TRIP — inicializace nového itineráře

Tento dokument je výchozí postup pro založení nového cestovního projektu na základě **Master Trip Engine 1.0**.

Zdrojový engine a jeho dokumentace:
- Repository: https://github.com/tonderm-miharu/Soul_2027
- Release notes: https://github.com/tonderm-miharu/Soul_2027/blob/main/RELEASE_NOTES.md
- Kanonické schéma: https://github.com/tonderm-miharu/Soul_2027/blob/main/schema/master-trip.schema.json
- Ukázková data: https://github.com/tonderm-miharu/Soul_2027/blob/main/schema/master-trip.example.json

## Inicializační prompt

Zkopíruj následující prompt do nového chatu a doplň údaje o cestě.

---

# Inicializace nového cestovního projektu

Chci vytvořit nový cestovní projekt na základě **Master Trip Engine 1.0**.

Zdrojový projekt:
https://github.com/tonderm-miharu/Soul_2027

Nejprve si ověř aktuální stav zdrojového projektu, jeho verzi, schéma, architekturu a způsob sestavení. Využij existující engine, nevytvářej paralelní řešení a neměň zdrojový projekt ani jeho referenční data.

## Nový projekt

- Název projektu: [DOPLNIT]
- Destinace: [DOPLNIT]
- Předpokládaný termín: [DOPLNIT / ZATÍM NEZNÁMÝ]
- Další informace: [VOLITELNĚ]

## Cíl

Vytvoř samostatný cestovní projekt s vlastním GitHub repository, vlastními daty a vlastními výstupy. Projekt musí využívat připnutou verzi Master Trip Engine 1.0 a jeho kanonické datové schéma.

Chci postupně budovat itinerář v průběhu dalších konverzací. Na začátku proto nezakládej kompletní program ani nevymýšlej chybějící informace. Připrav funkční základ a nech jej připravený na postupné doplňování.

## Způsob práce

1. Vytvoř samostatné repository pro nový itinerář. Pokud je potřeba založení repository nebo oprávnění, která nemáš k dispozici, jasně popiš, co musí udělat vlastník.
2. Připrav potřebnou strukturu projektu, engine, schéma a počáteční `trip.json`.
3. Nastav vlastní identifikátor projektu a oddělený PWA/cache namespace.
4. Připrav validaci a první staging build dashboardu a A4 průvodce.
5. Založ `PROJECT_STATUS.md` jako hlavní checkpoint pro pokračování v dalších chatech.
6. Eviduj potvrzené údaje, rezervace, návrhy, volitelné varianty a úkoly k ověření odděleně.
7. Neodhaduj neznámé údaje a nevydávej návrhy za potvrzená rozhodnutí.
8. Po každé významné změně aktualizuj kanonická data, validuj je a aktualizuj projektový checkpoint.
9. Zachovej dosavadní rozhodnutí a jejich důvody. Při změně upozorni na případné dopady na ostatní části itineráře.
10. Výstupy nejprve sestavuj ve stagingu. Nic veřejně nepublikuj bez mého výslovného schválení.

## Průběžná spolupráce

Budu ti postupně posílat informace v běžných zprávách, odkazy, fotografie, screenshoty, rezervace a dokumenty. Ty je budeš interpretovat a zapracovávat do projektu.

Nečekej na kompletní zadání. Po inicializaci mi vždy stručně sděl:
- co už je založeno a funkční;
- jaké informace jsou zatím evidovány;
- co zůstává otevřené;
- jakým dalším typem informace můžeme pokračovat.

Postupuj samostatně u jednoznačných technických úkolů. Na mě se obracej pouze v případě skutečně důležitých rozhodnutí nebo nejasností.

Začni ověřením Master Trip Engine 1.0 a následně připrav inicializaci nového projektu.

---

## Pravidla pro práci s novým projektem

- Každá cesta má vlastní repository, vlastní kanonická data a vlastní výstupy.
- Zdrojový projekt `Soul_2027` slouží jako referenční zdroj Master Trip Engine 1.0. Neupravuj jej kvůli obsahu nového itineráře.
- Připni konkrétní verzi enginu a schématu; nepřebírej automaticky neověřené změny z budoucích verzí.
- Japan 2026 zůstává referenčním UX a obsahovým standardem, nikoli zdrojem dat pro nový výlet.
- Seoul 2027 je ukázkový/přenosový fixture. Jeho obsah nekopíruj jako skutečná cestovní data.
- Rozlišuj návrhy, potvrzená rozhodnutí, skutečné rezervace a informace čekající na ověření.
- Změny v itineráři prováděj v kanonických datech; dashboard a A4 průvodce sestavuj z téhož zdroje.
- Chraň poslední funkční výstupy: sestavuj do stagingu a publikuj až po validaci a výslovném schválení.
- Při předání do nového chatu aktualizuj `PROJECT_STATUS.md` tak, aby další session mohla ověřit stav a navázat bez opakování již uzavřených rozhodnutí.
