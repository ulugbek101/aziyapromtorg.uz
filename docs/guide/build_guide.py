"""
Builds the bilingual PDF guide: annotated screenshots from the local docker stack and PDFs rendered by Chromium.

Example:
    python docs/guide/build_guide.py shots   # docs/guide/dist/img/<lang>/*.png and shots.json
    python docs/guide/build_guide.py pdf     # docs/guide/dist/guide-ru.pdf and guide-uz.pdf
    python docs/guide/build_guide.py all

Credentials for the accounts table are read from the JSON file named by GUIDE_CREDENTIALS
({"admin": "...", "admin_1": "...", "admin_2": "..."}); without it the table shows placeholders.
"""
import datetime
import html
import json
import os
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from shots import BASE, clear_operator_desk, env_value, login  # noqa: E402
import content as C  # noqa: E402

DIST = HERE / 'dist'
IMG = DIST / 'img'
LANGS = ['ru', 'uz']
DESKTOP_VP = {'width': 1280, 'height': 800}
MOBILE_VP = {'width': 390, 'height': 844}
LOGO = (HERE.parent.parent / 'static-dev' / 'images' / 'logo.png').as_uri()

ACCOUNTS = {
    'superuser': lambda: (env_value('DJANGO_SUPERUSER_USERNAME'), env_value('DJANGO_SUPERUSER_PASSWORD')),
    'operator': lambda: ('operator', os.environ.get('GUIDE_OPERATOR_PASSWORD', 'operator-demo-2026')),
    'dealer': lambda: ('ENERGY', os.environ.get('GUIDE_DEALER_PASSWORD', 'dealer-demo-2026')),
}

CALLOUTS = {shot['img']: shot['callouts'] for page in C.PAGES for shot in page['shots']}


def log(*parts):
    """Prints a progress line."""
    print(*parts, flush=True)


