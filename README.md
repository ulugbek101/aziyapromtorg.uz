# aziyapromtorg.uz

Corporate website of **AZIYA PROM TORG** — industrial equipment, metal products and related services in Tashkent.
Built with Django 5.1, served in Russian, Uzbek and English, with a real-time support chat.

Live: https://aziyapromtorg.uz

> This repository is proprietary. See [LICENSE](LICENSE) — the code belongs to the author and may not be used
> without written permission.

## Screenshots

| Home | Home (mobile) | Menu (mobile) |
| --- | --- | --- |
| ![Home](docs/screenshots/home.png) | ![Home mobile](docs/screenshots/home-mobile.png) | ![Mobile menu](docs/screenshots/mobile-menu.png) |

| Categories | Products of a category | Product |
| --- | --- | --- |
| ![Categories](docs/screenshots/categories.png) | ![Category products](docs/screenshots/category-products.png) | ![Product](docs/screenshots/product.png) |

| Product (mobile) | Services | Service |
| --- | --- | --- |
| ![Product mobile](docs/screenshots/product-mobile.png) | ![Services](docs/screenshots/services.png) | ![Service](docs/screenshots/service-detail.png) |

| Reviews | FAQ | Contacts |
| --- | --- | --- |
| ![Reviews](docs/screenshots/reviews.png) | ![FAQ](docs/screenshots/faq.png) | ![Contacts](docs/screenshots/contacts.png) |

| Dealers | Dealer | Login |
| --- | --- | --- |
| ![Dealers](docs/screenshots/dealers.png) | ![Dealer](docs/screenshots/dealer-detail.png) | ![Login](docs/screenshots/login.png) |

| Chat widget | Chat widget (mobile) | Operator chat |
| --- | --- | --- |
| ![Chat widget](docs/screenshots/chat-widget.png) | ![Chat widget mobile](docs/screenshots/chat-widget-mobile.png) | ![Operator chat](docs/screenshots/chat-admin.png) |

| Operator chat (mobile) | Admin dashboard | Admin: product |
| --- | --- | --- |
| ![Operator chat mobile](docs/screenshots/chat-admin-mobile.png) | ![Admin dashboard](docs/screenshots/admin-dashboard.png) | ![Admin product](docs/screenshots/admin-product.png) |

## Features

- Product catalog: categories, products with photos, properties, prices in USD/UZS, discounts, installments, delivery.
- Services with photo galleries.
- Company page: certificates, FAQ, customer reviews (moderated before publishing), requisites, contacts.
- Contact form on the home page mailed to the company address through SMTP (rate limited per IP).
- Dealers: dealer list and dealer pages; dealers manage their own content through the admin.
- Live support chat (Django Channels over WebSocket, Redis):
  - visitors see whether operators are online, queue position and typing indicators;
  - several operators work at once, each serving `CHAT_ADMIN_MAX_ACTIVE` chats; new requests go to the least
    loaded free operator or wait in a queue and are handed over as soon as someone is free;
  - operators who go offline release their chats back to the front of the queue after a grace period;
  - operator page with lists "My chats / Queue / Closed", browser notifications and sound.
- Admin panel on django-unfold restyled in the site colors, with per-dealer data isolation.
- Three languages (ru, uz, en) with django-modeltranslation and `i18n_patterns`.
- Mobile-first responsive layout, inline SVG icons, hashed static files for long caching.
- USD→UZS price conversion from an external exchange-rate API (cached for 30 minutes).

## Stack

| Layer | Technology |
| --- | --- |
| Backend | Python 3.10+, Django 5.1 |
| Realtime | Django Channels 4, channels-redis, Daphne |
| Admin | django-unfold |
| i18n | django-modeltranslation |
| Database / cache | PostgreSQL (SQLite when `DEBUG=true`), Redis |
| Frontend | Django templates, Tailwind CSS, vanilla JS |
| Production | Gunicorn (HTTP) + Daphne (WebSocket) behind Nginx, Let's Encrypt |
| Local | Docker Compose (`docker-compose.yml`) |

## Project layout

```
PROJECT/        settings, urls, asgi (HTTP + WebSocket routing), wsgi
app_main/       companies, categories, products, services, FAQ, reviews, contact form
  services.py   contact form validation and mailing
  templatetags/ inline SVG icons ({% icon 'phone' %})
  tests/        page, admin and contact form tests
app_users/      custom user model (is_dealer), login/logout, user admin
app_chat/       live chat
  models.py     ChatSession, ChatMessage
  services.py   presence in Redis, queue, dispatch, serialization
  consumers.py  VisitorConsumer, AdminConsumer (WebSocket)
  views.py      operator page, visitor session bootstrap
  tests/        service, view and WebSocket tests
templates/      base layout, shared components (nav, drawer, footer, chat widget), admin overrides
static-dev/     source static files: css/, js/ (chat-widget, chat-admin, slider, faq), images/
docker/         nginx config for the compose stack
deploy/         production files: daphne unit, nginx site, deploy.sh
docs/           screenshots (shots.py) and the PDF user guide generator (guide/)
locale/         translations (ru, uz, en)
```

