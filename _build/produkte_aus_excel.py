# Erzeugt produkte.json (Sortiment für sortiment.html) aus der Artikelliste (Excel, Blatt "Artikel").
# Aufruf aus dem Repo-Hauptordner:
#   python3 _build/produkte_aus_excel.py Artikelliste.xlsx produkte.json
# Die Excel-Datei selbst NICHT ins öffentliche Repo committen.
# Artikel ohne Preis, doppelte Artikel und mit "ACHTUNG" markierte Artikel werden ausgelassen (Liste erscheint in der Konsole).
# Eigene Produktfotos: in produkte.json beim Produkt das Feld "img" auf den Dateipfad setzen (z. B. "bilder/123.jpg").
import json, re, sys
import pandas as pd

SRC = sys.argv[1]
OUT = sys.argv[2]

df = pd.read_excel(SRC, sheet_name="Artikel", header=0, dtype={"EAN / Barcode": str}).iloc[1:].reset_index(drop=True)

CAT_FIX = {"tiefkühl": "Tiefkühl", "Drogerie & Hygiene": "Drogerie & Hygiene"}


def s(v):
    return v.strip() if isinstance(v, str) else ""


def fmt_size(content, unit):
    unit = unit.lower()
    c = float(content)
    if unit == "g" and c >= 1000:
        c, unit = c / 1000, "kg"
    if unit == "ml" and c >= 1000:
        c, unit = c / 1000, "l"
    cs = ("%g" % c).replace(".", ",")
    return {"stück": "Stück", "g": "g", "kg": "kg", "ml": "ml", "l": "l"}[unit], cs


def base_price(price, content, unit):
    unit = unit.lower()
    c = float(content)
    if unit == "g":
        return price / c * 1000, "kg"
    if unit == "ml":
        return price / c * 1000, "l"
    if unit in ("kg", "l"):
        return price / c, unit
    return None, None