class Shooter:
    """Takes screenshots and measures callout boxes for one language."""

    def __init__(self, browser, lang):
        self.browser = browser
        self.lang = lang
        self.result = {}
        self.contexts = {}

    def context(self, name, mobile=False, role=None):
        """Returns a cached browser context, logging in the role on first use."""
        if name in self.contexts:
            return self.contexts[name]
        if mobile:
            ctx = self.browser.new_context(viewport=MOBILE_VP, device_scale_factor=2, is_mobile=True,
                                           has_touch=True, locale=self.lang)
        else:
            ctx = self.browser.new_context(viewport=DESKTOP_VP, device_scale_factor=2, locale=self.lang)
        page = ctx.new_page()
        if role:
            username, password = ACCOUNTS[role]()
            login(page, username, password)
        self.contexts[name] = page
        return page

    def url(self, path):
        """Prefixes a site path with the base URL and language unless it already carries a language."""
        if path.startswith(f'/{self.lang}/'):
            return f'{BASE}{path}'
        return f'{BASE}/{self.lang}{path}'

    def goto(self, page, path):
        page.goto(self.url(path))
        page.wait_for_load_state('networkidle')

    def measure(self, page, img, origin=(0, 0), size=None):
        """Finds every callout element of `img` inside the viewport and returns its box in CSS pixels."""
        vp = page.viewport_size
        size = size or (vp['width'], vp['height'])
        boxes = []
        for callout in CALLOUTS[img]:
            box, found = None, False
            for sel in callout['sel'].replace('{lang}', self.lang).split(' || '):
                for loc in page.locator(f'{sel} >> visible=true').all()[:12]:
                    found = True
                    bb = loc.bounding_box()
                    if not bb or bb['width'] <= 0 or bb['height'] <= 0:
                        continue
                    x, y = bb['x'] - origin[0], bb['y'] - origin[1]
                    if x + bb['width'] <= 0 or y + bb['height'] <= 0 or x >= size[0] or y >= size[1]:
                        continue
                    box = bb
                    break
                if box:
                    break
            if box is None:
                log(f'  ! {img}: {"outside viewport" if found else "no element for"} {callout["sel"]}')
                continue
            x, y = box['x'] - origin[0], box['y'] - origin[1]
            w, h = box['width'], box['height']
            x2, y2 = min(x + w, size[0]), min(y + h, size[1])
            x, y = max(x, 0), max(y, 0)
            boxes.append({'x': round(x), 'y': round(y), 'w': round(x2 - x), 'h': round(y2 - y),
                          'text': callout['text'][self.lang]})
        return boxes

    def shot(self, page, img, scroll=None, clip=None, before=None, settle=0.7, height=None):
        """Scrolls, runs `before`, saves `img` and records its callout boxes; `height` enlarges the viewport."""
        original = page.viewport_size
        if height:
            page.set_viewport_size({'width': original['width'], 'height': height})
            time.sleep(0.3)
        try:
            self._shot(page, img, scroll, clip, before, settle)
        finally:
            if height:
                page.set_viewport_size(original)

    def _shot(self, page, img, scroll, clip, before, settle):
        if scroll:
            page.locator(scroll).first.evaluate('e => e.scrollIntoView({block: "center"})')
            time.sleep(0.4)
        if before:
            before(page)
        time.sleep(settle)
        folder = IMG / self.lang
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f'{img}.png'
        vp = page.viewport_size
        if clip:
            bb = page.locator(clip).first.bounding_box()
            pad = 8
            area = {'x': max(bb['x'] - pad, 0), 'y': max(bb['y'] - pad, 0),
                    'width': min(bb['width'] + 2 * pad, vp['width']), 'height': min(bb['height'] + 2 * pad, vp['height'])}
            page.screenshot(path=str(path), clip=area)
            boxes = self.measure(page, img, (area['x'], area['y']), (area['width'], area['height']))
            size = (area['width'], area['height'])
        else:
            page.screenshot(path=str(path))
            boxes = self.measure(page, img)
            size = (vp['width'], vp['height'])
        self.result[img] = {'file': f'img/{self.lang}/{img}.png', 'w': round(size[0]), 'h': round(size[1]),
                            'boxes': boxes}
        log(f'  {img}: {len(boxes)} callouts')

    def first_href(self, page, selector):
        """Returns the path of the first matching link."""
        href = page.get_attribute(selector, 'href')
        return href.replace(BASE, '') if href else None

    def run(self):
        """Takes every screenshot of the guide for this language."""
        self.visitor_pages()
        self.chat_scenario()
        self.operator_pages()
        self.dealer_pages()
        self.superuser_pages()
        for page in self.contexts.values():
            page.context.close()

    def visitor_pages(self):
        d = self.context('visitor')
        m = self.context('visitor-m', mobile=True)
        self.goto(d, '/users/login/')
        self.shot(d, 'login')
        self.goto(d, '/')
        self.shot(d, 'home-top')
        self.shot(d, 'home-products', scroll='#slider-wrapper')
        self.shot(d, 'home-contact', scroll='#contactForm')
        self.goto(d, '/faq/')
        self.shot(d, 'faq')
        self.goto(d, '/categories/')
        self.shot(d, 'categories')
        self.goto(d, '/category/stalnye-kanaty/')
        self.shot(d, 'category-products')
        product_url = '/product/kanat-talevyj/'
        self.goto(d, product_url)
        self.shot(d, 'product', height=1500)
        self.goto(d, '/services/')
        self.shot(d, 'services')
        self.goto(d, self.first_href(d, 'a[href*="/service-detail/"]'))
        self.shot(d, 'service-detail')
        self.goto(d, '/reviews/')
        self.shot(d, 'reviews')
        self.goto(d, '/contacts/')
        self.shot(d, 'contacts', height=1000)
        self.goto(d, '/requisites/')
        self.shot(d, 'requisites')
        self.goto(d, '/dealers/')
        self.shot(d, 'dealers', scroll='#dealers-heading')
        self.goto(d, self.first_href(d, 'a[href*="/dealer-detail/"]'))
        self.shot(d, 'dealer-detail')
        self.goto(m, '/')
        self.shot(m, 'home-mobile')
        self.shot(m, 'home-drawer', before=lambda pg: pg.click('#burger-btn'))
        self.goto(m, product_url)
        self.shot(m, 'product-mobile')
        self.shot(m, 'product-mobile-price', scroll='#main-block div.rounded-xl.bg-white.py-4.px-4')

    def chat_scenario(self):
        """Operator online, first visitor talks, second visitor waits in the queue."""
        op = self.context('operator', role='operator')
        self.goto(op, '/chat/chat-list/')
        op.wait_for_selector('#chatConnDot.bg-green-500, #chatConnState', timeout=10000)
        time.sleep(1.5)
        clear_operator_desk(op)

        v = self.context('visitor')
        self.goto(v, '/')
        v.evaluate('() => localStorage.clear()')
        v.reload()
        v.wait_for_load_state('networkidle')
        v.click('#chatOpenBtn')
        v.wait_for_selector('#chatNameForm', state='visible')
        time.sleep(1)
        self.shot(v, 'chat-name', clip='#chatPanel')
        v.fill('#chatNameInput', 'Иван Петров' if self.lang == 'ru' else 'Anvar Karimov')
        v.click('#chatNameForm button[type=submit]')
        v.wait_for_selector('#chatComposer', state='visible')
        v.fill('#chatInput', 'Здравствуйте! Есть в наличии канат ГОСТ 3064-80?' if self.lang == 'ru'
               else 'Assalomu alaykum! GOST 3064-80 arqoni bormi?')
        v.click('#chatSendBtn')
        op.wait_for_selector('#chatPaneInput', state='visible', timeout=15000)
        op.fill('#chatPaneInput', 'Добрый день! Да, канат ГОСТ 3064-80 есть в наличии, 1200 м.' if self.lang == 'ru'
                else 'Xayrli kun! Ha, GOST 3064-80 arqoni mavjud, 1200 m.')
        op.click('#chatPaneComposer button[type=submit]')
        time.sleep(1.5)
        self.shot(v, 'chat-conv', clip='#chatPanel')
        self.shot(op, 'operator-desk')

        v2 = self.context('visitor2')
        self.goto(v2, '/')
        v2.click('#chatOpenBtn')
        v2.wait_for_selector('#chatNameForm', state='visible')
        v2.fill('#chatNameInput', 'Анна Сидорова' if self.lang == 'ru' else 'Dilnoza Rashidova')
        v2.click('#chatNameForm button[type=submit]')
        v2.wait_for_selector('#chatComposer', state='visible')
        v2.fill('#chatInput', 'Здравствуйте, нужна консультация по шинам.' if self.lang == 'ru'
                else 'Assalomu alaykum, shinalar bo‘yicha maslahat kerak.')
        v2.click('#chatSendBtn')
        v2.wait_for_selector('#chatQueueNote', state='visible', timeout=10000)
        time.sleep(1)
        self.shot(v2, 'chat-queue', clip='#chatPanel')
        op.wait_for_selector('#chatQueueList button[data-token]', timeout=10000)
        op.click('#chatQueueList button[data-token]')
        op.wait_for_selector('#chatTakeBtn', state='visible', timeout=5000)
        time.sleep(0.8)
        self.shot(op, 'operator-queue')

        mv = self.context('visitor-m', mobile=True)
        self.goto(mv, '/')
        mv.evaluate('() => localStorage.clear()')
        mv.reload()
        mv.wait_for_load_state('networkidle')
        mv.click('#chatOpenBtn')
        mv.wait_for_selector('#chatNameForm', state='visible')
        mv.fill('#chatNameInput', 'Тимур' if self.lang == 'ru' else 'Timur')
        mv.click('#chatNameForm button[type=submit]')
        mv.wait_for_selector('#chatComposer', state='visible')
        mv.fill('#chatInput', 'Добрый день! Какие сроки доставки в Самарканд?' if self.lang == 'ru'
                else 'Xayrli kun! Samarqandga yetkazib berish muddati qancha?')
        mv.click('#chatSendBtn')
        time.sleep(1.5)
        self.shot(mv, 'chat-widget-mobile', clip='#chatPanel')

        mo = self.context('operator-m', mobile=True, role='operator')
        self.goto(mo, '/chat/chat-list/')
        mo.wait_for_selector('#chatActiveList button[data-token]', timeout=10000)
        time.sleep(1)
        self.shot(mo, 'operator-mobile-list')
        mo.click('#chatActiveList button[data-token]')
        time.sleep(0.8)
        self.shot(mo, 'operator-mobile-chat')
        mo.context.close()
        del self.contexts['operator-m']

    def operator_pages(self):
        op = self.context('operator', role='operator')
        self.goto(op, '/admin/')
        self.shot(op, 'operator-admin')
        self.goto(op, '/admin/app_main/companyfeedback/')
        self.shot(op, 'operator-reviews')
        op.context.close()
        del self.contexts['operator']

    def dealer_pages(self):
        d = self.context('dealer', role='dealer')
        self.goto(d, '/admin/')
        self.shot(d, 'dealer-dashboard')
        self.goto(d, '/admin/app_main/product/')
        self.shot(d, 'dealer-products')
        self.goto(d, '/admin/app_main/product/add/')
        self.shot(d, 'dealer-product-add')
        self.shot(d, 'dealer-product-add-bottom', scroll='#productphoto_set-group')
        self.goto(d, '/admin/app_main/company/')
        self.goto(d, self.first_href(d, '#result_list a[href*="/change/"]'))
        self.shot(d, 'dealer-company', height=1450)
        self.shot(d, 'dealer-company-mid', scroll='#id_work_start_time')
        self.shot(d, 'dealer-company-bottom', scroll='#certificates-group')
        self.goto(d, '/admin/app_main/service/')
        self.shot(d, 'dealer-services')
        self.goto(d, '/admin/app_main/companyfeedback/')
        self.shot(d, 'dealer-reviews')
        d.context.close()
        del self.contexts['dealer']

    def superuser_pages(self):
        s = self.context('superuser', role='superuser')
        self.goto(s, '/admin/')
        self.shot(s, 'su-dashboard', height=1100)
        self.goto(s, '/admin/app_users/customusermodel/')
        self.shot(s, 'su-users')
        operator_link = s.locator('#result_list a', has_text='operator').first.get_attribute('href')
        self.goto(s, '/admin/app_users/customusermodel/add/')
        self.shot(s, 'su-user-add')
        self.goto(s, operator_link.replace(BASE, ''))
        self.shot(s, 'su-user-change', scroll='#id_is_staff')
        self.goto(s, '/admin/app_main/company/')
        self.shot(s, 'su-companies')
        main_link = s.locator('#result_list a', has_text='AZIYA').first.get_attribute('href')
        self.goto(s, main_link.replace(BASE, ''))
        self.shot(s, 'su-company-main', scroll='#id_is_main_company')
        self.goto(s, '/admin/app_main/product/add/')
        self.shot(s, 'su-product-add')
        self.goto(s, '/admin/app_main/deliverytype/')
        self.shot(s, 'su-delivery')
        self.goto(s, '/admin/app_chat/chatsession/')
        self.shot(s, 'su-chat-sessions')
        self.goto(s, '/admin/app_chat/chatmessage/')
        self.shot(s, 'su-chat-messages')
        s.context.close()
        del self.contexts['superuser']


