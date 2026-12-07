#!/usr/bin/env python3
"""Build the triratnaontario.org static site.

Usage: python3 src/build_site.py   (from the new-site/ folder)
Reads original images/PDFs from ../original/public_html (or ORIG env var),
writes the finished site to site/.
"""
import os, re, shutil, json, html, datetime
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
ORIG = os.environ.get("ORIG", os.path.join(os.path.dirname(ROOT), "original", "public_html"))
OUT = os.path.join(ROOT, "site")
DOMAIN = "https://triratnaontario.org"
EMAIL = "harshaprabha@gbstephen.com"
TODAY = datetime.date.today().isoformat()

def enc(s):  # entity-encode (light obfuscation, works without JavaScript)
    return "".join(f"&#{ord(c)};" for c in s)
MAILTO = enc("mailto:" + EMAIL)
EMAIL_TXT = enc(EMAIL)

# ---------------------------------------------------------------- images
IMG_OUT = os.path.join(OUT, "assets", "img")
if os.path.isdir(OUT): shutil.rmtree(OUT)
os.makedirs(IMG_OUT); os.makedirs(os.path.join(OUT, "assets", "fonts"))
_done = {}
def build_img(src, widths=(480, 960, 1440), crop=None):
    key = (src, widths, crop)
    if key in _done: return _done[key]
    im = Image.open(os.path.join(ORIG, src))
    im = ImageOps.exif_transpose(im).convert("RGB")
    if crop: im = im.crop(crop)
    W, H = im.size
    base = re.sub(r"[^a-z0-9]+", "-", os.path.splitext(src.split("/")[-1])[0].lower()).strip("-")
    if crop: base += "-c"
    ws = sorted({w for w in widths if w < W} | {min(W, max(widths))})
    out = []
    for w in ws:
        h = round(H * w / W)
        r = im.resize((w, h), Image.LANCZOS) if w != W else im
        r.save(os.path.join(IMG_OUT, f"{base}-{w}.webp"), "WEBP", quality=76, method=6)
        r.save(os.path.join(IMG_OUT, f"{base}-{w}.jpg"), "JPEG", quality=80, optimize=True, progressive=True)
        out.append((w, h))
    _done[key] = (base, out)
    return _done[key]

def pic(src, alt, sizes="100vw", widths=(480, 960, 1440), eager=False, crop=None, cls=""):
    base, out = build_img(src, widths, crop)
    w, h = out[-1]
    ss = lambda ext: ", ".join(f"/assets/img/{base}-{x}.{ext} {x}w" for x, _ in out)
    mid = out[min(1, len(out) - 1)][0]
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return (f'<picture{c}><source type="image/webp" srcset="{ss("webp")}" sizes="{sizes}">'
            f'<img src="/assets/img/{base}-{mid}.jpg" srcset="{ss("jpg")}" sizes="{sizes}" '
            f'width="{w}" height="{h}" alt="{html.escape(alt)}" {load}></picture>')

def fig(src, alt, caption, sizes="(min-width: 60rem) 33vw, 100vw", widths=(480, 960), cls="photo"):
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return f'<figure class="{cls}">{pic(src, alt, sizes, widths)}{cap}</figure>'

# ---------------------------------------------------------------- chrome
NAV = [("index.html", "Home", "/"), ("events.htm", "Events", "/events.htm"),
       ("harshaprabha.htm", "Harshaprabha", "/harshaprabha.htm"), ("news.htm", "News", "/news.htm"),
       ("media.htm", "Media", "/media.htm"), ("links.htm", "Links", "/links.htm")]

TRIRATNA_LINKS = [
    ("https://thebuddhistcentre.com/", "Triratna Buddhist Community", "The worldwide movement"),
    ("http://www.freebuddhistaudio.com/", "Free Buddhist Audio", "Audio downloads"),
    ("http://www.sangharakshita.org/", "Urgyen Sangharakshita", "The founder"),
    ("https://thebuddhistcentre.com/ontario?display=about", "Triratna Ontario forum", "On The Buddhist Centre"),
]

def head(page, title, desc, og_img="/assets/img/og-shrine.jpg", extra="", robots=""):
    path = "/" if page == "index.html" else "/" + page
    rb = f'<meta name="robots" content="{robots}">' if robots else ""
    return f"""<!doctype html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{html.escape(desc)}">
{rb}
<link rel="canonical" href="{DOMAIN}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Triratna Buddhist Community Ontario">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{DOMAIN}{path}">
<meta property="og:image" content="{DOMAIN}{og_img}">
<meta property="og:locale" content="en_CA">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#173a24">
<link rel="icon" href="/assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/vollkorn-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/hanken-grotesk.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
{extra}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="slab">
  <div class="container slab__inner">
    <a class="brand" href="/"><img src="/assets/img/emblem-96.png" width="48" height="48" alt=""><span>Triratna Buddhist Community Ontario</span></a>
    <nav aria-label="Main"><ul class="nav">{''.join(f'<li><a href="{h}"' + (' aria-current="page"' if p == page else '') + f'>{t}</a></li>' for p, t, h in NAV)}</ul></nav>
  </div>
</header>
<main id="main">
"""

