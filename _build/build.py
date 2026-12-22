# Builds index.html and the translated pages (en, fr, es, ur, hi).
# Run from the repo root:  python3 _build/build.py
# Edit texts in LANGS below, then re-run and commit the generated .html files.
import json, os
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I = json.load(open(os.path.join(ROOT, '_build', 'icons.json'), encoding='utf-8'))

PHONE = '+4915215994879'
PHONE_SHOWN = '+49 152 15994879'
EMAIL = 'pind-enterprise114@proton.me'
MAPS = 'https://www.google.com/maps/search/?api=1&amp;query=Hindenburgstra%C3%9Fe+220%2C+41061+M%C3%B6nchengladbach'
# Ziel-Kategorie in sortiment.html für die 6 Kacheln (gleiche Reihenfolge wie CAT_ICONS)
CAT_LINKS = ['Reis, Mehl & Getreide', 'Gewürze & Saucen', 'Obst & Gemüse', 'Tiefkühl', 'Getränke alkoholfrei', 'Speiseöl']
CAT_ICONS = [('grain', 'var(--gold)'), ('pepper', 'var(--red)'), ('leaf', 'var(--green)'),
             ('snow', 'var(--teal)'), ('cup', 'var(--orange)'), ('pot', '#8a5a2b')]

LANGS = [
 dict(code='de', file='index.html', name='Deutsch', dir='ltr',
      title='Globia – Supermarkt für Afrika &amp; Asien in Mönchengladbach',
      desc='Globia – Ihr Supermarkt für Lebensmittel aus Afrika und Asien in Mönchengladbach, Hindenburgstraße 220.',
      h1='Lebensmittel aus <em>Afrika &amp; Asien</em>', sub='Ihr Supermarkt in Mönchengladbach',
      call='Anrufen', route='Route', address='Adresse', hours_t='Öffnungszeiten',
      hours=['<strong>Montag – Samstag: 10:00 – 20:00 Uhr</strong>', 'Sonntag: geschlossen'],
      contact='Kontakt', products='Unser Sortiment', shop='Alle Produkte ansehen',
      cats=['Reis &amp; Mehl', 'Gewürze &amp; Saucen', 'Obst &amp; Gemüse', 'Tiefkühlware', 'Getränke &amp; Snacks', 'Kochzutaten']),
 dict(code='en', file='en.html', name='English', dir='ltr',
      title='Globia – Supermarket for African &amp; Asian food in Mönchengladbach',
      desc='Globia – your supermarket for groceries from Africa and Asia in Mönchengladbach, Hindenburgstraße 220.',
      h1='Groceries from <em>Africa &amp; Asia</em>', sub='Your supermarket in Mönchengladbach',
      call='Call us', route='Directions', address='Address', hours_t='Opening hours',
      hours=['<strong>Monday – Saturday: 10 am – 8 pm</strong>', 'Sunday: closed'],
      contact='Contact', products='Our products', shop='Browse all products',
      cats=['Rice &amp; flour', 'Spices &amp; sauces', 'Fruit &amp; vegetables', 'Frozen food', 'Drinks &amp; snacks', 'Cooking essentials']),
 dict(code='fr', file='fr.html', name='Français', dir='ltr',
      title='Globia – Supermarché africain et asiatique à Mönchengladbach',
      desc='Globia – votre supermarché de produits d’Afrique et d’Asie à Mönchengladbach, Hindenburgstraße 220.',
      h1='Produits d’<em>Afrique et d’Asie</em>', sub='Votre supermarché à Mönchengladbach',
      call='Appeler', route='Itinéraire', address='Adresse', hours_t='Horaires d’ouverture',
      hours=['<strong>Lundi – samedi : 10h – 20h</strong>', 'Dimanche : fermé'],
      contact='Contact', products='Nos produits', shop='Voir tous les produits',
      cats=['Riz &amp; farine', 'Épices &amp; sauces', 'Fruits &amp; légumes', 'Surgelés', 'Boissons &amp; snacks', 'Ingrédients de cuisine']),
 dict(code='es', file='es.html', name='Español', dir='ltr',
      title='Globia – Supermercado africano y asiático en Mönchengladbach',
      desc='Globia – tu supermercado de productos de África y Asia en Mönchengladbach, Hindenburgstraße 220.',
      h1='Alimentos de <em>África y Asia</em>', sub='Tu supermercado en Mönchengladbach',
      call='Llamar', route='Cómo llegar', address='Dirección', hours_t='Horario',
      hours=['<strong>Lunes – sábado: 10:00 – 20:00</strong>', 'Domingo: cerrado'],
      contact='Contacto', products='Nuestros productos', shop='Ver todos los productos',
      cats=['Arroz y harina', 'Especias y salsas', 'Frutas y verduras', 'Congelados', 'Bebidas y snacks', 'Ingredientes de cocina']),
 dict(code='ur', file='ur.html', name='اردو', dir='rtl',
      title='Globia – مونشن گلاڈباخ میں افریقی اور ایشیائی سپر مارکیٹ',
      desc='Globia – مونشن گلاڈباخ میں افریقہ اور ایشیا کی کھانے پینے کی اشیاء، Hindenburgstraße 220۔',
      h1='<em>افریقہ اور ایشیا</em> کی کھانے پینے کی اشیاء', sub='مونشن گلاڈباخ میں آپ کی سپر مارکیٹ',
      call='کال کریں', route='راستہ دیکھیں', address='پتہ', hours_t='اوقاتِ کار',
      hours=['<strong>پیر تا ہفتہ: صبح 10 بجے سے رات 8 بجے تک</strong>', 'اتوار: بند'],
      contact='رابطہ', products='ہماری مصنوعات', shop='تمام مصنوعات دیکھیں',
      cats=['چاول اور آٹا', 'مصالحے اور ساس', 'پھل اور سبزیاں', 'فروزن اشیاء', 'مشروبات اور اسنیکس', 'کھانا پکانے کا سامان']),
 dict(code='hi', file='hi.html', name='हिन्दी', dir='ltr',
      title='Globia – Mönchengladbach में अफ्रीकी और एशियाई सुपरमार्केट',
      desc='Globia – Mönchengladbach में अफ्रीका और एशिया की खाने-पीने की चीज़ें, Hindenburgstraße 220.',
      h1='<em>अफ्रीका और एशिया</em> की खाने-पीने की चीज़ें', sub='Mönchengladbach में आपका सुपरमार्केट',
      call='कॉल करें', route='रास्ता देखें', address='पता', hours_t='खुलने का समय',
      hours=['<strong>सोमवार – शनिवार: सुबह 10 बजे से रात 8 बजे तक</strong>', 'रविवार: बंद'],
      contact='संपर्क', products='हमारे उत्पाद', shop='सभी उत्पाद देखें',
      cats=['चावल और आटा', 'मसाले और सॉस', 'फल और सब्ज़ियाँ', 'फ्रोज़न सामान', 'पेय और स्नैक्स', 'खाना पकाने का सामान']),
]

