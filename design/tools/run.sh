#!/bin/bash
# usage: run.sh "<query string>" <tag> [seconds]
S="$(cd "$(dirname "$0")" && pwd)"
CH="/c/Program Files/Google/Chrome/Application/chrome.exe"
UD="$(cygpath -w "$S/chrome-profile-$2")"
rm -f "$S/out/$2_log.txt"
"$CH" --headless=new --disable-extensions --no-first-run --user-data-dir="$UD" --enable-unsafe-swiftshader --window-size=1300,1400 "http://127.0.0.1:8765/render.html?$1&tag=$2" >/dev/null 2>&1 &
PID=$!
for i in $(seq 1 "${3:-60}"); do
  sleep 1
  if grep -q "DONE\|ERR" "$S/out/$2_log.txt" 2>/dev/null; then break; fi
done
cat "$S/out/$2_log.txt" 2>/dev/null || echo "no log for $2"
kill $PID >/dev/null 2>&1
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | Where-Object { \$_.CommandLine -like '*chrome-profile-$2*' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force -ErrorAction SilentlyContinue }" >/dev/null 2>&1
rm -rf "$S/chrome-profile-$2" 2>/dev/null