def foot():
    return f"""</main>
<footer class="footer">
  <div class="container footer__grid">
    <div>
      <p class="footer__name">Triratna Buddhist Community Ontario</p>
      <p>Day events and retreats in Ontario led by Harshaprabha.</p>
    </div>
    <nav aria-label="Site pages"><h2 class="footer__head">This site</h2><ul>{''.join(f'<li><a href="{h}">{t}</a></li>' for _, t, h in NAV)}</ul></nav>
    <nav aria-label="Triratna online"><h2 class="footer__head">Triratna online</h2><ul>{''.join(f'<li><a href="{u}">{t}</a></li>' for u, t, _ in TRIRATNA_LINKS)}</ul></nav>
    <div><h2 class="footer__head">Contact</h2><p>To register for events or to contact Harshaprabha, email <a href="{MAILTO}">{EMAIL_TXT}</a></p></div>
  </div>
  <div class="container footer__base"><p>&copy; Triratna Buddhist Order</p></div>
</footer>
</body>
</html>
"""

def contact_band(text="To register for events or to contact Harshaprabha, email"):
    return f"""<section class="band band--ink" aria-labelledby="contact-h">
  <div class="container band__inner">
    <h2 id="contact-h">Come to an event</h2>
    <p class="lead">{text} <a href="{MAILTO}">{EMAIL_TXT}</a></p>
  </div>
</section>"""

# ---------------------------------------------------------------- content
EVENTS_2026 = [
    dict(place="Toronto", date="Saturday 31 October 2026",
         title="Open day: come and find out about Buddhism",
         time="Morning session 11.30am to 1.30pm. Afternoon session 3.00pm to 5.00pm.",
         what="Each session: introduction to meditation, comfort break, introduction to an aspect of Buddhism.",
         venue="Carrot Common, Room 212, 348 Danforth Avenue, Toronto, M4K 1N2",
         cost="Suggested donation $20.00 per session",
         pdf="docs/open-day-toronto-oct2026.pdf", group="Toronto Triratna Buddhist Group"),
]
EVENTS_2025 = [
    dict(place="Goderich", date="Saturday 25 and Sunday 26 October 2025",
         time="Saturday and Sunday afternoons. Each day the door opens at 1.30pm; start at 1.45pm, end at 5pm.",
         venue="MacKay Centre for Seniors, 10 Nelson St. East, Goderich, N7A 1R6",
         cost="Suggested donation $30.00, concession donation $25.00",
         pdf="docs/buddhism-meditation-goderich-nov2025.pdf", group="Goderich Triratna Buddhist Group"),
    dict(place="Toronto", date="Saturday 1 November 2025",
         time="Door opens at 10.30am. Start at 11am, end at 5.30pm.",
         venue="Inner Arts Collective, 257 Danforth Avenue, Toronto, M4K 1N2",
         cost="Suggested donation $50.00, concession donation $40.00",
         pdf="docs/buddhism-meditation-day-toronto-nov2025.pdf", group="Toronto Triratna Buddhist Group"),
]
EVENTS_2022 = [
    ("Guelph", "Saturday 21 May 2022", "Buddhism and meditation, from 2pm till 4.30pm",
     'The 9th Vibration, 497 Woolwich Street, Unit 6, Guelph, N1H 3X9', "docs/buddhism-meditation-guelph.pdf",
     "An introduction to meditation and the practice of it, a tea break, then a presentation on a key aspect of Buddhism with an opportunity to discuss the topics covered."),
    ("Belgrave", "Wednesday 25 May 2022", "A day retreat, from 11am till 5pm",
     "The Metta Studio, Renewal Retreat, 8515 Marnoch Line, Belgrave, N0G 1E0", "docs/metta-studio-day-retreat-belgrave.pdf",
     "Introductions to the mindfulness of breathing and the metta bhavana meditations, the practice of both meditations, chanting, readings, discussion and periods of silence. Please bring vegan and / or vegetarian food to share for lunch."),
    ("Goderich", "Saturday 28 May 2022", "Buddhism and meditation day, from 11am till 5.30pm",
     "The MacKay Centre for Seniors, 10 Nelson Street East, Goderich, N7A 1R6", "docs/buddhism-meditation-goderich.pdf",
     "Introductions to the mindfulness of breathing and the metta bhavana meditations, the practice of both meditations, a presentation on a key aspect of Buddhism followed by discussion. An hour&rsquo;s break for lunch at nearby cafes."),
    ("Toronto", "Sunday 5 June 2022", "Buddhism and meditation day, from 11am till 5.30pm",
     "Transense Healing Arts Holistic Centre, Suite 610, 344 Bloor Street West, Toronto, M5S 3A7", "docs/buddhism-meditation-day-toronto.pdf",
     "Introductions to the mindfulness of breathing and the metta bhavana meditations, the practice of both meditations, a presentation on a key aspect of Buddhism followed by discussion. An hour&rsquo;s break for lunch at nearby cafes / restaurants."),
]