# Kopfzeile im Kaufland-Stil
KF = {
 'de': dict(box='Online-<br>Sortiment', shop='Online-Sortiment', store='Filiale', list='Einkaufsliste', all='Alle Kategorien', search='Produkte durchsuchen'),
 'en': dict(box='Online<br>products', shop='Online products', store='Our store', list='Shopping list', all='All categories', search='Search products'),
 'fr': dict(box='Produits<br>en ligne', shop='Produits en ligne', store='Magasin', list='Liste de courses', all='Toutes les catégories', search='Rechercher des produits'),
 'es': dict(box='Productos<br>online', shop='Productos online', store='Tienda', list='Lista de compras', all='Todas las categorías', search='Buscar productos'),
 'ur': dict(box='آن لائن<br>مصنوعات', shop='آن لائن مصنوعات', store='دکان', list='خریداری کی فہرست', all='تمام زمرے', search='مصنوعات تلاش کریں'),
 'hi': dict(box='ऑनलाइन<br>उत्पाद', shop='ऑनलाइन उत्पाद', store='दुकान', list='खरीदारी सूची', all='सभी श्रेणियाँ', search='उत्पाद खोजें'),
}
CART = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4h2l2.4 11h11l2-8H6.2"/><circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/></svg>'
SEARCH = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>'
try:
    _cats = json.load(open(os.path.join(ROOT, 'produkte.json'), encoding='utf-8'))['categories']
except Exception:
    _cats = {}
MENU_CATS = sorted(_cats.items(), key=lambda kv: -kv[1])


