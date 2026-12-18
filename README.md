# aziyapromtorg.uz

Corporate website of **AZIYA PROM TORG** — industrial equipment, metal products and related services in Tashkent.
Built with Django 5.1, served in Russian, Uzbek and English.

Live: https://aziyapromtorg.uz

> This repository is proprietary. See [LICENSE](LICENSE) — the code belongs to the author and may not be used
> without written permission.

## Screenshots

| Home | Home (mobile) |
| --- | --- |
| ![Home](docs/screenshots/home.png) | ![Home mobile](docs/screenshots/home-mobile.png) |

| Categories | Products of a category |
| --- | --- |
| ![Categories](docs/screenshots/categories.png) | ![Category products](docs/screenshots/category-products.png) |

| Product | Services |
| --- | --- |
| ![Product](docs/screenshots/product.png) | ![Services](docs/screenshots/services.png) |

| Service | Reviews |
| --- | --- |
| ![Service](docs/screenshots/service-detail.png) | ![Reviews](docs/screenshots/reviews.png) |

| FAQ | Contacts |
| --- | --- |
| ![FAQ](docs/screenshots/faq.png) | ![Contacts](docs/screenshots/contacts.png) |

| Dealers | Dealer |
| --- | --- |
| ![Dealers](docs/screenshots/dealers.png) | ![Dealer](docs/screenshots/dealer-detail.png) |

| Login | Admin login |
| --- | --- |
| ![Login](docs/screenshots/login.png) | ![Admin login](docs/screenshots/admin-login.png) |

## Features

- Product catalog: categories, products with photos, properties, prices in USD/UZS, discounts, installments, delivery.
- Services with photo galleries.
- Company page: certificates, FAQ, customer reviews (moderated before publishing), requisites, contacts.
- Dealers: dealer list and dealer pages; dealers manage their own content through the admin.
- Live chat between site visitors and the administrator (Django Channels, WebSocket).
- Admin panel on django-unfold with per-dealer data isolation.
- Three languages (ru, uz, en) with django-modeltranslation and `i18n_patterns`.
- USD→UZS price conversion from an external exchange-rate API (cached for 30 minutes).

## Stack

| Layer | Technology |
| --- | --- |
| Backend | Python 3.10+, Django 5.1, Django REST Framework |
| Realtime | Django Channels 4, Daphne |
| Admin | django-unfold |
| i18n | django-modeltranslation |
| Database | PostgreSQL (SQLite when `DEBUG=true`) |
| Frontend | Django templates, Tailwind CSS (prebuilt in `static-dev`) |
| Production | Gunicorn + Nginx, Let's Encrypt |

## Project layout

```
PROJECT/      settings, urls, asgi/wsgi
app_main/     companies, categories, products, services, FAQ, reviews, certificates
app_users/    custom user model, login/logout
app_chat/     chat sessions, messages, WebSocket consumer
templates/    base layout and shared components
static-dev/   source static files (collected into static/)
locale/       translations (ru, uz, en)
```

## Local setup

```bash
git clone git@github.com:ulugbek101/aziyapromtorg.uz.git
cd aziyapromtorg.uz
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate
pip install -r requirements.txt
```

Create `.env` in the project root:

```text
# Django
DJANGO_SECRET_KEY=change-me
DEBUG=true
ALLOWED_HOSTS=127.0.0.1,localhost

# Database (used when DEBUG=false; SQLite is used while DEBUG=true)
DB_NAME=allintorg
DB_USER=allintorg_user
DB_PASSWORD=change-me
DB_HOST=localhost
DB_PORT=5432

# Email
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=

# Utils
CURRENCY_EXCHANGE_URL=https://cbu.uz/ru/arkhiv-kursov-valyut/json/USD/
```

Then:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ — the site redirects to the default language prefix (`/ru/`).

Create the main company in the admin and tick **"Основная компания (НЕ ДИЛЕР)"**: the site header, services, FAQ,
certificates and reviews are read from that company.

## Production

- `DEBUG=false`, PostgreSQL credentials and the real domains in `ALLOWED_HOSTS`.
- `python manage.py collectstatic` (static root is `static/`), `python manage.py migrate`.
- Gunicorn with `PROJECT.wsgi:application` behind Nginx, which serves `/static/` and `/media/` directly.
- The service runs under its own Linux user; Nginx only needs read access to `static/` and `media/` and the socket.
- HTTPS via certbot (`certbot --nginx`).

## License

Copyright (c) 2025-2026 Ulugbek Umaraliyev. All rights reserved. See [LICENSE](LICENSE).
