#!/usr/bin/env python3
"""Build index.html for GitHub Pages from the single-file game (the artifact source).

usage: python3 tools/build.py path/to/ktx-game.html
Wraps the game in a full HTML document with the PWA head, registers the
service worker, and bumps VERSION in sw.js plus version.json.
"""
import datetime, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(sys.argv[1], encoding="utf-8").read()

# the game file starts with its own <title> and the artifact-only viewport meta
src = re.sub(r"^<title>.*?</title>\s*", "", src, count=1, flags=re.S)
src = re.sub(r'<meta name="claude:viewport-fit-sides"[^>]*>\s*', "", src, count=1)
m = re.search(r"<style>.*?</style>", src, flags=re.S)
font_link = re.search(r'<link rel="stylesheet" href="https://fonts[^>]*>', src).group(0)
src = src.replace(font_link, "", 1)
style = m.group(0)
body = src.replace(style, "", 1).strip()

vfile = os.path.join(ROOT, "version.json")
ver = json.load(open(vfile))["version"] + 1 if os.path.exists(vfile) else 1
build = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d %H:%M")

head = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>KTX 기관사 · 서울→부산</title>
<meta name="description" content="KTX를 직접 운전해 할머니, 할아버지가 계신 부산까지 가는 아이용 기차 게임">
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#0b4ea2">
<link rel="icon" href="icons/icon-192.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="KTX 기관사">
<meta name="application-name" content="KTX 기관사">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<link rel="preconnect" href="https://fonts.googleapis.com">
{font_link}
<style>
/* page reset (the artifact host supplied this; the standalone app needs its own) */
:root{{color-scheme:light;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}}
html{{touch-action:manipulation;overscroll-behavior:none;-webkit-text-size-adjust:100%}}
body{{margin:0;font-size:14px;-webkit-tap-highlight-color:transparent;overscroll-behavior:none}}
img{{max-width:100%}}
[hidden]{{display:none!important}}
</style>
{style}
</head>
<body>
"""

tail = f"""
<script>
/* offline app: register the service worker; reload once when a new version takes over */
if("serviceWorker" in navigator){{
  var had=!!navigator.serviceWorker.controller,reloaded=false;
  navigator.serviceWorker.addEventListener("controllerchange",function(){{if(had&&!reloaded){{reloaded=true;location.reload();}}}});
  navigator.serviceWorker.register("sw.js",{{updateViaCache:"none"}}).then(function(r){{r.update();}}).catch(function(){{}});
}}
</script>
<!-- build {ver} · {build} -->
</body>
</html>
"""

open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(head + body + tail)
json.dump({"version": ver, "build": build}, open(vfile, "w"), ensure_ascii=False)
sw = os.path.join(ROOT, "sw.js")
s = open(sw, encoding="utf-8").read()
s = re.sub(r'const VERSION = "v\d+";', f'const VERSION = "v{ver}";', s)
open(sw, "w", encoding="utf-8").write(s)
print("built version", ver, build)
