#!/usr/bin/env python3
"""Render the design-canvas pages (.dc.html) into a plain static website."""
import hashlib
import html, json, os, re, shutil, subprocess, sys

SRC = sys.argv[1]   # folder with *.dc.html
OUT = sys.argv[2]   # output site folder
ASSETS = sys.argv[3]  # folder with images

PAGES = {  # source -> (output file, page title)
    'Main.dc.html': ('index.html', 'SuRe Lab · Superintelligence Representation Lab'),
    'People.dc.html': ('people.html', 'People · SuRe Lab'),
    'Publications.dc.html': ('publications.html', 'Publications · SuRe Lab'),
    'Join.dc.html': ('join.html', 'Join us · SuRe Lab'),
    'Seminars.dc.html': ('seminars.html', 'Seminars · SuRe Lab'),
}
BLOBS = {
    '/_blob/a3ee0678477709fd1e4950324c257fd4': 'images/lab/2026-12-19_wedding.jpg',
    '/_blob/54cf152f5532ebe26283adb9509a5b8d': 'images/lab/2026-04_jisoo_wedding.jpg',
    '/_blob/20361d9ed9564fc8f826743ea95d2bdb': 'images/lab/2025-02_graduation.jpg',
    '/_blob/4ffade9ff98f067c8cc0806e17116472': 'images/lab/2024-06-18_seattle2.jpg',
    '/_blob/8cd1b60e931f8037b67fbad209610e26': 'images/lab/2024-05-07_iclr.jpg',
    '/_blob/a3a9dab05a011792ca44a45615f3d8ea': 'images/lab/2018-09-10_eccv.jpg',
    '/_blob/49b4cf2866d02bcdfdf41234ee9b3e35': 'images/lab/2018-03-24_campus.jpg',
    '/_blob/1b5f1688d60576a32b007d16ab2b6251': 'images/lab/2017-10-26_iccv.jpg',
    '/_blob/56d84c8b0171137a81f72fe02728dfad': 'images/lab/2016-10-13_amsterdam.jpg',
    '/_blob/dfa2e72d32d3fa5b23dd352de80d92ec': 'images/lab/2013-06-01_homecoming_hike.jpg',
    '/_blob/0409f7454b4105734a2f3d1a7cf03a56': 'images/lab/2013-06-25_hallasan.jpg',
    '/_blob/818da920b90f1105febc487ab0a0e1d2': 'images/lab/2023-06-10_homecoming.jpg',
    '/_blob/f417ea441167bda0bee81cc55ff58b73': 'images/lab/2015-09-19_tip_dinner.jpg',
    '/_blob/c41825ee574ddcd2305c3f9452f0d5a4': 'images/lab/2012-07-24_workshop.jpg',
    '/_blob/d14812de4321dea9eda3e8ced75774af': 'images/lab/2012-02-24_graduation.jpg',
    '/_blob/08db0974bd99d612abec2b3cf2613a4f': 'images/lab/2012-09-30_keywest.jpg',
    '/_blob/c6912a5afdcebd7323c604867e150251': 'images/lab/2012-07-23_rafting.jpg',
    '/_blob/157ca248fed8ae556110a9b489eef988': 'images/lab/2011-08-29_rafting.jpg',
    '/_blob/e8a992ce74d4fb2e407c5270611e41e0': 'images/lab/2011-03-12_hiking.jpg',
    '/_blob/1dbf19ab7acb30caa5e6b3870b4859ce': 'images/lab/2011-02-25_graduation.jpg',
    '/_blob/45ae452fd8a23bbe2a777e89d1011187': 'images/lab/2010_hiking.jpg',
    '/_blob/cd3e8cc7bc2cc7abfadc189de70bb937': 'images/lab/2009-07-10_summer_mt.jpg',
    '/_blob/b53fed6a6ecfa101327a6715b72f657b': 'images/lab/2008-10-12_icip.jpg',
    '/_blob/d04874c91419641bc29f1bd5cf0e07ce': 'images/lab/2008_mt.jpg',
    '/_blob/1ade60e518ada71cb101374aa0c2d61e': 'images/lab/2007-02-06_muju_ski.jpg',
    '/_blob/b5bf79403b6fa50453c2e985f52e4820': 'images/lab/2025-09_icip_anchorage.jpg',
    '/_blob/6a35856ba09d17c2bef2fdf800c47315': 'images/lab/2022-10-18_icip_bordeaux.jpg',
    '/_blob/be267d10a5765ccf35892956972cbc6e': 'images/lab/2019-11-19_apsipa_lanzhou.jpg',
    '/_blob/e1420e6aa4118caba8aacb0b4c610595': 'images/lab/2018-02_ipiu_jeju.jpg',
    '/_blob/56776ddf7da93b912db9d221f06e28ef': 'images/lab/2019-06_cvpr_longbeach.jpg',
    '/_blob/6473b35afd2e7ce437167c0cefdea780': 'images/lab/2007-07-12_beomeosa.jpg',
    '/_blob/1b38c806437e8ab963e5cf9a103d928d': 'images/lab/2007-07-12_haeundae.jpg',
    '/_blob/3b92622e41f97326d3d5142a58f3fbbc': 'images/lab/2025-06-13_homecoming.jpg',
    '/_blob/10f937de9d8bf345ce22b847e62fbe09': 'images/lab/2013-01-08_lab_panorama.jpg',
    '/_blob/f702972512ab10b12e6d0a246e10f2a5': 'images/lab/2026-12-21_lab_today.jpg',
    '/_blob/714e76e1b57acf24b235b21f230e05e7': 'images/lab/2024-05-29_phd_graduation.jpg',
    '/_blob/e90995eafa321d24ce868aca00ddf2c2': 'images/lab/2023-10_iccv_paris.jpg',
    '/_blob/c99dabbd8546cf387a71398e5e1269e7': 'images/lab/2022-06_cvpr_neworleans_hall.jpg',
    '/_blob/f22d9665f05cd984402a90fe529f9409': 'images/lab/2020-03-26_screen_baseball.jpg',
    '/_blob/0e54377821f3fd09ae4b941900830591': 'images/lab/2023-02-09_hallasan.jpg',
    '/_blob/4b1018466f99ea89e275d6d272a0776a': 'images/lab/2021-10-07_lunch.jpg',
    '/_blob/bb6ba7ec82b381ae4d695d4aea3a803a': 'images/lab/2020-04-15_han_river_ride.jpg',
    '/_blob/4ce171f50d897eeaedf1c1d93d2dcc5b': 'images/lab/2014-04-26_homecoming.jpg',
    '/_blob/e4ad009a9491ef69b40d44442f11c0a7': 'images/lab/2011-09_icip_brussels.jpg',
    '/_blob/6825f9880ae7a9c04e173b8730de87ed': 'images/lab/2008-03_dinner.jpg',
    '/_blob/f4d481e338ed26509c5cd48874b27bda': 'images/lab/2008-02-25_marcelo.jpg',
    '/_blob/eb78a1e16175a13c8873a8f7041376aa': 'images/cskim.jpg',
    '/_blob/783912d736126c95b5de85192345e40a': 'images/people/jiwon_kim.jpg',
    '/_blob/09bf4bf43c3dff5297d26a142de54c83': 'images/people/junhyeok_heo.jpg',
    '/_blob/1b074af8ee16053049137c13335e7093': 'images/people/youngeon_kim.jpg',
    '/_blob/d7fdd4f5d7154b88cba05ed9cb625c17': 'images/people/minseo_cho.jpg',
    '/_blob/311cec25340ae8e15078fa79a2401e47': 'images/people/jinwon_ko.jpg',
    '/_blob/d61b903427a072803e5614a7b570b9a9': 'images/people/jaeseok_jang.jpg',
    '/_blob/5c749ba680f200760b3a82e4e8cbf377': 'images/people/seungmin_jeon.jpg',
    '/_blob/bb01036d2bcbcdc07958dbd3c2262285': 'images/people/donghyun_son.jpg',
    '/_blob/3104470b54c6270561a1d031b57ab750': 'images/people/hanbin_jeon.jpg',
    '/_blob/02c51b7c8286099bf0f76c6dc2251378': 'images/people/jintae_kim.jpg',
    '/_blob/96692bd09297d2354f27be5a82cf32e3': 'images/people/beomjun_shim.jpg',
    '/_blob/8249f3ddf6b9a3d8fda4bf3808255d10': 'images/people/seunggyun_woo.jpg',
    '/_blob/0a533688c2e34ef1652d2de64f81dcbc': 'images/people/chaewon_lee.jpg',
    '/_blob/d1353520c4fd854a6019c7cc62e7800b': 'images/people/saam.jpg',
    '/_blob/ec5ced9bdc459e3e62013aa2f28ddf38': 'images/people/thinh_nguyen.jpg',
    '/_blob/5583ebb25b09567b8a8654c6176e422a': 'images/card_order.svg',
    '/_blob/e94a593d9b08112bc906aab7616e7bae': 'images/card_compress.svg',
    '/_blob/0687550905e7399cd1c8c2c51ee1ffcc': 'images/card_vision.svg',
    '/_blob/b1e2f391931276083dac1048d7d894e7': 'images/hero.svg',
    '/_blob/83b91072d1403df0a48cb584c65ba301': 'images/sel/bli.jpg',
    '/_blob/ccb93590fcaeae9dae3b5b572996fd34': 'images/sel/conord.jpg',
    '/_blob/e40b11f7ef250d51daa900c0d772d3e8': 'images/sel/gol.jpg',
    '/_blob/2db5780d7e32c1e1e9c30a72d63029c8': 'images/sel/dpict.jpg',
    '/_blob/fd29455553f5810313fd228ea9e24e44': 'images/sel/ol.jpg',
    '/_blob/f974175da39b420d18efb99c63e7a00e': 'images/sel/brs.jpg',
}