def take_shots():
    """Runs the shooter for every language and writes shots.json."""
    DIST.mkdir(parents=True, exist_ok=True)
    data = {}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for lang in LANGS:
            log(f'== {lang}')
            shooter = Shooter(browser, lang)
            shooter.run()
            data[lang] = shooter.result
        browser.close()
    (DIST / 'shots.json').write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')


def esc(text):
    return html.escape(text, quote=True)


def svg_overlay(shot):
    """Draws numbered red frames with arrows over a screenshot."""
    w, h = shot['w'], shot['h']
    scale = max(w / 1280, 0.6)
    stroke = 3 * scale
    r = 15 * scale
    parts = [f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">',
             '<defs><marker id="ah" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">'
             '<path d="M0,0 L6,3 L0,6 z" fill="#dc2626"/></marker></defs>']
    for i, b in enumerate(shot['boxes'], 1):
        pad = 4 * scale
        x, y, bw, bh = b['x'] - pad, b['y'] - pad, b['w'] + 2 * pad, b['h'] + 2 * pad
        parts.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{bw:.0f}" height="{bh:.0f}" rx="{6 * scale:.0f}" '
                     f'fill="rgba(220,38,38,0.08)" stroke="#dc2626" stroke-width="{stroke:.1f}"/>')
        cx = x + bw + r * 1.6
        cy = y - r * 0.4
        if cx + r > w:
            cx = x - r * 1.6
        if cx - r < 0:
            cx = min(x + bw - r, w - r)
            cy = y - r * 1.4
        if cy - r < 0:
            cy = y + bh + r * 1.4 if y + bh + 2 * r < h else y + r
        tx = min(max(cx, x), x + bw)
        ty = min(max(cy, y), y + bh)
        parts.append(f'<line x1="{cx:.0f}" y1="{cy:.0f}" x2="{tx:.0f}" y2="{ty:.0f}" stroke="#dc2626" '
                     f'stroke-width="{stroke:.1f}" marker-end="url(#ah)"/>')
        parts.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="#dc2626" stroke="#fff" '
                     f'stroke-width="{stroke * 0.7:.1f}"/>')
        parts.append(f'<text x="{cx:.0f}" y="{cy + r * 0.38:.0f}" text-anchor="middle" font-size="{r * 1.15:.0f}" '
                     f'font-weight="700" font-family="Tektur, Inter, sans-serif" fill="#fff">{i}</text>')
    parts.append('</svg>')
    return ''.join(parts)


