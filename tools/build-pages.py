#!/usr/bin/env python3
"""One-off build: split the nine sector sections out of index.html into
dedicated pages, and turn index.html into an overview with a sector directory.

Run from the repository root:  python3 tools/build-pages.py
The script is idempotent only for a fresh checkout; it does not re-split pages.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / 'index.html'

PAGES = [
    {'file': 'education.html', 'id': 's1', 'label': '1 · Education',
     'title_en': 'Education | Bheerkot Vision 2084',
     'title_ne': 'शिक्षा | भीरकोट भिजन २०८४',
     'desc_en': 'Education and skills for Bheerkot: digital classrooms, one skills hub per ward, teacher support, evening adult literacy, scholarships, school enterprise from Class 8, and competing beyond Bheerkot.',
     'desc_ne': 'भीरकोटका लागि शिक्षा र कौशल: डिजिटल कक्षा, वडाफर्का एक कौशल हब, शिक्षक सहयोग, साँझको साक्षरता कक्षा, छात्रवृत्ति, कक्षा ८ बाट विद्यालय उद्यम, र भीरकोटभन्दा ठूलो बजारमा प्रतिस्पर्धा।'},
    {'file': 'jobs.html', 'id': 's2', 'label': '2 · Employment & income',
     'title_en': 'Jobs and income | Bheerkot Vision 2084',
     'title_ne': 'रोजगारी र आय | भीरकोट भिजन २०८४',
     'desc_en': 'Jobs and income in Bheerkot: the national employment programme through ward offices, a municipal unemployed registry, a remote-work hub, a returnee and remittance programme, and women’s enterprise support.',
     'desc_ne': 'भीरकोटमा रोजगारी र आय: वडा कार्यालयबाट राष्ट्रिय रोजगारी कार्यक्रम, नगरपालिकाका बेरोजगार दर्ता, दूरकाम हब, फर्किएका र भत्ता पाएका घरको लागि बचत र व्यवसाय, र महिला उद्यम सहयोग।'},
    {'file': 'agriculture.html', 'id': 's3', 'label': '3 · Agriculture',
     'title_en': 'Agriculture and livestock | Bheerkot Vision 2084',
     'title_ne': 'कृषि र पशुपालन | भीरकोट भिजन २०८४',
     'desc_en': 'Agriculture and livestock in Bheerkot: collection points, price boards, input support, veterinary service, farm-to-market roads, cooperative processing, compost fertilizer over chemical fertilizer, international market access, and technology as a pilot.',
     'desc_ne': 'भीरकोटका कृषि र पशुपालन: सङ्कलन केन्द्र, मूल्य बोर्ड, उत्पादन सामग्री सहयोग, पशु चिकित्सक सेवा, खेतदेखि बजार सडक, सहकारी प्रशोधन, रासायनिक खाद्यको सट्टा कम्पोस्ट खाद्य, अन्तर्राष्ट्रिय बजार पहुँच, र प्रविधि परीक्षण।'},
    {'file': 'roads.html', 'id': 's4', 'label': '4 · Roads & water',
     'title_en': 'Roads and water | Bheerkot Vision 2084',
     'title_ne': 'सडक र पानी | भीरकोट भिजन २०८४',
     'desc_en': 'Roads and water in Bheerkot: a Year 1 road master plan and ranking, remote-ward and farm-to-market priority, drainage and landslide checks, drinking water and micro-hydro repair, ward-office fibre and Wi-Fi, published tenders, and legal housing materials.',
     'desc_ne': 'भीरकोटका सडक र पानी: पहिलो वर्षको सडक गुरुयोजना र क्रम, टाढाका वडा र खेतदेखि बजार जोड, निकासी र पहिरो जोखिम जाँच, खानेपानी र सानो हरियाती पुनर्स्थापना, वडा कार्यालयबाट फाइबर र वाईफाई, प्रकाशित नीलाम, र कानुनी स्थानीय सामग्रीसहित आवास।'},
    {'file': 'health.html', 'id': 's5', 'label': '5 · Health & insurance',
     'title_en': 'Health and insurance | Bheerkot Vision 2084',
     'title_ne': 'स्वास्थ्य र बीमा | भीरकोट भिजन २०८४',
     'desc_en': 'Health and insurance in Bheerkot: basic health and sanitation duties, offline records, telemedicine and specialist camps, a Bheerkot Hospital feasibility study, insurance enrolment help, premium support for the poorest, and mental health, elderly and disability support.',
     'desc_ne': 'भीरकोटका स्वास्थ्य र बीमा: आधारभूत स्वास्थ्य र सफाई कार्य, अफलाइन अभिलेख, टेलिमेडिसिन र विशेषज्ञ क्याम्प, भीरकोट अस्पतालको सम्भाव्यता अध्ययन, बीमा दर्ता सहयोग, गरीब घरधुरीका लागि प्रीमियम सहयोग, र मानसिक स्वास्थ्य, ज्येष्ठ र अपांगता सहयोग।'},
    {'file': 'tourism.html', 'id': 'tourism', 'label': '6 · Tourism',
     'title_en': 'Tourism and paragliding | Bheerkot Vision 2084',
     'title_ne': 'पर्यटन र प्याराग्लाइडिङ | भीरकोट भिजन २०८४',
     'desc_en': 'Tourism and paragliding in Bheerkot: Swarek Maidan and the Babu Adventures school, safety and facilities, local sky jobs, homestays around Swarek and Tamuko, a pricing guide, a three-day circuit, and small linked businesses.',
     'desc_ne': 'भीरकोटका पर्यटन र प्याराग्लाइडिङ: स्वरेक मैदान र बाबु एडवेन्चर्स विद्यालय, सुरक्षा र सुविधा, आकाश अर्थतन्त्रका स्थानीय रोजगारी, स्वरेक र तामुकोबाट होमस्टे, मूल्य मार्गदर्शक, तीन दिनको चार्टर, र सानो जोडिएका व्यवसाय।'},
    {'file': 'digital.html', 'id': 's7', 'label': '7 · Digital services',
     'title_en': 'Digital services | Bheerkot Vision 2084',
     'title_ne': 'डिजिटल सेवा | भीरकोट भिजन २०८४',
     'desc_en': 'Digital services in Bheerkot: one citizen entry point, complaint tracking with receipt numbers, a public budget and project dashboard, a voice-first Nepali interface, and careful data handling.',
     'desc_ne': 'भीरकोटका डिजिटल सेवा: एक नागरिक प्रवेश बिन्दु, रसिद नम्बरसहित मेल खानो ट्र्याकिङ, सार्वजनिक बजेट र परियोजना ड्यासबोर्ड, आवाजमा नेपाली इन्टरफेस, र सतर्क डेटा व्यवस्थापन।'},
    {'file': 'women-youth.html', 'id': 's8', 'label': '8 · Women, youth, inclusion',
     'title_en': 'Women and youth | Bheerkot Vision 2084',
     'title_ne': 'महिला र युवा | भीरकोट भिजन २०८४',
     'desc_en': 'Women and youth in Bheerkot: female-headed households first, a women’s enterprise fund, culture and language, disability inclusion, and youth sports, clubs and startup grants with published criteria.',
     'desc_ne': 'भीरकोटका महिला र युवा: महिला प्रमुख घरधुरीलाई पहिलो, महिला उद्यम कोष, संस्कृति र भाषा, अपांगता समावेशीकरण, र युवाका खेल, क्लब र प्रकाशित मापदण्डसहित स्टार्टअप ग्रान्ट।'},
    {'file': 'environment.html', 'id': 's9', 'label': '9 · Environment & disaster',
     'title_en': 'Environment and safety | Bheerkot Vision 2084',
     'title_ne': 'वातावरण र सुरक्षा | भीरकोट भिजन २०८४',
     'desc_en': 'Environment and safety in Bheerkot: an Aandhikhola flood early-warning pilot, landslide-risk mapping, forestry with landowners and no promised carbon income, and waste segregation and clean sites.',
     'desc_ne': 'भीरकोटका वातावरण र सुरक्षा: अण्धिखोला बाढी पूर्व चेतावनी परीक्षण, पहिरो जोखिम नक्सा, स्वामीमाथि कारोबार गर्ने जंगल काम र वाचा नभएको कार्बन आय, स्रोतबाट फाल्टा पृथक्करण र सफा स्थान।'},
]

# Goal lines used as the card text on the home overview, exact NE-dict keys.
GOALS = {
    's1': "Goal: every child enrolled and learning, and every adult able to use a phone service, including the roughly 3,900 residents (17.1% of the 2021 population) who were not literate.",
    's2': "Goal: create work inside Bheerkot so families do not have to separate for income, through the national employment programme, local public works, farm and tourism jobs, and digital work done from home.",
    's3': "Goal: raise farm income mainly through better markets, water and animal health, with technology as a support, not the headline.",
    's4': "Goal: every ward reachable in all seasons, with safe drinking water, and a published, ranked list so road money cannot be quietly redirected.",
    's5': "Goal: care close to home, and no family pushed into poverty by one illness, by running basic health well and helping every household into the national health-insurance scheme.",
    'tourism': "Goal: make tourism Bheerkot's second economy, led by paragliding, held up by homestays, and spread across a real circuit. Pilots and trainees stay for days; that stay is where local income is made.",
    's7': "Goal: routine services reachable by phone and at the ward office, with every rupee of public money visible, on an honest 6-18 month timeline for basic services.",
    's8': "Goal: design every scheme for the Bheerkot that actually exists, women run most resident households (54.7% of the 2021 population was female, with many men working abroad), and Gurung, Magar, Dalit, Bhujel, Newar and other communities all call Bheerkot home.",
    's9': "Goal: fewer flood and landslide losses on the Aandhikhola side, cleaner public places, and forests worked with, not against, the people who own and use them.",
}

SHELL = '''<!DOCTYPE html>
<html lang="ne">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover"/>
<title>__TITLE_EN__</title>
<meta name="description" content="__DESC_EN__"/>
<meta name="page-title-en" content="__TITLE_EN__"/>
<meta name="page-title-ne" content="__TITLE_NE__"/>
<meta name="page-desc-ne" content="__DESC_NE__"/>
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1"/>
<meta name="author" content="Sagar Thapa (Dolphin)"/>
<link rel="alternate" hreflang="ne" href="__FILE__?lang=ne"/>
<link rel="alternate" hreflang="en" href="__FILE__?lang=en"/>
<link rel="alternate" hreflang="x-default" href="__FILE__?lang=ne"/>
<link rel="canonical" href="https://aidolphin.github.io/mayor.com/__FILE__"/>
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'"/>
<meta name="referrer" content="strict-origin-when-cross-origin"/>
<meta http-equiv="X-Content-Type-Options" content="nosniff"/>
<meta name="theme-color" content="#0b5fa5"/>
<meta property="og:type" content="article"/>
<meta property="og:site_name" content="Bheerkot Vision 2084"/>
<meta property="og:url" content="https://aidolphin.github.io/mayor.com/__FILE__"/>
<meta property="og:title" content="__TITLE_EN__"/>
<meta property="og:description" content="__DESC_EN__"/>
<meta property="og:image" content="public/og-image.svg"/>
<meta property="og:locale" content="en_US"/>
<meta property="og:locale:alternate" content="ne_NP"/>
<meta name="twitter:card" content="summary_large_image"/>
<meta name="twitter:title" content="__TITLE_EN__"/>
<meta name="twitter:description" content="__DESC_EN__"/>
<meta name="twitter:image" content="public/og-image.svg"/>
<link rel="stylesheet" href="src/styles/main.css">
<link rel="icon" type="image/svg+xml" href="public/favicon.svg">
<script type="application/ld+json">
{"@context":"https://schema.org","@graph":[
{"@type":"Person","name":"Sagar Thapa (Dolphin)","jobTitle":"Mayoral candidate for Bheerkot Municipality, 2084 BS election","description":"AI engineer and founder of Quantum Leaf Automation, standing for mayor of Bheerkot Municipality, Syangja, in the 2084 BS election with a published ward-by-ward plan.","sameAs":["https://www.linkedin.com/in/dolphin-st-4514852aa/","https://github.com/aidolphin"]},
{"@type":"WebPage","name":"__TITLE_EN__","url":"https://aidolphin.github.io/mayor.com/__FILE__","isPartOf":{"@type":"WebSite","name":"Bheerkot Vision 2084","url":"https://aidolphin.github.io/mayor.com/"}}
]}
</script>
</head>
<body>
<a class="skip-link" href="#top">Skip to content</a>

<nav class="nav" aria-label="Main navigation">
  <a class="nav-brand" href="index.html">Bheerkot Vision 2084 <span>Sagar Thapa (Dolphin)</span></a>
  <div class="nav-links" id="nav-links">
    <a href="index.html#candidate">Candidate</a>
    <a href="index.html#sectors">Sectors</a>
    <a href="index.html#wards">Wards</a>
    <a href="index.html#plan">Plan</a>
    <a href="index.html#facts">Facts &amp; sources</a>
  </div>
  <div class="lang-switch" role="group" aria-label="Language / भाषा">
    <button type="button" data-setlang="en" id="lang-en">EN</button>
    <button type="button" data-setlang="ne" id="lang-ne" class="active">नेपाली</button>
  </div>
  <button class="nav-toggle" id="nav-toggle" aria-label="Toggle menu" aria-expanded="false">☰</button>
</nav>

<div class="layout">

  <aside class="toc" aria-label="Contents">
    <h2>Contents</h2>
    <a href="index.html">Home</a>
    <a href="index.html#sectors">Sector plan</a>
    <a href="education.html">1 · Education</a>
    <a href="jobs.html">2 · Employment &amp; income</a>
    <a href="agriculture.html">3 · Agriculture</a>
    <a href="roads.html">4 · Roads &amp; water</a>
    <a href="health.html">5 · Health &amp; insurance</a>
    <a href="tourism.html">6 · Tourism</a>
    <a href="digital.html">7 · Digital services</a>
    <a href="women-youth.html">8 · Women, youth, inclusion</a>
    <a href="environment.html">9 · Environment &amp; disaster</a>
    <a href="#__ID__">This sector</a>
  </aside>

  <main id="top">
__SECTION__
  </main>
</div>

<footer>
  <div class="wrap">
    <div>
      <p><strong>Bheerkot Vision 2084</strong></p>
      <p style="margin-top:0.4rem;">Sagar Thapa (Dolphin), mayoral candidate for Bheerkot Municipality, election 2084 BS. Founder of Quantum Leaf Automation. The election date is announced by the Election Commission of Nepal.</p>
      <p style="margin-top:0.4rem;">भीरकोट नगरपालिका · बयरघारी, स्याङ्जा · गण्डकी प्रदेश</p>
      <div id="social-links" class="social-row" aria-label="Social media links"></div>
    </div>
    <div>
      <h2>Plan</h2>
      <a href="index.html#sectors">Sector plan</a>
      <a href="tourism.html">Sky Bheerkot, Swarek</a>
      <a href="index.html#wards">Ward focus</a>
      <a href="index.html#budget">Budget principle</a>
    </div>
    <div>
      <h2>Municipality</h2>
      <a href="https://bheerkotmun.gov.np" target="_blank" rel="noopener">bheerkotmun.gov.np</a>
      <a href="mailto:info@bheerkotmun.gov.np">info@bheerkotmun.gov.np</a>
      <a href="tel:+97763400106">063-400106</a>
      <a href="index.html#facts">Facts &amp; sources</a>
      <a href="dashboard/">Candidate dashboard (local file)</a>
    </div>
  </div>
</footer>

<nav class="bottom-bar" aria-label="Quick actions">
  <a href="index.html#sectors">All sectors</a>
  <a href="index.html#input">Your ward priority</a>
</nav>

<script src="src/scripts/main.js"></script>
<script src="src/scripts/i18n.js"></script>
</body>
</html>
'''


def extract_section(html, sid):
    start = html.find('<section id="%s">' % sid)
    if start == -1:
        raise SystemExit('section not found: ' + sid)
    end = html.find('</section>', start)
    if end == -1:
        raise SystemExit('section close not found: ' + sid)
    end += len('</section>')
    return html[start:end]


def remove_block(html, comment, sid):
    start = html.find(comment)
    if start == -1:
        return html
    end = html.find('</section>', start)
    if end == -1:
        return html
    end += len('</section>')
    while end < len(html) and html[end] == '\n':
        end += 1
    return html[:start] + html[end:]


def main():
    html = INDEX.read_text(encoding='utf-8')

    # 1. Extract the sector sections before removing them.
    sections = {}
    for p in PAGES:
        sections[p['id']] = extract_section(html, p['id'])

    # 2. Remove the sector sections (and their comments) from the home page.
    comments = {
        's1': '<!-- 1 EDUCATION -->', 's2': '<!-- 2 EMPLOYMENT -->',
        's3': '<!-- 3 AGRICULTURE -->', 's4': '<!-- 4 ROADS -->',
        's5': '<!-- 5 HEALTH -->', 'tourism': '<!-- 6 TOURISM -->',
        's7': '<!-- 7 DIGITAL -->', 's8': '<!-- 8 INCLUSION -->',
        's9': '<!-- 9 ENVIRONMENT -->',
    }
    for p in PAGES:
        html = remove_block(html, comments[p['id']], p['id'])

    # 3. Insert the sector directory into the home "Sector plan" section.
    sectors_start = html.find('<section id="sectors">')
    if sectors_start == -1:
        raise SystemExit('sectors section not found')
    close = html.find('</section>', sectors_start)
    if close == -1:
        raise SystemExit('sectors close not found')
    cards = []
    for i, p in enumerate(PAGES, 1):
        cards.append(
            '        <a class="sector-card" href="%s">\n'
            '          <span class="no">%d</span>\n'
            '          <h3>%s</h3>\n'
            '          <p>%s</p>\n'
            '        </a>' % (p['file'], i, p['label'], GOALS[p['id']])
        )
    grid = '        <div class="sector-grid">\n' + '\n'.join(cards) + '\n        </div>\n'
    html = html[:close] + '\n' + grid + html[close:]

    # 4. Point home-page links at the new pages.
    href_map = {
        'href="#s1"': 'href="education.html"',
        'href="#s2"': 'href="jobs.html"',
        'href="#s3"': 'href="agriculture.html"',
        'href="#s4"': 'href="roads.html"',
        'href="#s5"': 'href="health.html"',
        'href="#tourism"': 'href="tourism.html"',
        'href="#s7"': 'href="digital.html"',
        'href="#s8"': 'href="women-youth.html"',
        'href="#s9"': 'href="environment.html"',
    }
    for old, new in href_map.items():
        html = html.replace(old, new)

    INDEX.write_text(html, encoding='utf-8')

    # 5. Write the nine pages.
    for p in PAGES:
        page = (SHELL
                .replace('__TITLE_EN__', p['title_en'])
                .replace('__TITLE_NE__', p['title_ne'])
                .replace('__DESC_EN__', p['desc_en'])
                .replace('__DESC_NE__', p['desc_ne'])
                .replace('__FILE__', p['file'])
                .replace('__ID__', p['id'])
                .replace('__SECTION__', sections[p['id']]))
        (ROOT / p['file']).write_text(page, encoding='utf-8')
        print('wrote', p['file'])


if __name__ == '__main__':
    main()
