#!/usr/bin/env bash
# Deploys a branch to the production server (run as root on the server).
#
#   bash /home/allintorg/deploy/deploy.sh main
#
# Steps: pull the branch into /home/allintorg, install requirements, rebuild the Tailwind stylesheet when npm is
# installed (otherwise the committed static-dev/css/tailwind.css is served), migrate, collectstatic,
# compile translations, install the daphne unit and the nginx site, restart gunicorn and daphne.
set -euo pipefail

BRANCH="${1:-main}"
APP_USER=allintorg
APP_HOME=/home/$APP_USER
VENV=$APP_HOME/.venv
run() { sudo -u $APP_USER "$@"; }

cd "$APP_HOME"
git fetch --all --prune
git checkout -q "$BRANCH"
git reset -q --hard "origin/$BRANCH"
chown -R $APP_USER:$APP_USER .git
chown -R $APP_USER:$APP_USER --from=root .

run "$VENV/bin/pip" install -q -r requirements.txt
if command -v npm >/dev/null; then
  sudo -u $APP_USER -H npm ci --no-audit --no-fund >/dev/null
  sudo -u $APP_USER -H npm run build >/dev/null
fi
run "$VENV/bin/python" manage.py migrate --noinput
run "$VENV/bin/python" manage.py collectstatic --noinput --clear
run "$VENV/bin/python" manage.py compilemessages >/dev/null
chgrp -R www-data static media

install -m 644 deploy/allintorg-ws.service /etc/systemd/system/allintorg-ws.service
if ! grep -qs ssl_certificate /etc/nginx/sites-available/allintorg; then
  install -m 644 deploy/nginx-allintorg.conf /etc/nginx/sites-available/allintorg
fi
ln -sf /etc/nginx/sites-available/allintorg /etc/nginx/sites-enabled/allintorg

systemctl daemon-reload
systemctl enable -q allintorg-ws.service
systemctl restart allintorg.service allintorg-ws.service
nginx -t && systemctl reload nginx
systemctl --no-pager --lines=0 status allintorg.service allintorg-ws.service | grep -E "\.service|Active"