FOOD_RULES = [
    (r"okra|garden eggs|chili pepper|bullet chili|süßkartoffel|taro|eddoes|ingwer|limette|knoblauch|kokosnuss|\byam\b|zwiebel", "Frisches Obst bzw. Gemüse, frisch eingekauft."),
    (r"palm ?oil|palmöl", "Palmöl, eine klassische Zutat der westafrikanischen Küche, z. B. für Eintöpfe, Suppen und Reisgerichte."),
    (r"palmnut|palm nut", "Palmfruchtpüree als Basis für traditionelle westafrikanische Suppen und Eintöpfe."),
    (r"mustard oil|senföl", "Senföl (Mustard Oil), traditionell in der südasiatischen Küche und Körperpflege verwendet. Bitte die Hinweise auf der Verpackung beachten."),
    (r"olive oil|olivenöl", "Olivenöl für Salate, zum Braten und für Marinaden."),
    (r"sonnenblumenöl|pflanzenöl", "Pflanzenöl zum Braten, Backen und Frittieren."),
    (r"tomatenmark", "Tomatenmark als kräftige Basis für Saucen, Eintöpfe, Reisgerichte und Currys."),
    (r"custard", "Dessertpulver zum Anrühren: einfach mit Milch zubereiten."),
    (r"jelly", "Gelee-Dessert zum Anrühren."),
    (r"kheer|khurma|sheer", "Traditionelles Dessert aus Südasien, einfach zuzubereiten."),
    (r"food colou?r", "Lebensmittelfarbe zum Einfärben von Speisen und Gebäck."),
    (r"baking powder|backpulver", "Backpulver für lockeres Gebäck und Kuchen."),
    (r"monosodium", "Würzmittel zum Abrunden herzhafter Gerichte."),
    (r"garam masala", "Garam Masala: klassische indische Gewürzmischung zum Abschmecken von Currys und Eintöpfen."),
    (r"biryani", "Würzmischung für aromatisches Biryani."),
    (r"tikka|kabab|kebab|seekh|kofta|karahi|nihari|haleem|paya|charga|chaat|tandoori|masala", "Würzmischung für die südasiatische Küche – einfach nach Packungsanleitung zubereiten."),
    (r"curry", "Currypulver zum Würzen von Currys, Saucen und Eintöpfen."),
    (r"cardamom|cardamon", "Kardamom, ein aromatisches Gewürz für Tee, Currys, Reis und Desserts."),
    (r"cinnamon|dalchini|zimt", "Zimt, ein vielseitiges Gewürz für herzhafte Gerichte, Tee und Desserts."),
    (r"chilli|chili|chillies|cayenne", "Scharfes Gewürz zum Nachwürzen von Currys, Saucen und Eintöpfen."),
    (r"turmeric|haldi|kurkuma", "Kurkuma (Haldi), ein Basisgewürz für Currys, Reis- und Linsengerichte."),
    (r"cumin|jeera", "Kreuzkümmel (Jeera), ein Basisgewürz der indischen und orientalischen Küche."),
    (r"pepper|pfeffer", "Pfeffer zum Würzen und Abschmecken."),
    (r"garlic", "Knoblauch-Gewürz zum Verfeinern von Fleisch, Gemüse und Saucen."),
    (r"salt|salz", "Salz zum Würzen und Abschmecken."),
    (r"seeds|samen|ajwain|kalonjee|jaifal|nutmeg", "Gewürzsaat bzw. Gewürz zum Würzen, Backen und Kochen."),
    (r"bay leaves|lorbeer|curry leaves|kasoori|methi", "Getrocknete Blätter zum Aromatisieren von Currys und Eintöpfen."),
    (r"coriander|dhania", "Koriander, ein Basisgewürz der internationalen Küche."),
    (r"matembele|potato leaves|kakande|bissap|kinkeliba|hibiscus", "Spezialität aus der westafrikanischen Küche bzw. Teekultur. Zubereitung laut Packungsangabe."),
    (r"raisin|sultana", "Getrocknete Trauben als Zutat zum Kochen, Backen oder als Snack."),
    (r"plantain chips|chips", "Knusprige Chips als Snack für zwischendurch."),
    (r"digestive|shortbread|biscuit|keks", "Knuspriges Gebäck zum Tee oder Kaffee."),
    (r"\bcola\b|\bfanta\b|vimto|\bmalt\b|energy|juice|\borange\b|ginger drink|\bdrink\b", "Erfrischungsgetränk. Gut gekühlt am besten."),
    (r"wasser|water", "Trinkwasser, erfrischend und ohne Zusätze."),
    (r"stout|orijin|bier|beer", "Bier. Abgabe nur an Personen ab 16 Jahren."),
    (r"ghee", "Butterschmalz (Ghee) zum Braten, Backen und Verfeinern."),
    (r"milk powder|milchpulver", "Milchpulver, lange haltbar und vielseitig einsetzbar."),
    (r"basmati|rice|reis", "Reis als Beilage und Basis für viele Gerichte."),
    (r"semolina|griess|grieß", "Grieß für Desserts, Brei und Gebäck."),
    (r"flour|mehl|atta|fufu|garri|gari|yam flour", "Mehl bzw. Mehlprodukt zum Kochen und Backen. Zubereitung laut Packungsangabe."),
    (r"daal|dal\b|lentil|linsen|beans|bohnen|chana|peanut|erdnuss", "Hülsenfrucht bzw. Nuss, reich an Pflanzeneiweiß. Vor dem Kochen ggf. einweichen."),
    (r"anchov|sardel|sardine|mackerel|fish|fisch|tuna|thunfisch|shrimp|stockfish", "Fisch bzw. Meeresfrucht für Suppen, Eintöpfe und Pfannengerichte."),
    (r"okra|garden eggs|pepper lose|süßkartoffel|taro|eddoes|ingwer|limette|knoblauch|kokosnuss|yam|zwiebel", "Frisches Obst bzw. Gemüse, frisch eingekauft."),
]