NEWS_PHOTOS = [
    ("2005-friends.jpg", "Three Friends who supported and regularly attended events in the basement room on Woolwich Street, Guelph. From 2004-05."),
    ("april-2014-guelph-day-event.jpg", "Three Friends with Harshaprabha at a day event at arrive YOGA, Guelph. April 2014"),
    ("day-retreat-guelph--feb-08.jpg", "A day event held at Living Yoga (now arrive YOGA). Friends old and new attended. (2015)"),
    ("friends-april-2012.jpg", "Sue, Kerry and Harshaprabha at a day event at arrive YOGA, April 2012."),
    ("goderich-day-event-april-2013.jpg", "27 &amp; 28 April 2013. Friends at the McKay Centre for Seniors, Goderich."),
    ("guelph-day-event-2006-friends.jpg", "Three Friends at the first ever event on returning a year after leaving Guelph; a weekend event at the community centre, Cole Road Co-operative Community. About twelve people attended the 2 day event, new and old Friends. (2006)"),
    ("june-07-day-event.jpg", "A day event where friends from Guelph and Toronto attended. The couple from Toronto originally came from Mexico. (June 2007)"),
    ("nov-08-weekend-retreat.jpg", "The first weekend retreat held at Glen Tara Retreat Centre, Halton region, November 2008. The retreat was well attended by Friends from Goderich, Guelph, Toronto and Chris, a Mitra from Colchester, Essex, UK"),
    ("sept-2010-weekend-retreat.jpg", "September 2012. Friends who attended a weekend retreat at Ashfield-Colborne-Wawanosh near Lake Huron. All were from Huron County, Guelph and Toronto."),
    ("sept-2012-weekend-retreat.jpg", "A weekend retreat held at Renewal Retreat, Belgrave. Nagarakshita from the UK supported the retreat which had friends from Huron County and Toronto enjoying a spacious weekend retreat not far from Goderich. (September 2012)"),
    ("shrine-april-12-guelph-day-event.jpg", "The Buddha image that is used at TBCO events in Ontario. Bought in Guelph during Harshaprabha&rsquo;s stay in 2004 - 05. The photo below it is of Sangharakshita the founder of the Triratna Buddhist Community and Order. (April 2012)"),
    ("the-shrine-2004-05.jpg", "The shrine in the basement room on Woolwich Street, Guelph. It was made up and taken apart for every event. (2004-05)"),
    ("wasaga-beach-day-event-2005.jpg", "An event set up by my good friend Sue Rochford at her and her husband&rsquo;s home. Both meditation and Buddhism was introduced. (2005)"),
    ("weekend-event-goderich-april-2014.jpg", "A weekend retreat 5 &amp; 6 April 2014 at the McKay Centre for Seniors, Goderich led by Vimalasara and Harshaprabha with Friends visiting from Vancouver, Toronto, Goderich and Huron County."),
    ("weekend-event-goderich-oct-2014.jpg", "A weekend event in Goderich with friends from Toronto, Sudbury and Goderich. Held at a local B&amp;B. (October 2014)"),
    ("weekend-event-sudbury-6-june-2015.jpg", "Friends from Toronto and Sudbury on a weekend event at Finlandia Village, Sudbury. (June 2015)"),
    ("weekly-newcomers-event-guelph-2004-05.jpg", "The building in the centre where a weekly Newcomers event was held in the basement room. Guelph 2004-05 - Woolwich Street, Guelph"),
]

def ev_rows(evs):
    out = []
    for e in evs:
        out.append(f"""<article class="event">
  <h3 class="event__place">{e['place']}</h3>
  <div class="event__body">
    <p class="event__date">{e['date']}</p>
    {f"<p>{e['title']}</p>" if e.get('title') else ""}
    <dl class="facts">
      <div><dt>When</dt><dd>{e['time']}</dd></div>
      {f"<div><dt>What</dt><dd>{e['what']}</dd></div>" if e.get('what') else ""}
      <div><dt>Where</dt><dd>{e['venue']}</dd></div>
      <div><dt>Cost</dt><dd>{e['cost']}</dd></div>
    </dl>
    <p><a href="/{e['pdf']}">View poster and how to book <span class="meta">(PDF)</span></a></p>
  </div>
</article>""")
    return "\n".join(out)

PAGES = {}

