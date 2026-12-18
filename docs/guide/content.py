"""
Texts of the client guide in Russian and Uzbek: sections, pages, callout labels, role descriptions.

Every user-facing string is a dict {'ru': ..., 'uz': ...} built with `t()`. Callout selectors are Playwright
selectors; `{lang}` is replaced with the language code and ' || ' separates fallbacks tried in order.

Example:
    >>> t('Главная', 'Bosh sahifa')['uz']
    'Bosh sahifa'
"""


def t(ru, uz):
    """Builds a bilingual string."""
    return {'ru': ru, 'uz': uz}


def c(sel, ru, uz):
    """Builds a callout: selector plus bilingual label."""
    return {'sel': sel, 'text': t(ru, uz)}


SITE = 'https://aziyapromtorg.uz'

UI = {
    'title': t('Руководство пользователя сайта', 'Sayt foydalanuvchi qo‘llanmasi'),
    'subtitle': t('Сайт, онлайн-чат с клиентами и панель управления',
                  'Sayt, mijozlar bilan onlayn chat va boshqaruv paneli'),
    'version': t('Версия от', 'Versiya sanasi'),
    'toc': t('Содержание', 'Mundarija'),
    'page': t('стр.', 'bet'),
    'role': t('Роль', 'Rol'),
    'where': t('Где находится', 'Qayerda joylashgan'),
    'legend': t('Что отмечено на снимке', 'Rasmda nima belgilangan'),
    'note': t('Обратите внимание', 'E’tibor bering'),
    'section': t('Раздел', 'Bo‘lim'),
    'footer': t('AZIYA PROM TORG · Руководство пользователя', 'AZIYA PROM TORG · Foydalanuvchi qo‘llanmasi'),
    'login': t('Логин', 'Login'),
    'password': t('Пароль', 'Parol'),
    'access': t('Доступ', 'Ruxsat'),
    'feature': t('Возможность', 'Imkoniyat'),
    'yes': t('да', 'ha'),
    'no': t('нет', 'yo‘q'),
    'own': t('своя компания', 'o‘z kompaniyasi'),
    'readonly': t('только просмотр', 'faqat ko‘rish'),
    'how_to_read': t('Как читать это руководство', 'Qo‘llanmani qanday o‘qish kerak'),
    'addresses': t('Адреса', 'Manzillar'),
    'roles_title': t('Роли на сайте', 'Saytdagi rollar'),
    'accounts_title': t('Учётные записи', 'Hisob yozuvlari'),
    'matrix_title': t('Кто что может', 'Kim nima qila oladi'),
}

ROLES = {
    'all': {'name': t('Все роли', 'Barcha rollar'), 'color': '#374151'},
    'visitor': {'name': t('Посетитель', 'Tashrif buyuruvchi'), 'color': '#2563eb'},
    'operator': {'name': t('Оператор чата', 'Chat operatori'), 'color': '#16a34a'},
    'dealer': {'name': t('Дилер', 'Diler'), 'color': '#d97706'},
    'superuser': {'name': t('Суперпользователь', 'Superfoydalanuvchi'), 'color': '#dc2626'},
}

ROLE_DESCRIPTIONS = {
    'visitor': t(
        'Любой человек, открывший сайт. Смотрит каталог, услуги, отзывы, контакты и реквизиты, оставляет заявку '
        'через форму на главной, пишет в онлайн-чат и отправляет отзыв о компании. Вход на сайт не нужен.',
        'Saytni ochgan har qanday odam. Katalog, xizmatlar, fikrlar, aloqa va rekvizitlarni ko‘radi, bosh sahifadagi '
        'forma orqali ariza qoldiradi, onlayn chatga yozadi va '
        'kompaniya haqida fikr yuboradi. Tizimga kirish shart emas.'),
    'operator': t(
        'Сотрудник компании, который отвечает клиентам в онлайн-чате. Видит очередь обращений, берёт их в работу, '
        'завершает диалоги. В панели управления может смотреть каталог и проверять отзывы перед публикацией, '
        'но не добавляет и не удаляет товары. Не видит пользователей и историю чатов в панели.',
        'Onlayn chatda mijozlarga javob beradigan kompaniya xodimi. Murojaatlar navbatini ko‘radi, ularni ishga oladi, '
        'suhbatlarni yakunlaydi. Boshqaruv panelida katalogni ko‘rishi va fikrlarni e’lon qilishdan oldin tekshirishi '
        'mumkin, lekin mahsulot qo‘sha olmaydi va o‘chira '
        'olmaydi. Foydalanuvchilarni va chat tarixini panelda ko‘rmaydi.'),
    'dealer': t(
        'Партнёр-дилер со своей компанией на сайте. В панели управления ведёт только записи своей компании: '
        'товары, категории, услуги, вопросы-ответы, отзывы, данные компании и сертификаты. Чужие компании, '
        'пользователей, типы доставки и чат не видит.',
        'Saytda o‘z kompaniyasiga ega hamkor-diler. Boshqaruv panelida faqat o‘z kompaniyasining yozuvlarini yuritadi: '
        'mahsulotlar, kategoriyalar, xizmatlar, savol-javoblar, fikrlar, kompaniya ma’lumotlari va sertifikatlar. '
        'Boshqa kompaniyalarni, foydalanuvchilarni, yetkazib berish turlarini va chatni ko‘rmaydi.'),
    'superuser': t(
        'Владелец сайта. Полный доступ: все компании и товары, типы доставки, пользователи и их права, '
        'история чатов, страница оператора. Отмечает основную компанию, чьи данные показываются на сайте.',
        'Sayt egasi. To‘liq ruxsat: barcha kompaniyalar va mahsulotlar, yetkazib berish turlari, foydalanuvchilar va '
        'ularning huquqlari, chat tarixi, operator sahifasi. Saytda ko‘rsatiladigan asosiy kompaniyani belgilaydi.'),
}

ACCOUNTS = [
    {'username': 'admin', 'role': 'superuser',
     'note': t('Полный доступ. Также владелец основной компании AZIYA PROM TORG.',
               'To‘liq ruxsat. Shuningdek, AZIYA PROM TORG asosiy kompaniyasining egasi.')},
    {'username': 'admin_1', 'role': 'operator',
     'note': t('Оператор чата, проверка отзывов, просмотр каталога.',
               'Chat operatori, fikrlarni tekshirish, katalogni ko‘rish.')},
    {'username': 'admin_2', 'role': 'operator',
     'note': t('Оператор чата, проверка отзывов, просмотр каталога.',
               'Chat operatori, fikrlarni tekshirish, katalogni ko‘rish.')},
]

ACCESS_MATRIX = [
    (t('Просмотр сайта: каталог, услуги, отзывы, контакты', 'Saytni ko‘rish: katalog, xizmatlar, fikrlar, aloqa'),
     'yes', 'yes', 'yes', 'yes'),
    (t('Заявка с главной страницы, отзыв о компании, онлайн-чат',
       'Bosh sahifadan ariza, kompaniya haqida fikr, onlayn chat'),
     'yes', 'yes', 'yes', 'yes'),
    (t('Страница оператора: ответы клиентам в чате', 'Operator sahifasi: chatda mijozlarga javob'),
     'no', 'yes', 'no', 'yes'),
    (t('Проверка отзывов перед публикацией', 'Fikrlarni e’lon qilishdan oldin tekshirish'),
     'no', 'yes', 'own', 'yes'),
    (t('Просмотр каталога в панели управления', 'Boshqaruv panelida katalogni ko‘rish'),
     'no', 'readonly', 'own', 'yes'),
    (t('Добавление и изменение товаров, категорий, услуг, FAQ',
       'Mahsulot, kategoriya, xizmat, FAQ qo‘shish va o‘zgartirish'),
     'no', 'no', 'own', 'yes'),
    (t('Данные компании: логотип, контакты, часы работы, сертификаты',
       'Kompaniya ma’lumotlari: logotip, aloqa, ish vaqti, sertifikatlar'),
     'no', 'no', 'own', 'yes'),
    (t('Типы доставки', 'Yetkazib berish turlari'), 'no', 'no', 'no', 'yes'),
    (t('Пользователи и их права', 'Foydalanuvchilar va ularning huquqlari'), 'no', 'no', 'no', 'yes'),
    (t('История чатов: сессии и сообщения в панели', 'Chat tarixi: paneldagi seanslar va xabarlar'),
     'no', 'no', 'no', 'yes'),
    (t('Отметка «Основная компания»', '«Asosiy kompaniya» belgisi'), 'no', 'no', 'no', 'yes'),
]

