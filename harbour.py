"""A pixel harbour on Beijing time. Python 3.10+, standard library only."""
import re
import random
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from shutil import copyfile
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree
import json
import os

PENGUIN = 'Huayunong2'
BEIJING = ZoneInfo('Asia/Shanghai')
API = ('https://api.open-meteo.com/v1/forecast?latitude=22.30&longitude=114.17'
       '&current=weather_code&timezone=Asia%2FShanghai')
ROOT = Path(os.environ.get('TIDE_DIR', 'tide'))

# Public GitHub calendar only. Never count stars or private repository contents.
def get(url):
    request = Request(url, headers={'User-Agent': 'Huayunong2-profile/1.0', 'Accept-Language': 'en-US'})
    with urlopen(request, timeout=18) as response:
        return response.read().decode('utf-8')


def calendar(html, day):
    counts = dict(re.findall(r'<tool-tip\b[^>]*\bfor="(contribution-day-[^"]+)"[^>]*>\s*([0-9,]+) contributions? on', html))
    days = {}
    for tag in re.findall(r'<td\b[^>]*data-date="[^"]+"[^>]*>', html):
        attr = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        date = attr['data-date']
        count = int(counts.get(attr.get('id'), '0').replace(',', ''))
        if attr.get('data-level', '0') != '0' and count == 0:
            raise ValueError('Contribution tip has changed')
        days[date] = count
    if len(days) < 300:
        raise ValueError('Calendar unavailable')
    recent = [days.get((day - timedelta(days=i)).isoformat(), 0) for i in range(30)]
    return sum(recent), sum(v > 0 for v in recent), not any(recent[:4])


def weather(code):
    if code is None:
        return '风向未明', 'cloud'
    if code == 0:
        return '晴', 'sun'
    if code < 4:
        return ('多云' if code < 3 else '阴'), 'cloud'
    if code < 50:
        return '有雾', 'fog'
    if code >= 95:
        return '雷雨', 'storm'
    if 71 <= code <= 77 or code in (85,86):
        return '雪', 'snow'
    return ('细雨' if code < 60 else '雨'), 'rain'


def status(hour):
    for cutoff, value in [(6, '高性能待机中'), (9, '正在加载咖啡因'), (12, '和编译器谈判中'),
                          (14, '出海找午餐'), (18, '戴上耳机写代码'), (23, '在码头吹晚风'), (24, '高性能待机中')]:
        if hour < cutoff:
            return value


SHELL = [
    ('uptime', 'awake for 3 s, dreaming for 8 h'),
    ('cat /proc/mood', 'calm seas, quiet threads'),
    ('echo $HOME', '/home/penguin/pier-03'),
    ('make coffee', 'nothing to brew, kettle is empty'),
    ('ls ~/pockets', 'shells/   pebbles/   one_small_fish'),
    ('git status', 'on branch driftwood'),
    ('whoami', 'a penguin in headphones'),
    ('pwd', '/somewhere/by/the/sea'),
    ('uname -r', '6.6.6-sardine'),
    ('tail -1 ocean.log', 'a whale has joined the channel'),
    ('cat /etc/motd', 'one wave at a time'),
    ('which fish', '/usr/local/bin/mackerel'),
    ('date +%Z', 'island time'),
    ('cat TODO', 'finish this nap'),
    ('ls /dev', 'fish0   tide0   coffee0   null'),
    ('git stash list', 'stash@{0}: lunch'),
    ('du -sh ocean', 'too many bytes'),
    ('sleep 5', 'five more minutes, please'),
    ('cat /proc/loadavg', '0.00  0.00  0.00  perfect'),
    ('readlink pillow', '/dev/cloud'),
    ('make waves', 'built 7 waves and a ripple'),
    ('ls ~/.cache', 'mackerel   mackerel.old'),
    ('find . -name bug', 'only a small crab'),
    ('git log -1', 'fix: let the tide come back'),
]


def sprite(rows, palette):
    # Merge same-colour runs into a single crisp, small SVG path.
    paths = {}
    for y,row in enumerate(rows.split()):
        for run in re.finditer(r'([^.])\1*', row):
            n = len(run[0])
            paths.setdefault(run[1], []).append(f'M{run.start()} {y}h{n}v1h-{n}z')
    return ''.join(f'<path fill="#{palette[k]}" d="{"".join(v)}"/>' for k,v in paths.items())