# ---- home
PAGES["index.html"] = head("index.html", "Triratna Buddhist Community Ontario | Buddhism, Meditation, Retreats",
  "Buddhism and meditation in Ontario: day events and weekend retreats in Toronto, Goderich and Guelph led by Harshaprabha of the Triratna Buddhist Order.") + f"""
<section class="hero container" aria-labelledby="hero-h">
  <div class="hero__text">
    <h1 id="hero-h">Buddhism and meditation in Ontario</h1>
    <p class="lead">Day events and retreats in Toronto, Goderich and Guelph, led by Harshaprabha.</p>
    <p class="actions"><a class="btn btn--primary" href="/events.htm">See events</a><a class="btn" href="{MAILTO}">Email Harshaprabha</a></p>
  </div>
  <figure class="hero__photo photo">
    {pic("pics/news/shrine-april-12-guelph-day-event.jpg", "A small golden Buddha image on a shrine by a window, with flowers and a framed photograph of Sangharakshita below it", "(min-width: 60rem) 56vw, 100vw", (640, 1024, 1440, 1920), eager=True)}
    <figcaption>The Buddha image used at events in Ontario, bought in Guelph in 2004-05.</figcaption>
  </figure>
</section>

<section class="section container split" aria-labelledby="welcome-h">
  <div class="split__main prose">
    <h2 id="welcome-h">Welcome</h2>
    <p>The website introduces the Triratna Buddhist Community, its founder and various helpful resources.</p>
    <p>There are at present no structured Triratna activities in Ontario, however it is Harshaprabha&rsquo;s wish to see Triratna established here.</p>
    <p><a href="/harshaprabha.htm">Harshaprabha</a> visits Toronto, Goderich and Guelph once a year to offer day and/or weekend events for those wishing to explore Buddhism and meditation. The visits also allow him to keep in contact with his Buddhist friends and family. His father who died in 2011 had moved from the UK to the GTA in 1993 to remarry. It was his closeness to his father and visiting him and his new family that inspired Harshaprabha to leave the UK for Guelph in 2004 having secured work there. Sadly the work only lasted 6 months and he had no option but to return in 2005. Since the Fall of 2006 he has returned regularly.</p>
  </div>
  <figure class="split__aside photo photo--portrait">
    {pic("pics/IMG_0596.JPG", "Harshaprabha, smiling, wearing a white kesa", "(min-width: 60rem) 24rem, 100vw", (422,))}
    <figcaption><a href="/harshaprabha.htm">About Harshaprabha</a></figcaption>
  </figure>
</section>

<section class="section container" aria-labelledby="recent-h">
  <div class="section__head">
    <h2 id="recent-h">Most recent events</h2>
    <p>Autumn 2026: an open day in Toronto with the Toronto Triratna Buddhist Group. Autumn 2025: Steer to the Deep, in Goderich and Toronto.</p>
  </div>
  <div class="events">{ev_rows(EVENTS_2026 + EVENTS_2025)}</div>
  <p class="more"><a href="/events.htm">All events and photos</a></p>
</section>

<section class="band band--ink" aria-labelledby="friend-h">
  <div class="container band__inner">
    <h2 id="friend-h">Triratna places an emphasis on the importance of spiritual friendship.</h2>
    <p class="lead">It was on this that <a href="http://www.sangharakshita.org/">Urgyen Sangharakshita</a> built Triratna. The <a href="https://thebuddhistcentre.com">Triratna Buddhist Community</a> is a worldwide Buddhist movement in over 20 countries.</p>
  </div>
</section>

<section class="section container" aria-labelledby="places-h">
  <h2 id="places-h">Where events have been held</h2>
  <ul class="index">
    <li><span class="index__name">Toronto</span><span class="index__note">Carrot Common, Danforth Avenue (2026); Inner Arts Collective, Danforth Avenue (2023, 2025); Transense Healing Arts, Bloor Street West (2022)</span></li>
    <li><span class="index__name">Goderich</span><span class="index__note">MacKay Centre for Seniors, Nelson Street East; near Lake Huron</span></li>
    <li><span class="index__name">Guelph</span><span class="index__note">Woolwich Street (2004-05); arrive YOGA, formerly Living Yoga; The 9th Vibration</span></li>
    <li><span class="index__name">Belgrave</span><span class="index__note">The Metta Studio, Renewal Retreat</span></li>
    <li><span class="index__name">Sudbury</span><span class="index__note">Finlandia Village (2015)</span></li>
  </ul>
</section>

<section class="section container" aria-labelledby="faq-h">
  <h2 id="faq-h">Before you come</h2>
  <dl class="qa">
    <div><dt>Who are the events for?</dt><dd>Newcomers and experienced Buddhists are welcome.</dd></div>
    <div><dt>What happens on a day event?</dt><dd>Introductions to the mindfulness of breathing and the metta bhavana meditations, the practice of both meditations, and a presentation on a key aspect of Buddhism followed by discussion.</dd></div>
    <div><dt>What does it cost?</dt><dd>The 2022 events were free. The autumn 2025 events asked for a suggested donation, with a concession rate. The October 2026 open day asked for a suggested donation of $20 per session.</dd></div>
    <div><dt>How do I register?</dt><dd>Email Harshaprabha at <a href="{MAILTO}">{EMAIL_TXT}</a></dd></div>
  </dl>
</section>

""" + foot()

# ---- events
toronto23 = "".join(fig(f"pics/toronto-2023-0{i}.jpg", a, None, "(min-width: 60rem) 25vw, 50vw", (480,)) for i, a in [
    (1, "Participants of the Toronto day gathered together for a group photo"),
    (2, "The shrine set up for the day, with a Buddha image, candles and a photograph of Sangharakshita"),
    (3, "Participants seated in the room at the Inner Arts Collective"),
    (4, "Harshaprabha, wearing his white kesa around his neck, with a participant")])
e22 = "".join(f"""<article class="event event--past">
  <h3 class="event__place">{p}</h3>
  <div class="event__body"><p class="event__date">{d}</p><p>{w}</p><p class="meta">{v}</p><p>{desc} Free. Led by Harshaprabha.</p><p><a href="/{pdf}">View poster <span class="meta">(PDF)</span></a></p></div>
</article>""" for p, d, w, v, pdf, desc in EVENTS_2022)
PAGES["events.htm"] = head("events.htm", "Events | Triratna Buddhist Community Ontario",
  "Buddhism and meditation days and retreats in Goderich, Toronto, Guelph and Belgrave, led by Harshaprabha, with reports and photos from past events.") + f"""
<section class="page-head container">
  <h1>Events</h1>
  <p class="lead">Harshaprabha visits Ontario twice a year. On each visit he gives time for introducing people to Buddhism and Meditation as introduced at Centres of the Triratna Buddhist Community worldwide. This could take the forms of half day or day events and weekend retreats.</p>
</section>

<section class="section container" aria-labelledby="a26">
  <div class="section__head">
    <h2 id="a26">Events autumn 2026</h2>
    <p>Toronto Triratna Buddhist Group open day: come and find out about Buddhism.</p>
  </div>
  <div class="events">{ev_rows(EVENTS_2026)}</div>
</section>

<section class="section container" aria-labelledby="a25">
  <div class="section__head">
    <h2 id="a25">Events autumn 2025</h2>
    <p>Steer to the Deep. Meditate, explore and discuss: mind reactive and creative, and spiritual friendship. Led by Harshaprabha.</p>
  </div>
  <div class="events">{ev_rows(EVENTS_2025)}</div>
</section>

<section class="section container" aria-labelledby="t23">
  <div class="section__head">
    <h2 id="t23">Triratna Toronto, 21 October 2023</h2>
    <p>A day of Buddhism &amp; Meditation at The Inner Arts Collective, Danforth Avenue.</p>
  </div>
  <div class="prose">
    <p>Harshaprabha led the day at the IAC. The theme was A Path to Enlightenment.</p>
    <p>There were 16 participants from a wide range of experience, cultures and reasons for attending the day.</p>
    <p>The photos show the shrine set up for the day, some of the participants and Harshaprabha wearing his white kesa around his neck.</p>
  </div>
  <div class="gallery gallery--4">{toronto23}</div>
</section>

<section class="section container" aria-labelledby="e22">
  <div class="section__head">
    <h2 id="e22">Events spring 2022</h2>
    <p>From the posters for the May and June 2022 visit.</p>
  </div>
  <div class="events">{e22}</div>
</section>

<section class="section container" aria-labelledby="retreatants">
  <h2 id="retreatants">Day retreatants</h2>
  <div class="gallery gallery--3">
    {fig("pics/goderich2017.jpg", "Day retreatants standing together in Goderich", "Day retreatants, Goderich, 27th April 2017")}
    {fig("pics/sudbury2015.jpg", "Day retreatants outdoors in front of a house in Sudbury", "Day retreatants, Sudbury, 6th &amp; 7th June 2015")}
    {fig("pics/goderich14_2.jpg", "Day retreatants seated in a living room in Goderich", "Day retreatants, Goderich, 5th October 2014")}
  </div>
</section>
""" + contact_band() + foot()

