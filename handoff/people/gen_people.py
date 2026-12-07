import re, sys
src, out, tplp = sys.argv[1], sys.argv[2], sys.argv[3]
t = open(src, encoding='utf-8').read()
IDS = {'미야모토 시게루':'miyamoto','코지마 히데오':'kojima','송재경':'songjk','김동건':'kimdg','타이난 실베스터':'tynan','토비 폭스':'tobyfox','시드 마이어':'sidmeier','윌 라이트':'willwright','존 카맥':'carmack','리처드 개리엇':'garriott','이정웅':'leejw','김창한':'kimch','ZUN':'zun','미야자키 히데타카':'miyazaki',
'페이커':'faker','플래시':'flash','s1mple':'s1mple','무릎':'knee','우메하라 다이고':'daigo','꼬마':'kkoma','Thresh':'thresh','Fatal1ty':'fatal1ty','임요환':'limyh','게구리':'geguri','마이크 우야마':'uyama','풍월량':'pungwol','서새봄':'saebom',
'도티':'ddotty','Tasteless와 Artosis':'tastosis','PewDiePie':'pewdiepie','Markiplier':'markiplier','Ninja':'ninja','키즈나 아이':'kizuna','전용준':'jeonyj','클템':'cloudtemplar','이와타 사토루':'iwata','게이브 뉴웰':'gaben','김정주':'kimjj'}
lede = t.split('\n\n')[1]
parts = re.split(r'^## ', t, flags=re.M)[1:]
toc, body, n = [], [], 0
for p in parts:
    head, rest = p.split('\n', 1)
    pno, ptitle = head.split('. ', 1)
    items, sec = [], []
    chunks = re.split(r'^### ', rest, flags=re.M)
    intro = chunks[0].strip()
    if intro:
        sec.append(f' <p>{intro}</p>')
    for sub in chunks[1:]:
        sname, srest = sub.split('\n', 1)
        sec.append(f' <h3 class="sub">{sname.strip()}</h3>')
        segs = re.split(r'((?:^> .*(?:\n|$))+)', srest, flags=re.M)
        pers = []
        for seg in segs:
            if seg.startswith('> '):
                lines = [l[2:].strip() for l in seg.strip().split('\n')]
                title = lines[0].strip('*')
                bps = ''.join(f'<p>{x.strip()}</p>' for x in ' '.join(lines[1:]).split('<br>') if x.strip())
                pers.append(('BOX', f' <aside class="box"><small>함께 보기</small><h4>{title}</h4>{bps}</aside>\n'))
            else:
                pers += [('PER', x) for x in re.split(r'^#### ', seg, flags=re.M)[1:]]
        for kind, per in pers:
            if kind == 'BOX':
                sec.append(per); continue
            name, raw = per.split('\n', 1)
            raw = raw.strip()
            m = re.match(r'(.+?)\((.+)\)$', name.strip())
            ko, en = (m.group(1), m.group(2)) if m else (name.strip(), '')
            pid = IDS[ko]; n += 1; no = f'{n:02d}'
            items.append(f'  <li><a href="#{pid}"><span>{no}</span>{ko}</a></li>')
            hh = f'  <div class="term-head"><span class="no">{no}</span><h3>{ko}</h3><span class="en">{en}</span></div>'
            why = re.search(r'^\*\*왜 대단한가\*\*:\s*(.+)$', raw, flags=re.M)
            if why:
                rest = raw[:why.start()] + raw[why.end():]
                works = ''
                wm = re.search(r'^\*\*(대표작|주요 기록)\*\*\s*\n((?:- .+\n?)+)', rest, flags=re.M)
                if wm:
                    rows = []
                    for ln in wm.group(2).strip().split('\n'):
                        w, _, v = ln[2:].partition(': ')
                        rows.append(f'    <li><b>{w.strip()}</b><span>{v.strip()}</span></li>')
                    works = '\n  <div class="works"><h4>' + wm.group(1) + '</h4><ul>\n' + '\n'.join(rows) + '\n  </ul></div>'
                    rest = rest[:wm.start()] + rest[wm.end():]
                if re.search(r'^\*\*이전\*\*:', rest, flags=re.M):
                    blocks = re.split(r'^\*\*(이전|바꾼 것|이후)\*\*:\s*', rest.strip(), flags=re.M)[1:]
                    divs = []
                    for lab, txt in zip(blocks[::2], blocks[1::2]):
                        ps2 = ''.join(f'<p>{x.strip()}</p>' for x in txt.split('\n\n') if x.strip())
                        divs.append(f'   <div class="s-{ {"이전":"before","바꾼 것":"turn","이후":"after"}[lab] }"><dt>{lab}</dt><dd>{ps2}</dd></div>')
                    sec.append(f' <article class="term" id="{pid}">\n{hh}\n  <p class="one"><small>왜 대단한가</small>{why.group(1).strip()}</p>\n  <dl class="shift">\n' + '\n'.join(divs) + f'\n  </dl>{works}\n </article>\n')
                    continue
                paras = [x.strip() for x in rest.split('\n\n') if x.strip()]
                ps = '\n'.join(f'   <p>{x}</p>' for x in paras)
                sec.append(f' <article class="term" id="{pid}">\n{hh}\n  <p class="one"><small>왜 대단한가</small>{why.group(1).strip()}</p>\n  <div class="prose">\n{ps}\n  </div>{works}\n </article>\n')
                continue
            txt = ' '.join(raw.split())
            ss = re.split(r'(?<=[다요]\.)\s+', txt)
            first, mid, last = ss[0], ' '.join(ss[1:-1]), ss[-1]
            facts = ''
            if mid: facts += f'\n   <div><dt>한 일</dt><dd>{mid}</dd></div>'
            facts += f'\n   <div><dt>알면 보이는 것</dt><dd>{last}</dd></div>'
            sec.append(f' <article class="term" id="{pid}">\n{hh}\n  <p class="one">{first}</p>\n  <dl class="facts">{facts}\n  </dl>\n </article>\n')
    if not items: items=['  <li><a href="#p'+pno+'">작성 중</a></li>']
    toc.append(f' <div><h2>{pno}장 {ptitle}</h2><ol>\n' + '\n'.join(items) + '\n </ol></div>')
    body.append(f'<section class="part" aria-labelledby="p{pno}">\n <h2 id="p{pno}">{pno}장 {ptitle}</h2>\n' + '\n'.join(sec) + '</section>\n')
tpl = open(tplp, encoding='utf-8').read()
res = tpl.replace('@@LEDE@@', lede).replace('@@TOC@@', '\n'.join(toc)).replace('@@BODY@@', '\n'.join(body))
open(out, 'w', encoding='utf-8').write(res)
print(n, res.count('·'), res.count('class="prose"'))