COSM_RULES = [
    (r"hair oil|haaröl", "Haaröl zur Pflege von Haar und Kopfhaut. Anwendung laut Packungsangabe."),
    (r"castor oil|almond oil|coconut oil|black seed oil|argan", "Pflegeöl für Haut und Haar. Anwendung laut Packungsangabe."),
    (r"shampoo", "Shampoo zur täglichen Haarpflege."),
    (r"conditioner", "Conditioner für geschmeidiges, gepflegtes Haar."),
    (r"relaxer", "Haarglättungs-Creme für den professionellen Gebrauch. Bitte die Anwendungshinweise genau beachten."),
    (r"hair ?colou?r|henna", "Haarfarbe. Bitte vor der Anwendung die Gebrauchsanweisung lesen und einen Verträglichkeitstest machen."),
    (r"hair gel|styling gel|hair wax|hair polisher|hair gro|indian hemp|\bgel\b", "Styling- und Pflegeprodukt für das Haar."),
    (r"shower gel|duschgel", "Duschgel für die tägliche Körperpflege."),
    (r"toothpaste|zahnpasta", "Zahnpasta für die tägliche Zahnpflege."),
    (r"toothbrush|zahnbürste", "Zahnbürste für die tägliche Mundhygiene."),
    (r"soap|seife|savon", "Seife für die tägliche Hand- und Körperpflege."),
    (r"glycerin", "Glycerin zur Pflege der Haut."),
    (r"shea butter|cocoa butter|body lotion|lotion|moisturi[sz]ing|jelly aloe|jelly|vaseline|cream", "Körperpflege für geschmeidige, gepflegte Haut."),
    (r"colonia|cologne|perfume|parfum", "Erfrischendes Duftwasser (Colonia) für den täglichen Gebrauch."),
    (r"shaving", "Rasierpulver für eine gründliche Rasur."),
    (r"incense", "Räucherstäbchen für ein angenehmes Raumaroma."),
    (r"air freshener", "Lufterfrischer für ein frisches Raumklima."),
    (r"dettol", "Hygiene-Produkt für den Haushalt. Anwendung laut Packungsangabe."),
    (r"rice cooker", "Elektrischer Reiskocher für gleichmäßig gegarten Reis."),
    (r"kettle|wasserkocher", "Wasserkocher aus Edelstahl."),
    (r"gaskocher", "Praktischer Gaskocher für Küche, Camping und unterwegs."),
    (r"butan", "Gaskartusche (Butan) für Gaskocher."),
    (r"ventilator", "Ventilator für angenehme Frische an warmen Tagen."),
    (r"bettdecke", "Bettdecke für erholsamen Schlaf."),
]

COSM_CATS = {"Kosmetik", "Haare & Beauty", "Drogerie & Hygiene", "Haushalt & Non-Food", "Küchenware"}

CAT_FALLBACK = {
    "Gewürze & Saucen": "Gewürz bzw. Sauce zum Verfeinern internationaler Gerichte.",
    "Reis, Mehl & Getreide": "Grundnahrungsmittel für die tägliche Küche. Zubereitung laut Packungsangabe.",
    "Kosmetik": "Pflegeprodukt für Haut und Haar. Anwendung laut Packungsangabe.",
    "Trockenware": "Haltbares Trockenprodukt für den Vorratsschrank.",
    "Tiefkühl": "Tiefkühlprodukt. Bitte bei -18 °C lagern und nach dem Auftauen nicht wieder einfrieren.",
    "Haushalt & Non-Food": "Artikel für den Haushalt.",
    "Konserven": "Haltbare Konserve für den Vorratsschrank.",
    "Fisch & Meeresfrüchte": "Fisch bzw. Meeresfrüchte für Suppen, Eintöpfe und Pfannengerichte.",
    "Speiseöl": "Speiseöl für die tägliche Küche.",
    "Getränke alkoholfrei": "Erfrischendes alkoholfreies Getränk.",
    "Haare & Beauty": "Produkt für Haar- und Schönheitspflege.",
    "Obst & Gemüse": "Frisches Obst bzw. Gemüse.",
    "Kaffee & Tee": "Kaffee bzw. Tee zum Genießen.",
    "Süßwaren & Snacks": "Süßes bzw. herzhaftes für zwischendurch.",
    "Küchenware": "Praktischer Artikel für die Küche.",
    "Molkereiprodukte": "Milchprodukt für die tägliche Küche.",
    "Brot & Backwaren": "Backware für Frühstück und Brotzeit.",
    "Bier & Wein": "Alkoholisches Getränk. Abgabe nur an Personen ab 16 Jahren.",
    "Drogerie & Hygiene": "Artikel für Hygiene und Körperpflege.",
}