def figure_html(img, shot_meta, callouts, lang, mobile):
    """One screenshot with its overlay and numbered legend."""
    legend = ''.join(f'<li><span class="n">{i}</span>{esc(b["text"])}</li>' for i, b in enumerate(shot_meta['boxes'], 1))
    cls = 'mobile' if mobile else 'desktop'
    return (f'<figure class="shot {cls}"><div class="frame" style="aspect-ratio: {shot_meta["w"]} / {shot_meta["h"]}">'
            f'<img src="{shot_meta["file"]}" alt=""/>{svg_overlay(shot_meta)}</div>'
            f'<figcaption><ol class="legend">{legend}</ol></figcaption></figure>')


def role_chip(role, lang):
    info = C.ROLES[role]
    return f'<span class="chip" style="background:{info["color"]}">{esc(info["name"][lang])}</span>'


def marker(key):
    return f'<span class="marker">[[pg:{key}]]</span>'


def render(lang, shots, creds, toc_pages):
    """Builds the full HTML document for one language."""
    L = lambda d: d[lang]  # noqa: E731
    today = datetime.date.today()
    months_ru = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября',
                 'ноября', 'декабря']
    months_uz = ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr',
                 'dekabr']
    date_str = (f'{today.day} {months_ru[today.month - 1]} {today.year}' if lang == 'ru'
                else f'{today.year}-yil {today.day}-{months_uz[today.month - 1]}')
    out = []
    numbered = {}
    for si, section in enumerate(C.SECTIONS, 1):
        numbered[section['key']] = si
    pages_by_section = {}
    for page in C.PAGES:
        pages_by_section.setdefault(page['section'], []).append(page)

    def pg_num(key):
        return toc_pages.get(key, '…') if toc_pages else '…'

    out.append(f'''<section class="cover">
      <img class="logo" src="{LOGO}" alt=""/>
      <div class="brand">AZIYA PROM TORG</div>
      <h1>{esc(L(C.UI['title']))}</h1>
      <p class="sub">{esc(L(C.UI['subtitle']))}</p>
      <p class="site">{C.SITE}</p>
      <p class="date">{esc(L(C.UI['version']))} {date_str}</p>
    </section>''')

    toc_items = []
    for section in C.SECTIONS:
        si = numbered[section['key']]
        toc_items.append(f'<li class="l1"><span class="t">{si}. {esc(L(section["title"]))}</span>'
                         f'<span class="dots"></span><span class="p">{pg_num(section["key"])}</span></li>')
        for pi, page in enumerate(pages_by_section.get(section['key'], []), 1):
            toc_items.append(f'<li class="l2"><span class="t">{si}.{pi} {esc(L(page["title"]))}</span>'
                             f'<span class="dots"></span><span class="p">{pg_num(page["key"])}</span></li>')
    out.append(f'<section class="page toc"><h2>{esc(L(C.UI["toc"]))}</h2><ul>{"".join(toc_items)}</ul></section>')

    for section in C.SECTIONS:
        si = numbered[section['key']]
        role = section['role']
        color = C.ROLES[role]['color']
        head = (f'<div class="band" style="border-color:{color}"><div class="band-left">'
                f'<span class="sec">{esc(L(C.UI["section"]))} {si}</span>{role_chip(role, lang)}</div>'
                f'<span class="band-title">{esc(L(section["title"]))}</span></div>')
        kind = section.get('kind')
        if kind == 'intro':
            how = ''.join(f'<li>{esc(L(x))}</li>' for x in C.INTRO['how'])
            addr = ''.join(f'<tr><td>{esc(L(n))}</td><td><a href="{u}">{u}</a></td></tr>' for n, u in C.INTRO['addresses'])
            out.append(f'''<section class="page">{head}{marker(section['key'])}
              <h2 class="sec-title">{si}. {esc(L(section['title']))}</h2>
              <p class="lead">{esc(L(C.INTRO['about']))}</p>
              <h3>{esc(L(C.UI['how_to_read']))}</h3><ul class="bullets">{how}</ul>
              <h3>{esc(L(C.UI['addresses']))}</h3><table class="plain">{addr}</table>
              <p>{esc(L(C.INTRO['languages']))}</p>
              <h3>{esc(L(C.UI['roles_title']))}</h3>
              <div class="roles">{''.join(f'<div class="role-card" style="border-color:{C.ROLES[r]["color"]}">'
                                           f'<div class="role-head">{role_chip(r, lang)}</div><p>{esc(L(C.ROLE_DESCRIPTIONS[r]))}</p></div>'
                                           for r in ('visitor', 'operator', 'dealer', 'superuser'))}</div>
            </section>''')
        elif kind == 'accounts':
            rows = ''.join(
                f'<tr><td><code>{a["username"]}</code></td><td><code>{esc(creds.get(a["username"], "—"))}</code></td>'
                f'<td>{role_chip(a["role"], lang)}</td><td>{esc(L(a["note"]))}</td></tr>' for a in C.ACCOUNTS)
            labels = {'yes': ('yes', L(C.UI['yes'])), 'no': ('no', L(C.UI['no'])), 'own': ('own', L(C.UI['own'])),
                      'readonly': ('own', L(C.UI['readonly']))}
            matrix = ''.join(
                f'<tr><td>{esc(L(row[0]))}</td>' + ''.join(
                    f'<td class="{labels[v][0]}">{esc(labels[v][1])}</td>' for v in row[1:]) + '</tr>'
                for row in C.ACCESS_MATRIX)
            heads = ''.join(f'<th>{esc(L(C.ROLES[r]["name"]))}</th>' for r in ('visitor', 'operator', 'dealer', 'superuser'))
            out.append(f'''<section class="page">{head}{marker(section['key'])}
              <h2 class="sec-title">{si}. {esc(L(section['title']))}</h2>
              <h3>{esc(L(C.UI['accounts_title']))}</h3>
              <table class="grid accounts"><tr><th>{esc(L(C.UI['login']))}</th><th>{esc(L(C.UI['password']))}</th>
              <th>{esc(L(C.UI['role']))}</th><th>{esc(L(C.UI['access']))}</th></tr>{rows}</table>
              <p class="note"><b>{esc(L(C.UI['note']))}.</b> {esc(L(C.ACCOUNTS_NOTE))}</p>
              <h3>{esc(L(C.UI['matrix_title']))}</h3>
              <table class="grid matrix"><tr><th>{esc(L(C.UI['feature']))}</th>{heads}</tr>{matrix}</table>
            </section>''')
        elif kind == 'tips':
            items = ''.join(f'<div class="tip"><h3>{esc(L(q))}</h3><p>{esc(L(a))}</p></div>' for q, a in C.TIPS)
            out.append(f'<section class="page">{head}{marker(section["key"])}'
                       f'<h2 class="sec-title">{si}. {esc(L(section["title"]))}</h2>{items}</section>')
        else:
            out.append(f'''<section class="page sec-cover">{head}{marker(section['key'])}
              <div class="sec-cover-body" style="border-color:{color}">
                <div class="sec-num" style="color:{color}">{si}</div>
                <h2>{esc(L(section['title']))}</h2>{role_chip(role, lang)}
                <p class="lead">{esc(L(section['intro']))}</p>
                <ul class="sec-list">{''.join(f'<li>{si}.{pi} {esc(L(p["title"]))}</li>' for pi, p in enumerate(pages_by_section[section['key']], 1))}</ul>
              </div></section>''')
        for pi, page in enumerate(pages_by_section.get(section['key'], []), 1):
            figs = []
            mobile = all(shots.get(s['img'], {}).get('w', 1280) < 700 for s in page['shots'])
            for s in page['shots']:
                meta = shots.get(s['img'])
                if not meta:
                    log(f'  ! {lang}: no screenshot {s["img"]}')
                    continue
                figs.append(figure_html(s['img'], meta, s['callouts'], lang, meta['w'] < 700))
            layout = 'row' if (mobile and len(figs) > 1) or any(
                shots.get(s['img'], {}).get('w', 1280) < 700 and shots.get(s['img'], {}).get('h', 0) > 500
                for s in page['shots']) and len(figs) > 1 else 'stack'
            where = page['where'].replace('/ru/', f'/{lang}/')
            out.append(f'''<section class="page">{head}{marker(page['key'])}
              <h2 class="pg-title">{si}.{pi} {esc(L(page['title']))}</h2>
              <p class="where"><b>{esc(L(C.UI['where']))}:</b> <code>{esc(where)}</code></p>
              <p class="lead">{esc(L(page['intro']))}</p>
              <div class="shots {layout} n{len(figs)}">{''.join(figs)}</div>
            </section>''')

    css = CSS
    return f'''<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>{esc(L(C.UI['title']))}</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Tektur:wght@500;700&display=swap" rel="stylesheet">
    <style>{css}</style></head><body>{''.join(out)}</body></html>'''


