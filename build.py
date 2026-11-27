#!/usr/bin/env python3
import json, html, pathlib, shutil, re, hashlib
P=pathlib.Path(__file__).resolve().parent
M=json.loads((P/'DESIGN_ROUTE_MAP.json').read_text())
C=json.loads((P/'content.json').read_text())
D=P/'dist-v2'
def esc(s):
    return html.escape(str(s),quote=True)
def money(s):
    return esc(re.sub(r'(?<=\d) (?=\d|₽)', '\u00a0', s))
def price_display(s):
    parts=[]
    for part in s.split(' · '):
        match=re.search(r'\d[\d ]*\s*₽',part)
        if match:
            label=part[:match.start()].strip().rstrip('—').strip()
            parts.append(f'<span class="offer-part"><span class="offer-label">{esc(label)}</span><strong>{money(match.group())}</strong></span>')
        else:
            parts.append(f'<span class="offer-part">{esc(part)}</span>')
    return ''.join(parts)
def link(t,u,cls=""):
    return f'<a class="{cls}" href="{esc(u)}">{esc(t)}</a>'
def btn(t="Записаться на приём"):
    return link(t,'#callback','button')
def img(f,alt,cls="",lazy=True):
    return f'<img class="{cls}" src="/assets/{esc(f)}" alt="{esc(alt)}" '+('loading="lazy"' if lazy else 'fetchpriority="high"')+' decoding="async">'
def brand():
    pts=[(8,18,3.2),(15,13,3.6),(23,10,3.9),(32,9,4.1),(41,10,3.9),(49,13,3.6),(56,18,3.2),(8,30,3.2),(15,35,3.6),(23,38,3.9),(32,39,4.1),(41,38,3.9),(49,35,3.6),(56,30,3.2)]
    return '<span class="brand"><svg viewBox="0 0 64 48" aria-hidden="true">'+''.join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x,y,r in pts)+'</svg><b>Дентал <i>Кеа</i></b></span>'
phone=M['phoneCandidate']
display=f'+7 ({phone[2:5]}) {phone[5:8]}-{phone[8:10]}-{phone[10:12]}'
def call(label=display):
    return link(label,'tel:'+phone,'call')
def header(landing=True):
    actions=call()+ (link('Записаться','#callback','small-button') if landing else '')
    return '<header class="header">'+brand()+'<span class="location">Ростов-на-Дону<br>Стоматология</span><div class="header-actions">'+actions+'</div></header>'
def footer():
    return '<footer><p class="warning">Имеются противопоказания. Необходима консультация специалиста.</p><div class="footer-inner">'+brand()+'<div><p>ООО «МЕДЛАЙФ» · ИНН 6161081080<br>Лицензия Л041-01050-61/00316473</p><p>ООО «ДЕНТАЛКЕА» · ИНН 6143074996<br>Лицензия Л041-01050-61/00380136</p></div><div>'+link('Реквизиты','/requisites/')+'<br>'+link('Конфиденциальность','/privacy/')+'<br>'+call()+'</div></div></footer>'
def doc(title,body,theme=""):
    return f'<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow,noarchive"><title>{esc(title)} · Дентал Кеа</title><link rel="stylesheet" href="/assets/style.css"><script defer src="/assets/site.js"></script></head><body class="{theme}"><div class="preview-bar">Предпросмотр · отправка заявок отключена</div>{body}</body></html>'
def write(path,body):
    p=D/path.strip('/')/'index.html'
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(body)
def rows(rs):
    return '<dl class="price-list">'+''.join(f'<div><dt>{esc(k)}</dt><dd>{esc(v)} ₽</dd></div>' for k,v in rs)+'</dl>'
def section(id,kicker,title,inner,cls=""):
    return f'<section class="section {cls}" id="{id}"><div class="section-head"><span class="eyebrow">{esc(kicker)}</span><h2>{esc(title)}</h2></div><div class="section-content">{inner}</div></section>'
def material(e,id,title,rs,note=""):
    return section(id,"Материалы",title,rows(rs)+(f'<p class="note">{esc(note)}</p>' if note else '')+btn(e['hero']['cta']),"material")