# ---- harshaprabha
PAGES["harshaprabha.htm"] = head("harshaprabha.htm", "Harshaprabha | Triratna Buddhist Community Ontario",
  "Harshaprabha, a member of the Triratna Buddhist Order since 1982, who leads Buddhism and meditation events in Ontario.") + f"""
<section class="page-head container split">
  <div class="split__main">
    <h1>Harshaprabha</h1>
    <p class="lead">Led by Harshaprabha, who has been involved with the Triratna Buddhist Community since 1974 and was ordained by Sangharakshita in Tuscany, Italy, in 1982.</p>
    <p class="meta">From the autumn 2025 event posters.</p>
  </div>
  <figure class="split__aside photo photo--portrait">{pic("pics/IMG_0596.JPG", "Portrait of Harshaprabha wearing a white kesa", "(min-width: 60rem) 24rem, 100vw", (422,), eager=True)}</figure>
</section>

<section class="section container" aria-labelledby="life-h">
  <h2 id="life-h">A life in Triratna</h2>
  <ol class="timeline">
    <li><span class="timeline__year">1953</span><p>Born in Swansea, S. Wales, Great Britain. Parents from NE Scotland. One of three children, older sister and younger brother. Brought up in Aden, S. Arabia, Scotland and S. Wales.</p></li>
    <li><span class="timeline__year">1974</span><p>Made contact with the Triratna Buddhist Community in London, Great Britain. Lived in Buddhist Communities for many years in London (Sukhavati) and Colchester.</p></li>
    <li><span class="timeline__year">1981</span><p>Set up a Buddhist Right Livelihood: Octagon Architects + Designers. Business closed in 2002.</p></li>
    <li><span class="timeline__year">1982</span><p>Ordained by Urgyen Sangharakshita at Il Convento, Tuscany, Italy.</p></li>
    <li><span class="timeline__year">1988</span><p>First visited Colchester.</p></li>
    <li><span class="timeline__year">1998</span><p>Founding Order Member of Colchester Buddhist Centre (opened in 1998).</p></li>
    <li><span class="timeline__year">2004</span><p>Left Colchester for Guelph, Ontario.</p></li>
    <li><span class="timeline__year">2005</span><p>Returned from Guelph to Great Britain.</p></li>
  </ol>
</section>

<section class="section container prose" aria-labelledby="now-h">
  <h2 id="now-h">Today</h2>
  <p>He founded a Buddhist architecture and design company in London (1981-2002) and went on to establish the Colchester Buddhist Centre in Essex, UK (1998-). Since living in Guelph, Ontario (2004-05), he has returned annually to introduce Buddhism across Ontario. He is now based at the Ipswich Buddhist Centre, Suffolk, UK, where he leads Friends Night and the Men&rsquo;s Group.</p>
  <p class="meta">From the autumn 2025 event posters.</p>
  <p><a href="/media.htm">Watch Harshaprabha introduce himself</a></p>
</section>
""" + contact_band() + foot()

