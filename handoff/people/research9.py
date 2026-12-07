import json, os, sys, time, urllib.request, urllib.error, concurrent.futures as cf

MODEL = os.environ.get("OPENAI_MODEL", "gpt-5.5")
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

BASE = """너는 게임 칼럼 'B3'의 자료 조사원이다. 웹 검색으로 아래 인물을 조사해 한국어로 정리하라. 한국어, 영어, 일본어 자료를 함께 찾는다.
이 인물은 칼럼 3장 '보여주는 사람'(중계하는 사람, 플레이를 보여주는 사람)에 들어간다. 3장의 의의는 게임이 팔리는 길이 방송으로 옮겨 가고, 개발사가 보기 좋은 게임을 설계하고, e스포츠가 중계로 관객에게 닿게 된 변화다.
편집자는 인기나 구독자 수가 아니라 '게임 업계 전반'에 남긴 영향을 본다. 게임사의 제작, 출시, 마케팅, 계약 판단이 이 사람 때문에 달라졌다는 근거가 가장 중요하다. 방송계 안의 영향(밈, 말투를 따라 한 방송인)은 보조 근거다.
꼭지는 이전 / 바꾼 것 / 이후(후대 영향) 순서로 쓴다.

## 찾을 것
1. 이전: 이 사람이 자리 잡기 직전, 게임 중계나 게임 영상, 게임 홍보는 어땠나. 당시 방식 2~3개(잡지, TV 광고, 매장, 리뷰 코드 등)와 게임사가 방송을 대하던 태도.
2. 바꾼 것: 이 사람이 무엇을 보고 어떤 판단을 했나. 방송 형식에서 새로 만든 규칙이나 습관(중계 말투, 해설 구조, 리액션, 편집, 업로드 방식 등)과 본인 발언. 활동을 시작한 계기와 환경.
3. 이후(후대 영향): (가) 이 사람 때문에 게임사나 플랫폼이 내린 결정(재생산, 마케팅 방식, 계약, 정책, 게임 설계)을 회사 발표, 개발자 발언, 주요 언론으로. (나) 이 사람에게 영향을 받았다고 공개적으로 밝힌 방송인, 해설자, 개발자(직접 인용 짧게와 한국어 번역). [본인 발언] / [게임사 결정] / [평론] 표시.
4. 반론(편집자 참고용): '최초'가 아니라는 반례, 과장된 통념, 논란. 본문에는 쓰지 않지만 틀린 주장을 피하려고 확인한다.
5. 주요 기록 3~5개: '항목(연도): 수치(기준 시점과 출처)' 형식. 예: 대표 방송이나 영상, 시청자 수 기록, 계약 규모, 수상. 공식 수치가 없으면 "공개 수치 없음".

## 출력 형식
- 위 다섯 절. 사실마다 한 줄, 연도를 넣고 줄 끝에 출처 URL을 괄호로 단다. 출처 없는 내용은 쓰지 않는다. 약한 출처(위키 하나, 개인 블로그, 나무위키)는 [약함].
- 마지막에 '편집 메모' 절: 가장 강한 이전과 이후의 짝 한 줄, 한국 독자에게 익숙한 연결 고리 한 줄.
- 가운뎃점(·)을 쓰지 않는다.

[인물]
{name}

[찾을 방향]
{direction}
"""