DOTS = ''.join(f'<circle cx="{x}" cy="{y}" r="7" fill="{c}"/>' for x, y, c in [
    (12, 12, '#D6D3CE'), (36, 12, '#D6D3CE'), (60, 12, '#862633'), (12, 36, '#D6D3CE'), (36, 36, '#862633'),
    (60, 36, '#862633'), (12, 60, '#862633'), (36, 60, '#862633'), (60, 60, '#862633')])
FAVICON = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 72 72">{DOTS}</svg>'

PUB_FILTER_JS = """<script>
(function () {
  var btns = document.querySelectorAll('[data-filter]');
  function show(k) {
    btns.forEach(function (b) {
      var on = b.getAttribute('data-filter') === k;
      b.style.background = on ? '#17171B' : '#FFFFFF';
      b.style.color = on ? '#FFFFFF' : '#17171B';
      b.style.borderColor = on ? '#17171B' : '#D6D3CE';
    });
    document.querySelectorAll('[data-kind]').forEach(function (r) {
      r.style.display = (k === 'all' || r.getAttribute('data-kind') === k) ? '' : 'none';
    });
    document.querySelectorAll('[data-year]').forEach(function (y) {
      var any = Array.prototype.some.call(y.querySelectorAll('[data-kind]'), function (r) { return r.style.display !== 'none'; });
      y.style.display = any ? '' : 'none';
    });
  }
  btns.forEach(function (b) { b.addEventListener('click', function () { show(b.getAttribute('data-filter')); }); });
})();
</script>"""