# ---- news
gallery = "".join(fig(f"pics/news/{f}", "", c, "(min-width: 60rem) 30vw, (min-width: 40rem) 45vw, 100vw", (480, 960)) for f, c in NEWS_PHOTOS)
PAGES["news.htm"] = head("news.htm", "News | Triratna Buddhist Community Ontario",
  "News and photos from Triratna Buddhist Community events in Ontario since 2004: Guelph, Goderich, Toronto, Sudbury, Belgrave and more.") + f"""
<section class="page-head container">
  <h1>News</h1>
  <p class="lead">Photos from 2004 onwards, uploaded in spring 2022, and news from Harshaprabha&rsquo;s visits.</p>
  <nav aria-label="On this page" class="toc"><ul>
    <li><a href="#photos">Photos from 2004</a></li><li><a href="#s2017">Spring 2017</a></li><li><a href="#s2016">Spring 2016</a></li>
    <li><a href="#s2015">Spring 2015</a></li><li><a href="#montreal">Montreal</a></li><li><a href="#support">How you can support</a></li></ul></nav>
</section>

<section class="section container" id="photos" aria-labelledby="photos-h">
  <h2 id="photos-h">Photos from 2004 onwards</h2>
  <div class="gallery gallery--3 gallery--captioned">{gallery}</div>
</section>

<section class="section container split" id="s2017" aria-labelledby="s2017-h">
  <div class="split__main"><h2 id="s2017-h">Spring 2017</h2></div>
  {fig("pics/goderich_17.jpg", "A group of Friends standing together in Goderich", "Goderich 29 April 2017", "(min-width: 60rem) 40vw, 100vw", (640,), cls="photo split__aside split__aside--wide")}
</section>

<section class="section container" id="s2016" aria-labelledby="s2016-h">
  <div class="section__head"><h2 id="s2016-h">Spring 2016</h2><p>Newcomers events in Goderich and Guelph, led by Harshaprabha. Goderich: 14 May. Guelph: 15 May.</p></div>
  <div class="programme">
    <h3>Programme, the same for Goderich &amp; Guelph</h3>
    <ol class="timeline timeline--day">
      <li><span class="timeline__year">10.30am</span><p>Start. Introduction to Mindfulness of Breathing meditation and practicing it. Tea break. Introduction to Sangha (Spiritual Community) followed by discussion.</p></li>
      <li><span class="timeline__year">1.00pm</span><p>End of the morning session.</p></li>
      <li><span class="timeline__year">2.30pm</span><p>Start. Introduction to Metta Bhavana meditation and practicing it. Tea break. Introduction to What Supports a Buddhist Life followed by discussion.</p></li>
      <li><span class="timeline__year">5.00pm</span><p>End.</p></li>
    </ol>
    <dl class="facts">
      <div><dt>Goderich</dt><dd>Events held at a member&rsquo;s home in Goderich; contact us for details.</dd></div>
      <div><dt>Guelph</dt><dd>Events to be held at Living Yoga &amp; Health, 105 Wyndham St N, Guelph, ON N1H</dd></div>
      <div><dt>Cost</dt><dd>No charge for the Events. Donations most welcome.</dd></div>
    </dl>
  </div>
</section>

<section class="section container split" id="s2015" aria-labelledby="s2015-h">
  <div class="split__main prose">
    <h2 id="s2015-h">Spring 2015</h2>
    <p>On 10th June I returned back from a two week trip to Ontario, Canada where I went to lead eight Newcomers Events in two towns (Goderich &amp; Sudbury) and a city (Guelph).</p>
    <p>It was my best and most travelled trip ever. Kindness was a recurrent theme. This I experienced from the time I got on the plane to go there to the time I walked off the plane on my return.</p>
    <p>I started two days after arriving by driving two hours to Goderich on Lake Huron to lead an Event on the first Friday night where 19 people attended and then the next day another one in a different location in the town where 8 attended. The next day I led two Events in Guelph which were attended by 5 and then 3 people. The following weekend I was driven five hours to Sudbury to lead two Events on the Saturday and Sunday. 8 came for the Saturday and 6 for the Sunday.</p>
    <p>What was interesting in Sudbury was that the event was held at Finlandia Village, a lovely retirement village with a good variety of options for living and so well looked after. The woman I first spoke to in the small hall we hired was a member of the kitchen staff. I noticed her accent wasn&rsquo;t Canadian or Finnish! She originated from Crystal Palace in London, UK and had moved to Canada to live with family in the town since her husband died four years ago!!</p>
    <p>Those who attended each of the events were genuinely looking to make more of their spiritual lives and most wish to remain in contact.</p>
    <p>In between Newcomers activities I met friends in all the places mentioned, some I have known since 2004. It was great to catch up with their lives and times and them mine.</p>
    <p>I had one day in Toronto where I spent a good part of the day with Suprabha and her husband Govind from Nagpur. They were there for a month visiting their daughter Shruti who is a friend.</p>
    <p>I had a much stronger impression that it would be good to return and live in Canada if opportunities allowed. I wonder what those opportunities might be!?</p>
    <p>See under <a href="/events.htm">Events</a> for details.</p>
  </div>
  {fig("pics/sudbury_15.jpg", "Friends gathered outdoors at Finlandia Village, Sudbury", "Sudbury, Saturday 6 June at Finlandia Village", "(min-width: 60rem) 24rem, 100vw", (320,), cls="photo split__aside")}
</section>

<section class="section container" id="montreal" aria-labelledby="montreal-h">
  <div class="split">
    <div class="split__main prose">
      <h2 id="montreal-h">Montreal, September 2011</h2>
      <p>There is an interest in setting up a Triratna Buddhist Community Group in Montreal. Two Friends there have appreciated what our Buddhist Movement has to offer and are in communication with Harshaprabha and a French woman Order Member to set up a group there. This would be a great development.</p>
      <h3>A visit from Buddhapalita, September 2010</h3>
      <p>Buddhapalita from Missoula, Montana visited Toronto at the end of September 2010 to market Tipus Chai (<a href="http://www.tipuschai.com/">www.tipuschai.com</a>) at The Canadian Coffee and Tea Show. Buddhapalita was Ordained with Harshaprabha in Tuscany 1982.</p>
      <p>Melissa, Joe and Harshaprabha spent an excellent evening with him.</p>
    </div>
  </div>
  <div class="gallery gallery--2">
    {fig("pics/a_pic06.jpg", "", "Melissa, Buddhapalita and Joe", "(min-width: 40rem) 45vw, 100vw", (600,))}
    {fig("pics/a_pic07.jpg", "", "Harshaprabha, Melissa and Joe", "(min-width: 40rem) 45vw, 100vw", (600,))}
  </div>
</section>

<section class="band band--moss" id="support" aria-labelledby="support-h">
  <div class="container split">
    <div class="split__main prose">
      <h2 id="support-h">How you can support</h2>
      <p>I try to visit twice a year and on all occasions notice that the Dharma as set out by Sangharakshita has an uplifting effect on all that come in contact with it.</p>
      <p>Would you like to support my work in Ontario, Canada? If so then please <a href="{MAILTO}">contact me</a> to arrange a safe way for your donation to be made.</p>
      <p>With heartfelt thanks and appreciation, Harshaprabha</p>
    </div>
    <div class="split__aside deco">{pic("pics/rhpic2.jpg", "", "(min-width: 60rem) 16rem, 60vw", (259,))}</div>
  </div>
</section>

<section class="section container" id="archive" aria-labelledby="archive-h">
  <div class="section__head"><h2 id="archive-h">From the archive</h2><p>Posters and pictures that were stored on the old website without a page of their own.</p></div>
  <ul class="links">
    <li><a href="/pics/2014_Goderich.pdf">Goderich poster, 2014</a><span>PDF</span></li>
    <li><a href="/pics/2014_Guelph.pdf">Guelph poster, 2014</a><span>PDF</span></li>
    <li><a href="/pics/goderich_2015.pdf">Goderich poster, 2015</a><span>PDF</span></li>
    <li><a href="/pics/guelph_2015.pdf">Guelph poster, 2015</a><span>PDF</span></li>
    <li><a href="/pics/Sudbury_2015.pdf">Sudbury poster, 2015</a><span>PDF</span></li>
  </ul>
  <div class="gallery gallery--4">
    {fig("pics/21st.jpeg", "Poster: Just doing it! Being a Buddhist today, with a Buddha image on a green background", None, "(min-width: 60rem) 22vw, 50vw", (452,))}
    {fig("pics/22nd.jpeg", "Poster: Just doing it! Being a Buddhist today, with a Buddha image on a red background", None, "(min-width: 60rem) 22vw, 50vw", (452,))}
    {fig("pics/news/day-event-goderich-nov-2015.jpg", "A group of Friends at a day event in Goderich", "Day event, Goderich, November 2015 (from the file name)", "(min-width: 60rem) 22vw, 50vw", (480, 960))}
    {fig("pics/goderich14_1.jpg", "Friends seated in a room in Goderich", "Goderich, 2014 (from the file name)", "(min-width: 60rem) 22vw, 50vw", (320,))}
    {fig("pics/a_pic01.jpg", "A grey lake under heavy clouds", None, "(min-width: 60rem) 22vw, 50vw", (600,))}
  </div>
</section>
""" + foot()

