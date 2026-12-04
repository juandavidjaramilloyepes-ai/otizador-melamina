import sys,os,json
from PIL import Image,ImageDraw
src,out=sys.argv[1],sys.argv[2]
os.makedirs(out,exist_ok=True)
s=open(src).read()
def rep(a,b):
    global s
    assert s.count(a)==1,a; s=s.replace(a,b)
rep('Toma una foto del mueble, de un plano a mano o de una lista de medidas. Claude propone el despiece con cantos, o mides tú sobre la foto.',
    'Para pasar un despiece escrito a mano, sin costo: abre la foto con <b>Google Lens</b> (Android) o <b>Texto en vivo</b> (iPhone), copia el texto y pégalo en Piezas › Escribir despiece rápido. También puedes dictarlo con el micrófono del teclado. Aquí abajo puedes medir sobre una foto.')
i=s.index('  <p class="note">Listas a mano:');j=s.index('</p>',i)+5;s=s[:i]+s[j:]
rep("<h1>Foto del mueble</h1>","<h1>Medir con foto</h1>")
rep("if(!C||!C.use){$('aiNo').hidden=false;return}","if(!C||!C.use){return}")
rep('<p class="note" id="aiNo" hidden>La lectura automática con Claude funciona al abrir esta app dentro de Claude (web o app del celular). Puedes medir sobre la foto aquí abajo.</p>','<p class="note" id="aiNo" hidden></p>')
rep("$('aiNo').hidden=!!sample;","$('aiNo').hidden=true;")
head='''<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#17181a">
<meta name="description" content="Cotiza muebles en melamina desde el celular: piezas, cantos, plano de corte y presupuesto.">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Cotizador">
<style>[hidden]{display:none!important}img{max-width:100%}:root{padding:env(safe-area-inset-top,0) 0 0}</style>
'''
s=s.replace('<meta name="claude:viewport-fit-sides" content="cover">\n','').replace('<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n','')
t_end=s.index('</title>')+8
s=head+s[:t_end]+'\n'+s[t_end:]
s=s.replace('<header class="top">','</head><body>\n<header class="top">',1)
s+='''
<script>if('serviceWorker' in navigator){addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}))}</script>
</body></html>
'''
open(os.path.join(out,'index.html'),'w').write(s)
json.dump({"name":"Cotizador Melamina","short_name":"Cotizador","description":"Presupuestos de muebles en melamina: piezas, cantos, plano de corte y precio.","start_url":"./","scope":"./","display":"standalone","orientation":"portrait","background_color":"#ffffff","theme_color":"#17181a","lang":"es",
 "icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png"},{"src":"icon-maskable-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]},
 open(os.path.join(out,'manifest.webmanifest'),'w'),ensure_ascii=False,indent=1)
open(os.path.join(out,'sw.js'),'w').write('''const V='cotizador-v2';
const CORE=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png','apple-touch-icon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;
  const u=new URL(e.request.url);
  if(u.origin===location.origin){ // red primero para recibir actualizaciones, cache si no hay internet
    e.respondWith(fetch(e.request).then(r=>{const cp=r.clone();caches.open(V).then(c=>c.put(e.request,cp));return r}).catch(()=>caches.match(e.request).then(r=>r||caches.match('index.html'))));
  }else if(/fonts\\.(googleapis|gstatic)\\.com$/.test(u.hostname)){
    e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request).then(res=>{const cp=res.clone();caches.open(V).then(c=>c.put(e.request,cp));return res})));
  }});
''')
def icon(size,pad_frac,path):
    S=size*4;im=Image.new('RGB',(S,S),'#17181a');d=ImageDraw.Draw(im)
    p=int(S*pad_frac);w=S-2*p
    bx,by,bw,bh=p+int(w*.18),p+int(w*.08),int(w*.64),int(w*.84)
    d.rectangle([bx,by,bx+bw,by+bh],fill='#eadfca')
    for k in range(6):
        x=bx+int(bw*(.15+k*.14));d.line([x,by+8,x,by+bh-8],fill='#d9c9aa',width=max(2,S//200))
    t=int(w*.06)
    d.rectangle([bx,by,bx+t,by+bh],fill='#c8102e')
    d.rectangle([bx,by,bx+bw,by+t],fill='#1565c0')
    d.rectangle([bx+bw-t,by,bx+bw,by+bh],fill='#c8102e')
    im.resize((size,size),Image.LANCZOS).save(os.path.join(out,path))
icon(192,.08,'icon-192.png');icon(512,.08,'icon-512.png');icon(512,.2,'icon-maskable-512.png');icon(180,.1,'apple-touch-icon.png')