FISH = """
...dd...........
..doodd.......d.
.doowoood...dod.
doooooooodddood.
dowdoooooooooood
doooooaaooodood.
.dwwwwwwdd..dod.
..dddddd......d.
"""
WHALE = """
....................ww.................
..................ww..ww...............
...................w..w................
....................ww.................
.......................................
............ddddddddddd................
.........dddlllllllllllddd............d
.......ddlllhhhhlllllllllldd.......ddld
......dlllhhlllllllllllllllldd....dllld
.....dllhlllllllllllllllllllllddddllld.
....dllllllllllllllllllllllllllllllld..
...dlllllllllllllllllllllllllllllllld..
...dllllldllllllllllllllaaaaaalllllldd.
...dlllllllllllllllaaaaaaaddaaadddlllld
....dwwwwwwwwwwwwwaaaawwwwddddd...ddddd
.....dwwwwwwwwwwwwwwwwwwdd.............
......dddddddddddddddddd...............
"""
POT = """
dddddddddddddd
dyyyyyyyyyyayd
daaaaaaaaaaaad
.dddddddddddd.
.doooooooaaad.
.dooowoooaaad.
..doowooaaad..
..doooooaaad..
...dddddddd...
"""
PLANT = ['...ggg........','..glhlg.......','..glllg..gggg.','...ggglgglhlg.','......g.gllg..','......ggggg...','......g.......']
SUN = '....y.... .y..y..y. ..yyyyy.. ..yoooy.. yyyoooyyy ..yoooy.. ..yyyyy.. .y..y..y. ....y....'
CLOUD = '....wwww.... ...wwwwww... .wwwwwwwwww. wwwwwwwwwwww .hhhhhhhhhh.'
MOON = '...www.. ..ww.... .www.... .www.... .wwww..w ..wwwww. ...www..'


def after_dark(now):
    return not 6 <= now.astimezone(BEIJING).hour < 18