INTRO = {
    'about': t(
        'Это руководство описывает сайт AZIYA PROM TORG: публичные страницы, онлайн-чат с клиентами и панель '
        'управления. Оно разбито по ролям — посетитель, оператор чата, дилер и суперпользователь. Каждая '
        'страница руководства посвящена одному экрану сайта.',
        'Ushbu qo‘llanma AZIYA PROM TORG saytini tasvirlaydi: ochiq sahifalar, mijozlar bilan onlayn chat va boshqaruv '
        'paneli. U rollar bo‘yicha bo‘lingan — tashrif buyuruvchi, chat operatori, diler va superfoydalanuvchi. '
        'Qo‘llanmaning har bir sahifasi saytning bitta ekraniga bag‘ishlangan.'),
    'how': [
        t('Цветная полоса сверху страницы показывает раздел и роль, о которой идёт речь.',
          'Sahifa tepasidagi rangli chiziq bo‘lim va gap ketayotgan rolni ko‘rsatadi.'),
        t('Красные рамки с номерами выделяют элементы на снимке экрана, а список под снимком объясняет каждый номер.',
          'Raqamli qizil ramkalar ekran rasmidagi elementlarni ajratib ko‘rsatadi, rasm ostidagi ro‘yxat har bir '
          'raqamni tushuntiradi.'),
        t('Строка «Где находится» даёт адрес страницы: добавьте его после адреса сайта.',
          '«Qayerda joylashgan» qatori sahifa manzilini beradi: uni sayt manzilidan keyin qo‘shing.'),
        t('Снимки сделаны на тестовых данных, поэтому товары и имена на них могут отличаться от реальных.',
          'Rasmlar sinov ma’lumotlarida olingan, shuning uchun ulardagi mahsulot va ismlar haqiqiysidan farq qilishi '
          'mumkin.'),
    ],
    'addresses': [
        (t('Сайт', 'Sayt'), SITE),
        (t('Вход для сотрудников и дилеров', 'Xodimlar va dilerlar uchun kirish'), SITE + '/ru/users/login/'),
        (t('Панель управления', 'Boshqaruv paneli'), SITE + '/ru/admin/'),
        (t('Страница оператора чата', 'Chat operatori sahifasi'), SITE + '/ru/chat/chat-list/'),
    ],
    'languages': t(
        'Сайт работает на русском, узбекском и английском: язык переключается в шапке (RU / UZ / EN), '
        'адрес страницы начинается с кода языка, например /uz/.',
        'Sayt rus, o‘zbek va ingliz tillarida ishlaydi: til sarlavhada almashtiriladi (RU / UZ / EN), '
        'sahifa manzili til kodi bilan boshlanadi, masalan /uz/.'),
}

ACCOUNTS_NOTE = t(
    'Пароли выданы один раз для передачи клиенту. Рекомендуем сменить их после первого входа '
    '(суперпользователь делает это в разделе «Пользователи») и не пересылать документ посторонним.',
    'Parollar mijozga topshirish uchun bir marta berilgan. Birinchi kirishdan keyin ularni almashtirishni '
    '(superfoydalanuvchi buni «Foydalanuvchilar» bo‘limida qiladi) va hujjatni begonalarga yubormaslikni tavsiya '
    'qilamiz.')

SECTIONS = [
    {'key': 'intro', 'title': t('Введение', 'Kirish'), 'role': 'all', 'kind': 'intro'},
    {'key': 'accounts', 'title': t('Учётные записи и роли', 'Hisob yozuvlari va rollar'), 'role': 'all',
     'kind': 'accounts'},
    {'key': 'visitor', 'title': t('Сайт глазами посетителя', 'Sayt tashrif buyuruvchi nazarida'), 'role': 'visitor',
     'intro': t('Публичная часть сайта: что видит клиент и какие действия ему доступны без входа.',
                'Saytning ochiq qismi: mijoz nimani ko‘radi va kirmasdan qanday amallarni bajara oladi.')},
    {'key': 'operator', 'title': t('Оператор чата', 'Chat operatori'), 'role': 'operator',
     'intro': t('Страница оператора, работа с очередью обращений и проверка отзывов. '
                'Учётные записи admin_1 и admin_2.',
                'Operator sahifasi, murojaatlar navbati bilan ishlash va fikrlarni tekshirish. '
                'admin_1 va admin_2 hisoblari.')},
    {'key': 'dealer', 'title': t('Кабинет дилера', 'Diler kabineti'), 'role': 'dealer',
     'intro': t('Панель управления для партнёра: товары, услуги, вопросы-ответы и данные своей компании.',
                'Hamkor uchun boshqaruv paneli: mahsulotlar, xizmatlar, savol-javoblar va o‘z kompaniyasi '
                'ma’lumotlari.')},
    {'key': 'superuser', 'title': t('Суперпользователь', 'Superfoydalanuvchi'), 'role': 'superuser',
     'intro': t('Полное управление сайтом: пользователи и права, все компании, типы доставки, история чатов. '
                'Учётная запись admin.',
                'Saytni to‘liq boshqarish: foydalanuvchilar va huquqlar, barcha kompaniyalar, yetkazib berish '
                'turlari, chat tarixi. admin hisobi.')},
    {'key': 'tips', 'title': t('Советы и частые вопросы', 'Maslahatlar va ko‘p so‘raladigan savollar'),
     'role': 'all', 'kind': 'tips'},
]

LOGIN_PAGE = {
    'section': 'accounts', 'key': 'login', 'title': t('Как войти', 'Qanday kirish'), 'where': '/ru/users/login/',
    'intro': t('Одна страница входа для операторов, дилеров и суперпользователя. После входа оператор попадает '
               'на страницу чата, дилер и суперпользователь — в панель управления.',
               'Operatorlar, dilerlar va superfoydalanuvchi uchun bitta kirish sahifasi. Kirgandan so‘ng operator '
               'chat sahifasiga, diler va superfoydalanuvchi boshqaruv paneliga o‘tadi.'),
    'shots': [{'img': 'login', 'callouts': [
        c('#username', 'Логин из таблицы учётных записей', 'Hisob yozuvlari jadvalidagi login'),
        c('#password', 'Пароль', 'Parol'),
        c('form button[type=submit]', 'Кнопка входа', 'Kirish tugmasi'),
        c('form a[href="/"]', 'Вернуться на сайт', 'Saytga qaytish'),
    ]}],
}