PHOTO_JS = """<script>
(function(){var W=document.querySelectorAll('.album-wrap');for(var w=0;w<W.length;w++)(function(wrap){
var box=wrap.querySelector('.album'),tr=wrap.querySelector('.album-track'),nav=wrap.querySelector('.album-nav');if(!box||!tr)return;
var a=Array.prototype.slice.call(tr.children);for(var c=a.length-1;c>0;c--){var r=Math.floor(Math.random()*(c+1)),x=a[c];a[c]=a[r];a[r]=x;}var U=[],K={};for(c=0;c<a.length;c++){var pr=(a[c].getAttribute('data-pair')||'').split(':');if(pr[0]){if(!K[pr[0]]){K[pr[0]]=[];U.push(K[pr[0]]);}K[pr[0]].push(a[c]);}else U.push([a[c]]);}for(c=0;c<U.length;c++){U[c].sort(function(x,y){return (+(x.getAttribute('data-pair')||'').split(':')[1]||0)-(+(y.getAttribute('data-pair')||'').split(':')[1]||0);});for(var e=0;e<U[c].length;e++)tr.appendChild(U[c][e]);}
var it=tr.children,n=it.length,i=0,G=16,timer=null,hover=false;
function vis(){var x=window.innerWidth;return Math.min(n,x<640?1:(x<960?2:3));}
function lay(){var v=vis();for(var k=0;k<n;k++)it[k].style.flex='0 0 calc((100% - '+((v-1)*G)+'px) / '+v+')';
box.style.maxWidth=(n==1?'820px':'');if(nav)nav.style.display=(n>v?'flex':'none');if(i>n-v)i=Math.max(0,n-v);go();}
function go(){var w=it[0]?it[0].getBoundingClientRect().width:0;tr.style.transform='translateX('+(-i*(w+G))+'px)';}
function step(d){var v=vis();if(n<=v)return;i=(i+d+(n-v+1))%(n-v+1);go();}
function start(){if(timer)clearInterval(timer);if(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches)return;timer=setInterval(function(){if(!hover)step(1);},5000);}
var p=wrap.querySelector('.album-prev'),q=wrap.querySelector('.album-next');
if(p)p.addEventListener('click',function(){step(-1);start();});if(q)q.addEventListener('click',function(){step(1);start();});
box.addEventListener('mouseenter',function(){hover=true;});box.addEventListener('mouseleave',function(){hover=false;});
window.addEventListener('resize',lay);lay();start();})(W[w]);})();
</script>"""