def render(now, stats, code, dark_theme):
    night = after_dark(now)
    fish, growth, idle = stats
    hour = now.hour
    weather_text, sky = weather(code)
    state = '甩竿钓鱼中' if idle and 9 <= hour < 18 else status(hour)
    slot = sum(hour >= boundary for boundary in (6,9,12,14,18,23))
    prompt, reply = SHELL[(now.toordinal()*7 + slot) % len(SHELL)]
    if (now.month,now.day) in {(12,24),(12,25)}:
        state = '正在给圣诞树接电'
    if now.strftime('%Y-%m-%d') in ('2027-02-06','2028-01-26','2029-02-13','2030-02-03'):
        state = '挂好灯笼，等开饭'
    ink,muted,accent = ('e6edf3','a4bbd3','69e1cb') if dark_theme else ('1e3448','49657e','087c78')
    pal = dict(d='192e48',w='fff5d7',a='c25838',o='ff9247',y='ffd072',g='206456',l='41bd81',h='9de5ae')
    title = f'HYN_03 · {state} · {weather_text} · 鱼获 {fish} 条，出海 {growth} 天'
    art = [f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="170" viewBox="0 0 900 170" role="img"><title>{title}</title>']
    add = art.append
    add('<metadata>Weather icons derived from Open-Meteo (https://open-meteo.com/), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).</metadata>')
    def word(x,y,s,k,size=18,bold=400):
        add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{bold}" fill="#{k}">{escape(str(s))}</text>')
    def place(x,y,pixels,colors,scale=2):
        add(f'<g transform="translate({x} {y}) scale({scale})" shape-rendering="crispEdges">{sprite(pixels,colors)}</g>')
    add('<defs><clipPath id="cmd"><rect width="900" height="86"><animate attributeName="width" values="0;610;610;0" keyTimes="0;0.38;0.95;1" dur="13s" repeatCount="indefinite" calcMode="linear"/></rect></clipPath></defs>')
    add('<g font-family="ui-monospace,Consolas,monospace">')
    word(4,32,'HYN_03',ink,23,700)
    add(f'<circle cx="110" cy="25" r="5" fill="#{accent}"><animate attributeName="opacity" values="1;.45;1" dur="3s" repeatCount="indefinite"/></circle>')
    word(126,32,state,ink,20)
    word(4,67,'❯',accent,20,700)
    add('<g clip-path="url(#cmd)">')
    line = prompt+'  →  '+reply
    add(f'<text x="26" y="67" font-size="17" fill="#{muted}">{escape(line)}<tspan fill="#{accent}"> ▮<animate attributeName="opacity" values="1;0" dur="1.25s" calcMode="discrete" repeatCount="indefinite"/></tspan></text>')
    add('</g>')
    if sky=='sun':
        place(615,14,MOON if night else SUN,pal)
    else:
        place(610,13,CLOUD,dict(pal,w='b8d9fa' if night else '83b4db',h='5987b4'))
        for j in range(3):
            if sky in ('rain','snow','storm'):
                add(f'<path stroke="#65b8ef" stroke-width="2" d="M{614+j*7} 24l-2 5"><animateTransform attributeName="transform" type="translate" values="0 0;-2 5" dur=".85s" begin="-{j*.21}s" repeatCount="indefinite"/></path>')
            if sky=='fog':
                add(f'<path stroke="#8bacc8" stroke-width="1.5" d="M613 {26+3*j}h18"/>')
    word(644,31,weather_text,muted,17)
    place(763,15,FISH,pal)
    word(802,31,'×'+str(fish),ink,19,700)
    word(611,66,f'出海 {growth} 天',muted,16)
    place(861,49,POT,pal)
    for j in range(min(4,1+growth//4)):
        place(861-(j%2)*2,36-j*8,' '.join(PLANT),pal)
    if (now.month,now.day) in {(12,24),(12,25)}:
        place(856,2,'...y... ..yyy.. ...y... ..ggg.. .ggogg. ..ggg.. .gggyg. ggggggg',pal)
    elif state.startswith('挂好灯笼'):
        place(856,2,'..yyy.. .ooooo. oooyooo oooyooo .ooooo. ..yyy.. ...o...',pal)
    elif growth>=8:
        flower='..oo.. .oyyo. oyyyyo .oyyo. ..oo..'
        place(867,27-min(3,growth//4)*8,flower,dict(pal,o='ff7675',y='fff1a5'))
    add('</g>')
    # A cross-section of the harbour. Shoals and kelp follow the public calendar.
    rng = random.Random(2320)
    water = ('24446c','183557','132947','0c1c37') if night else ('b4ebef','6bced8','42aebe','167184')
    shimmer = '6fadc9' if night else 'f0ffff'
    add('<defs><linearGradient id="depth" x2="0%" y2="100%">')
    for pos,col in zip((0,42,80,100),water):
        add(f'<stop offset="{pos}%" stop-color="#{col}"/>')
    add('</linearGradient><clipPath id="sea"><rect y="82" width="900" height="88"/></clipPath></defs>')
    add('<g clip-path="url(#sea)" shape-rendering="crispEdges">')
    add('<path fill="url(#depth)" d="M0 92'+('h12v-2h10v-2h20v2h10v2h12'*15)+'V170H0Z"/>')
    for i in range(15):
        x=i*64
        add(f'<path d="M{x} 91h22v-2h15" fill="none" stroke="#{shimmer}" stroke-width="2"><animateTransform attributeName="transform" type="translate" values="-16 0;10 0;-16 0" dur="{4+i%3}s" repeatCount="indefinite"/></path>')
    for i in range(70):
        x,y = rng.randint(0,898),rng.randint(96,154)
        add(f'<rect x="{x}" y="{y}" width="{rng.choice([2,4,10,16])}" height="2" fill="#{shimmer}" opacity=".38"/>')
    if sky in ('rain','storm','snow'):
        for j in range(12):
            x=27+72*j
            add(f'<ellipse cx="{x}" cy="99" rx="3" ry="1" fill="none" stroke="#{shimmer}"><animate attributeName="rx" from="1" to="14" dur="2s" begin="-{j*.34:.2f}s" repeatCount="indefinite"/><animate attributeName="opacity" from=".8" to="0" dur="2s" begin="-{j*.34:.2f}s" repeatCount="indefinite"/></ellipse>')
    for i in range(19):
        x = rng.randint(0,899)
        add(f'<circle cx="{x}" cy="157" r="{rng.randint(1,3)}" stroke="#{shimmer}" fill="none" opacity=".75"><animate attributeName="cy" from="160" to="96" dur="{5+i%6}s" begin="-{i*1.71:.2f}s" repeatCount="indefinite"/></circle>')
    add('<g><animateTransform attributeName="transform" type="translate" values="945 105;945 105;-95 110;-95 110" keyTimes="0;.12;.8;1" dur="38s" repeatCount="indefinite"/>')
    add('<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="4s" repeatCount="indefinite"/>')
    place(0,0,WHALE,dict(pal,d='183658',h='9ce3ef',l='488aba',a='3473a4',w='d7f5f2'))
    add('</g></g>')
    for i in range(min(17,3 + fish//4)):
        x = (i*173+55)%820
        y = rng.randint(101,139)
        hue = [('ff9247','cd533a'),('ffd76b','e49932'),('ff8776','c8536b'),('8eedbb','209096')][i%4]
        side = -1 if i%3 else 1
        period=8+i%6
        scale = 2 if i%3==0 else 1.4
        add(f'<g transform="translate({x} {y})"><g><animateTransform attributeName="transform" type="translate" values="0 0;{side*43} -4;0 0" dur="{period}s" begin="-{i%8}s" repeatCount="indefinite"/>')
        add(f'<g transform="scale({-side} 1)"><animateTransform attributeName="transform" type="scale" values="{-side} 1;{side} 1;{-side} 1" calcMode="discrete" keyTimes="0;.5;1" dur="{period}s" begin="-{i%8}s" repeatCount="indefinite"/>')
        place(-8*scale,0,FISH,dict(pal,o=hue[0],a=hue[1]),scale)
        add('</g></g></g>')
    bottom='112338' if night else '11556a'
    for x in range(0,900,8):
        y=158+rng.randint(-2,3)*2
        add(f'<path fill="#{bottom}" d="M{x} {y}h8V170h-8z"/>')
    for i in range(12+min(growth,22)):
        x = rng.choice([rng.randint(0,80),rng.randint(805,895),rng.randint(95,804)])
        height=rng.randrange(4,14 if 80<x<805 else 25)*2
        color = rng.choice(['1d686f','278d88','206479','388da0'] if night else ['148077','238c77','0c6b75','31a288'])
        path=f'M{x} 166v-{height//2}h3v-{height//2}h-3v-5'
        add(f'<path d="{path}" stroke="#{color}" fill="none" stroke-width="4"/>')
        for j in range(2,height//6):
            side=1 if j%2==0 else -1
            add(f'<path d="M{x+2} {166-j*5}h{4*side}v-4h{4*side}" stroke="#{color}" stroke-width="3" fill="none"/>')
    coral = '..o..o.....o. ..o..o..o..o. o.oo.o..o.oo. oo.ooo.oooo.. .ooo.ooo.o..o ...o..oo.oooo ...ooooooo... .....ooo..... .....oo......'
    for x,y in [(12,141),(98,151),(740,151),(848,139),(868,147)]:
        place(x,y,coral,dict(pal,o='ea777d' if night else 'f47759'))
    if idle:
        add('<path d="M328 88v40q0 10 8 6v-3" stroke="#fff2c9" stroke-width="2" fill="none"/><rect x="325" y="92" width="8" height="6" fill="#fa6c43"/>')
    add('</g></svg>')
    svg=''.join(art)
    ElementTree.fromstring(svg)
    return svg


def main():
    now=datetime.now(BEIJING)
    ROOT.mkdir(parents=True,exist_ok=True)
    stats=calendar(get('https://github.com/users/'+PENGUIN+'/contributions'),now.date())
    try:
        code=int(json.loads(get(API))['current']['weather_code'])
    except (OSError,ValueError,KeyError,TypeError):
        code=None
    print('Harbour:',now.isoformat(),weather(code),stats)
    scene = 'penguin-night.gif' if after_dark(now) else 'penguin-day.gif'
    copyfile(Path(__file__).with_name(scene), ROOT / 'pier.gif')
    for dark_theme,label in enumerate(('day','night')):
        svg=render(now,stats,code,dark_theme)
        (ROOT/(label+'.svg')).write_text(svg,encoding='utf-8')


if __name__=='__main__':
    main()