VISITOR_PAGES = [
    {'section': 'visitor', 'key': 'home-top', 'title': t('Главная страница', 'Bosh sahifa'), 'where': '/ru/',
     'intro': t('Шапка сайта повторяется на всех страницах: меню, язык, телефон и кнопка чата всегда под рукой.',
                'Sayt sarlavhasi barcha sahifalarda takrorlanadi: menyu, til, telefon va chat tugmasi doim qo‘l '
                'ostida.'),
     'shots': [{'img': 'home-top', 'callouts': [
         c('#nav a:has(img) || #nav img || #sticky-navbar img',
           'Логотип — возврат на главную', 'Logotip — bosh sahifaga qaytish'),
         c('#nav nav', 'Главное меню: разделы сайта, у «О нас» и «Услуги» есть выпадающие списки',
           'Asosiy menyu: sayt bo‘limlari, «Biz haqimizda» va «Xizmatlar»da ochiluvchi ro‘yxatlar bor'),
         c('#site-nav form[action*="setlang"]', 'Переключатель языка RU / EN / UZ', 'Til almashtirgich RU / EN / UZ'),
         c('#nav a[href^="tel:"]', 'Телефон компании — нажатие начинает звонок на телефоне',
           'Kompaniya telefoni — bosilganda telefonda qo‘ng‘iroq boshlanadi'),
         c('#site-nav a[aria-label="Telegram"]', 'Ссылки на Telegram, Instagram и WhatsApp',
           'Telegram, Instagram va WhatsApp havolalari'),
         c('#chatOpenBtn',
           'Кнопка онлайн-чата (есть на каждой странице)', 'Onlayn chat tugmasi (har bir sahifada bor)'),
     ]}]},
    {'section': 'visitor', 'key': 'home-mobile', 'title': t('Главная на телефоне', 'Telefonda bosh sahifa'),
     'where': '/ru/',
     'intro': t('На телефоне меню прячется за кнопку-«бургер», а телефон и чат остаются в один клик.',
                'Telefonda menyu «burger» tugmasi ortiga yashirinadi, telefon va chat esa bir bosishda qoladi.'),
     'shots': [
         {'img': 'home-mobile', 'callouts': [
             c('#burger-btn', 'Кнопка меню', 'Menyu tugmasi'),
             c('#site-nav a[href^="tel:"] || #nav a[href^="tel:"]', 'Позвонить', 'Qo‘ng‘iroq qilish'),
             c('section.hero-section a', 'Заявка', 'Ariza'),
             c('#chatOpenBtn', 'Чат', 'Chat'),
         ]},
         {'img': 'home-drawer', 'callouts': [
             c('#mobile-drawer nav || #mobile-drawer a[href*="/categories/"]', 'Разделы сайта', 'Sayt bo‘limlari'),
             c('#mobile-drawer a[href^="tel:"]', 'Телефон и часы работы', 'Telefon va ish vaqti'),
             c('#mobile-drawer form[action*="setlang"]', 'Язык', 'Til'),
             c('#drawer-close', 'Закрыть меню', 'Menyuni yopish'),
         ]},
     ]},
    {'section': 'visitor', 'key': 'home-products', 'title': t('Популярная продукция', 'Mashhur mahsulotlar'),
     'where': '/ru/',
     'intro': t('Ниже на главной — карусель товаров, блоки об услугах, сертификаты, вопросы-ответы, форма заявки '
                'и отзывы.',
                'Bosh sahifada pastroqda — mahsulotlar karuseli, xizmatlar bloklari, sertifikatlar, savol-javoblar, '
                'ariza formasi va fikrlar.'),
     'shots': [{'img': 'home-products', 'callouts': [
         c('#slider-wrapper', 'Карусель: листается свайпом на телефоне и колесом мыши на компьютере',
           'Karusel: telefonda svayp, kompyuterda sichqoncha g‘ildiragi bilan varaqlanadi'),
         c('#slider-track a', 'Карточка товара — открывает страницу товара',
           'Mahsulot kartochkasi — mahsulot sahifasini ochadi'),
     ]}]},
    {'section': 'visitor', 'key': 'home-contact', 'title': t('Форма заявки', 'Ariza formasi'),
     'where': '/ru/#contactForm',
     'intro': t('Заявка уходит письмом на электронную почту основной компании с темой «[aziyapromtorg.uz] Заявка '
                'с сайта». Ответить клиенту можно прямо из письма — его адрес подставлен в «Ответить». С одного '
                'адреса принимается не более 5 заявок в час.',
                'Ariza asosiy kompaniyaning elektron pochtasiga «[aziyapromtorg.uz] Заявка с сайта» mavzusi bilan '
                'xat bo‘lib ketadi. Mijozga to‘g‘ridan-to‘g‘ri xatdan javob berish mumkin — uning manzili «Javob '
                'berish»ga qo‘yilgan. Bitta manzildan soatiga 5 tadan ortiq ariza qabul qilinmaydi.'),
     'shots': [{'img': 'home-contact', 'callouts': [
         c('#fullName', 'Имя клиента', 'Mijoz ismi'),
         c('#phoneNumber', 'Телефон', 'Telefon'),
         c('#email', 'Электронная почта', 'Elektron pochta'),
         c('#message', 'Текст заявки', 'Ariza matni'),
         c('#agree-term', 'Согласие на обработку данных — без галочки форма не отправится',
           'Ma’lumotlarni qayta ishlashga rozilik — belgisiz forma yuborilmaydi'),
         c('#contactForm button[type=submit]', 'Отправить', 'Yuborish'),
     ]}]},
    {'section': 'visitor', 'key': 'faq', 'title': t('Вопросы и ответы', 'Savol-javoblar'), 'where': '/ru/faq/',
     'intro': t('Список вопросов основной компании с ответами. На главной странице те же вопросы показаны аккордеоном. '
                'Вопросы редактируются в панели управления.',
                'Asosiy kompaniyaning javobli savollar ro‘yxati. Bosh '
                'sahifada xuddi shu savollar akkordeon ko‘rinishida. '
                'Savollar boshqaruv panelida tahrirlanadi.'),
     'shots': [{'img': 'faq', 'callouts': [
         c('#main-block article h2', 'Вопрос', 'Savol'),
         c('#main-block article p', 'Ответ', 'Javob'),
     ]}]},
    {'section': 'visitor', 'key': 'catalog', 'title': t('Каталог: категории и товары',
                                                        'Katalog: kategoriyalar va mahsulotlar'),
     'where': '/ru/categories/',
     'intro': t('Каталог строится из категорий. Внутри категории — карточки товаров с фото, ценой и остатком.',
                'Katalog kategoriyalardan tuziladi. Kategoriya ichida — rasm, narx va qoldiqli mahsulot '
                'kartochkalari.'),
     'shots': [
         {'img': 'categories', 'callouts': [
             c('nav[aria-label]', 'Хлебные крошки — путь до текущей страницы',
               'Yo‘l ko‘rsatkich — joriy sahifagacha bo‘lgan yo‘l'),
             c('#all-categories-heading', 'Заголовок раздела', 'Bo‘lim sarlavhasi'),
             c('a[href*="/category/"]', 'Категория — открывает список её товаров',
               'Kategoriya — uning mahsulotlar ro‘yxatini ochadi'),
         ]},
         {'img': 'category-products', 'callouts': [
             c('nav[aria-label] || #main-block nav', 'Хлебные крошки', 'Yo‘l ko‘rsatkich'),
             c('a[href*="/product/"]',
               'Карточка товара: фото, название, цена', 'Mahsulot kartochkasi: rasm, nom, narx'),
         ]},
     ]},
    {'section': 'visitor', 'key': 'product', 'title': t('Страница товара', 'Mahsulot sahifasi'),
     'where': '/ru/product/<товар>/',
     'intro': t('Полная информация о товаре: галерея, поставщик, остаток, цена в выбранной валюте (сумы '
                'пересчитываются по курсу ЦБ), рассрочка, доставка и характеристики. Кнопки заказа ведут на '
                'контакты и звонок.',
                'Mahsulot haqida to‘liq ma’lumot: galereya, yetkazib beruvchi, qoldiq, tanlangan valyutadagi narx '
                '(so‘m MB kursi bo‘yicha hisoblanadi), muddatli to‘lov, yetkazib berish va xususiyatlar. Buyurtma '
                'tugmalari aloqa va qo‘ng‘iroqqa olib boradi.'),
     'shots': [{'img': 'product', 'callouts': [
         c('#main-block h1', 'Название товара', 'Mahsulot nomi'),
         c('#slider', 'Галерея фото', 'Rasmlar galereyasi'),
         c('#nextBtn', 'Стрелки листают фото', 'Strelkalar rasmlarni varaqlaydi'),
         c('#main-block div.gap-2.py-2.px-4', 'Поставщик и остаток на складе', 'Yetkazib beruvchi va ombordagi qoldiq'),
         c('#main-block div.rounded-xl.bg-white.py-4.px-4 h2', 'Цена и условия рассрочки',
           'Narx va muddatli to‘lov shartlari'),
         c('#main-block a[href*="/contacts/"]', 'Заказать — переход на контакты', 'Buyurtma — aloqa sahifasiga o‘tish'),
         c('#main-block a[href^="tel:"]', 'Позвонить поставщику', 'Yetkazib beruvchiga qo‘ng‘iroq'),
     ]}]},
    {'section': 'visitor', 'key': 'product-mobile', 'title': t('Товар на телефоне', 'Telefonda mahsulot'),
     'where': '/ru/product/<товар>/',
     'intro': t('На телефоне блоки выстраиваются в одну колонку; все действия остаются доступны.',
                'Telefonda bloklar bir ustunga tiziladi; barcha amallar mavjud bo‘lib qoladi.'),
     'shots': [
         {'img': 'product-mobile', 'callouts': [
             c('#main-block h1', 'Название', 'Nomi'),
             c('#slider', 'Галерея', 'Galereya'),
             c('#main-block div.gap-2.py-2.px-4', 'Поставщик, остаток', 'Yetkazib beruvchi, qoldiq'),
         ]},
         {'img': 'product-mobile-price', 'callouts': [
             c('#main-block div.rounded-xl.bg-white.py-4.px-4 h2', 'Цена', 'Narx'),
             c('#main-block a[href*="/contacts/"]', 'Заказать', 'Buyurtma'),
             c('#main-block a[href^="tel:"]', 'Позвонить', 'Qo‘ng‘iroq'),
         ]},
     ]},
    {'section': 'visitor', 'key': 'services', 'title': t('Услуги', 'Xizmatlar'), 'where': '/ru/services/',
     'intro': t('Список услуг основной компании и страница каждой услуги с описанием и фотографиями.',
                'Asosiy kompaniya xizmatlari ro‘yxati va har bir xizmatning tavsif va rasmli sahifasi.'),
     'shots': [
         {'img': 'services', 'callouts': [
             c('a[href*="/service-detail/"]', 'Карточка услуги — открывает подробности',
               'Xizmat kartochkasi — tafsilotlarni ochadi'),
         ]},
         {'img': 'service-detail', 'callouts': [
             c('#main-block h1', 'Название услуги', 'Xizmat nomi'),
             c('#main-block img', 'Фотографии услуги', 'Xizmat rasmlari'),
         ]},
     ]},
    {'section': 'visitor', 'key': 'reviews', 'title': t('Отзывы', 'Fikrlar'), 'where': '/ru/reviews/',
     'intro': t('Клиент оставляет отзыв через форму. На сайте он появится только после проверки сотрудником '
                '(галочка «Проверен» в панели управления).',
                'Mijoz forma orqali fikr qoldiradi. U saytda faqat xodim tekshirgandan keyin paydo bo‘ladi '
                '(boshqaruv panelidagi «Tekshirilgan» belgisi).'),
     'shots': [{'img': 'reviews', 'callouts': [
         c('#main-block h1', 'Опубликованные отзывы', 'E’lon qilingan fikrlar'),
         c('#fullname', 'Имя автора', 'Muallif ismi'),
         c('#text', 'Текст отзыва', 'Fikr matni'),
         c('#main-block form button[type=submit]', 'Отправить на проверку', 'Tekshiruvga yuborish'),
     ]}]},
    {'section': 'visitor', 'key': 'contacts', 'title': t('Контакты и реквизиты', 'Aloqa va rekvizitlar'),
     'where': '/ru/contacts/',
     'intro': t('Телефон, почта, адрес и карта. На странице «Реквизиты» — юридические данные компании. '
                'Все эти данные берутся из карточки основной компании в панели управления.',
                'Telefon, pochta, manzil va xarita. «Rekvizitlar» sahifasida — kompaniyaning yuridik ma’lumotlari. '
                'Bu ma’lumotlar boshqaruv panelidagi asosiy kompaniya kartochkasidan olinadi.'),
     'shots': [
         {'img': 'contacts', 'callouts': [
             c('#main-block a[href^="tel:"]', 'Телефон', 'Telefon'),
             c('#main-block a[href^="mailto:"]', 'Электронная почта', 'Elektron pochta'),
             c('iframe', 'Карта проезда', 'Yo‘l xaritasi'),
         ]},
         {'img': 'requisites', 'callouts': [
             c('#main-block h1', 'Реквизиты', 'Rekvizitlar'),
             c('#main-block h2',
               'Название компании и данные: адрес, ИНН', 'Kompaniya nomi va ma’lumotlari: manzil, STIR'),
         ]},
     ]},
    {'section': 'visitor', 'key': 'dealers', 'title': t('Дилеры', 'Dilerlar'), 'where': '/ru/dealers/',
     'intro': t('Список компаний-партнёров. У каждого дилера своя страница с контактами и его товарами. '
                'Кнопка «Войти как дилер» ведёт на страницу входа.',
                'Hamkor kompaniyalar ro‘yxati. Har bir dilerning aloqa va mahsulotlari bilan o‘z sahifasi bor. '
                '«Diler sifatida kirish» tugmasi kirish sahifasiga olib boradi.'),
     'shots': [
         {'img': 'dealers', 'callouts': [
             c('#main-block h1 || #main-block h2', 'Заголовок', 'Sarlavha'),
             c('#main-block a[href*="/contacts/"]',
               'Стать дилером — переход на контакты', 'Diler bo‘lish — aloqaga o‘tish'),
             c('a[href*="/users/login/"]', 'Вход для дилеров', 'Dilerlar uchun kirish'),
             c('a[href*="/dealer-detail/"]', 'Карточка дилера', 'Diler kartochkasi'),
         ]},
         {'img': 'dealer-detail', 'callouts': [
             c('#main-block h1', 'Название дилера', 'Diler nomi'),
             c('#main-block img', 'Логотип', 'Logotip'),
         ]},
     ]},
    {'section': 'visitor', 'key': 'chat', 'title': t('Онлайн-чат: начало разговора', 'Onlayn chat: suhbat boshlanishi'),
     'where': '/ru/',
     'intro': t('Клиент нажимает кнопку чата, представляется и пишет сообщение. В шапке чата видно, на связи ли '
                'оператор. Переписка сохраняется в браузере клиента: вернувшись на сайт, он увидит историю.',
                'Mijoz chat tugmasini bosadi, o‘zini tanishtiradi va xabar yozadi. Chat sarlavhasida operator '
                'aloqadami-yo‘qmi ko‘rinadi. Yozishmalar mijoz brauzerida saqlanadi: saytga qaytganda u tarixni '
                'ko‘radi.'),
     'shots': [
         {'img': 'chat-name', 'callouts': [
             c('#chatStatus', 'Статус: оператор онлайн или офлайн', 'Holat: operator onlayn yoki oflayn'),
             c('#chatNameInput', 'Имя клиента (не короче 3 символов)', 'Mijoz ismi (kamida 3 belgi)'),
             c('#chatNameForm button[type=submit]', 'Начать чат', 'Chatni boshlash'),
             c('#chatCloseBtn', 'Свернуть окно чата', 'Chat oynasini yig‘ish'),
         ]},
         {'img': 'chat-conv', 'callouts': [
             c('#chatStatusText', 'Имя оператора, который ведёт диалог', 'Suhbatni olib borayotgan operator ismi'),
             c('#chatMessages', 'Сообщения клиента (красные) и оператора (белые)',
               'Mijoz (qizil) va operator (oq) xabarlari'),
             c('#chatInput', 'Поле сообщения; Enter отправляет на компьютере',
               'Xabar maydoni; kompyuterda Enter yuboradi'),
             c('#chatSendBtn', 'Отправить', 'Yuborish'),
         ]},
     ]},
    {'section': 'visitor', 'key': 'chat-queue', 'title': t('Онлайн-чат: очередь и телефон',
                                                           'Onlayn chat: navbat va telefon'),
     'where': '/ru/',
     'intro': t('Если все операторы заняты или офлайн, сообщение сохраняется, а клиент видит свою позицию в '
                'очереди. Как только оператор освободится, диалог автоматически попадёт к нему, и клиент получит '
                'ответ.',
                'Agar barcha operatorlar band yoki oflayn bo‘lsa, xabar saqlanadi, mijoz esa navbatdagi o‘rnini '
                'ko‘radi. Operator bo‘shashi bilan suhbat avtomatik unga tushadi va mijoz javob oladi.'),
     'shots': [
         {'img': 'chat-queue', 'callouts': [
             c('#chatStatusText', 'Позиция в очереди', 'Navbatdagi o‘rin'),
             c('#chatQueueNote', 'Пояснение, что операторы заняты', 'Operatorlar bandligi haqida izoh'),
         ]},
         {'img': 'chat-widget-mobile', 'callouts': [
             c('#chatStatusText', 'Статус', 'Holat'),
             c('#chatMessages', 'Переписка', 'Yozishmalar'),
             c('#chatInput', 'Сообщение', 'Xabar'),
             c('#chatCloseBtn', 'Свернуть', 'Yig‘ish'),
         ]},
     ]},
]

