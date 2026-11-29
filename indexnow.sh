#!/usr/bin/env bash
# indexnow.sh — powiadomienie Bing/Yandex (IndexNow) o zmienionych adresach
# Użycie: ./indexnow.sh https://www.getmarried.pl/strona.html [kolejne...]   lub   ./indexnow.sh --all
KEY="b2554db53f35d84e45e1b914e6a6471a"
HOST="www.getmarried.pl"
if [ "$1" = "--all" ]; then set -- $(curl -s https://$HOST/sitemap.xml | grep -o '<loc>[^<]*' | sed 's/<loc>//'); fi
[ $# -eq 0 ] && { echo "Użycie: ./indexnow.sh URL [URL...] | --all"; exit 1; }
URLS=$(printf '"%s",' "$@" | sed 's/,$//')
curl -s -X POST "https://api.indexnow.org/IndexNow" -H "Content-Type: application/json; charset=utf-8" \
  -d "{\"host\":\"$HOST\",\"key\":\"$KEY\",\"keyLocation\":\"https://$HOST/$KEY.txt\",\"urlList\":[$URLS]}" -w "\nHTTP %{http_code}\n"
