#!/usr/bin/env python3
"""Isolated, full-length design pilot. Existing V2 is the source of factual content."""
from pathlib import Path
import importlib.util, re, shutil, html, subprocess, hashlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'dist-v414'
spec=importlib.util.spec_from_file_location('promo', ROOT/'build.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
E=m.esc
phone_icon='<svg class="phone-icon" aria-hidden="true" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2A19.8 19.8 0 0 1 11.2 19a19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.3 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7l.6 3a2 2 0 0 1-.6 2.1l-1.3 1.3a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.6l3 .6a2 2 0 0 1 1.8 2.1z"/></svg>'
def image(name,alt,cls='',lazy=True):
    return f'<img src="/assets/{E(name)}" alt="{E(alt)}" class="{cls}" '+('loading="lazy"' if lazy else 'fetchpriority="high"')+' decoding="async">'

def action(h):
    return f'<a class="action" href="#callback">{E(h["cta"])}<span aria-hidden="true" class="arrow">→</span></a>'

def contact_links():
    return f'<a class="phone-action" href="tel:{E(m.phone)}" aria-label="Позвонить в клинику: {E(m.display)}">{phone_icon}<span class="phone-copy"><strong>{E(m.display)}</strong><span>Позвонить в клинику</span></span></a><a class="quick-book" href="#callback">Записаться</a>'

def header(landing=False):
    contacts=f'<div class="mast-contacts">{contact_links()}</div>' if landing else f'<a class="phone-action" href="tel:{E(m.phone)}">{phone_icon}<span class="phone-copy"><strong>{E(m.display)}</strong><span>Позвонить в клинику</span></span></a>'
    return f'<header class="mast"><div class="identity">{m.brand()}<span class="city">Стоматология <br>Ростов-на-Дону</span></div>{contacts}</header>'

def doc(title,body,theme=''):
    refinements='<link rel="stylesheet" href="/assets/promo-v41.css?v=4.4">' if theme and theme!='implant' else ''
    if theme and theme!='consult':
        refinements+='<link rel="stylesheet" href="/assets/doctor-scenes.css?v=4.7">'
    if theme=='consult':
        refinements+='<link rel="stylesheet" href="/assets/consult-v43.css?v=4.6">'
    if theme:
        refinements+='<link rel="stylesheet" href="/assets/scene-transitions.css?v=4.8"><link rel="stylesheet" href="/assets/cost-disclosure.css?v=4.12"><link rel="stylesheet" href="/assets/fixed-contacts.css?v=4.14">'
    return f'<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow,noarchive"><title>{E(title)} · Дентал Кеа</title><link rel="stylesheet" href="/assets/onest.css"><link rel="stylesheet" href="/assets/promo-v4.css?v=4.4">{refinements}<script defer src="/assets/site.js"></script><script defer src="/assets/promo-v4.js?v=4.14"></script></head><body class="{E(theme)}">{body}</body></html>'

def offer(h):
    parts=[]
    for item in h['price'].split(' · '):
        match=re.search(r'(?:от\s+)?\d[\d ]*\s*₽|бесплатно',item,re.I)
        if not match:raise ValueError(item)
        label=item[:match.start()].strip()
        parts.append(f'<div class="offer-item"><span>{E(label)}</span><strong>{m.money(match.group())}</strong></div>')
    return ''.join(parts)

def portrait(key,*,hero=False,normalized=False):
    d=m.C['doctors'][key]
    years=d['experienceYears']
    unit='год' if years%10==1 and years%100!=11 else 'года' if 2<=years%10<=4 and not 12<=years%100<=14 else 'лет'
    ident=f' id="doctor-{E(key)}"'
    asset='portrait-kocharov-waist.webp' if key=='kocharov' and hero else f'portrait-{key}-trim.webp' if normalized else d['image']
    return f'<figure class="doctor-photo"{ident}>{image(asset,d["name"],"portrait",not hero)}<figcaption class="name"><strong>{E(d["name"])}</strong><span>{E(d["role"])}</span><span>Приём на Орбитальной, 15</span><span class="experience"><strong>{years}</strong> {unit} опыта</span></figcaption></figure>'

def method(e,c,h):
    theme=c['theme']
    title='Один зуб.<br>Или весь ряд.' if theme=='implant' else E(c['method'][0])
    if theme=='braces':title='Брекеты или элайнеры?'
    if theme=='align':title='Лечение прозрачными капами'
    target='materials' if e['family']=='prost' else 'methods'
    if theme=='consult':
        # The real portrait is already the visual focus of the opening scene.
        key=c['doctors'][0]
        d=m.C['doctors'][key]
        return f'<section class="consult-story" id="{target}"><div><h2>{title}</h2><p class="story-text">{E(c["method"][1])}</p>{action(h)}</div><figure class="consult-clinic">{image("consult-restoration-v43.webp","Иллюстрация керамических реставраций и коронки на имплантате")}</figure></section>'
    if theme=='all':
        doctors=''.join(portrait(k,normalized=True) for k in c['doctors'])
        return f'<section class="all-method" id="methods"><div><h2>{title}</h2><p class="story-text">{E(c["method"][1])}</p>{action(h)}</div><figure>{image("jaw.webp","Иллюстрация метода All-on-4")}</figure></section><section class="team" id="doctor"><div class="team-heading"><h2>Врачи, которые помогут восстановить зубной ряд</h2><p>Хирургический и ортопедический этапы</p></div><div class="team-portraits">{doctors}</div></section>'
    extra=''
    links=''
    if target=='materials':
        links='<div class="material-links">'+''.join(m.link(v['title'],'#'+k) for k,v in m.C['materials'].items())+'</div>'
    second=''
    if len(c['doctors'])>1:
        second=f'<section class="second-doctor"><div><h2>Восстановление зубного ряда — работа специалистов</h2><p>{E(m.C["doctors"][c["doctors"][1]]["role"])}</p>{action(h)}</div>{portrait(c["doctors"][1])}</section>'
    return f'<section class="story" id="{target}"><h2 class="story-heading" id="doctor">{title}</h2>{portrait(c["doctors"][0],normalized=theme!="implant")}<div class="doctor-bio"><p class="story-text">{E(c["method"][1])}</p>{extra}{links}<div class="doctor-next">{action(h)}</div></div></section>'+second

def materials(h):
    blocks=[]
    for key,v in m.C['materials'].items():
        note=f'<p class="cost-note">{E(v["note"])}</p>' if v.get('note') else ''
        blocks.append(f'<section class="material-option" id="{key}"><h3>{E(v["title"])}</h3>{m.rows(v["rows"])}{note}</section>')
    return '<div class="material-scene"><h2>Выбор материала и конструкции</h2><div class="material-options">'+''.join(blocks)+'</div>'+action(h)+'</div>'

def cost_rows(c):
    if c.get('priceTopics'):
        return '<div class="price-list" role="list">'+''.join(f'<div role="listitem">{E(topic)}</div>' for topic in c['priceTopics'])+'</div>'
    return tariff_rows(c['prices'])

def tariff_rows(prices):
    return '<dl class="price-list">'+''.join(f'<div><dt>{E(k)}</dt><dd>{E(v)}{" ₽" if re.fullmatch(r"[0-9 –]+",v) else ""}</dd></div>' for k,v in prices)+'</dl>'

def cost_alternative(c):
    alt=c.get('alternative')
    if not alt:return ''
    source=dict(m.C['entries'][alt['route']]['prices'])
    rows=[(label,source[label]) for label in alt['rowLabels']]
    return f'<div class="cost-alternative"><h3>{E(alt["title"])}</h3>{tariff_rows(rows)}<p class="cost-note">{E(alt["note"])}</p><a href="{E(alt["route"])}#prices">{E(alt["linkLabel"])} →</a></div>'

def pricing_disclosure():
    d=m.C['pricingDisclosure']
    return f'<aside class="price-transparency" aria-label="{E(d["title"])}"><h3>{E(d["title"])}</h3><p>{E(d["text"])}</p></aside>'

def cost(e,c,h):
    theme=c['theme']
    title='Стоимость консультации' if theme=='consult' else 'Из чего складывается стоимость'
    guidance='Обсудите подходящий вариант и план лечения на консультации.'
    start=h['price']
    if theme=='implant':
        guidance='Врач поможет составить план восстановления зуба.'
    elif theme=='align':
        start=e['priceDisclosure']['text']
        guidance='На консультации обсудите, подходит ли вам лечение элайнерами.'
    elif theme=='crown':
        guidance='На бесплатной консультации ортопед поможет выбрать конструкцию и материал.'
    head=offer({'price':start})
    return f'<section class="cost" id="prices"><div class="cost-head"><h2>{title}</h2><div class="cost-start">{head}</div><p>{E(guidance)}</p>{action(h)}</div><div class="cost-data"><h3>{E(c["priceTitle"])}</h3>{cost_rows(c)}<p class="cost-note">{E(c["note"])}</p>{cost_alternative(c)}</div>{pricing_disclosure()}</section>'

def journey(c):
    steps=''.join(f'<li><span class="num">{n:02d}</span><div><h3>{E(t)}</h3><p>{E(v)}</p></div></li>' for n,(t,v) in enumerate(c['steps'],1))
    return f'<section class="journey" id="process"><div class="section-title"><h2>Как проходит лечение</h2><p>Врач определит последовательность этапов после осмотра и диагностики.</p></div><ol>{steps}</ol></section>'

def render(e):
    c=m.C['entries'][e['path']];h=e['hero'];theme=c['theme']
    title=E(h['headline']).replace(' в Ростове-на-Дону',' <span>в Ростове-на-Дону</span>')
    art=image(c['art'],'Иллюстрация: '+c['caption'],'hero-image',False)
    if theme=='implant':
        art=f'<picture><source media="(min-width:901px)" srcset="/assets/hero-implant-desktop.webp">{art}</picture>'
    if theme=='consult':
        title=title.replace(' стоматолога-ортопеда',' <span class="consult-specialty">стоматолога-ортопеда</span>')
        hero_art='<div class="consult-visual" id="doctor"><div class="consult-atmosphere" aria-hidden="true"></div>'+portrait(c['doctors'][0],hero=True,normalized=True).replace('class="doctor-photo"','class="doctor-photo hero-portrait"')+'</div>'
    else:
        hero_art=f'<figure class="hero-art">{art}</figure>'
    detail=h.get('detailsLink',{'label':'Из чего складывается стоимость','target':'#prices'})
    bridge_title=E('Консультация ортопеда' if theme=='consult' else detail['label'])
    bridge_sub='<p>Что вы обсудите с врачом</p>' if theme=='consult' else ''
    related_title='All-on-4' if theme=='implant' else E(c['other'][1])
    related_sub='<p>Восстановление всего зубного ряда на 4 имплантах</p>' if theme=='implant' else '<p>Варианты восстановления зубов</p>' if theme=='consult' else ''
    hero=f'<main id="main"><div class="cover">{header(landing=True)}<section class="hero" aria-labelledby="service-title">{hero_art}<div class="hero-copy"><h1 id="service-title">{title}</h1><div class="hero-offer" aria-label="{E(h["price"])}">{offer(h)}</div><p class="hero-desc">{E(h["qualification"])}</p>{action(h)}</div></section><nav class="bridge" aria-label="Подробнее об услуге"><a href="{E(detail["target"])}">{f'<div><span>{bridge_title}</span>{bridge_sub}</div>' if theme=='consult' else f'<span>{bridge_title}</span>'}<span aria-hidden="true" class="arrow">→</span></a><a href="{E(c["other"][0])}"><div><span>{related_title}</span>{related_sub}</div><span aria-hidden="true" class="arrow">→</span></a></nav></div>'
    story=method(e,c,h);price=cost(e,c,h);process=journey(c)
    if theme=='align':
        scenes=price+story+process
    elif theme=='crown':
        scenes=story+materials(h)+price+process
    elif theme=='consult':
        scenes=story+process+price+materials(h)
    else:
        scenes=story+process+price
    faq=''.join(f'<details><summary>{E(q)}<span aria-hidden="true"></span></summary><p>{E(a)}</p></details>' for q,a in c['faq'])
    tail=f"""<div class="visit-sequence"><section class="questions" id="faq"><h2>Что ещё важно знать</h2><div class="answers">{faq}</div></section>
<section class="clinics" id="clinics">
<div class="clinic-head"><h2>Дентал Кеа<br>в Ростове-на-Дону</h2></div>
<div class="clinic-layout"><div class="clinic-gallery" role="group" aria-labelledby="orbital-address"><figure>{image('clinic.webp','Вход в клинику на Орбитальной, 15')}</figure><figure>{image('reception.webp','Ресепшен клиники на Орбитальной, 15')}</figure></div>
<div class="addresses"><div><h3 id="orbital-address">ул. Орбитальная, 15</h3><p>Пн–Сб 09:00–20:00</p></div><div><h3>ул. Кулагина, 21</h3><p>Пн–Сб 09:00–20:00</p></div></div></div>
</section>
<section class="contact" id="callback"><div><h2>Давайте обсудим<br>ваш план лечения.</h2><p>Администратор поможет записаться на приём.</p><a class="contact-phone" href="tel:{E(m.phone)}"><span>Позвонить в клинику</span><strong>{E(m.display)}</strong>{phone_icon}</a></div><form id="callback-form"><h3>Обратный звонок</h3><label for="phone">Номер телефона</label><input id="phone" type="tel" inputmode="tel" autocomplete="off" placeholder="+7 (___) ___-__-__" disabled><label class="consent"><input type="checkbox" disabled> Согласие на обработку персональных данных</label><button type="submit" disabled>Перезвоните мне</button><p class="form-note">Онлайн-запись пока недоступна. Позвоните в клинику.</p></form></section></div>
</main>
{m.footer()}
<div class="fixed-contacts" role="group" aria-label="Связаться с клиникой" hidden>{contact_links()}</div>
"""
    return doc(h['headline'],hero+'<div class="care-sequence">'+scenes+'</div>'+tail,theme)

def write(route,data):
    p=OUT/route.strip('/')/'index.html';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(data)

def build():
    sources=m.verify_sources()
    out=OUT/'assets';out.mkdir(parents=True,exist_ok=True)
    for name,source in sources.items():shutil.copyfile(source,out/name)
    src=sources[m.C['entries']['/implantation/']['art']]
    width,height=map(int,subprocess.check_output(['identify','-format','%w %h',str(src)]).split())
    pad=round(height*.12)
    edge=subprocess.check_output(['convert',str(src),'-crop',f'{width}x1+0+0','+repage','-scale',f'{width}x{pad}!','png:-'])
    subprocess.run(['convert','png:-',str(src),'-append','-quality','88',str(out/'hero-implant-desktop.webp')],input=edge,check=True)
    # Derivatives only: remove transparent margins using the real alpha channel, keep original photographs intact.
    for key,d in m.C['doctors'].items():
        src=sources[d['image']]
        w,h=map(int,subprocess.check_output(['identify','-format','%w %h',str(src)]).split())
        box=subprocess.check_output(['convert',str(src),'-alpha','extract','-threshold','1%','-trim','-format','%wx%h%O','info:']).decode()
        bw,bh,x,y=map(int,re.fullmatch(r'(\d+)x(\d+)\+(\d+)\+(\d+)',box).groups())
        x0,y0=max(0,x-12),max(0,y-12)
        x1,y1=min(w,x+bw+12),min(h,y+bh+12)
        subprocess.run(['convert',str(src),'-crop',f'{x1-x0}x{y1-y0}+{x0}+{y0}','+repage','-quality','92',str(out/f'portrait-{key}-trim.webp')],check=True)
        print('portrait',key,box,'->',x1-x0,y1-y0)
        if key=='kocharov':
            # Crop at the lower torso for the consultation's editorial portrait. No geometry changes.
            trimmed=out/f'portrait-{key}-trim.webp'
            subprocess.run(['convert',str(trimmed),'-crop',f'{x1-x0}x{round((y1-y0)*.83)}+0+0','+repage','-quality','92',str(out/'portrait-kocharov-waist.webp')],check=True)
    for source in sorted((ROOT/'v3-pilot/fonts').iterdir()):
        if source.suffix in ('.css','.woff2'):shutil.copyfile(source,out/source.name)
    shutil.copyfile(ROOT/'v3-pilot/OFL-Onest.txt',out/'OFL-Onest.txt')
    # The user transferred both approved, full-resolution artworks. Verify before copying.
    for line in (Path(__file__).with_name('consult-assets-v43.sha256')).read_text().splitlines():
        digest,source_name,target_name=line.split()
        source=ROOT/'art'/'v2'/source_name
        if hashlib.sha256(source.read_bytes()).hexdigest()!=digest:
            raise ValueError('Consult artwork integrity mismatch: '+source_name)
        shutil.copyfile(source,out/target_name)
    for n in ('promo-v4.css','promo-v4.js','promo-v41.css','consult-v43.css','doctor-scenes.css','scene-transitions.css','cost-disclosure.css','fixed-contacts.css'):shutil.copyfile(Path(__file__).with_name(n),out/n)
    shutil.copyfile(ROOT/'site.js',out/'site.js')
    for e in m.M['entries']:write(e['path'],render(e))
    write('/review-v3/',render(m.M['entries'][0]))
    # The existing reviewed legal text is reused, with the new shared typography and header.
    for route in ('/privacy/','/requisites/'):
        inner=(Path(__file__).with_name('legal')/(route.strip('/')+'.html')).read_text().strip()
        write(route,doc('Документы',header()+'<main class="index">'+inner+'</main>'+m.footer()))
    links=''.join(m.link(e['hero']['headline'],e['path'],'index-link') for e in m.M['entries'])
    write('/',doc('Предпросмотр',header()+'<main class="index"><h1>Дентал Кеа</h1><p>Рекламные страницы · предпросмотр</p><div class="index-list">'+links+'</div></main>'+m.footer()))
    (OUT/'robots.txt').write_text('User-agent: *\nDisallow: /\n')
    print('Built six entries, review alias, index and legal pages:',OUT)
if __name__=='__main__':build()