OPERATOR_PAGES = [
    {'section': 'operator', 'key': 'operator-desk', 'title': t('Страница оператора', 'Operator sahifasi'),
     'where': '/ru/chat/chat-list/',
     'intro': t('Держите эту страницу открытой в рабочее время: пока она открыта, клиенты видят, что оператор на '
                'связи. Новые обращения приходят автоматически — звуковой сигнал и уведомление браузера (разрешите '
                'их при первом запросе).',
                'Ish vaqtida bu sahifani ochiq tuting: u ochiq ekan, mijozlar operator aloqada ekanini ko‘radi. '
                'Yangi murojaatlar avtomatik keladi — tovush signali va brauzer bildirishnomasi (birinchi so‘rovda '
                'ularga ruxsat bering).'),
     'shots': [{'img': 'operator-desk', 'callouts': [
         c('#chatConnState', 'Состояние подключения: «На связи» — всё работает',
           'Ulanish holati: «Aloqada» — hammasi ishlayapti'),
         c('#chatAdminsOnline', 'Кто из операторов сейчас онлайн', 'Hozir qaysi operatorlar onlayn'),
         c('#chatActiveList',
           'Мои чаты — диалоги, которые вы ведёте', 'Mening chatlarim — siz olib borayotgan suhbatlar'),
         c('#chatQueueList || #chatQueueEmpty', 'Очередь — клиенты, ждущие свободного оператора',
           'Navbat — bo‘sh operatorni kutayotgan mijozlar'),
         c('#chatClosedList || #chatClosedEmpty', 'Завершённые диалоги (только просмотр)',
           'Yakunlangan suhbatlar (faqat ko‘rish)'),
         c('#chatPaneName', 'Имя клиента, его статус и кто ведёт диалог',
           'Mijoz ismi, holati va suhbatni kim olib borayotgani'),
         c('#chatCloseBtn', 'Завершить диалог, когда вопрос решён', 'Savol hal bo‘lganda suhbatni yakunlash'),
         c('#chatPaneMessages', 'Переписка', 'Yozishmalar'),
         c('#chatPaneInput', 'Ответ клиенту; Enter отправляет, Shift+Enter — новая строка',
           'Mijozga javob; Enter yuboradi, Shift+Enter — yangi qator'),
         c('#chatPaneComposer button[type=submit]', 'Отправить', 'Yuborish'),
         c('header form[action*="logout"] button', 'Выйти — после выхода вы считаетесь офлайн',
           'Chiqish — chiqqandan keyin siz oflayn hisoblanasiz'),
     ]}]},
    {'section': 'operator', 'key': 'operator-queue', 'title': t('Очередь обращений', 'Murojaatlar navbati'),
     'where': '/ru/chat/chat-list/',
     'intro': t('Один оператор одновременно ведёт один диалог. Пока вы заняты, новые клиенты ждут в очереди и видят '
                'свою позицию. Завершите текущий диалог — и первый из очереди автоматически станет вашим. Если '
                'свободен другой оператор, клиент уйдёт к нему. Можно взять клиента из очереди вручную кнопкой '
                '«Взять в работу», когда у вас нет активных чатов.',
                'Bitta operator bir vaqtda bitta suhbatni olib boradi. Siz band ekansiz, yangi mijozlar navbatda '
                'kutadi va o‘z o‘rnini ko‘radi. Joriy suhbatni yakunlang — navbatdagi birinchi mijoz avtomatik '
                'sizniki bo‘ladi. Agar boshqa operator bo‘sh bo‘lsa, mijoz unga o‘tadi. Aktiv chatlaringiz '
                'bo‘lmaganda mijozni navbatdan «Ishga olish» tugmasi bilan qo‘lda olish mumkin.'),
     'shots': [{'img': 'operator-queue', 'callouts': [
         c('#chatQueueCount', 'Сколько клиентов ждут', 'Nechta mijoz kutmoqda'),
         c('#chatQueueList button[data-token]', 'Клиент в очереди — нажмите, чтобы прочитать его сообщение',
           'Navbatdagi mijoz — xabarini o‘qish uchun bosing'),
         c('#chatTakeBtn', '«Взять в работу» — доступна, когда у вас нет активного чата',
           '«Ishga olish» — aktiv chatingiz bo‘lmaganda mavjud'),
         c('#chatPaneReadonly', 'Подсказка: диалог ещё не ваш, писать нельзя',
           'Eslatma: suhbat hali sizniki emas, yozib bo‘lmaydi'),
     ]}]},
    {'section': 'operator', 'key': 'operator-mobile', 'title': t('Оператор с телефона', 'Telefondan operator'),
     'where': '/ru/chat/chat-list/',
     'intro': t('С телефона можно отвечать так же: список и диалог открываются по очереди.',
                'Telefondan ham xuddi shunday javob berish mumkin: ro‘yxat va suhbat navbatma-navbat ochiladi.'),
     'shots': [
         {'img': 'operator-mobile-list', 'callouts': [
             c('#chatConnState', 'Подключение', 'Ulanish'),
             c('#chatActiveList', 'Мои чаты', 'Mening chatlarim'),
             c('#chatQueueList || #chatQueueEmpty', 'Очередь', 'Navbat'),
         ]},
         {'img': 'operator-mobile-chat', 'callouts': [
             c('#chatBackBtn', 'Назад к списку', 'Ro‘yxatga qaytish'),
             c('#chatCloseBtn', 'Завершить', 'Yakunlash'),
             c('#chatPaneInput', 'Ответ', 'Javob'),
         ]},
     ]},
    {'section': 'operator', 'key': 'operator-admin', 'title': t('Панель управления для оператора',
                                                                'Operator uchun boshqaruv paneli'),
     'where': '/ru/admin/',
     'intro': t('Оператору доступны: ссылка на чат, каталог только для просмотра и проверка отзывов. '
                'Чтобы отзыв появился на сайте, поставьте галочку «Проверен» и нажмите «Сохранить» внизу списка.',
                'Operatorga mavjud: chat havolasi, faqat ko‘rish uchun katalog va fikrlarni tekshirish. '
                'Fikr saytda chiqishi uchun «Tekshirilgan» belgisini qo‘ying va ro‘yxat pastidagi «Saqlash»ni '
                'bosing.'),
     'shots': [
         {'img': 'operator-admin', 'callouts': [
             c('#nav-sidebar a[href*="/chat/chat-list/"]', 'Переход на страницу чата', 'Chat sahifasiga o‘tish'),
             c('#nav-sidebar a[href="/"]', 'Открыть сайт', 'Saytni ochish'),
             c('#nav-sidebar a[href*="/companyfeedback/"]', 'Отзывы о компании — проверка перед публикацией',
               'Kompaniya haqidagi fikrlar — e’lon qilishdan oldin tekshirish'),
             c('#nav-sidebar a[href*="/app_main/product/"]', 'Товары — только просмотр', 'Mahsulotlar — faqat ko‘rish'),
         ]},
         {'img': 'operator-reviews', 'callouts': [
             c('#result_list input[type=checkbox][name$="is_checked"]', 'Галочка «Проверен» — отзыв выходит на сайт',
               '«Tekshirilgan» belgisi — fikr saytga chiqadi'),
             c('#searchbar', 'Поиск по имени и тексту', 'Ism va matn bo‘yicha qidiruv'),
             c('button[name=_save] || input[name=_save]', 'Сохранить изменения в списке',
               'Ro‘yxatdagi o‘zgarishlarni saqlash'),
         ]},
     ]},
]