SEASON_JS = """<script>
(function(){
// Korean holidays (KASI): [Seollal day, Chuseok day], 2026-2031. Extend this table for later years.
var L={2026:['02-17','09-25'],2027:['02-07','09-15'],2028:['01-27','10-03'],2029:['02-13','09-22'],2030:['02-03','09-12'],2031:['01-23','10-01']};
var now=new Date(Date.now()+9*3600*1000),y=now.getUTCFullYear(),m=now.getUTCMonth(),d=now.getUTCDate(),t=Date.UTC(y,m,d),s='';
function near(md){if(!md)return false;var c=Date.UTC(y,+md.slice(0,2)-1,+md.slice(3));return Math.abs(t-c)<=3*86400000;}
var h=L[y]||[];
if(near(h[0]))s='seollal';else if(near(h[1]))s='chuseok';
else if(m===11&&d<=25)s='xmas';else if(m===11||(m===0&&d<=10))s='ny';
else if(m===2&&d<=7)s='spring';else if(m===8&&d<=7)s='fall';
if(s)document.body.setAttribute('data-season',s);
var ts=now.toISOString().slice(0,16),n=document.querySelectorAll('.news,.dated');for(var k=0;k<n.length;k++){var a=n[k].getAttribute('data-from')||'0000',z=n[k].getAttribute('data-until')||'9999';if(ts.slice(0,a.length)>=a&&ts.slice(0,z.length)<=z)n[k].classList.add('on');}
var e=document.querySelectorAll('.cur-year');for(var i=0;i<e.length;i++)e[i].textContent=y;e=document.querySelectorAll('.ny-year');for(i=0;i<e.length;i++)e[i].textContent=m===11?y+1:y;
})();
</script>"""


def render_vals(script):
    js = ('class DCLogic{constructor(){this.props={};this.state={}}setState(){}}\n' + script +
          '\nprocess.stdout.write(JSON.stringify(new Component().renderVals(),(k,v)=>typeof v==="function"?undefined:v));')
    return json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout)


def lookup(path, ctx):
    path = path.strip()
    if path in ('true', 'false'):
        return path == 'true'
    cur = None
    parts = path.split('.')
    for scope in reversed(ctx):
        if parts[0] in scope:
            cur = scope[parts[0]]
            break
    else:
        raise KeyError(path)
    for p in parts[1:]:
        cur = cur[p]
    return cur


def fill_holes(text, ctx):
    return re.sub(r'\{\{\s*([\w.$]+)\s*\}\}', lambda m: html.escape(str(lookup(m.group(1), ctx)), quote=True), text)