PEOPLE = {
 "jyj": ("전용준, 한국 e스포츠 캐스터(온게임넷, OGN, 스타크래프트, LoL)", "1999년 무렵 경인방송 게임 프로그램과 투니버스/온게임넷 스타리그 시작, 그 전의 게임 방송(게임 소개 프로그램, 바둑 중계 같은 기존 중계 문법), 전용준이 스포츠 중계 말투와 고함을 게임 중계에 들여온 판단과 본인 발언, 엄재경 김태형 등 해설자와의 3인 중계 구조, 게임 전문 채널과 방송 리그가 산업이 된 경위(광고, 스폰서, 게임사의 리그 활용), LoL 챔피언스(LCK 전신) 중계, 후배 캐스터(성승헌, 정소림 등)나 해외 캐스터가 영향을 받았다고 말한 발언, 게임사가 그의 목소리를 게임 안에 넣거나 광고에 쓴 사례(예: 게임 내 캐스터 음성)."),
 "tastosis": ("Nick 'Tasteless' Plott와 Dan 'Artosis' Stemkoski, GOM TV GSL 영어 해설 듀오", "2008년 무렵 GOM TV의 영어 중계 기용 경위, 그 전 영어권 시청자가 한국 스타크래프트를 보던 방식(팬 번역, 비공식 해설), 두 사람이 서울에 살며 한국 리그를 영어로 해설한 판단, 플레이 바이 플레이와 전략 분석 분담, 스타크래프트2 GSL의 해외 유료 시청권, Blizzard가 이들을 공식 행사(블리즈컨, 리마스터 발표)에 기용한 일, 영어권 e스포츠 해설자가 영향을 받았다고 말한 발언, 워싱턴포스트 2022년 기사."),
 "pewdiepie": ("PewDiePie(펠릭스 셸버그)", "2010년 무렵 Let's Play 이전 게임 홍보 방식(잡지, TV 광고, 리뷰 점수), PewDiePie가 호러 게임 리액션(Amnesia)으로 시작한 판단과 본인 발언, 얼굴 캠과 과장된 리액션 형식, Skate 3 재생산과 판매 증가(MCV, bit-tech, 2014), Outlast 개발자 Philippe Morin 발언, Goat Simulator, Octodad, Surgeon Simulator 등 유튜버 효과를 말한 인디 개발자, 게임사가 유튜버에게 키를 보내는 마케팅 관행이 생긴 근거, 2017년 Firewatch DMCA 같은 갈등은 반론 절에만, 그가 직접 낸 게임(Tuber Simulator 등)."),
 "markiplier": ("Markiplier(마크 피시바크)", "2012년 무렵 시작, 인디 호러 Let's Play, Five Nights at Freddy's(2014) 영상과 출시 나흘 뒤 업로드, DiGRA 2024 논문, 스콧 커손이나 FNaF 측이 유튜버를 언급한 발언(카메오, 이스터에그, 영화 관련 발언이 있으면), 그 뒤 '스트리머 친화 호러'(점프스케어, 짧은 루프, 로어) 설계가 퍼졌다는 개발자나 평론 근거, Markiplier가 FNaF 영화 출연 논의, 다른 인디 호러 개발자가 그의 영향을 말한 발언."),
 "dotty": ("도티(나희선), 게임 유튜버, 샌드박스네트워크 공동 창업자", "2012~2013년 마인크래프트 유튜브 시작, 그 전 한국 게임 방송(아프리카TV 생방송 중심), 도티가 어린이 시청자를 겨냥한 편집 영상을 택한 판단과 본인 발언, 2014~2015년 샌드박스네트워크 공동 창업(이필성), 창업 초기 게임사를 찾아가 신작 마케팅에 채널을 쓰자고 제안한 일(동아일보 2024), 샌드박스가 게임사 광고와 크리에이터 마케팅 사업을 한 근거, 한국 게임사가 유튜버 마케팅을 정례화한 근거, 도티에게 영향을 받았다고 말한 크리에이터."),
 "ninja": ("Ninja(타일러 블레빈스)", "Halo 프로 선수에서 스트리머로, 2018년 3월 Drake, Travis Scott, JuJu Smith-Schuster와의 포트나이트 방송과 Twitch 동시 시청 기록, Epic Games와의 관계(Fortnite 스킨 Icon Series 2020, Ninja 스킨이 첫 크리에이터 스킨인지), Red Bull과 Adidas 등 비게임 브랜드 계약, 2019년 Mixer 독점 이적과 규모, 그 뒤 Shroud, Pokimane, YouTube Gaming의 독점 계약 경쟁, 2020년 Mixer 종료, Apex Legends 출시 때 EA가 그에게 돈을 주고 방송시킨 일(2019, 규모 보도), 게임사가 스트리머를 출시 마케팅에 쓰는 관행의 근거."),
 "kizuna": ("키즈나 아이(Kizuna AI), 버추얼 유튜버", "2016년 12월 데뷔, '버추얼 유튜버' 이름을 쓴 경위(자칭 최초, Ami Yamato 같은 선례는 반론 절), Activ8 기획 의도, 모션 캡처와 3D 모델 형식, 게임 실황 채널(A.I.Games) 분리, 그 뒤 버튜버 급증(2018년 수천 명 등 통계), hololive, 니지산지 등 기업 버튜버, 게임사가 버튜버와 협업한 사례(게임 내 콜라보, 공식 홍보대사), 일본 관광청 홍보대사 같은 공적 기용, 2022년 활동 중단, 버튜버들이 키즈나 아이 영향을 말한 발언."),
}

def ask(pid):
    name, direction = PEOPLE[pid]
    body = {"model": MODEL, "tools": [{"type": "web_search"}],
            "input": BASE.format(name=name, direction=direction)}
    req = urllib.request.Request("https://api.openai.com/v1/responses", data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]})

    for k in range(6):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=900)); break
        except urllib.error.HTTPError as e:
            if e.code not in (429,500,502,503,504) or k == 5: raise
            time.sleep(20 * (k + 1))
    text = "".join(c.get("text", "") for o in r.get("output", []) if o.get("type") == "message" for c in o.get("content", []))
    open(os.path.join(OUT, pid + ".md"), "w", encoding="utf-8").write(text)
    return pid, len(text)

ids = sys.argv[2:] or list(PEOPLE)
with cf.ThreadPoolExecutor(4) as ex:
    for f in cf.as_completed([ex.submit(ask, i) for i in ids]):
        try: print(*f.result(), flush=True)
        except Exception as e: print("ERR", e, flush=True)