DEALER_PAGES = [
    {'section': 'dealer', 'key': 'dealer-dashboard', 'title': t('Панель дилера', 'Diler paneli'), 'where': '/ru/admin/',
     'intro': t('После входа дилер видит только разделы своей компании: каталог и данные компании. '
                'Разделов «Чат» и «Доступ» у дилера нет.',
                'Kirgandan so‘ng diler faqat o‘z kompaniyasining bo‘limlarini ko‘radi: katalog va kompaniya '
                'ma’lumotlari. Dilerda «Chat» va «Ruxsat» bo‘limlari yo‘q.'),
     'shots': [{'img': 'dealer-dashboard', 'callouts': [
         c('#nav-sidebar', 'Боковое меню: Каталог и Компания', 'Yon menyu: Katalog va Kompaniya'),
         c('#nav-sidebar a[href="/"]', 'Открыть сайт', 'Saytni ochish'),
         c('a[href$="/add/"]', 'Быстрое добавление записи («+»)', 'Yozuvni tez qo‘shish («+»)'),
     ]}]},
    {'section': 'dealer', 'key': 'dealer-products', 'title': t('Товары дилера', 'Diler mahsulotlari'),
     'where': '/ru/admin/app_main/product/',
     'intro': t('Список содержит только товары вашей компании. Поиск, фильтры и массовые действия помогают с '
                'большим каталогом.',
                'Ro‘yxatda faqat kompaniyangiz mahsulotlari bor. Qidiruv, filtrlar va ommaviy amallar katta katalog '
                'bilan ishlashga yordam beradi.'),
     'shots': [{'img': 'dealer-products', 'callouts': [
         c('a[href$="/add/"]', 'Добавить товар', 'Mahsulot qo‘shish'),
         c('#searchbar', 'Поиск по названию', 'Nom bo‘yicha qidiruv'),
         c('#result_list a',
           'Нажмите на название, чтобы изменить товар', 'Mahsulotni o‘zgartirish uchun nomiga bosing'),
     ]}]},
    {'section': 'dealer', 'key': 'dealer-product-add', 'title': t('Добавление товара', 'Mahsulot qo‘shish'),
     'where': '/ru/admin/app_main/product/add/',
     'intro': t('Заполните название и описание на трёх языках (ru, uz, en), выберите категорию, укажите цену, '
                'валюту и остаток. Ниже — свойства (характеристики) и фотографии: нажмите «Добавить ещё», чтобы '
                'добавить строку. Компания подставляется автоматически.',
                'Nom va tavsifni uch tilda (ru, uz, en) to‘ldiring, kategoriyani tanlang, narx, valyuta va qoldiqni '
                'ko‘rsating. Pastda — xususiyatlar va rasmlar: qator qo‘shish uchun «Yana qo‘shish»ni bosing. '
                'Kompaniya avtomatik qo‘yiladi.'),
     'shots': [
         {'img': 'dealer-product-add', 'callouts': [
             c('fieldset', 'Основная информация', 'Asosiy ma’lumot'),
             c('#id_category', 'Категория', 'Kategoriya'),
             c('#id_name_ru',
               'Название на русском (есть поля для uz и en)', 'Ruscha nom (uz va en uchun maydonlar bor)'),
         ]},
         {'img': 'dealer-product-add-bottom', 'callouts': [
             c('#productproperty_set-group', 'Свойства товара', 'Mahsulot xususiyatlari'),
             c('#productphoto_set-group', 'Фотографии', 'Rasmlar'),
             c('button[name=_save] || input[name=_save]', 'Сохранить', 'Saqlash'),
             c('button[name=_continue] || input[name=_continue]', 'Сохранить и продолжить редактирование',
               'Saqlash va tahrirlashni davom ettirish'),
         ]},
     ]},
    {'section': 'dealer', 'key': 'dealer-company', 'title': t('Данные компании', 'Kompaniya ma’lumotlari'),
     'where': '/ru/admin/app_main/company/',
     'intro': t('Логотип, телефон, почта, адрес, часы работы, соцсети, описания и сертификаты. Эти данные '
                'показываются на странице дилера на сайте; у основной компании — в шапке, подвале и на страницах '
                '«Контакты» и «Реквизиты».',
                'Logotip, telefon, pochta, manzil, ish vaqti, ijtimoiy tarmoqlar, tavsiflar va sertifikatlar. Bu '
                'ma’lumotlar saytdagi diler sahifasida ko‘rsatiladi; asosiy kompaniyada — sarlavha, pastki qism hamda '
                '«Aloqa» va «Rekvizitlar» sahifalarida.'),
     'shots': [
         {'img': 'dealer-company', 'callouts': [
             c('#id_name', 'Название', 'Nomi'),
             c('#id_email', 'Почта — сюда приходят заявки с сайта (для основной компании)',
               'Pochta — saytdan arizalar shu yerga keladi (asosiy kompaniya uchun)'),
             c('#id_logo', 'Логотип', 'Logotip'),
         ]},
         {'img': 'dealer-company-mid', 'callouts': [
             c('#id_phone_number', 'Телефон', 'Telefon'),
             c('#id_work_start_time', 'Часы работы', 'Ish vaqti'),
             c('#id_telegram', 'Ссылки на соцсети', 'Ijtimoiy tarmoq havolalari'),
         ]},
     ]},
    {'section': 'dealer', 'key': 'dealer-certificates', 'title': t('Сертификаты компании', 'Kompaniya sertifikatlari'),
     'where': '/ru/admin/app_main/company/',
     'intro': t('В конце той же формы — блок «Сертификаты»: добавьте изображения сертификатов качества, они появятся '
                'на странице компании. После любых правок нажмите «Сохранить» внизу.',
                'Xuddi shu shaklning oxirida «Sertifikatlar» bloki: sifat sertifikatlari rasmlarini qo‘shing, ular '
                'kompaniya sahifasida chiqadi. Har qanday o‘zgarishdan keyin pastdagi «Saqlash» tugmasini bosing.'),
     'shots': [
         {'img': 'dealer-company-bottom', 'callouts': [
             c('#certificates-group', 'Сертификаты — раскройте блок и добавьте изображения',
               'Sertifikatlar — blokni oching va rasmlar qo‘shing'),
             c('button[name=_save] || input[name=_save]', 'Сохранить', 'Saqlash'),
         ]},
     ]},
    {'section': 'dealer', 'key': 'dealer-content', 'title': t('Услуги, вопросы-ответы, отзывы',
                                                              'Xizmatlar, savol-javoblar, fikrlar'),
     'where': '/ru/admin/',
     'intro': t('Остальные разделы устроены одинаково: список, кнопка добавления, поиск. Отзывы о вашей компании '
                'публикуются после галочки «Проверен».',
                'Qolgan bo‘limlar bir xil tuzilgan: ro‘yxat, qo‘shish tugmasi, qidiruv. Kompaniyangiz haqidagi '
                'fikrlar «Tekshirilgan» belgisidan keyin e’lon qilinadi.'),
     'shots': [
         {'img': 'dealer-services', 'callouts': [
             c('a[href$="/add/"]', 'Добавить услугу', 'Xizmat qo‘shish'),
             c('#result_list || #changelist', 'Список услуг вашей компании', 'Kompaniyangiz xizmatlari ro‘yxati'),
         ]},
         {'img': 'dealer-reviews', 'callouts': [
             c('#result_list input[type=checkbox][name$="is_checked"]', 'Галочка «Проверен»', '«Tekshirilgan» belgisi'),
             c('button[name=_save] || input[name=_save]', 'Сохранить', 'Saqlash'),
         ]},
     ]},
]