def render(tpl, ctx):
    out = []
    i = 0
    while True:
        j = tpl.find('<sc-for', i)
        if j < 0:
            out.append(fill_holes(tpl[i:], ctx))
            break
        out.append(fill_holes(tpl[i:j], ctx))
        tag_end = tpl.index('>', j)
        tag = tpl[j:tag_end + 1]
        depth, k = 1, tag_end + 1
        while depth:
            o = tpl.find('<sc-for', k)
            c = tpl.find('</sc-for>', k)
            if o != -1 and o < c:
                depth += 1
                k = o + 7
            else:
                depth -= 1
                k = c + 9
        body = tpl[tag_end + 1:k - 9]
        lst = lookup(re.search(r'list="\{\{\s*([\w.$]+)\s*\}\}"', tag).group(1), ctx)
        name = re.search(r'as="(\w+)"', tag).group(1)
        for idx, item in enumerate(lst):
            out.append(render(body, ctx + [{name: item, '$index': idx}]))
        i = k
    return ''.join(out)


def asset_ver(path):
    """Cache-busting suffix from the source file's content, so browsers fetch a changed image."""
    rel = path[len('images/'):] if path.startswith('images/') else path
    if rel == 'cskim.jpg':
        rel = 'cskim2.jpg'
    f = os.path.join(ASSETS, rel)
    if not os.path.exists(f):
        return ''
    return '?v=' + hashlib.md5(open(f, 'rb').read()).hexdigest()[:8]


def build_page(src_name, out_name, title):
    s = open(os.path.join(SRC, src_name), encoding='utf-8').read()
    helmet = re.search(r'<helmet>(.*?)</helmet>', s, re.S).group(1)
    body = re.search(r'<x-dc>(.*?)</x-dc>', s, re.S).group(1)
    body = re.sub(r'<helmet>.*?</helmet>', '', body, flags=re.S)
    script = re.search(r'<script type="text/x-dc" data-dc-script[^>]*>(.*?)</script>', s, re.S).group(1)
    vals = render_vals(script)
    body = re.sub(r'\s(hint-[\w-]+|onClick)="[^"]*"', '', body)
    body = render(body, [vals])
    for blob, path in BLOBS.items():
        body = body.replace(blob, path + asset_ver(path))
    for src, (dst, _) in PAGES.items():
        body = body.replace(f'href="{src}', f'href="{dst}')
    body = body.replace('href="#" style="color: #862633; border-bottom', f'href="{out_name}" style="color: #862633; border-bottom')
    body = body.replace('<a href="#" style="display: flex; align-items: center; gap: 12px">', '<a href="index.html" style="display: flex; align-items: center; gap: 12px">')
    body += SEASON_JS + PHOTO_JS
    if src_name == 'Publications.dc.html' and 'data-filter' in body:
        body += PUB_FILTER_JS
    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="SuRe Lab (Superintelligence Representation Lab), School of Electrical Engineering, Korea University. Order learning, learned compression, and visual understanding.">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
{helmet.strip()}
</head>
<body>
{body.strip()}
</body>
</html>
'''
    assert '{{' not in page and '<sc-for' not in page and '.dc.html' not in page and '/_blob/' not in page, out_name
    open(os.path.join(OUT, out_name), 'w', encoding='utf-8').write(page)


os.makedirs(os.path.join(OUT, 'images'), exist_ok=True)
for src, (dst, title) in PAGES.items():
    build_page(src, dst, title)
shutil.copy(os.path.join(ASSETS, 'cskim2.jpg'), os.path.join(OUT, 'images', 'cskim.jpg'))
shutil.copy(os.path.join(ASSETS, 'hero.svg'), os.path.join(OUT, 'images', 'hero.svg'))
for _n in ('order','compress','vision'): shutil.copy(os.path.join(ASSETS, f'card_{_n}.svg'), os.path.join(OUT, 'images', f'card_{_n}.svg'))
if os.path.isdir(os.path.join(ASSETS, 'lab')): shutil.copytree(os.path.join(ASSETS, 'lab'), os.path.join(OUT, 'images', 'lab'), dirs_exist_ok=True)
shutil.copytree(os.path.join(ASSETS, 'people'), os.path.join(OUT, 'images', 'people'), dirs_exist_ok=True)
shutil.copytree(os.path.join(ASSETS, 'sel'), os.path.join(OUT, 'images', 'sel'), dirs_exist_ok=True)
open(os.path.join(OUT, 'favicon.svg'), 'w').write(FAVICON)
open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\n')
print('built', sorted(os.listdir(OUT)))
