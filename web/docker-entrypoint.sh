#!/bin/sh
# Geliştirme konteyneri başlangıcı.
# node_modules ayrı bir Docker volume'unda durur; biri yeni paket eklediyse
# (package-lock.json değiştiyse) burada otomatik olarak yeniden kurulur.
set -e
if ! sha1sum -c node_modules/.lock-hash >/dev/null 2>&1; then
  echo "package-lock.json hat sich geändert – installiere Abhängigkeiten neu ..."
  npm ci --no-audit --no-fund
  sha1sum package-lock.json > node_modules/.lock-hash
fi
exec npm run dev -- --hostname 0.0.0.0 --port 3000