CSS = '''
* { box-sizing: border-box; }
body { font-family: Inter, Arial, sans-serif; color: #111827; font-size: 10.5pt; line-height: 1.45; margin: 0; }
h1, h2, h3, .brand, .chip, .n, .sec-num { font-family: Tektur, Inter, sans-serif; }
code { font-family: Consolas, 'Courier New', monospace; font-size: 95%; background: #f3f4f6; padding: 1px 5px; border-radius: 4px; }
a { color: #dc2626; text-decoration: none; }
.page { break-before: page; }
.cover { height: 265mm; display: flex; flex-direction: column; justify-content: center; align-items: flex-start; padding: 0 10mm;
  border-left: 10px solid #dc2626; }
.cover .logo { width: 34mm; height: 34mm; border-radius: 50%; border: 1px solid #e5e7eb; object-fit: contain; background: #fff; margin-bottom: 10mm; }
.cover .brand { font-size: 16pt; letter-spacing: .08em; color: #6b7280; font-weight: 700; }
.cover h1 { font-size: 34pt; line-height: 1.1; margin: 6mm 0 4mm; }
.cover .sub { font-size: 14pt; color: #374151; margin: 0 0 14mm; }
.cover .site { font-size: 13pt; color: #dc2626; font-weight: 600; margin: 0; }
.cover .date { color: #6b7280; margin-top: 2mm; }
.toc h2 { font-size: 22pt; margin: 0 0 6mm; }
.toc ul { list-style: none; padding: 0; margin: 0; }
.toc li { display: flex; align-items: baseline; gap: 2mm; padding: 1.2mm 0; }
.toc li.l1 { font-weight: 700; font-size: 12pt; margin-top: 3mm; }
.toc li.l2 { padding-left: 7mm; color: #374151; }
.toc .dots { flex: 1; border-bottom: 1px dotted #9ca3af; transform: translateY(-3px); }
.toc .p { min-width: 8mm; text-align: right; }
.band { display: flex; justify-content: space-between; align-items: center; border-top: 4px solid; padding: 2mm 0 2.5mm; margin-bottom: 4mm;
  border-bottom: 1px solid #e5e7eb; }
.band-left { display: flex; align-items: center; gap: 3mm; }
.band .sec { font-size: 9pt; text-transform: uppercase; letter-spacing: .08em; color: #6b7280; font-weight: 600; }
.band-title { font-size: 9.5pt; color: #6b7280; }
.chip { display: inline-block; color: #fff; font-size: 8.5pt; font-weight: 700; padding: 1mm 3mm; border-radius: 999px; letter-spacing: .02em; }
.sec-title { font-size: 22pt; margin: 2mm 0 4mm; }
.pg-title { font-size: 17pt; margin: 1mm 0 2mm; }
.lead { font-size: 10.5pt; color: #374151; margin: 0 0 3mm; }
.where { margin: 0 0 2mm; color: #374151; }
h3 { font-size: 12.5pt; margin: 5mm 0 2mm; }
.bullets { margin: 0; padding-left: 5mm; }
.bullets li { margin-bottom: 1mm; }
.demo { display: flex; align-items: center; gap: 5mm; margin: 3mm 0; }
.demo-box { position: relative; width: 36mm; height: 12mm; border: 2.5px solid #dc2626; border-radius: 6px; background: rgba(220,38,38,.08); }
.demo-num { position: absolute; right: -6mm; top: -5mm; width: 9mm; height: 9mm; border-radius: 50%; background: #dc2626; color: #fff;
  display: flex; align-items: center; justify-content: center; font-weight: 700; border: 2px solid #fff; }
.demo p { margin: 0; color: #374151; }
table.plain td { padding: 1mm 4mm 1mm 0; vertical-align: top; }
.roles { display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; }
.role-card { border-left: 4px solid; padding: 2mm 3mm; background: #f9fafb; border-radius: 0 6px 6px 0; }
.role-card p { margin: 1.5mm 0 0; font-size: 9pt; line-height: 1.35; color: #374151; }
table.grid { width: 100%; border-collapse: collapse; margin: 2mm 0; font-size: 9pt; }
table.grid th, table.grid td { border: 1px solid #e5e7eb; padding: 1.3mm 2.2mm; text-align: left; vertical-align: top; }
table.grid th { background: #111827; color: #fff; font-weight: 600; }
table.accounts code { font-size: 11pt; background: #fef2f2; color: #991b1b; }
table.matrix td.yes { background: #ecfdf5; color: #065f46; font-weight: 600; }
table.matrix td.no { background: #fef2f2; color: #991b1b; }
table.matrix td.own { background: #fffbeb; color: #92400e; font-weight: 600; }
.note { background: #fffbeb; border-left: 4px solid #d97706; padding: 2mm 3mm; border-radius: 0 6px 6px 0; }
.sec-cover-body { margin-top: 30mm; border-left: 6px solid; padding-left: 8mm; }
.sec-num { font-size: 60pt; font-weight: 700; line-height: 1; }
.sec-cover-body h2 { font-size: 28pt; margin: 2mm 0 3mm; }
.sec-cover-body .lead { margin-top: 5mm; font-size: 12pt; }
.sec-list { margin: 6mm 0 0; padding-left: 5mm; color: #374151; font-size: 11pt; }
.sec-list li { margin-bottom: 1.2mm; }
.shots.stack figure { margin: 0 0 4mm; }
.shots.row { display: flex; gap: 6mm; align-items: flex-start; }
.shots.row figure { flex: 1; margin: 0; min-width: 0; }
.frame { position: relative; width: 100%; border: 1px solid #d1d5db; border-radius: 6px; overflow: hidden; box-shadow: 0 2px 6px rgba(0,0,0,.08); }
.frame img { display: block; width: 100%; height: 100%; }
.frame svg { position: absolute; inset: 0; width: 100%; height: 100%; }
.shots.stack .desktop .frame { max-height: 108mm; margin: 0 auto; }
.shots.stack.n2 .desktop .frame { max-height: 84mm; }
.shots.stack.n3 .desktop .frame { max-height: 60mm; }
.shots.stack.n3 .legend { columns: 3; }
.shots.stack .mobile .frame { max-height: 130mm; width: auto; margin: 0 auto; }
.shots.row .mobile .frame { max-height: 150mm; width: auto; margin: 0 auto; }
.shots.row .desktop .frame { max-height: 120mm; }
figure.shot { break-inside: avoid; }
.roles { break-inside: avoid; }
.demo { break-inside: avoid; }
figcaption { margin-top: 2mm; }
.legend { list-style: none; padding: 0; margin: 0; columns: 2; column-gap: 6mm; font-size: 9.5pt; }
.shots.row .legend { columns: 1; }
.legend li { break-inside: avoid; display: flex; gap: 2mm; margin-bottom: 1.2mm; align-items: flex-start; }
.n { flex: none; width: 5.5mm; height: 5.5mm; border-radius: 50%; background: #dc2626; color: #fff; font-size: 8pt; font-weight: 700;
  display: inline-flex; align-items: center; justify-content: center; margin-top: .3mm; }
.tip { border-left: 4px solid #e5e7eb; padding: 1mm 4mm; margin-bottom: 4mm; }
.tip h3 { margin: 0 0 1mm; font-size: 12pt; }
.tip p { margin: 0; color: #374151; }
.marker { font-size: 1px; color: #fff; position: absolute; }
'''