def render(e):
    p=e['path']
    h=e['hero']
    c=C['entries'][p]
    other=c['other']
    theme=c['theme']
    photo=img(c['art'],c['caption'],'hero-img'+(' doctor-hero' if theme=='consult' else ''),False)
    details=h.get('detailsLink',{'label':'О стоимости','target':'#prices'})
    detail_link=link(details['label'],details['target'],'text-link')
    if theme=='consult':
        d=C['doctors'][c['doctors'][0]]
        artist_caption=esc(d['name'])+' · '+esc(d['role'])
    else:
        artist_caption='Иллюстративное изображение'
    hero=(
        '<main><section class="hero" aria-labelledby="service-title">'
        f'<div class="hero-copy"><h1 class="service-title" id="service-title">{esc(h["headline"])}</h1>'
        f'<p class="lead">{esc(c["lead"])}</p>'
        f'<p class="hero-desc">{esc(h["qualification"])}</p>'
        f'<div class="hero-price" aria-label="{esc(h["price"])}">{price_display(h["price"])}</div>'
        f'<div class="hero-actions">{btn(h["cta"])}{detail_link}</div>'
        f'<div class="hero-bottom">{link(other[1],other[0],"other-link")}</div></div>'
        f'<figure class="hero-art">{photo}<figcaption>{artist_caption}</figcaption></figure>'
        '</section>'
    )
    blocks={}
    blocks['methods']=section('methods','Метод',c['method'][0],f'<p class="intro">{esc(c["method"][1])}</p>'+ (img('jaw.webp','Иллюстрация All-on-4','method-img') if theme=='all' else '')+link(other[1],other[0],'text-link'),'method')
    blocks['materials']=section('materials','Выбор конструкции',c['method'][0],f'<p class="intro">{esc(c["method"][1])}</p><div class="inline-links">{link("Металлокерамика","#metal","text-link")}{link("Цирконий","#zirconia","text-link")}{link("Коронка на имплантате","#implant-crown","text-link")}</div>')
    for mid,m in C['materials'].items():
        blocks[mid]=material(e,mid,m['title'],m['rows'],m.get('note',''))
    material_links=''
    if e['family']=='prost':
        material_links='<div class="inline-links">'+''.join(link(m['title'],'#'+mid,'text-link') for mid,m in C['materials'].items())+'</div>'
    blocks['prices']=section('prices','Стоимость',c['priceTitle'],material_links+rows(c['prices'])+f'<p class="note">{esc(c["note"])}</p>'+btn(h['cta']),'prices')
    dr=''
    for key in c['doctors']:
        d=C['doctors'][key]
        portrait='' if theme=='consult' else img(d["image"],d["name"])
        dr+=f'<article id="doctor-{key}" class="doctor">{portrait}<div><span class="eyebrow">{esc(d["role"])}</span><h3>{esc(d["name"])}</h3><p>Приём на Орбитальной, 15</p>{btn(h["cta"])}</div></article>'
    blocks['doctor']=section('doctor','Специалисты','Встреча с вашим врачом',dr,'doctor-section')
    steps=''.join(f'<li><span>{n:02}</span><div><h3>{esc(t)}</h3><p>{esc(v)}</p></div></li>' for n,(t,v) in enumerate(c['steps'],1))
    blocks['process']=section('process','Ваш путь','С чего начинается лечение',f'<ol class="steps">{steps}</ol>')
    blocks['faq']=section('faq','Вопросы','Что важно знать',''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q,a in c['faq']))
    blocks['clinics']=section('clinics','Ростов-на-Дону','Дентал Кеа рядом с вами',f'<div class="clinic-photo">{img("clinic.webp","Вход в клинику на Орбитальной, 15")}{img("reception.webp","Ресепшен клиники на Орбитальной, 15")}</div><p class="note">На фотографиях — клиника на Орбитальной, 15.</p><div class="addresses"><p><b>ул. Орбитальная, 15</b><br>Пн–Сб 09:00–20:00</p><p><b>ул. Кулагина, 21</b><br>Пн–Сб 09:00–20:00</p></div><p class="note">Администратор поможет подобрать филиал и время приёма.</p>')
    blocks['callback']='<section id="callback" class="callback"><div><span class="eyebrow">Первый шаг</span><h2>Давайте обсудим вашу улыбку</h2><p>Администратор поможет записаться на приём.</p>'+call()+'</div><form id="callback-form"><label for="phone">Номер телефона</label><input id="phone" type="tel" inputmode="tel" autocomplete="off" placeholder="+7 (___) ___-__-__" disabled><label class="consent"><input type="checkbox" disabled> Согласие на обработку персональных данных</label><button type="submit" disabled class="button">Перезвоните мне</button><p class="note">Демонстрация формы. Отправка и Lilith будут включены после проверки интеграций.</p></form></section>'
    sections=[]
    for s in e['sections']:
        if s=='metal' and 'zirconia' in e['sections']:
            sections.append('<div class="material-pair">'+blocks['metal']+blocks['zirconia']+'</div>')
        elif s=='zirconia' and 'metal' in e['sections']:
            continue
        else:
            sections.append(blocks[s])
    body=header()+hero+''.join(sections)+'</main>'+footer()+'<div class="mobile-actions">'+call('Позвонить')+link('Записаться','#callback','button')+'</div>'
    return doc(h['headline'],body,theme)
