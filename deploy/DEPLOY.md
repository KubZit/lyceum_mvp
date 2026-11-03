# Deploying to account.cajk.org

Target: Ubuntu 24.04, Python 3.12, custom nginx at `/opt/nginx`, TLS fronted by
sslh. The app runs as **gunicorn** (systemd, user `deploy`) on
`127.0.0.1:8017`, reverse-proxied by nginx with **mutual TLS** (client cert
from `ca-cajk.crt` required). Static files are served by **WhiteNoise**.

All files referenced below live in this `deploy/` folder.

## 0. DNS + TLS certificate (once)

1. Point `account.cajk.org` (A + AAAA) at the server.
2. Issue the cert with your usual acme.sh workflow, as root, e.g.:
   ```bash
   sudo /root/.acme.sh/acme.sh --issue -d account.cajk.org <your-usual-flags>
   ```
   The nginx vhost expects `/root/.acme.sh/account.cajk.org_ecc/fullchain.cer`
   and `account.cajk.org.key` (the standard acme.sh ECC layout here).

## 1. Code + virtualenv

```bash
sudo install -d -o deploy -g deploy /var/www/account.cajk.org
sudo -u deploy git clone <repo-url> /var/www/account.cajk.org   # or rsync the app/ folder
cd /var/www/account.cajk.org
sudo -u deploy python3.12 -m venv .venv
sudo -u deploy .venv/bin/pip install -U pip
sudo -u deploy .venv/bin/pip install -r requirements.txt
```

## 2. Environment file

```bash
sudo cp deploy/account-cajk.env.example /etc/account-cajk.env
sudo .venv/bin/python -c "import secrets; print('DJANGO_SECRET_KEY=' + secrets.token_urlsafe(64))"
# paste that key into /etc/account-cajk.env, then lock it down:
sudo chown root:deploy /etc/account-cajk.env
sudo chmod 640 /etc/account-cajk.env
```

## 3. Database + static + first admin

```bash
cd /var/www/account.cajk.org
set -a; . /etc/account-cajk.env; set +a
sudo -u deploy -E .venv/bin/python manage.py migrate
sudo -u deploy -E .venv/bin/python manage.py collectstatic --noinput
sudo -u deploy -E .venv/bin/python manage.py createsuperuser   # or: seed_demo (demo data)
```

## 4. systemd service

```bash
sudo cp deploy/systemd/account-cajk.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now account-cajk
systemctl status account-cajk --no-pager
curl -sS -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8017/ucet/login/   # expect 200
```

## 5. nginx vhost

```bash
sudo cp deploy/nginx/015-account.cajk.org /opt/nginx/conf/sites-available/
sudo ln -s ../sites-available/015-account.cajk.org \
           /opt/nginx/conf/sites-enabled/015-account.cajk.org
sudo /opt/nginx/sbin/nginx -t          # config test
sudo /opt/nginx/sbin/nginx -s reload
```

## 6. Verify end to end

```bash
# Without a client cert -> expect 400 "No required SSL certificate was sent":
curl -sS -o /dev/null -w "%{http_code}\n" https://account.cajk.org/

# With your client cert (as a browser would, or via curl):
curl --cert client.pem --key client.key https://account.cajk.org/ucet/login/
```

## Updating later

```bash
cd /var/www/account.cajk.org
sudo -u deploy git pull
sudo -u deploy .venv/bin/pip install -r requirements.txt
set -a; . /etc/account-cajk.env; set +a
sudo -u deploy -E .venv/bin/python manage.py migrate
sudo -u deploy -E .venv/bin/python manage.py collectstatic --noinput
sudo systemctl restart account-cajk
```

## Notes / knobs

- **Port 8017** is arbitrary but currently free. If it clashes, change it in
  both `systemd/account-cajk.service` and `nginx/015-account.cajk.org`.
- **SQLite** is fine for this app's traffic. If you ever want Postgres (it's
  installed), switch `DATABASES` and add `psycopg[binary]`; nothing else
  changes.
- Real client IP: sslh fronts :443, so `X-Real-IP` may show `127.0.0.1` unless
  sslh is in transparent/PROXY mode. Not relevant to app correctness here.
- The client-cert check is enforced **at nginx** (`ssl_verify_client on`). The
  app still uses its own password login — the cert is an extra gate at the edge.
