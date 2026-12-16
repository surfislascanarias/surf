import urllib.request, urllib.parse, xml.etree.ElementTree as ET, re, json, html, pathlib, datetime, email.utils, unicodedata
sources=["https://fcsurf.es/feed/","https://www.fesurf.es/feed/","https://ibcworldtour.com/feed/"]
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
islands=r'canarias|canary islands|gran canaria|tenerife|lanzarote|fuerteventura|la palma|la gomera|el hierro|la graciosa|galdar|fronton king'
p=pathlib.Path("blog.html")
page=p.read_text()
items={}
success=0
for url in sources:
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"SurfIslasCanariasNews/1.0"}),timeout=25) as f:
   if urllib.parse.urlparse(f.url).hostname.removeprefix("www.") != urllib.parse.urlparse(url).hostname.removeprefix("www."): raise ValueError("Unexpected source")
   root=ET.fromstring(f.read(4000000))
  entries=root.findall("./channel/item")
  if root.tag!="rss": raise ValueError("Not RSS")
  success+=1
  for e in entries:
   title=e.findtext("title","").strip()
   link=e.findtext("link","").strip()
   desc=re.sub(r"<[^>]+>"," ",html.unescape(e.findtext("description","")))
   if not title or not re.search(islands,norm(title+" "+desc)): continue
   u=urllib.parse.urlparse(link)
   if u.scheme!="https" or not u.hostname or u.hostname.removeprefix("www.")!=urllib.parse.urlparse(url).hostname.removeprefix("www."): continue
   try: date=email.utils.parsedate_to_datetime(e.findtext("pubDate","")).astimezone(datetime.timezone.utc)
   except Exception: continue
   items[link]=(date,title,u.hostname)
 except Exception as exc: print(url,exc)
if not success: raise SystemExit("No official feeds available; retaining previous page")
if success<len(sources): raise SystemExit("Partial source failure; retaining previous page")
cards=[]
for link,(date,title,host) in sorted(items.items(),key=lambda x:x[1][0],reverse=True)[:40]:
 cards.append('<article class="news-card"><div><p class="eyebrow">'+html.escape(host)+' · '+date.strftime("%d/%m/%Y")+'</p><h3><a href="'+html.escape(link,quote=True)+'" rel="noopener noreferrer">'+html.escape(title)+'</a></h3><p>Publicación de la fuente oficial.</p></div></article>')
body='<p>Última consulta completa: '+datetime.datetime.now(datetime.timezone.utc).strftime("%d/%m/%Y %H:%M UTC")+'</p><div class="news-grid">'+(''.join(cards) or '<p>No se han localizado novedades canarias en los canales consultados.</p>')+'</div>'
p.write_text(re.sub(r'(?s)(<!-- OFFICIAL_NEWS_START -->).*?(<!-- OFFICIAL_NEWS_END -->)',lambda m:m[1]+body+m[2],page))