## Run locally with Docker

```bash
cp .env.example .env          # fill DJANGO_SECRET_KEY and DB_*
docker compose up --build
docker compose exec web python manage.py createsuperuser
```

Site: http://localhost:8080 (change `HTTP_PORT` in `.env`). Containers: `aziyapromtorg-db`, `aziyapromtorg-redis`,
`aziyapromtorg-web` (gunicorn), `aziyapromtorg-ws` (daphne), `aziyapromtorg-nginx`. Migrations and `collectstatic`
run on start, and the Tailwind stylesheet is compiled in a Node build stage of the image. After changing templates
or static files rebuild the image:

```bash
docker compose build web && docker compose up -d web ws
```

Tests (uses a separate Redis database so local chat presence is untouched):

```bash
docker compose exec -e REDIS_URL=redis://redis:6379/5 web python manage.py test
```

## Run locally without Docker

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\Activate
pip install -r requirements.txt
cp .env.example .env                                   # DEBUG=true uses SQLite
python manage.py migrate && python manage.py createsuperuser
python manage.py runserver                             # HTTP + WebSocket (daphne is the dev server)
```

Redis must be running for the chat (`REDIS_URL`, default `redis://127.0.0.1:6379/3`). Open
http://127.0.0.1:8000/ — the site redirects to the default language prefix (`/ru/`).

Create the main company in the admin and tick **"Основная компания (НЕ ДИЛЕР)"**: the site header, services, FAQ,
certificates, reviews and the contact form recipient are read from that company.

### Tailwind CSS

Tailwind is compiled from the templates and `static-dev/js` into `static-dev/css/tailwind.css` (config in
`tailwind.config.js`). The built file is committed, so a server without Node serves it as is. After adding or
changing classes rebuild it and commit the result (Node 18+):

```bash
npm ci && npm run build        # npm run watch rebuilds on every change while editing
```

## User guide (PDF)

`docs/guide/build_guide.py` renders an illustrated guide for every role (visitor, chat operator, dealer,
superuser) in Russian and Uzbek. It takes annotated screenshots from the local Docker stack and lays
them out with Chromium:

```bash
pip install playwright pypdf && playwright install chromium
python docs/guide/build_guide.py shots            # screenshots -> docs/guide/dist/
GUIDE_CREDENTIALS=creds.json python docs/guide/build_guide.py pdf   # guide-ru.pdf, guide-uz.pdf
```

`creds.json` lists the accounts printed in the first chapter; `docs/guide/dist/` is ignored by git.

## Roles

| Role | How it is set | Access |
| --- | --- | --- |
| Visitor | — | public pages, reviews form, contact form, chat widget |
| Chat operator | `is_staff`, not `is_dealer` | login → operator chat page `/chat/chat-list/`; admin sections by permissions |
| Dealer | `is_staff` + `is_dealer`, owns a company | login → admin limited to the own company's records |
| Superuser | `is_superuser` | everything, including users and chat history |

## Environment

See [`.env.example`](.env.example). Key variables: `DJANGO_SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `DB_*`,
`REDIS_URL`, `CHAT_ADMIN_MAX_ACTIVE`, `EMAIL_*` and `DEFAULT_FROM_EMAIL` (contact form letters),
`CURRENCY_EXCHANGE_URL`.

## Production

The server runs the app under its own Linux user (`allintorg`) from `/home/allintorg`:

- `allintorg.service` — Gunicorn on `/run/allintorg.sock` (HTTP);
- `allintorg-ws.service` — Daphne on `/run/allintorg-ws/daphne.sock` (WebSocket, `/ws/`), see [`deploy/`](deploy/);
- Nginx serves `/static/` and `/media/` and proxies the rest (config in `deploy/nginx-allintorg.conf`);
- Redis (database 3) keeps chat presence and the channel layer.

Deploy a branch with:

```bash
bash /home/allintorg/deploy/deploy.sh main
```

It pulls the branch, installs requirements, rebuilds the Tailwind stylesheet when `npm` is installed on the server,
runs migrations, `collectstatic` and `compilemessages`, installs the daphne unit and the nginx site, and restarts both
services. HTTPS via certbot (`certbot --nginx`).

## License

Copyright (c) 2025-2026 Ulugbek Umaraliyev. All rights reserved. See [LICENSE](LICENSE).
