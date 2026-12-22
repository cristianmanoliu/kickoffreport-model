# kickoffreport.com farewell site

Static single-page archive served by Caddy on the Hetzner VM (`fin@204.168.251.20`).

## Files

- `index.html`: page content. Self-contained: inline CSS, no scripts, no external assets, no analytics.
- `Caddyfile`: copy of `/etc/caddy/Caddyfile` on the VM.

## Deploy (on the VM as `fin`, with `sudo`)

Install Caddy and open the web ports:

```bash
sudo apt-get install -y caddy
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
```

Install the page and config:

```bash
sudo install -d -o root -g root -m 0755 /srv/kickoffreport.com
sudo install -o root -g root -m 0644 index.html /srv/kickoffreport.com/index.html
sudo install -o root -g caddy -m 0640 Caddyfile /etc/caddy/Caddyfile
sudo caddy validate --config /etc/caddy/Caddyfile
sudo systemctl reload caddy
```

Caddy runs as user `caddy` and only serves files from `/srv/kickoffreport.com`. It does not proxy to any other service.

## DNS (Hostinger hPanel)

Nameservers: `byte.dns-parking.com`, `pixel.dns-parking.com`.

| Name | Type | Value |
| --- | --- | --- |
| `@` | A | `204.168.251.20` |
| `@` | AAAA | delete the old Hostinger record, or use `2a01:4f9:c015:b024::1` (VM IPv6) |
| `www` | CNAME | `kickoffreport.com` (keep) |

Keep MX, TXT and all other records unchanged. Caddy obtains and renews certificates automatically for `kickoffreport.com` and `www.kickoffreport.com` once DNS points to the VM. If the certificate is not ready within 2 minutes of the DNS change, run `sudo systemctl reload caddy` to retry immediately.

## Verify

```bash
curl -sSI https://kickoffreport.com/
curl -sS https://kickoffreport.com/ | grep -F 'https://github.com/cristianmanoliu/kickoffreport-model'
curl -sSI https://www.kickoffreport.com/
dig +short A kickoffreport.com
dig +short AAAA kickoffreport.com
```

## Rollback

Stop Caddy and close the ports:

```bash
sudo systemctl disable --now caddy
sudo ufw delete allow 80/tcp
sudo ufw delete allow 443/tcp
```

Then restore the previous DNS records in Hostinger hPanel:

| Name | Type | Previous value |
| --- | --- | --- |
| `@` | A | `82.198.229.161` |
| `@` | AAAA | `2a02:4780:3f:2247:0:1561:4da4:2` |