def page(L):
    K = KF[L['code']]
    menu = f'<a href="sortiment.html#/alle=1"><b>Alle Produkte</b></a>' + ''.join(
        f'<a href="sortiment.html#/kat={quote(c)}">{c.replace("&", "&amp;")}<small>{n}</small></a>' for c, n in MENU_CATS)
    alts = '\n'.join(f'<link rel="alternate" hreflang="{x["code"]}" href="https://globia.shop/{"" if x["file"] == "index.html" else x["file"]}">' for x in LANGS)
    switch = ''.join(
        f'<a href="{"/" if x["file"] == "index.html" else x["file"]}" lang="{x["code"]}"'
        + (' aria-current="page"' if x is L else '') + f'>{x["name"]}</a>' for x in LANGS)
    cats = '\n'.join(
        f'      <a class="cat" href="sortiment.html#/kat={quote(k)}"><div class="icon" style="background:{c}">{I[i]}</div><h3>{t}</h3></a>'
        for (i, c), t, k in zip(CAT_ICONS, L['cats'], CAT_LINKS))
    hours = '<br>'.join(L['hours'])
    fav = f'<link rel="icon" href="{I["favicon"]}">\n' if I.get('favicon') else ''
    return f'''<!doctype html>
<html lang="{L["code"]}" dir="{L["dir"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{L["title"]}</title>
<meta name="description" content="{L["desc"]}">
<meta name="theme-color" content="#1f7a4a">
{fav}{alts}
<link rel="stylesheet" href="style.css?v=4">
</head>
<body>
<div class="langbar"><div class="wrap"><nav class="lang" aria-label="Sprache / Language">{switch}</nav></div></div>
<header class="kfh"><div class="wrap">
  <a class="kf-logo" href="/" dir="ltr" aria-label="Globia"><span class="kf-sq"><img src="logo/korb.svg" alt=""></span><span class="kf-word"><picture><source srcset="logo/schrift-hell.svg" media="(prefers-color-scheme: dark)"><img src="logo/schrift.svg" alt="globia" width="163" height="56"></picture><small lang="en">the whole world in your basket</small></span></a>
  <div class="kf-right">
    <div class="kf-top">
      <nav class="kf-tabs"><a href="sortiment.html">{K["shop"]}</a><a href="#besuch" aria-current="page">{K["store"]}</a></nav>
      <div class="kf-icons" dir="ltr">
        <a href="#besuch">{I["clock"]}<span>{L["hours_t"]}</span></a>
        <a href="{MAPS}">{I["pin"]}<span>{L["route"]}</span></a>
        <a href="tel:{PHONE}">{I["phone"]}<span>{L["call"]}</span></a>
        <a href="sortiment.html">{CART}<span>{K["list"]}</span></a>
      </div>
    </div>
    <div class="kf-bottom">
      <details class="kf-cats"><summary><i aria-hidden="true"></i><span>{K["all"]}</span></summary>
        <div class="kf-menu" lang="de">{menu}</div></details>
      <form class="kf-search" role="search" action="sortiment.html" onsubmit="event.preventDefault();location.href='sortiment.html#/q='+encodeURIComponent(this.q.value.trim())">
        <input name="q" type="search" placeholder="{K["search"]}" aria-label="{K["search"]}">
        <button type="submit" aria-label="{K["search"]}">{SEARCH}</button>
      </form>
    </div>
  </div>
</div></header>

<div class="hero"><div class="wrap">
  <h1>{L["h1"]}</h1>
  <p>{L["sub"]}</p>
  <div class="cta">
    <a class="btn btn-gold" href="tel:{PHONE}">{I["phone"]}{L["call"]}</a>
    <a class="btn btn-ghost" href="{MAPS}">{I["pin"]}{L["route"]}</a>
  </div>
</div></div>

<main class="wrap">
  <section id="besuch">
    <div class="visit">
      <div class="box"><div class="icon" style="background:var(--green)">{I["pin"]}</div>
        <h3>{L["address"]}</h3>
        <p dir="ltr">Globia<br>Hindenburgstraße 220<br>41061 Mönchengladbach</p>
      </div>
      <div class="box"><div class="icon" style="background:var(--orange)">{I["clock"]}</div>
        <h3>{L["hours_t"]}</h3>
        <p>{hours}</p>
      </div>
      <div class="box"><div class="icon" style="background:var(--teal)">{I["phone"]}</div>
        <h3>{L["contact"]}</h3>
        <p dir="ltr"><a href="tel:{PHONE}">{PHONE_SHOWN}</a><br>
        <a href="mailto:{EMAIL}">{EMAIL}</a></p>
      </div>
    </div>
  </section>

  <section id="sortiment">
    <div class="head"><h2>{L["products"]}</h2></div>
    <div class="grid">
{cats}
    </div>
    <div class="cta" style="margin-top:28px"><a class="btn btn-gold" href="sortiment.html">{L["shop"]}</a></div>
  </section>
</main>

<footer><div class="wrap">
  <a class="logo" href="/" dir="ltr">{I["logo"]}globia</a>
  <div lang="de" dir="ltr"><a href="impressum.html">Impressum</a><a href="datenschutz.html">Datenschutz</a><span>© 2026 Globia</span></div>
</div></footer>
</body>
</html>
'''


for L in LANGS:
    with open(os.path.join(ROOT, L['file']), 'w', encoding='utf-8') as f:
        f.write(page(L))
    print('wrote', L['file'])