# ---- media
def video(vid, title, caption):
    return f"""<figure class="video">
  <a class="video__link" href="https://www.youtube.com/watch?v={vid}" data-yt="{vid}" data-title="{html.escape(title)}">
    <img src="/assets/img/yt-{vid}.jpg" width="480" height="360" alt="" loading="lazy" decoding="async">
    <span class="video__play">Play video<span class="visually-hidden">: {html.escape(caption)}</span></span>
  </a>
  <figcaption><h2 class="video__title">{caption}</h2><p class="meta">YouTube: {html.escape(title)}</p></figcaption>
</figure>"""
PAGES["media.htm"] = head("media.htm", "Media | Triratna Buddhist Community Ontario",
  "Videos of Harshaprabha introducing himself, Triratna Ontario and the meaning of his Buddhist name.") + f"""
<section class="page-head container"><h1>Media</h1><p class="lead">Two short videos of Harshaprabha.</p></section>
<section class="section container videos">
  {video("MKgOz8oFgds", "Harshaprabha speaks about the meaning of his name", "Harshaprabha talks about his Buddhist name")}
  {video("hqiSbWm5tLk", "Harshaprabha introduces himself and FWBO Ontario", "Harshaprabha introduces himself and Triratna Ontario")}
</section>
<script>
document.querySelectorAll('[data-yt]').forEach(function (a) {{
  a.addEventListener('click', function (e) {{
    e.preventDefault();
    var f = document.createElement('iframe');
    f.src = 'https://www.youtube-nocookie.com/embed/' + a.dataset.yt + '?autoplay=1';
    f.title = a.dataset.title; f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
    f.allowFullscreen = true; f.className = 'video__frame';
    a.replaceWith(f); f.focus();
  }});
}});
</script>
""" + foot()

# ---- links
LINKS = [
    ("Triratna", [("https://thebuddhistcentre.com/news", "Triratna News")] + [(u, t) for u, t, _ in TRIRATNA_LINKS]),
    ("Canada", [("http://www.vancouverbuddhistcentre.com/", "Vancouver Buddhist Centre")]),
    ("USA", [("https://www.aryaloka.org/", "Aryaloka Buddhist Centre"), ("http://www.bostontriratna.org/", "Triratna Boston"),
             ("http://www.nagalokabuddhistcenter.org/", "Nagaloka Buddhist Center"), ("http://www.triratna-nyc.org/", "Triratna New York"),
             ("http://rockymountainbuddhistcenter.org/", "Rocky Mountain Buddhist Center"), ("https://www.sfbuddhistcenter.org/", "San Francisco Buddhist Center"),
             ("http://seattlebuddhistcenter.org/", "Seattle Buddhist Center")]),
    ("UK", [("http://www.taraloka.org.uk/", "Taraloka Women's Retreat Centre"), ("https://www.padmaloka.org.uk/", "Padmaloka Men's Retreat Centre"),
            ("https://www.vajraloka.org/", "Vajraloka Meditation Centre"), ("https://www.rivendellretreatcentre.com/", "Rivendell Retreat Centre"),
            ("https://www.dhanakosa.com/", "Dhanakosa Retreat Centre")]),
]
groups = "".join(f'<section class="linkgroup" aria-labelledby="lg-{i}"><h2 id="lg-{i}">{g}</h2><ul class="links">' +
                 "".join(f'<li><a href="{u}">{html.escape(t)}</a></li>' for u, t in ls) + "</ul></section>" for i, (g, ls) in enumerate(LINKS))
