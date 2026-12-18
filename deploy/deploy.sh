#!/usr/bin/env bash
# Deploys the current checkout to the production server (run as root on the server).
#
#   bash deploy/deploy.sh /path/to/fresh/checkout
#
# Steps: sync code into /home/allintorg, install requirements, migrate, collectstatic,
# install systemd units and the nginx site, restart gunicorn and daphne.
set -euo pipefail

SRC="${1:?path to the checkout to deploy}"
APP_USER=allintorg
APP_HOME=/home/$APP_USER
VENV=$APP_HOME/.venv

rsync -a --delete \
  --exclude '.git' --exclude '.env' --exclude 'media/' --exclude 'static/' --exclude 'db.sqlite3' \
  --exclude '__pycache__' --exclude 'docs/' \
  "$SRC"/ "$APP_HOME"/
chown -R $APP_USER:$APP_USER "$APP_HOME"

sudo -u $APP_USER "$VENV/bin/pip" install -q -r "$APP_HOME/requirements.txt"
cd "$APP_HOME"
sudo -u $APP_USER "$VENV/bin/python" manage.py migrate --noinput
sudo -u $APP_USER "$VENV/bin/python" manage.py collectstatic --noinput
sudo -u $APP_USER "$VENV/bin/python" manage.py compilemessages >/dev/null 2>&1 || true

install -m 644 "$APP_HOME/deploy/allintorg-ws.service" /etc/systemd/system/allintorg-ws.service
install -m 644 "$APP_HOME/deploy/nginx-allintorg.conf" /etc/nginx/sites-available/allintorg
ln -sf /etc/nginx/sites-available/allintorg /etc/nginx/sites-enabled/allintorg

systemctl daemon-reload
systemctl enable --now allintorg-ws.service
systemctl restart allintorg-ws.service allintorg.service
nginx -t && systemctl reload nginx
systemctl --no-pager --lines=0 status allintorg.service allintorg-ws.service | grep -E "allintorg|Active"