def asset_sources():
    result={name:P/'art'/'reference'/name for name in (
        'jaw.webp','tonyan.webp','kocharov.webp','ivanova.webp','clinic.webp','reception.webp'
    )}
    for c in C['entries'].values():
        name=c['art']
        if name not in result:
            result[name]=P/'art'/'v2'/name
    return result

def verify_sources():
    sources=asset_sources()
    missing=[str(p.relative_to(P)) for p in sources.values() if not p.is_file()]
    if missing:
        raise SystemExit("Missing required source assets: "+", ".join(missing))
    verified=set()
    for manifest in ('SHA256SUMS','SHA256SUMS-PART2'):
        path=P/'art'/'v2'/manifest
        if not path.is_file():
            raise SystemExit("Missing asset manifest: "+manifest)
        for line in path.read_text().splitlines():
            if not line.strip():
                continue
            digest,name=line.split(maxsplit=1)
            name=name.lstrip('*')
            if name not in sources:
                raise SystemExit("Unexpected asset in manifest: "+name)
            if hashlib.sha256(sources[name].read_bytes()).hexdigest()!=digest:
                raise SystemExit("Asset integrity mismatch: "+name)
            verified.add(name)
    required={name for name,p in sources.items() if p.parent.name=='v2'}
    if verified!=required:
        raise SystemExit('Asset manifests do not cover exactly the required V2 artworks')
    return sources

def main():
    sources=verify_sources()
    D.mkdir(exist_ok=True)
    for e in M['entries']:
        write(e['path'],render(e))
    write('/',doc('Предпросмотр',header(False)+'<main class="index"><span class="eyebrow">Рекламные страницы · предпросмотр</span><h1>Дентал Кеа</h1><p>Шесть тематических входов для визуальной проверки.</p><div class="index-list">'+''.join(link(e['hero']['headline'],e['path'],'index-link') for e in M['entries'])+'</div></main>'+footer()))
    write('/requisites/',doc('Реквизиты',header(False)+'<main class="index"><h1>Реквизиты</h1><h2>ООО «МЕДЛАЙФ»</h2><p>ИНН 6161081080 · ОГРН 1176196014037<br>Ростов-на-Дону, ул. Орбитальная, 15, помещ. 13<br>Лицензия Л041-01050-61/00316473</p><h2>ООО «ДЕНТАЛКЕА»</h2><p>ИНН 6143074996 · ОГРН 1106174001724<br>Ростов-на-Дону, ул. Кулагина, 21, офис 4<br>Лицензия Л041-01050-61/00380136</p>'+link('К списку страниц','/','text-link')+'</main>'+footer()))
    write('/privacy/',doc('Конфиденциальность',header(False)+'<main class="index"><h1>Конфиденциальность</h1><p>Это среда визуального предпросмотра. Отправка форм, чат и аналитика отключены. Документы для обработки персональных данных на окончательном домене должны быть утверждены до подключения заявок.</p>'+link('К списку страниц','/','text-link')+'</main>'+footer()))
    (D/'robots.txt').write_text('User-agent: *\nDisallow: /\n')
    (D/'assets').mkdir(exist_ok=True)
    for name,source in sources.items():
        shutil.copyfile(source,D/'assets'/name)
    for name in ('style.css','site.js'):
        shutil.copyfile(P/name,D/'assets'/name)
    print("Built",len(M['entries']),"entries and 3 supporting pages in",D)

if __name__=='__main__':
    main()