SUPERUSER_PAGES = [
    {'section': 'superuser', 'key': 'su-dashboard', 'title': t('Панель суперпользователя',
                                                               'Superfoydalanuvchi paneli'),
     'where': '/ru/admin/',
     'intro': t('Все разделы: Каталог, Компания, Чат (история) и Доступ (пользователи). Справа — последние '
                'действия в панели.',
                'Barcha bo‘limlar: Katalog, Kompaniya, Chat (tarix) va Ruxsat (foydalanuvchilar). O‘ngda — paneldagi '
                'so‘nggi amallar.'),
     'shots': [{'img': 'su-dashboard', 'callouts': [
         c('#nav-sidebar a[href*="/chat/chat-list/"]', 'Страница оператора — суперпользователь тоже может отвечать '
           'клиентам', 'Operator sahifasi — superfoydalanuvchi ham mijozlarga javob bera oladi'),
         c('#nav-sidebar a[href*="/app_main/company/"]', 'Компании — все компании и дилеры',
           'Kompaniyalar — barcha kompaniya va dilerlar'),
         c('#nav-sidebar a[href*="/app_chat/chatsession/"]', 'История чатов', 'Chat tarixi'),
         c('#nav-sidebar a[href*="/app_users/customusermodel/"]', 'Пользователи и права',
           'Foydalanuvchilar va huquqlar'),
     ]}]},
    {'section': 'superuser', 'key': 'su-users', 'title': t('Пользователи: создание', 'Foydalanuvchilar: yaratish'),
     'where': '/ru/admin/app_users/customusermodel/add/',
     'intro': t('Шаг 1: нажмите «Добавить», введите логин, почту, имя и пароль дважды. После сохранения откроется '
                'карточка пользователя для настройки роли (шаг 2 на следующей странице).',
                '1-qadam: «Qo‘shish»ni bosing, login, pochta, ism va parolni ikki marta kiriting. Saqlangandan so‘ng '
                'rolni sozlash uchun foydalanuvchi kartochkasi ochiladi (2-qadam keyingi sahifada).'),
     'shots': [
         {'img': 'su-users', 'callouts': [
             c('a[href$="/add/"]', 'Добавить пользователя', 'Foydalanuvchi qo‘shish'),
             c('#result_list', 'Список: логин, имя, статус сотрудника, активность',
               'Ro‘yxat: login, ism, xodim holati, faollik'),
             c('#searchbar', 'Поиск', 'Qidiruv'),
         ]},
         {'img': 'su-user-add', 'callouts': [
             c('#id_username', 'Логин', 'Login'),
             c('#id_email', 'Почта', 'Pochta'),
             c('#id_password1', 'Пароль', 'Parol'),
             c('#id_password2', 'Повтор пароля', 'Parolni takrorlash'),
             c('button[name=_save] || input[name=_save]', 'Сохранить', 'Saqlash'),
         ]},
     ]},
    {'section': 'superuser', 'key': 'su-user-change', 'title': t('Пользователи: роль и права',
                                                                 'Foydalanuvchilar: rol va huquqlar'),
     'where': '/ru/admin/app_users/customusermodel/<id>/change/',
     'intro': t('Шаг 2: роль задаётся галочками. Оператор чата — «Статус персонала» без «Статуса дилера». '
                'Дилер — «Статус персонала» + «Статус дилера» и права на свои разделы; затем создайте ему компанию '
                'в разделе «Компании», указав его владельцем. Суперпользователь — «Статус суперпользователя». '
                'Снимите «Активен», чтобы закрыть доступ без удаления. Здесь же меняется пароль.',
                '2-qadam: rol belgilar bilan beriladi. Chat operatori — «Diler holati»siz «Xodim holati». '
                'Diler — «Xodim holati» + «Diler holati» va o‘z bo‘limlariga huquqlar; keyin «Kompaniyalar» '
                'bo‘limida unga kompaniya yarating va egasi sifatida ko‘rsating. Superfoydalanuvchi — '
                '«Superfoydalanuvchi holati». O‘chirmasdan ruxsatni yopish uchun «Faol» belgisini olib tashlang. '
                'Parol ham shu yerda almashtiriladi.'),
     'shots': [{'img': 'su-user-change', 'callouts': [
         c('#id_is_active', 'Активен', 'Faol'),
         c('#id_is_dealer', 'Статус дилера', 'Diler holati'),
         c('#id_is_staff', 'Статус персонала — доступ в панель и чат', 'Xodim holati — panel va chatga kirish'),
         c('#id_is_superuser', 'Статус суперпользователя', 'Superfoydalanuvchi holati'),
         c('#id_user_permissions_from || #id_user_permissions || [name=user_permissions]',
           'Права: что разрешено в панели', 'Huquqlar: panelda nimaga ruxsat'),
         c('button[name=_save] || input[name=_save]', 'Сохранить', 'Saqlash'),
     ]}]},
    {'section': 'superuser', 'key': 'su-companies', 'title': t('Компании и основная компания',
                                                               'Kompaniyalar va asosiy kompaniya'),
     'where': '/ru/admin/app_main/company/',
     'intro': t('Суперпользователь видит все компании. У компании есть владелец (пользователь-дилер) и флаг '
                '«Основная компания (НЕ ДИЛЕР)». Данные основной компании показываются в шапке сайта, на главной, '
                'в контактах и реквизитах; на её почту приходят заявки. Основная компания должна быть ровно одна.',
                'Superfoydalanuvchi barcha kompaniyalarni ko‘radi. Kompaniyaning egasi (diler-foydalanuvchi) va '
                '«Asosiy kompaniya (DILER EMAS)» belgisi bor. Asosiy kompaniya ma’lumotlari sayt sarlavhasida, bosh '
                'sahifada, aloqa va rekvizitlarda ko‘rsatiladi; arizalar uning pochtasiga keladi. Asosiy kompaniya '
                'aynan bitta bo‘lishi kerak.'),
     'shots': [
         {'img': 'su-companies', 'callouts': [
             c('a[href$="/add/"]', 'Добавить компанию (например, нового дилера)',
               'Kompaniya qo‘shish (masalan, yangi diler)'),
             c('#result_list', 'Все компании', 'Barcha kompaniyalar'),
         ]},
         {'img': 'su-company-main', 'callouts': [
             c('#id_owner', 'Владелец — пользователь-дилер', 'Egasi — diler-foydalanuvchi'),
             c('#id_is_main_company', 'Основная компания', 'Asosiy kompaniya'),
         ]},
     ]},
    {'section': 'superuser', 'key': 'su-catalog', 'title': t('Каталог для всех компаний',
                                                             'Barcha kompaniyalar uchun katalog'),
     'where': '/ru/admin/app_main/product/add/',
     'intro': t('При добавлении товара, категории, услуги или вопроса суперпользователь выбирает компанию вручную. '
                'Типы доставки — общий справочник, доступный только суперпользователю.',
                'Mahsulot, kategoriya, xizmat yoki savol qo‘shishda superfoydalanuvchi kompaniyani qo‘lda tanlaydi. '
                'Yetkazib berish turlari — faqat superfoydalanuvchiga ochiq umumiy ma’lumotnoma.'),
     'shots': [
         {'img': 'su-product-add', 'callouts': [
             c('#id_company', 'Компания товара', 'Mahsulot kompaniyasi'),
             c('#id_category', 'Категория', 'Kategoriya'),
             c('#id_name_ru', 'Название', 'Nomi'),
         ]},
         {'img': 'su-delivery', 'callouts': [
             c('a[href$="/add/"]', 'Добавить тип доставки', 'Yetkazib berish turini qo‘shish'),
             c('#result_list', 'Типы доставки, которые выбираются у товаров',
               'Mahsulotlarda tanlanadigan yetkazib berish turlari'),
         ]},
     ]},
    {'section': 'superuser', 'key': 'su-chat-history', 'title': t('История чатов', 'Chat tarixi'),
     'where': '/ru/admin/app_chat/chatsession/',
     'intro': t('Все диалоги с клиентами: имя, статус (новый, в очереди, в работе, завершён), оператор, время. '
                'В разделе «Сообщения» — текст каждого сообщения. Здесь можно искать прошлые обращения.',
                'Mijozlar bilan barcha suhbatlar: ism, holat (yangi, navbatda, ishda, yakunlangan), operator, vaqt. '
                '«Xabarlar» bo‘limida — har bir xabar matni. Bu yerda o‘tgan murojaatlarni qidirish mumkin.'),
     'shots': [
         {'img': 'su-chat-sessions', 'callouts': [
             c('#result_list', 'Сессии чата', 'Chat seanslari'),
             c('#searchbar', 'Поиск по имени клиента', 'Mijoz ismi bo‘yicha qidiruv'),
         ]},
         {'img': 'su-chat-messages', 'callouts': [
             c('#result_list', 'Сообщения с текстом и отправителем', 'Matn va yuboruvchili xabarlar'),
         ]},
     ]},
]

