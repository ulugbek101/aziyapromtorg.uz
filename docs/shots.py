"""
Takes the README and guide screenshots from the local docker stack with Playwright.

Example:
    python docs/shots.py                 # writes docs/screenshots/*.png
    python docs/shots.py --guide         # also writes docs/guide/img/*.png used by the PDF guide
"""
import os
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get('SHOTS_BASE', 'http://localhost:8080')
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'screenshots'
GUIDE = ROOT / 'guide' / 'img'
DESKTOP = {'width': 1440, 'height': 900}
MOBILE = {'width': 390, 'height': 844, 'device_scale_factor': 2, 'is_mobile': True, 'has_touch': True}


def env_value(key):
    """Reads one value from the project .env file."""
    for line in (ROOT.parent / '.env').read_text(encoding='utf-8').splitlines():
        if line.startswith(key + '='):
            return line.split('=', 1)[1].strip().strip('"')
    raise KeyError(key)


def login(page, username, password):
    """Signs in through the site login form."""
    page.goto(f'{BASE}/ru/users/login/')
    page.fill('input[name=username]', username)
    page.fill('input[name=password]', password)
    page.click('form button')
    page.wait_for_load_state('networkidle')


def shot(page, url, name, folder=OUT, full=False, before=None, wait=800):
    """Opens a URL, runs `before(page)` and saves a screenshot."""
    if url:
        page.goto(f'{BASE}{url}')
        page.wait_for_load_state('networkidle')
    if before:
        before(page)
    time.sleep(wait / 1000)
    folder.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(folder / f'{name}.png'), full_page=full)
    print('saved', name)


def open_widget_and_chat(visitor, name='Иван Петров', text='Здравствуйте! Есть в наличии канат ГОСТ 3064-80?'):
    """Opens the chat widget, introduces the visitor and sends one message."""
    visitor.click('#chatOpenBtn')
    if visitor.is_visible('#chatNameForm'):
        visitor.fill('#chatNameInput', name)
        visitor.click('#chatNameForm button[type=submit]')
        visitor.wait_for_selector('#chatComposer', state='visible')
    visitor.fill('#chatInput', text)
    visitor.click('#chatSendBtn')
    time.sleep(1.5)


def clear_operator_desk(admin):
    """Closes every active and queued chat so the operator is free for the demo visitor."""
    time.sleep(1.5)
    for _ in range(20):
        if admin.query_selector('#chatActiveList button[data-token]'):
            admin.click('#chatActiveList button[data-token]')
            admin.wait_for_selector('#chatCloseBtn', state='visible', timeout=5000)
            admin.click('#chatCloseBtn')
        elif admin.query_selector('#chatQueueList button[data-token]'):
            admin.click('#chatQueueList button[data-token]')
            admin.wait_for_selector('#chatTakeBtn', state='visible', timeout=5000)
            admin.click('#chatTakeBtn')
            admin.wait_for_selector('#chatCloseBtn', state='visible', timeout=5000)
            admin.click('#chatCloseBtn')
        else:
            return
        time.sleep(0.8)


def operator_reply(admin, text='Добрый день! Да, канат ГОСТ 3064-80 есть в наличии, 1200 м.'):
    """Replies in the currently open operator chat."""
    admin.wait_for_selector('#chatPaneInput', state='visible', timeout=10000)
    admin.fill('#chatPaneInput', text)
    admin.click('#chatPaneComposer button[type=submit]')
    time.sleep(1.2)