PAGES["links.htm"] = head("links.htm", "Links | Triratna Buddhist Community Ontario",
  "Triratna Buddhist centres and retreat centres in Canada, the USA and the UK, and Triratna resources online.") + f"""
<section class="page-head container split">
  <div class="split__main"><h1>Useful links</h1><p class="lead">Triratna centres and retreat centres in Canada, the USA and the UK.</p></div>
  <div class="split__aside deco">{pic("pics/rhpic3.jpg", "", "(min-width: 60rem) 16rem, 60vw", (259,), eager=True)}</div>
</section>
<div class="section container linkgroups">{groups}</div>
""" + foot()

# ---- old missing page (linked from the original harshaprabha.htm) and 404
PAGES["retreats.htm"] = """<!doctype html><html lang="en-CA"><head><meta charset="utf-8"><title>Events | Triratna Buddhist Community Ontario</title>
<meta name="robots" content="noindex"><link rel="canonical" href="https://triratnaontario.org/events.htm">
<meta http-equiv="refresh" content="0; url=/events.htm"></head><body><p>Retreats are now listed on the <a href="/events.htm">Events page</a>.</p></body></html>
"""
PAGES["404.html"] = head("404.html", "Page not found | Triratna Buddhist Community Ontario", "This page could not be found.", robots="noindex") + """
<section class="page-head container"><h1>This page could not be found</h1><p class="lead">It may have moved when the site was rebuilt. Try the <a href="/events.htm">events</a>, the <a href="/news.htm">news</a> or the <a href="/">home page</a>.</p></section>
""" + foot()

# ---------------------------------------------------------------- write
def relativize(body):
    """Make internal links relative so the site works at a subpath (GitHub Pages
    project URL) and at the root of triratnaontario.org. All pages sit in the
    site root, so stripping the leading slash is enough."""
    body = body.replace('href="/"', 'href="index.html"')
    body = re.sub(r'\b(href|src)="/(?!/)', r'\1="', body)
    body = re.sub(r'(srcset="|, )/assets/', r'\1assets/', body)
    body = body.replace('url=/', 'url=')
    return body

def main():
    # emblem cropped from the original banner
    ban = Image.open(os.path.join(ORIG, "pics/topbanner.jpg")).convert("RGB").crop((22, 2, 134, 130))
    for s, n in [(96, "emblem-96.png"), (32, "favicon-32.png"), (180, "apple-touch-icon.png")]:
        ban.resize((s, s), Image.LANCZOS).save(os.path.join(IMG_OUT, n), optimize=True)
    # Open Graph image
    og = Image.open(os.path.join(ORIG, "pics/news/shrine-april-12-guelph-day-event.jpg")).convert("RGB")
    W, H = og.size; h = int(W * 630 / 1200); top = max(0, (H - h) // 2)
    og.crop((0, top, W, top + h)).resize((1200, 630), Image.LANCZOS).save(os.path.join(IMG_OUT, "og-shrine.jpg"), quality=82, optimize=True)
    for vid in ("MKgOz8oFgds", "hqiSbWm5tLk"):
        shutil.copy(os.path.join(SRC, "yt", vid + ".jpg"), os.path.join(IMG_OUT, f"yt-{vid}.jpg"))
    for a, b in [("vollkorn-600.woff2", "0ybgGDoxxrvAnPhYGzMlQLzuMasz6Df27naeHmmc.woff2"),
                 ("hanken-grotesk.woff2", "ieVn2YZDLWuGJpnzaiwFXS9tYtpd59A.woff2"),
                 ("newsreader-400.woff2", "cY9VfjOCX1hbuyalUrK49dLafXjalZCsZBsgBgbNJYQ.woff2")]:
        shutil.copy(os.path.join(SRC, "fonts", b), os.path.join(OUT, "assets", "fonts", a))
    # posters (kept at their original paths)
    # posters added after the original site (e.g. the 2026 open day flyer)
    for f in os.listdir(os.path.join(SRC, "docs")):
        os.makedirs(os.path.join(OUT, "docs"), exist_ok=True)
        shutil.copy(os.path.join(SRC, "docs", f), os.path.join(OUT, "docs", f))
    for d in ("docs", "pics"):
        for f in os.listdir(os.path.join(ORIG, d)):
            if f.endswith(".pdf"):
                os.makedirs(os.path.join(OUT, d), exist_ok=True)
                shutil.copy(os.path.join(ORIG, d, f), os.path.join(OUT, d, f))
    css = "".join(open(os.path.join(SRC, f)).read() for f in ("site-head.css", "tokens.css", "base.css", "site.css"))
    css = re.sub(r'@import url\("\./(tokens|base)\.css"\);\n', "", css)
    css = css.replace('url("/assets/', 'url("')  # the stylesheet lives in assets/
    open(os.path.join(OUT, "assets", "site.css"), "w").write(css)
    for name, body in PAGES.items():
        open(os.path.join(OUT, name), "w", encoding="utf-8").write(relativize(body))
    open(os.path.join(OUT, "CNAME"), "w").write("triratnaontario.org\n")
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n")
    urls = ["/"] + [h for _, _, h in NAV[1:]]
    open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"  <url><loc>{DOMAIN}{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    # Netlify-style redirects for old image URLs that no longer exist
    red = ["/retreats.htm /events.htm 301", "/index.htm / 301", "/css/style.css /assets/site.css 301"]
    for f in os.listdir(os.path.join(ORIG, "pics")):
        if f.lower().endswith((".jpg", ".jpeg", ".gif")): red.append(f"/pics/{f} /news.htm 301")
    red.append("/pics/news/* /news.htm 301")
    open(os.path.join(OUT, "_redirects"), "w").write("\n".join(red) + "\n")
    print("built", len(PAGES), "pages;", len(os.listdir(IMG_OUT)), "image files")

if __name__ == "__main__":
    main()