PAGES = [LOGIN_PAGE] + VISITOR_PAGES + OPERATOR_PAGES + DEALER_PAGES + SUPERUSER_PAGES

TIPS = [
    (t('В чате написано «офлайн», хотя сотрудники на месте',
       'Chatda «oflayn» deb yozilgan, garchi xodimlar joyida bo‘lsa ham'),
     t('Оператор считается онлайн только пока у него открыта страница /chat/chat-list/ и горит «На связи». '
       'Откройте страницу и оставьте вкладку открытой.',
       'Operator faqat /chat/chat-list/ sahifasi ochiq va «Aloqada» yonib turganda onlayn hisoblanadi. Sahifani '
       'oching va varaqni ochiq qoldiring.')),
    (t('Отзыв клиента не появился на сайте', 'Mijoz fikri saytda chiqmadi'),
     t('Отзывы публикуются после галочки «Проверен» в разделе «Отзывы о компании» и нажатия «Сохранить».',
       'Fikrlar «Kompaniya haqidagi fikrlar» bo‘limida «Tekshirilgan» belgisi va «Saqlash»dan keyin e’lon '
       'qilinadi.')),
    (t('Куда приходят заявки с главной страницы', 'Bosh sahifadan arizalar qayerga keladi'),
     t('На электронную почту, указанную в карточке основной компании. Тема письма начинается с «[aziyapromtorg.uz]». '
       'Проверьте папку «Спам», если письма нет.',
       'Asosiy kompaniya kartochkasida ko‘rsatilgan elektron pochtaga. Xat mavzusi «[aziyapromtorg.uz]» bilan '
       'boshlanadi. Xat bo‘lmasa, «Spam» papkasini tekshiring.')),
    (t('Цены в сумах', 'So‘mdagi narxlar'),
     t('Цена в долларах пересчитывается в сумы по курсу ЦБ Узбекистана автоматически; курс обновляется каждые '
       '30 минут.',
       'Dollardagi narx O‘zbekiston MB kursi bo‘yicha so‘mga avtomatik hisoblanadi; kurs har 30 daqiqada '
       'yangilanadi.')),
    (t('Сотрудник забыл пароль', 'Xodim parolni unutdi'),
     t('Суперпользователь открывает пользователя в разделе «Пользователи», нажимает ссылку смены пароля в поле '
       '«Пароль» и задаёт новый.',
       'Superfoydalanuvchi «Foydalanuvchilar» bo‘limida foydalanuvchini ochadi, «Parol» maydonidagi parolni '
       'almashtirish havolasini bosadi va yangisini kiritadi.')),
    (t('Сколько клиентов оператор ведёт одновременно', 'Operator bir vaqtda nechta mijozni olib boradi'),
     t('По умолчанию одного; остальные ждут в очереди и видят позицию. Если нужно больше — это настройка сервера '
       '(CHAT_ADMIN_MAX_ACTIVE), обратитесь к разработчику.',
       'Odatda bittasini; qolganlar navbatda kutadi va o‘rnini ko‘radi. Ko‘proq kerak bo‘lsa — bu server sozlamasi '
       '(CHAT_ADMIN_MAX_ACTIVE), dasturchiga murojaat qiling.')),
    (t('Безопасность', 'Xavfsizlik'),
     t('Не передавайте пароли третьим лицам и смените их после ознакомления с этим документом. Для увольняющегося '
       'сотрудника снимите галочку «Активен».',
       'Parollarni begonalarga bermang va ushbu hujjat bilan tanishgandan keyin ularni almashtiring. Ishdan '
       'ketayotgan xodim uchun «Faol» belgisini olib tashlang.')),
]