def main(guide=False):
    username, password = env_value('DJANGO_SUPERUSER_USERNAME'), env_value('DJANGO_SUPERUSER_PASSWORD')
    with sync_playwright() as p:
        browser = p.chromium.launch()
        desktop = browser.new_context(viewport=DESKTOP, locale='ru-RU')
        mobile = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                                     is_mobile=True, has_touch=True, locale='ru-RU')
        page = desktop.new_page()
        mpage = mobile.new_page()

        pages = [
            ('/ru/', 'home'), ('/ru/categories/', 'categories'), ('/ru/category/kanaty/', 'category-products'),
            ('/ru/product/kanat-talevyj/', 'product'), ('/ru/services/', 'services'),
            ('/ru/reviews/', 'reviews'), ('/ru/faq/', 'faq'), ('/ru/contacts/', 'contacts'),
            ('/ru/dealers/', 'dealers'), ('/ru/users/login/', 'login'),
        ]
        for url, name in pages:
            shot(page, url, name)
        page.goto(f'{BASE}/ru/services/')
        first_service = page.get_attribute('a[href*="/service-detail/"]', 'href')
        shot(page, first_service.replace(BASE, ''), 'service-detail')
        page.goto(f'{BASE}/ru/dealers/')
        first_dealer = page.get_attribute('a[href*="/dealer-detail/"]', 'href')
        shot(page, first_dealer.replace(BASE, ''), 'dealer-detail')

        shot(mpage, '/ru/', 'home-mobile')
        shot(mpage, '/ru/product/kanat-talevyj/', 'product-mobile')
        shot(mpage, '/ru/', 'mobile-menu', before=lambda pg: pg.click('button[aria-controls=mobile-drawer]'))

        admin_ctx = browser.new_context(viewport=DESKTOP, locale='ru-RU')
        admin = admin_ctx.new_page()
        login(admin, username, password)
        admin.goto(f'{BASE}/ru/chat/chat-list/')
        admin.wait_for_selector('#chatConnText:has-text("На связи")', timeout=10000)
        clear_operator_desk(admin)

        page.goto(f'{BASE}/ru/')
        page.evaluate('() => localStorage.clear()')
        shot(page, '/ru/', 'chat-widget', before=open_widget_and_chat)
        operator_reply(admin)
        time.sleep(1)
        shot(page, None, 'chat-widget')
        shot(admin, None, 'chat-admin')

        madmin_ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                                         is_mobile=True, has_touch=True, locale='ru-RU')
        madmin = madmin_ctx.new_page()
        login(madmin, username, password)
        madmin.goto(f'{BASE}/ru/chat/chat-list/')
        madmin.wait_for_selector('#chatConnText:has-text("На связи")', timeout=10000)
        madmin.click('#chatActiveList button[data-token]')
        shot(madmin, None, 'chat-admin-mobile')

        mvisitor = mobile.new_page()
        mvisitor.goto(f'{BASE}/ru/')
        mvisitor.wait_for_load_state('networkidle')
        mvisitor.evaluate('() => localStorage.clear()')
        mvisitor.reload()
        mvisitor.wait_for_load_state('networkidle')
        shot(mvisitor, None, 'chat-widget-mobile',
             before=lambda pg: open_widget_and_chat(pg, 'Анна Сидорова', 'Здравствуйте, нужна консультация по шинам.'))

        shot(admin, '/ru/admin/', 'admin-dashboard')
        shot(admin, '/ru/admin/app_main/product/', 'admin-products')
        first_product = admin.get_attribute('#result_list a[href*="/change/"]', 'href')
        shot(admin, first_product.replace(BASE, ''), 'admin-product')

        if guide:
            guide_shots(page, mpage, admin, madmin, mvisitor)
        browser.close()


def guide_shots(page, mpage, admin, madmin, mvisitor):
    """Extra screenshots for the PDF guide."""
    shot(page, '/ru/', 'g-home', GUIDE, full=True)
    shot(mpage, '/ru/', 'g-home-mobile', GUIDE, full=True)
    shot(page, '/ru/categories/', 'g-categories', GUIDE)
    shot(page, '/ru/product/kanat-talevyj/', 'g-product', GUIDE, full=True)
    shot(page, '/ru/users/login/', 'g-login', GUIDE)
    shot(admin, '/ru/chat/chat-list/', 'g-chat-admin', GUIDE)
    shot(admin, '/ru/admin/', 'g-admin-dashboard', GUIDE, before=lambda pg: pg.click('button[x-on\\:click*="sidebar"]', timeout=3000) if pg.query_selector('button[x-on\\:click*="sidebar"]') else None)
    shot(admin, '/ru/admin/app_main/product/', 'g-admin-products', GUIDE)
    shot(admin, '/ru/admin/app_main/product/add/', 'g-admin-product-add', GUIDE, full=True)
    shot(admin, '/ru/admin/app_main/category/', 'g-admin-categories', GUIDE)
    shot(admin, '/ru/admin/app_main/service/', 'g-admin-services', GUIDE)
    shot(admin, '/ru/admin/app_main/company/', 'g-admin-companies', GUIDE)
    shot(admin, '/ru/admin/app_main/faq/', 'g-admin-faq', GUIDE)
    shot(admin, '/ru/admin/app_main/companyfeedback/', 'g-admin-reviews', GUIDE)
    shot(admin, '/ru/admin/app_users/customusermodel/', 'g-admin-users', GUIDE)
    shot(admin, '/ru/admin/app_users/customusermodel/add/', 'g-admin-user-add', GUIDE, full=True)
    shot(admin, '/ru/admin/app_chat/chatsession/', 'g-admin-chat-sessions', GUIDE)


if __name__ == '__main__':
    main(guide='--guide' in sys.argv)