ICONS = [
    (r"custard|jelly|kheer|khurma|pudding|firni", "🍮"), (r"mango", "🥭"),
    (r"palm|oil|öl", "🫒"), (r"soap|seife|savon", "🧼"), (r"incense", "🪔"), (r"shampoo|conditioner|hair|relaxer|henna|wax|gel", "🧴"),
    (r"lotion|cream|jelly|vaseline|butter|glycerin|colonia|shower", "🧴"), (r"toothbrush|toothpaste", "🪥"),
    (r"rice cooker|kettle|gaskocher|butan", "🍳"), (r"ventilator", "🌀"), (r"bettdecke", "🛏️"),
    (r"cola|fanta|vimto|malt|juice|drink|energy|wasser|water", "🥤"), (r"stout|orijin|bier|beer", "🍺"),
    (r"chips|biscuit|digestive|shortbread|candy", "🍪"), (r"okra|garden eggs|pepper lose|chili", "🌶️"), (r"yam|süßkartoffel|taro|eddoes|knoblauch|zwiebel|ingwer", "🥔"),
    (r"limette", "🍋"), (r"kokosnuss", "🥥"), (r"fish|fisch|sardel|anchov|shrimp|tuna|mackerel|stockfish", "🐟"),
    (r"tomatenmark|tomato", "🍅"), (r"rice|reis", "🍚"), (r"flour|mehl|semolina|atta|garri|fufu", "🌾"),
    (r"daal|beans|lentil|chana|peanut|erdnuss", "🫘"), (r"tea|tee|coffee|kaffee", "☕"), (r"ghee|milk|milch", "🥛"),
    (r"masala|powder|seeds|cardamom|cinnamon|pepper|salt|curry|spice|leaves|haldi|turmeric|cumin|jeera", "🧂"),
]
ICONS_COSM = [
    (r"soap|seife|savon", "🧼"), (r"incense", "🪔"), (r"toothbrush|toothpaste", "🪥"), (r"rice cooker|kettle|gaskocher|butan", "🍳"),
    (r"ventilator", "🌀"), (r"bettdecke", "🛏️"), (r"air freshener|dettol", "🏠"),
]
CAT_ICON = {"Gewürze & Saucen": "🧂", "Reis, Mehl & Getreide": "🌾", "Kosmetik": "🧴", "Trockenware": "🥫", "Tiefkühl": "❄️",
            "Haushalt & Non-Food": "🏠", "Konserven": "🥫", "Fisch & Meeresfrüchte": "🐟", "Speiseöl": "🫒", "Getränke alkoholfrei": "🥤",
            "Haare & Beauty": "💇", "Obst & Gemüse": "🥬", "Kaffee & Tee": "☕", "Süßwaren & Snacks": "🍪", "Küchenware": "🍳",
            "Molkereiprodukte": "🥛", "Brot & Backwaren": "🍞", "Bier & Wein": "🍺", "Drogerie & Hygiene": "🧻"}