def build_pdfs():
    """Renders both PDFs with a two-pass table of contents."""
    shots = json.loads((DIST / 'shots.json').read_text(encoding='utf-8'))
    creds_path = os.environ.get('GUIDE_CREDENTIALS', '')
    creds = json.loads(Path(creds_path).read_text(encoding='utf-8')) if creds_path and Path(creds_path).exists() else {}
    if not creds:
        log('! credentials file not found, passwords will be placeholders')
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        for lang in LANGS:
            footer = (f'<div style="font-family: Arial, sans-serif; font-size: 8pt; color: #6b7280; width: 100%; padding: 0 14mm; '
                      f'display: flex; justify-content: space-between;"><span>{esc(C.UI["footer"][lang])}</span>'
                      f'<span>{esc(C.UI["page"][lang])} <span class="pageNumber"></span></span></div>')
            toc_pages = None
            for attempt in range(2):
                html_path = DIST / f'guide-{lang}.html'
                html_path.write_text(render(lang, shots[lang], creds, toc_pages), encoding='utf-8')
                page.goto(html_path.as_uri())
                page.wait_for_load_state('networkidle')
                page.evaluate('document.fonts.ready')
                time.sleep(0.5)
                pdf_path = DIST / f'guide-{lang}.pdf'
                page.pdf(path=str(pdf_path), format='A4', print_background=True, display_header_footer=True,
                         header_template='<span></span>', footer_template=footer,
                         margin={'top': '12mm', 'bottom': '16mm', 'left': '14mm', 'right': '14mm'})
                reader = PdfReader(str(pdf_path))
                toc_pages = {}
                for number, pdf_page in enumerate(reader.pages, 1):
                    text = pdf_page.extract_text() or ''
                    start = 0
                    while True:
                        i = text.find('[[pg:', start)
                        if i < 0:
                            break
                        j = text.find(']]', i)
                        toc_pages.setdefault(text[i + 5:j], number)
                        start = j
                log(f'{lang}: {len(reader.pages)} pages, {len(toc_pages)} markers (pass {attempt + 1})')
        browser.close()


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if mode in ('shots', 'all'):
        take_shots()
    if mode in ('pdf', 'all'):
        build_pdfs()