excluded = []
rows = []
seen_ean = {}
seen_name = {}
for i, r in df.iterrows():
    name = s(r["Bezeichnung"])
    if s(r["EAN / Barcode"]) == "5078643001062":
        name = "Shezan Mango 1l"  # Bezeichnung in der Liste falsch (Bon-Text und Einheit sind Mango-Getränk)
    hint = s(r["Hinweis / prüfen"])
    ean = s(r["EAN / Barcode"])
    price = r["VK-Preis brutto €"]
    if "ACHTUNG" in hint:
        excluded.append((name, "Hinweis in der Liste: möglicherweise Arzneimittel/Bleichmittel, nicht verkaufbar"))
        continue
    if pd.isna(price):
        excluded.append((name, "VK-Preis fehlt"))
        continue
    key_n = re.sub(r"\W+", "", name.lower())
    if key_n in seen_name:
        excluded.append((name, "Doppelter Eintrag (Name)"))
        continue
    if ean and ean in seen_ean:
        excluded.append((name, "Doppelter Barcode mit „%s“" % seen_ean[ean]))
        continue
    seen_name[key_n] = True
    if ean:
        seen_ean[ean] = name
    rows.append((i, r, name, hint, ean, float(price)))

products = []
for n, (i, r, name, hint, ean, price) in enumerate(rows, 1):
    cat = CAT_FIX.get(s(r["Warengruppe"]), s(r["Warengruppe"]))
    unit_raw = s(r["Einheit"]) or "Stück"
    unit, cs = fmt_size(r["Inhalt"], unit_raw)
    loose = unit_raw.lower() in ("kg", "l") and float(r["Inhalt"]) == 1 and ("lose" in name.lower() or cat == "Obst & Gemüse")
    if unit == "Stück":
        size = "1 Stück" if cs == "1" else "%s Stück" % cs
    else:
        size = "%s %s" % (cs, unit)
    if loose:
        size = "pro kg"
    # Titel: Größenangabe am Ende entfernen
    title = re.sub(r"\s*\b\d+([.,]\d+)?\s?(g|kg|ml|l)\b\s*$", "", name, flags=re.I).strip() or name
    title = re.sub(r"\s+lose$", "", title, flags=re.I) if loose else title
    bp, bu = base_price(price, r["Inhalt"], unit_raw)
    base = ("%.2f €/%s" % (bp, bu)).replace(".", ",") if bp is not None and not loose and size != "1 Stück" else ""
    hay = (name + " " + s(r["Bon-Text"])).lower()
    desc = None
    for pat, d in (COSM_RULES if cat in COSM_CATS else FOOD_RULES):
        if re.search(pat, hay):
            desc = d
            break
    if not desc:
        desc = CAT_FALLBACK.get(cat, "Artikel aus unserem Sortiment.")
    icon = None
    for pat, ic in (ICONS_COSM if cat in COSM_CATS else ICONS):
        if re.search(pat, hay):
            icon = ic
            break
    icon = icon or CAT_ICON.get(cat, "🛒")
    age = int(r["Altersfreigabe"]) if not pd.isna(r["Altersfreigabe"]) else 0
    products.append({
        "id": n, "ean": ean, "name": title, "cat": cat, "price": round(price, 2), "size": size, "base": base,
        "loose": bool(loose), "vat": int(r["MwSt %"]), "age": age, "desc": desc, "icon": icon, "img": "",
    })

cats = {}
for p in products:
    cats[p["cat"]] = cats.get(p["cat"], 0) + 1
with open(OUT, "w", encoding="utf-8") as f:
    f.write('{"categories":' + json.dumps(cats, ensure_ascii=False) + ',\n"products":[\n')
    f.write(",\n".join(json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in products))
    f.write("\n]}\n")
print(len(products), "Produkte,", len(excluded), "ausgeschlossen")
for e in excluded:
    print(" -", e[0], "|", e[1])
print(cats)
