#!/usr/bin/env python3
"""구파발경희한의원 사이트 생성기.
사용법: python3 build.py   (이 폴더에 HTML, sitemap.xml, robots.txt, llms.txt 생성)
정보(전화/시간/주소)는 아래 CLINIC 한 곳에서만 수정하세요."""
import json, html, datetime, os, re, subprocess, sys, glob
from email.utils import format_datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://gupabalhani.org"
TODAY = datetime.date.today().isoformat()
OUT = ROOT   # 출력 폴더 (칼럼 미리보기는 preview/ 로 바뀜)

CLINIC = dict(
    name="구파발경희한의원",
    doctor="최솔",
    address="서울 은평구 진관4로 47 은평뉴타운 상림마을 708동 상가 115호",
    street="진관4로 47 은평뉴타운 상림마을 708동 상가 115호",
    phone="02-355-4517",
    phone_intl="+82-2-355-4517",
    phone_naver_intl="+82-507-1305-4517",   # 네이버 플레이스에 표시되는 안심번호(화면에는 노출하지 않고 구조화 데이터에만 기재)
    biz="218-90-15783",
    naver="https://map.naver.com/p/entry/place/13116400",   # 네이버지도: 구파발경희한의원 장소
    kakao="https://place.map.kakao.com/1052835355",          # 카카오맵: 구파발경희한의원 장소
)
FORM_BOPAE = "https://forms.gle/RTAiH2DJURJeiMsp9"  # 보폐고 엔오 처방 문의 접수(구글 설문지)
FORM_ANSHIM = "https://forms.gle/BaG681yk2Wxik8uc8"  # 안심환 엔오 처방 문의 접수(구글 설문지)
FORM_GEONJANG = "https://forms.gle/U9dYrCLi9DrHAG6P8"  # 건장환 엔오 처방 문의 접수(구글 설문지)
TEL = "tel:" + CLINIC["phone"].replace("-", "")
BOOKING = "https://booking.naver.com/booking/13/bizes/1548936"  # 네이버 예약
EXT = 'target="_blank" rel="noopener"'

# (표시용 요일, 시간, 비고)
HOURS = [
    ("월 · 화 · 수 · 금", "09:30 – 20:00", ""),
    ("목요일", "14:00 – 20:00", ""),
    ("토요일", "09:30 – 13:00", ""),
    ("일 · 공휴일", "휴진", ""),
]

import hashlib as _hl
def av(name):
    """이미지 파일 내용이 바뀌면 주소도 바뀌게(휴대폰 캐시 방지)"""
    return f"assets/img/{name}?v=" + _hl.md5(open(f"assets/img/{name}", "rb").read()).hexdigest()[:8]


ASSET_V = _hl.md5((open("css/site.css", "rb").read() + open("js/main.js", "rb").read())).hexdigest()[:8]  # 캐시 갱신용

MAP_EMBED = ('<div class="map-embed"><iframe src="https://www.google.com/maps/embed?pb=!1m5!3m3!1m2!1s0x357c970079609b21%3A0xf224f4ed784cac16!2z6rWs7YyM67Cc6rK97Z2s7ZWc7J2Y7JuQ!5e0!3m2!1sko!2skr!4v1794314697913!5m2!1sko!2skr" '
             'title="구파발경희한의원 위치 (구글 지도)" style="border:0" allowfullscreen loading="lazy" referrerpolicy="strict-origin-when-cross-origin"></iframe></div>')

TRANSIT = "지하철 3호선 구파발역 1번과 2번 출구 사이에서 704번, 708번, 7211번, 7723번 버스를 타고 상림마을 아이파크 701동 앞 정류장에서 내리시면 건너편에 있습니다."

DISCLAIMER = "치료 효과와 경과는 개인에 따라 다를 수 있습니다. 이 페이지는 일반적인 안내이며, 실제 치료는 진찰 후 개인별로 안내드립니다."

NAV = [
    ("병원소개", "about.html", [
        ("원장이력", "about.html"),
        ("진료시간 · 오시는 길", "hours-location.html"),
        ("예약 · 문의", "reservation.html"),
        ("공지사항", "notice.html"),
        ("생활안내", "lifeguide.html"),
        ("건강정보", "column/"),
        ("자주 묻는 질문", "faq.html"),
    ]),
    ("통증", "#", [
        ("목·어깨통증", "neck.html"),
        ("허리통증", "back.html"),
        ("무릎통증 (연골검사)", "knee.html"),
        ("발목통증", "ankle.html"),
        ("팔꿈치통증", "elbow.html"),
    ]),
    ("교통사고", "accident.html", []),
    ("엔오처방", "index.html#products", [
        ("보폐고 엔오", "bopae.html"),
        ("안심환 엔오", "anshim.html"),
        ("건장환 엔오", "geonjang.html"),
        ("부종환 엔오", "bujong.html"),
        ("활력 · 해울 공진단", "gongjindan.html"),
        ("엔오 리커버리 패치", "patch.html"),
    ]),
    ("다이어트", "diet.html", []),
    ("바른성장", "growth.html", []),
    ("산후보약", "postpartum.html", []),
    ("N약침", "yakchim.html", []),
]

ICON_PATHS = {
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 005 5L15 13l5 2v4a2 2 0 01-2 2A16 16 0 013 6a2 2 0 012-2z"/>',
    "cal": '<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "instagram": '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".9"/>',
    "youtube": '<rect x="2.5" y="5.5" width="19" height="13" rx="4"/><path d="M10 9.2v5.6l4.8-2.8z"/>',
    "pin": '<path d="M12 21s7-6.2 7-11.5A7 7 0 005 9.5C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "ext": '<path d="M7 17L17 7M9 7h8v8"/>',
}


def ico(name, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON_PATHS[name]}</svg>'


EMBLEMS = {
    "patch": '<rect x="8" y="18" width="48" height="28" rx="9"/><path d="M32 26v12M26 32h12"/><circle cx="17" cy="28" r="1"/><circle cx="47" cy="36" r="1"/>',
    "bopae": '<path d="M8 22h30a8 8 0 10-8-8"/><path d="M8 33h40a8 8 0 11-8 8"/><path d="M8 44h20"/>',
    "anshim": '<path d="M42 8a24 24 0 1014 32 19 19 0 01-14-32z"/><circle cx="50" cy="16" r="1.5"/><circle cx="56" cy="26" r="1"/>',
    "bujong": '<path d="M32 6C23 19 14 28 14 39a18 18 0 0036 0C50 28 41 19 32 6z"/><path d="M24 41a8 8 0 008 8"/>',
    "geonjang": '<path d="M12 16h36a8 8 0 010 16H16a8 8 0 000 16h32"/><circle cx="52" cy="48" r="1.6"/>',
    "gong": '<circle cx="32" cy="32" r="19"/><circle cx="32" cy="32" r="8"/><path d="M32 4v6M32 54v6M4 32h6M54 32h6"/>',
    "patch": '<rect x="10" y="10" width="32" height="32" rx="16"/><path d="M23 32h18M32 23v18"/>',
}


def emblem(key, cls="emb"):
    return f'<svg class="{cls}" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{EMBLEMS[key]}</svg>'

# ------------------------------------------------------------------ 약력 (홈·원장소개 공통)
CAREER = ["경희대학교 한의과대학 졸업", "경희대학교 침구경락센터 협력 한의사",
              "한국한의학연구원 임상연구협력 한의사", "국민건강보험공단 장기요양등급판정위원",
              "N약침 초음파 유도하 약침 정규과정 수료", "한의학적 비만 치료 최고급자 과정 수료", "제중학회 학술부회장", "한방비만학회 회원", "대한스포츠한의학회 회원", "대한산화질소한의학회 회원",
              "횡성군보건소 한방진료과장", "前 으뜸경희한의원 진료원장", "前 365경희솔한의원 대표원장"]


# ------------------------------------------------------------------ FAQ
F = {
    "hours": ("진료시간은 어떻게 되나요?",
              "월·화·수·금요일은 09:30~20:00(점심시간 12:30~14:00), 목요일은 14:00~20:00, 토요일은 09:30~13:00(점심시간 없음)입니다. 일요일과 공휴일은 휴진입니다. 휴진 일정이 바뀔 수 있어 방문 전 전화(02-355-4517)로 확인하시면 가장 정확합니다."),
    "where": ("위치와 가는 방법, 주차는 어떻게 되나요?",
              "서울 은평구 진관4로 47 은평뉴타운 상림마을 708동 상가 115호(708동 상가 1층)에 있으며 지하철 3호선 구파발역 인근입니다. 네이버지도·카카오맵에서 '구파발경희한의원'을 검색하시면 길 안내를 받으실 수 있습니다. 708동 지하주차장에 무료로 주차하실 수 있습니다."),
    "booking": ("예약 없이 방문해도 되나요?",
                "방문은 가능하지만 초음파 가이드 약침이나 초음파 성장 검사는 확인과 준비에 시간이 더 걸려 사전 예약을 권해 드립니다. 네이버 예약 또는 전화 02-355-4517로 문의해 주세요."),
    "change": ("예약을 변경하거나 취소하려면 어떻게 하나요?",
               "네이버 예약 내역에서 변경·취소하시거나 전화(02-355-4517)로 알려 주세요. 초음파 검사와 시술은 시간을 따로 준비하므로 일정이 바뀌면 미리 알려 주시면 도움이 됩니다."),
    "first_visit": ("처음 방문할 때 무엇을 준비하면 되나요?",
                    "신분증을 지참해 주시고, 복용 중인 약이 있으면 알려 주세요. 다른 병원에서 촬영한 X-ray·MRI 자료나 진단서가 있으면 진료에 참고할 수 있어 가져오시면 좋습니다. 교통사고라면 사고 일시와 보험사 정보도 함께 알려 주세요."),
    "insurance": ("건강보험이나 실손보험이 적용되나요?",
                  "침, 부항, 뜸처럼 건강보험이 적용되는 진료가 있고, 추나요법은 요건을 충족하는 경우 적용됩니다. 한약과 약침 등은 대체로 비용을 환자가 부담하는 비급여 항목입니다. 적용 여부와 비용은 진료 전에 안내해 드리며, 실손보험 청구에 필요한 영수증과 세부내역서는 요청하시면 발급해 드립니다."),
    "diet": ("저칼로리 다이어트는 어떻게 진행되나요?",
             "상담과 진찰로 현재 상태를 확인한 뒤, 저칼로리 식단과 함께 개인별로 구성한 맞춤 한약을 원내에서 직접 달여 드립니다. 진행 중에는 경과를 확인하며 식단과 처방을 조정하고, 이후 유지 관리까지 상담합니다. 건강 상태에 따라 적합하지 않을 수 있어 사전 진찰이 필요합니다."),
    "inhouse": ("'원내에서 직접 달이는 개별 맞춤 한약'은 무슨 뜻인가요?",
                "진찰을 마친 뒤 환자분의 체질과 상태에 맞춰 약재를 구성하고, 한의원 안에서 직접 달여 조제한다는 뜻입니다. 구성과 복용 기간은 진찰 결과에 따라 달라집니다."),
    "nyak": ("N약침(엔오약침)은 무엇인가요?",
             "한약재에서 추출·정제한 약액을 치료 부위에 주입하는 약침 가운데, 산화질소(NO) 관련 성분을 함유한 약침입니다."),
    "nyak_diff": ("N약침은 다른 약침과 무엇이 다른가요?",
                  "N약침은 혈관 확장과 림프 순환에 관여하는 산화질소(NO)를 함유했다는 점이 가장 큰 특징입니다. 어떤 약침이 적합한지는 진찰을 통해 현재 상태에 맞춰 선택합니다."),
    "us": ("초음파 가이드 약침은 일반 약침과 무엇이 다른가요?",
           "초음파 영상으로 치료 부위와 주변 구조물을 실시간으로 확인하면서 시술하는 방식입니다. 위치를 영상으로 확인하며 진행한다는 점이 다르며, 확인 과정에 시간이 조금 더 걸릴 수 있습니다."),
    "yak_pain": ("약침 시술은 많이 아픈가요?",
                 "초음파 검사는 젤을 바르고 프로브를 대는 비침습 검사로 통증이 없습니다. 약침 시술은 통증을 줄이기 위해 인슐린 주사기 수준의 매우 얇은 주사기를 사용하며, 염증이 있는 부위는 뻐근한 느낌이 들 수 있지만 보통 수분 안에 가라앉습니다. 통증에 예민하시면 미리 말씀해 주세요."),
    "yak_freq": ("약침은 얼마나 자주 받아야 하나요?",
                 "증상의 종류와 정도에 따라 다르지만 보통 주 3회 이상을 권해 드립니다. 급성 통증은 초기에 매일 치료하기도 하며, 호전 속도에 맞춰 상담 후 간격을 조절합니다."),
    "worse": ("치료를 시작했는데 통증이 더 심해진 것 같아요.",
              "치료를 시작하면 가장 심하던 통증이 줄면서 다른 부위의 불편이 더 느껴지거나, 오래 굳어 있던 근육이 풀리며 뻐근할 수 있습니다. 다만 통증이 계속 커지거나 새로운 증상이 생기면 바로 알려 주세요. 상태를 확인하고 치료를 조정해 드립니다."),
    "growth_us": ("초음파 성장 검사에도 방사선을 쓰나요?",
                  "초음파 검사는 방사선을 사용하지 않습니다. RUF 방식의 성장 검사는 요골, 척골, 대퇴골의 연골과 골화 비율을 분석해 아이의 현재 성장 상태와 예상키를 확인합니다. 예상키는 검사 시점의 상태를 바탕으로 한 추정치이며 성장 결과를 보장하는 것은 아닙니다."),
    "puberty": ("성조숙증은 몇 살부터 의심하나요?",
                "일반적으로 여아는 만 8세 미만에 유방이 발달하기 시작하거나, 남아는 만 9세 미만에 고환이 커지기 시작하면(고환 용적 4mL 이상) 성조숙증을 의심합니다. 대한소아내분비학회 2022 진료지침 등에서 제시하는 일반적인 기준이며, 정확한 진단은 진찰과 뼈 나이·성호르몬 검사 등으로 이루어집니다. 걱정되시면 상담을 받아 보세요."),
    "pp_when": ("산후보약은 언제부터 먹나요?",
                "출산 방식과 회복 정도, 수유 여부에 따라 달라 진찰 후 시작 시기를 안내합니다. 출산 후 몸 상태가 걱정되시면 시기와 상관없이 상담해 주세요."),
    "pp_nursing": ("모유 수유 중에도 산후보약을 먹을 수 있나요?",
                   "수유 여부와 아기의 상태, 복용 중인 약을 확인한 뒤 처방을 구성합니다. 수유 중이시라면 진찰 시 꼭 알려 주세요."),
    "pp_cs": ("제왕절개를 했어도 진료받을 수 있나요?",
              "네. 자연분만과 제왕절개 모두 상담할 수 있으며, 출산 방식과 회복 상태에 맞춰 진료 방법을 조정합니다."),
    "pp_late": ("출산한 지 시간이 오래 지났는데도 상담할 수 있나요?",
                "네. 출산 후 몇 달 또는 몇 년이 지났어도 피로, 관절 시림, 붓기 같은 불편이 이어지면 진찰 후 상태에 맞춰 안내해 드립니다."),
    "accident": ("교통사고 후유증 치료는 어떻게 받나요?",
                 "침, 부항, 물리치료, 추나요법, 약침, 맞춤 한약 중 상태에 맞는 치료를 조합해 진행합니다. 자동차보험 접수 방법은 전화로 문의해 주세요. 의식 소실, 극심한 통증, 팔다리 마비 같은 증상이 있으면 먼저 응급실을 방문하셔야 합니다."),
    "acc_late": ("사고 직후엔 괜찮았는데 며칠 뒤부터 아파도 진료받을 수 있나요?",
                 "네. 사고 당시에는 증상이 없다가 며칠 뒤 목·어깨·허리 통증이나 두통, 어지럼이 나타나는 경우가 있습니다. 사고 일시와 증상이 시작된 시기를 알려 주시면 진찰 후 필요한 치료를 안내해 드립니다."),
    "acc_imaging": ("X-ray나 MRI에서 이상이 없다는데도 치료가 필요한가요?",
                    "영상 검사에서 뚜렷한 이상이 없어도 근육·인대의 긴장, 결림, 두통, 어지럼 같은 불편이 이어질 수 있습니다. 진찰로 상태를 확인한 뒤 치료를 안내해 드리며, 마비나 심한 저림처럼 정밀 검사가 필요해 보이면 병원 검사를 권해 드립니다. 다른 병원에서 촬영한 영상 자료가 있으면 가져와 주세요."),
    "acc_insurance": ("자동차보험으로 진료받으려면 무엇이 필요한가요?",
                      "가입하신 보험사에 사고를 접수한 뒤 사고 일시, 보험사, 담당자 연락처를 알려 주시면 진료 접수를 도와드립니다. 신분증과 다른 병원의 진단서·영상 자료(있다면)를 가져오시면 좋습니다. 보험사와의 비용 처리 절차는 보험사마다 다를 수 있어 방문 전 전화(02-355-4517)로 문의해 주세요."),
    "acc_period": ("교통사고 후유증은 얼마나 치료해야 하나요?",
                   "손상 정도와 증상, 체력에 따라 사람마다 다릅니다. 진찰 후 예상되는 치료 방향과 기간을 설명드리고, 경과를 보며 조정합니다. 사고 후 증상이 있다면 일찍 진찰을 받아 보시길 권합니다."),
    "zero": ("당뇨가 있는데 보폐고 엔오를 복용해도 되나요?",
             "꿀이 들어가지 않은 제로 버전도 있습니다. 진찰 시 당뇨 여부와 복용 중인 약을 알려 주시면 상태에 맞게 안내해 드립니다."),
    "gong_choose": ("활력공진단과 해울공진단 중 무엇을 선택하나요?",
                    "기본은 활력공진단입니다. 스트레스가 심하고 신경이 예민한 편이라면 활력공진단 대신 해울공진단을 대안으로 고려합니다. 최종 선택은 진찰 후 체질과 상태를 보고 정합니다."),
    "gong_make": ("활력공진단은 어떻게 만드나요?",
                  "녹용, 산수유, 당귀, 구기자, 황기, 향부자, 육계, 백출, 건강, 녹차, 감국, 박하 12가지 약재와 엔오(NO)를 초미세분말로 갈아 꿀로 반죽한 뒤, 5일간 숙성하고 금박을 입혀 완성합니다."),
}
FAQS = list(F.values())  # faq.html 전체 목록 (페이지마다 필요한 것만 골라 씁니다)


# ------------------------------------------------------------------ helpers
def esc(s):
    return html.escape(s, quote=True)


def hours_rows():
    rows = "".join(
        f"<tr><th scope='row'>{d}</th><td>{t}</td><td class='muted'>{n}</td></tr>" for d, t, n in HOURS
    )
    lunch = "<tr class='lunch'><th scope='row'>점심시간</th><td>12:30 – 14:00</td><td class='muted'>토요일 제외</td></tr>"
    return rows + lunch


def clinic_schema():
    spec = []

    def add(days, o, c):
        spec.append({"@type": "OpeningHoursSpecification", "dayOfWeek": days, "opens": o, "closes": c})

    add(["Monday", "Tuesday", "Wednesday", "Friday"], "09:30", "12:30")
    add(["Monday", "Tuesday", "Wednesday", "Friday"], "14:00", "20:00")
    add(["Thursday"], "14:00", "20:00")
    add(["Saturday"], "09:30", "13:00")
    services = ["저칼로리 다이어트 맞춤 한약", "맞춤 한약", "활력공진단", "해울공진단", "사향 프리미엄 공진단", "N약침(엔오약침)",
                "초음파 가이드 약침", "초음파 성장 검사", "바른성장(성장 클리닉)", "산후보약", "침", "부항", "추나요법", "교통사고 후유증 진료"]
    return {
        "@type": ["MedicalClinic", "LocalBusiness"],
        "@id": DOMAIN + "/#clinic",
        "name": CLINIC["name"],
        "alternateName": "구파발 한의원",
        "url": DOMAIN + "/",
        "image": DOMAIN + "/assets/img/slide-1.jpg",
        "logo": DOMAIN + "/assets/img/brand/logo-square-512.png",
        "telephone": [CLINIC["phone_intl"], CLINIC["phone_naver_intl"]],  # 대표번호 + 네이버 플레이스 안심번호
        "address": {
            "@type": "PostalAddress",
            "streetAddress": CLINIC["street"],
            "addressLocality": "은평구",
            "postalCode": "03303",
            "addressRegion": "서울특별시",
            "addressCountry": "KR",
        },
        "geo": {"@type": "GeoCoordinates", "latitude": 37.64581, "longitude": 126.92706},  # 구글 플러스코드 JWWG+8R(8Q98JWWG+8R) 변환값
        "hasMap": [CLINIC["naver"], CLINIC["kakao"]],
        "amenityFeature": {"@type": "LocationFeatureSpecification", "name": "무료 주차 (708동 지하주차장)", "value": True},
        "areaServed": ["서울특별시 은평구", "구파발", "진관동"],
        "openingHoursSpecification": spec,
        "availableService": [{"@type": "MedicalTherapy", "name": s} for s in services],
        "founder": {"@id": DOMAIN + "/#doctor"},
        "potentialAction": {"@type": "ReserveAction", "name": "네이버 예약",
                            "target": {"@type": "EntryPoint", "urlTemplate": BOOKING, "actionPlatform": ["http://schema.org/DesktopWebPlatform", "http://schema.org/MobileWebPlatform"]},
                            "result": {"@type": "Reservation", "name": "구파발경희한의원 진료 예약"}},
    }


def doctor_schema():
    return {
        "@type": "Physician",
        "@id": DOMAIN + "/#doctor",
        "name": CLINIC["doctor"],
        "jobTitle": "원장 / 한의사",
        "worksFor": {"@id": DOMAIN + "/#clinic"},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "경희대학교 한의과대학"},
        "image": DOMAIN + "/assets/img/doctor.jpg",
        "url": DOMAIN + "/about.html",
    }


def website_schema():
    return {"@type": "WebSite", "@id": DOMAIN + "/#website", "name": CLINIC["name"], "url": DOMAIN + "/",
            "inLanguage": "ko-KR", "publisher": {"@id": DOMAIN + "/#clinic"}}


def breadcrumb(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": DOMAIN + "/" + (u if u else "")}
        for i, (n, u) in enumerate(items)]}


def faq_schema(faqs):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}


def brand_en(text="GUPABAL KYUNGHEE KOREAN MEDICINE CLINIC"):
    """영문명을 글자 단위로 균등하게 벌려 한글 상호 너비에 좌우 끝을 맞춥니다(CSS flex space-between)."""
    chars = "".join("<i class='sp'></i>" if c == " " else f"<i>{c}</i>" for c in text)
    return f"<small class='en' aria-hidden='true'>{chars}</small><span class='sr'>{text}</span>"


def brand_tag(text="은평뉴타운 평생주치의"):
    """로고 문구를 상호(구파발경희한의원) 글자 너비에 맞춰 양쪽 끝으로 펼쳐 보이게 합니다."""
    chars = "".join("<i class='sp'></i>" if c == " " else f"<i>{esc(c)}</i>" for c in text)
    return f"<small><span class='sr'>{esc(text)}</span><span class='jus' aria-hidden='true'>{chars}</span></small>"


# ------------------------------------------------------------------ 네이버 블로그 (원장님이 고른 글만)
# data/blog_posts.json 에는 원장님이 "가져와"라고 한 새 블로그 글만 넣습니다 (scripts/add_blog_post.py 사용).
# pages: 이 글을 아래에 보여 줄 진료 페이지 키 (accident, diet, growth, postpartum, yakchim, gongjindan, bopae, anshim, bujong, geonjang, patch)
def load_blog_posts():
    p = os.path.join(ROOT, "data", "blog_posts.json")
    if not os.path.exists(p):
        return []
    posts = json.load(open(p, encoding="utf-8"))
    return sorted(posts, key=lambda x: x.get("date", ""), reverse=True)


BLOG_POSTS = load_blog_posts()


def blog_card(b):
    img = (f"<img src='{esc(b['thumb'])}' alt='' loading='lazy' referrerpolicy='no-referrer' onerror=\"this.remove()\">"
           if b.get("thumb") else "")
    d = b.get("date", "").replace("-", ".")
    return (f"<a class='bcard' href='{esc(b['url'])}' target='_blank' rel='noopener'><span class='bc-img'>{img}</span>"
            f"<span class='bc-t'><small>네이버 블로그 · {esc(d)}</small><b>{esc(b['title'])}</b></span></a>")


def blog_section(posts, title, tag="BLOG", note=""):
    if not posts:
        return ""
    cards = "".join(blog_card(b) for b in posts[:3])
    note_html = f"<p>{note}</p>" if note else ""
    return f"""<section class="sec blog-sec"><div class="container">
  <div class="sec-head left"><span class="tag">{tag}</span><h2>{title}</h2>{note_html}</div>
  <div class="bcards">{cards}</div>
  <p style="margin-top:20px"><a class="btn btn-line" href="https://blog.naver.com/365khsol" target="_blank" rel="noopener">블로그 더 보기 {ico('ext')}</a></p>
</div></section>"""


def blog_related_html(page_key):
    """진료 페이지 하단: 이 페이지에 붙이기로 고른 블로그 글만 (없으면 표시 안 함)."""
    return blog_section([b for b in BLOG_POSTS if page_key in b.get("pages", [])], "블로그에서 더 읽기")


# 빠른 연결 (휴대폰 하단 바 · 데스크톱 오른쪽). 유튜브·인스타그램은 주소가 생기면 여기에 한 줄 추가합니다.
#   예) ("youtube", "유튜브", "https://www.youtube.com/@...", True),  (아이콘은 ICON_PATHS에 추가 필요)
QUICK_LINKS = [
    ("phone", "전화", TEL, False),
    ("pin", "길찾기", CLINIC["naver"], True),
    ("cal", "네이버 예약", BOOKING, True),
    ("youtube", "유튜브", "https://www.youtube.com/@gupabalhani", True),
    ("instagram", "인스타그램", "https://www.instagram.com/gupabalhani/", True),
]
RAIL_LABEL = {"네이버 예약": "예약", "길찾기": "지도", "인스타그램": "인스타"}


def quick_links_html():
    def a(icon, label, href, ext):
        t = " target='_blank' rel='noopener'" if ext else ""
        return f"<a href='{href}'{t}>{ico(icon)}<span>{label}</span></a>"
    fab = "".join(a(i, RAIL_LABEL.get(l, l), h, e) for i, l, h, e in QUICK_LINKS)
    rail = "".join(a(i, RAIL_LABEL.get(l, l), h, e) for i, l, h, e in QUICK_LINKS)
    return f"""<div class="fab" aria-label="빠른 메뉴">{fab}</div>
<nav class="side-rail" aria-label="빠른 연결">{rail}</nav>"""


def header_html(current):
    items = []
    for label, href, subs in NAV:
        if href == "column/" and not ARTICLES:
            continue
        if not ARTICLES:
            subs = [s for s in subs if s[1] != "column/"]
        is_active = current and (href == current or any(u == current for _, u in subs))
        active = " class='active'" if is_active else ""
        if subs:
            sub = "".join(f"<a href='{u}'>{esc(n)}</a>" for n, u in subs)
            top = f"<a href='{href}'{active}>{esc(label)}</a>" if href != "#" else f"<span class='navbtn'{active} tabindex='0'>{esc(label)}</span>"
            items.append(f"<li class='has-sub'>{top}<div class='sub'>{sub}</div></li>")
        else:
            items.append(f"<li><a href='{href}'{active}>{esc(label)}</a></li>")
    nav = "".join(items)
    return f"""<a class="skip" href="#main">본문 바로가기</a>
<header class="site-header">
  <div class="container nav-wrap">
    <a class="brand" href="index.html" aria-label="{CLINIC['name']} 홈">
      <img class="brand-mark" src="assets/img/brand/logo-mark.svg" alt="" width="46" height="44">
      <span class="lock"><b>{CLINIC['name']}</b>{brand_en()}</span>
    </a>
    <nav aria-label="주 메뉴" id="mainnav">
      <ul class="gnb">{nav}</ul>
      <div class="nav-cta-m">
        <a class="btn btn-ink" href="{BOOKING}" {EXT}>네이버 예약 {ico('ext')}</a>
        <a class="btn btn-line" href="{TEL}">{ico('phone')} {CLINIC['phone']}</a>
      </div>
    </nav>
    <div class="nav-right">
      <a class="tel" href="{TEL}">{ico('phone')}<span>{CLINIC['phone']}</span></a>
      <a class="btn btn-ink" href="{BOOKING}" {EXT}>네이버 예약</a>
    </div>
    <button class="burger" id="burger" aria-label="메뉴 열기" aria-expanded="false" aria-controls="mainnav"><i class="bars"><span></span><span></span><span></span></i></button>
  </div>
</header>"""


def footer_html():
    groups = [
        ("엔오처방", [("보폐고 엔오", "bopae.html"), ("안심환 엔오", "anshim.html"), ("건장환 엔오", "geonjang.html"), ("부종환 엔오", "bujong.html"), ("활력·해울 공진단", "gongjindan.html"), ("엔오 리커버리 패치", "patch.html")]),
        ("통증", [("목·어깨통증", "neck.html"), ("허리통증", "back.html"), ("무릎통증 (연골검사)", "knee.html"), ("발목통증", "ankle.html"), ("팔꿈치통증", "elbow.html")]),
        ("진료", [("교통사고", "accident.html"), ("다이어트", "diet.html"), ("바른성장", "growth.html"), ("산후보약", "postpartum.html"), ("N약침 · 초음파 가이드 약침", "yakchim.html")]),
        ("병원소개", [("원장이력", "about.html"), ("진료시간 · 오시는 길", "hours-location.html"), ("예약 · 문의", "reservation.html"), ("공지사항", "notice.html"), ("생활안내", "lifeguide.html"), ("건강정보", "column/"), ("작성·감수 원칙", "editorial-policy.html"), ("자주 묻는 질문", "faq.html"), ("개인정보처리방침", "privacy.html")]),
    ]
    cols = "".join(f"<div><h4>{g}</h4>" + "".join(f"<a href='{u}'>{esc(n)}</a>" for n, u in ls if ARTICLES or u not in ("column/", "editorial-policy.html")) + "</div>" for g, ls in groups)
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="foot-grid">
      <div class="foot-id">
        <div class="foot-brand"><img class="foot-mark" src="assets/img/brand/logo-mark-white.svg" alt="" width="46" height="44"><span class="lock"><b>{CLINIC['name']}</b>{brand_en()}</span></div>
        <address>
          원장 {CLINIC['doctor']} · 사업자등록번호 {CLINIC['biz']}<br>
          {CLINIC['address']}<br>
          TEL <a href="{TEL}">{CLINIC['phone']}</a>
        </address>
        <p class="foot-hours">월·화·수·금 09:30–20:00 (점심 12:30–14:00)<br>목 14:00–20:00 · 토 09:30–13:00 · 일·공휴일 휴진</p>
      </div>
      <nav class="foot-links" aria-label="푸터 메뉴">{cols}</nav>
    </div>
    <p class="foot-note">본 사이트의 내용은 일반적인 건강 정보이며 개인별 진단·치료를 대신하지 않습니다. {DISCLAIMER.split('. ')[0]}. 일부 이미지는 AI로 생성한 예시 이미지이며 실제 한의원 모습과 다를 수 있습니다.</p>
    <p class="foot-note">© {datetime.date.today().year} {CLINIC['name']}. All rights reserved.</p>
  </div>
</footer>
{quick_links_html()}
<button class="to-top" id="toTop" aria-label="맨 위로">{ico('arrow')}</button>
<script src="js/main.js?v={ASSET_V}" defer></script>"""


GA_ID = "G-8ZTVRW8MTR"


def ga_snippet():
    # 미리보기(preview/)에서는 방문 통계를 수집하지 않음
    if OUT != ROOT:
        return ""
    # 본인 기기 방문 제외: 주소 끝에 ?me=1 을 한 번 열면 그 브라우저는 기록하지 않음(?me=0 으로 해제). 자동 점검용 헤드리스 브라우저도 제외
    off = ("<script>(function(){try{var m=new URLSearchParams(location.search).get('me'),s=window.localStorage;"
           "if(m==='1')s.setItem('noga','1');if(m==='0')s.removeItem('noga');"
           f"if(s.getItem('noga')==='1'||/HeadlessChrome/.test(navigator.userAgent))window['ga-disable-{GA_ID}']=true;"
           "if(m==='1'||m==='0')document.addEventListener('DOMContentLoaded',function(){var d=document.createElement('div');d.setAttribute('role','status');"
           "d.textContent=s.getItem('noga')==='1'?'이 기기의 방문은 이제 통계에서 제외됩니다.':'이 기기의 방문을 다시 통계에 포함합니다.';"
           "d.style.cssText='position:fixed;left:16px;right:16px;top:90px;z-index:99999;max-width:480px;margin:0 auto;padding:16px 20px;border-radius:12px;background:#16264f;color:#fff;font:700 16px/1.5 sans-serif;text-align:center;box-shadow:0 12px 32px rgba(0,0,0,.25)';"
           "document.body.appendChild(d);});}catch(e){}})();</script>\n")
    return (off +
            f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>\n'
            "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
            f"gtag('js',new Date());gtag('config','{GA_ID}',{{allow_google_signals:false,allow_ad_personalization_signals:false}});</script>\n")


def page(slug, title, desc, body, current=None, schema=None, crumbs=None, og="brand/og-logo.png", home=False, theme=None, extra_head=""):
    graph = [website_schema(), clinic_schema(), doctor_schema()] if home else [clinic_schema(), doctor_schema()]
    if crumbs:
        graph.append(breadcrumb(crumbs))
    if schema:
        graph += schema
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    url = DOMAIN + "/" + (slug[:-len("index.html")] if slug.endswith("index.html") else slug)
    out = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="google-site-verification" content="0WJRUcRq2db2Q2VVxxIYOsuU9rB9CT01z4pxZ5DoDhI" />
{ga_snippet()}
<meta name="naver-site-verification" content="aa77e98bd2a46fc62fb05d2a746f7d0d25014f06" />
<link rel="canonical" href="{url}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/img/brand/favicon-48.png" sizes="48x48" type="image/png">
<link rel="icon" href="assets/img/brand/favicon-192.png" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="assets/img/brand/apple-touch-icon.png">
<meta name="theme-color" content="#16264f">
<meta property="og:type" content="website">
<meta property="og:locale" content="ko_KR">
<meta property="og:site_name" content="{CLINIC['name']}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMAIN}/assets/img/{og}">
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="구파발경희한의원 건강정보" href="{DOMAIN}/feed.xml">
<link rel="stylesheet" href="css/site.css?v={ASSET_V}">
<script type="application/ld+json">{ld}</script>
{extra_head}</head>
<body{(" class='" + " ".join(c for c in (("home" if home else ""), (("theme-" + theme) if theme else "")) if c) + "'") if (home or theme) else ""}>
{header_html(current)}
<main id="main">
{body}
</main>
{footer_html()}
</body>
</html>
"""
    if slug == "404.html" or slug.startswith("column/") or OUT != ROOT:  # 어떤 경로에서 열려도 깨지지 않도록 절대경로 사용
        out = re.sub(r'(href|src)=(["\'])(?!https?:|tel:|mailto:|#|/)', lambda mm: f"{mm.group(1)}={mm.group(2)}/", out)
    if OUT != ROOT:  # 미리보기: 칼럼 링크가 preview 폴더 안의 글로 연결되도록
        out = out.replace('href="/column/', 'href="/preview/column/').replace("href='/column/", "href='/preview/column/")
    path = os.path.join(OUT, slug)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(out)


def crumb_html(name):
    return f"<nav class='crumb' aria-label='현재 위치'><a href='index.html'>홈</a> <span>›</span> {esc(name)}</nav>"


def hero_sub(name, h1, lead, img, extra="", poster=None, poster_alt="초음파 성장 검사 안내 이미지", poster_wh=(1080, 1080)):
    return f"""<section class="phero">
  <div class="container phero-grid">
    <div>
      {crumb_html(name)}
      <h1>{h1}</h1>
      <p class="lead">{lead}</p>
      <div class="btn-row">
        <a class="btn btn-ink" href="{BOOKING}" {EXT}>네이버 예약 {ico('ext')}</a>
        <a class="btn btn-line" href="{TEL}">{ico('phone')} {CLINIC['phone']}</a>
      </div>
      {extra}
    </div>
    {('<figure class="phero-img poster-fig' + (' tall' if poster_wh[0] != poster_wh[1] else '') + '"><a href="assets/img/' + poster + '" target="_blank" rel="noopener" aria-label="안내 이미지 크게 보기"><img class="poster" src="assets/img/' + poster + '" alt="' + poster_alt + '" width="' + str(poster_wh[0]) + '" height="' + str(poster_wh[1]) + '"></a><figcaption class="pp-cap">이미지를 누르면 크게 볼 수 있습니다.</figcaption></figure>') if poster else ('<figure class="phero-img"><img src="assets/img/' + img + '" alt="" width="1600" height="1244"></figure>')}
  </div>
</section>"""


def cta_band():
    return f"""<section class="cta-band">
  <div class="container cta-inner">
    <div><h2>궁금한 점은 편하게 문의해 주세요</h2><p>진찰 후 상태에 맞는 방법을 설명드립니다.</p></div>
    <div class="btn-row"><a class="btn btn-light" href="{TEL}">{ico('phone')} {CLINIC['phone']}</a><a class="btn btn-ghost" href="{BOOKING}" {EXT}>네이버 예약</a></div>
  </div>
</section>"""


def faq_block(items, title="자주 묻는 질문"):
    d = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in items)
    return f"""<section class="sec"><div class="container narrow">
  <div class="sec-head"><span class="tag">FAQ</span><h2>{title}</h2></div>
  <div class="faq">{d}</div>
</div></section>"""


def steps(items):
    li = "".join(f"<li><span class='n'>{i+1}</span><div><h3>{esc(t)}</h3><p>{esc(p)}</p></div></li>" for i, (t, p) in enumerate(items))
    return f"<ol class='steps'>{li}</ol>"


def checks(items):
    return "<ul class='checks'>" + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul>"


def notice(text, title="안내 · 주의사항"):
    return f"<aside class='notice'><b>{title}</b><p>{text}</p></aside>"


def disclaimer():
    return f"<p class='disc'>※ {DISCLAIMER}</p>"


# ------------------------------------------------------------------ pages
HOME_FAQ = [F["hours"], F["where"], F["booking"], F["change"], F["first_visit"], F["insurance"]]


# 홈 첫 화면 팝업: 안내 이미지(1190×2000 기준 좌표)에 박스별 클릭 영역을 겹쳐 각 페이지로 이동
POPUP_BOXES = [
    ("보폐고 엔오 보기", "bopae.html", 60, 410, 587, 886),
    ("안심환 엔오 보기", "anshim.html", 613, 410, 1140, 886),
    ("건장환 엔오 보기", "geonjang.html", 60, 912, 587, 1388),
    ("부종환 엔오 보기", "bujong.html", 613, 912, 1140, 1388),
    ("활력공진단 보기", "gongjindan.html", 60, 1414, 587, 1890),
    ("엔오 리커버리 패치 보기", "patch.html", 613, 1414, 1140, 1890),
]


def popup_html():
    W, H = 1200, 2166
    spots = "".join(
        f'<a class="pu-hot" href="{h}" aria-label="{esc(l)}" style="left:{x0/W*100:.3f}%;top:{y0/H*100:.3f}%;width:{(x1-x0)/W*100:.3f}%;height:{(y1-y0)/H*100:.3f}%"></a>'
        for l, h, x0, y0, x1, y1 in POPUP_BOXES)
    return f"""<div class="popup" id="homePopup" role="dialog" aria-modal="true" aria-label="치료 안내" hidden>
  <div class="pu-panel" tabindex="-1">
    <div class="pu-img"><img src="assets/img/popup-guide.jpg?v={_hl.md5(open("assets/img/popup-guide.jpg","rb").read()).hexdigest()[:8]}" alt="내 몸의 불편함, 어떤 치료가 좋을지 알아볼까요? 보폐고 엔오, 안심환 엔오, 건장환 엔오, 부종환 엔오, 활력공진단, 엔오 리커버리 패치 안내" width="1200" height="2166" decoding="async">{spots}</div>
    <div class="pu-bar"><button type="button" class="pu-today">오늘 하루 보지 않기</button><button type="button" class="pu-close">닫기</button></div>
  </div>
</div>"""


# 홈 엔오처방 카드 순서 (메뉴와 같게, 12/23 건장환↔부종환)
HOME_ORDER = ["bopae", "anshim", "geonjang", "bujong"]


def build_home():
    prods = "".join(f"""<a class="lineup t-{k} reveal{' has-poster' if pr.get('poster') else ''}" href="{pr['slug']}">
  <span class="lu-emb">{emblem(k)}</span>
  <span class="lu-tag">{pr['tag']}</span>
  <h3>{pr['name']}</h3>
  <p>{pr['tagline']}</p>
  {('<img class="poster" src="' + av(pr['poster']) + '" alt="' + pr['name'] + ' 안내 이미지" loading="lazy" width="1080" height="1080">') if pr.get('poster') else ('<img src="assets/img/' + pr['img'] + '" alt="" loading="lazy" width="1400" height="1090">')}
  <span class="lu-go">{ico('arrow')}</span>
</a>""" for k, pr in sorted(PRODUCTS.items(), key=lambda kv: HOME_ORDER.index(kv[0])))
    gong = f"""<a class="lineup t-gong reveal" href="gongjindan.html">
  <span class="lu-emb">{emblem('gong')}</span>
  <span class="lu-tag">공진단</span>
  <h3>활력 · 해울 공진단</h3>
  <p>기운을 뿌리부터 채우는 활력공진단.<br>예민한 분께는 해울공진단.</p>
  <img src="assets/img/gong-card.jpg" alt="활력 · 해울 공진단 안내 이미지" loading="lazy" width="1080" height="1080">
  <span class="lu-go">{ico('arrow')}</span>
</a>"""
    patch = f"""<a class="lineup t-patch reveal has-poster" href="patch.html">
  <span class="lu-emb">{emblem('patch')}</span>
  <span class="lu-tag">근육 · 관절</span>
  <h3>엔오 리커버리 패치</h3>
  <p>간편하게 붙이는 셀프케어</p>
  <img class="poster" src="{av('poster-patch.jpg')}" alt="엔오 리커버리 패치 안내 이미지" loading="lazy" width="1080" height="1080">
  <span class="lu-go">{ico('arrow')}</span>
</a>"""
    services = [
        ("01", "교통사고 후유증", "침 · 부항 · 물리치료 · 추나 · 약침 · 맞춤 한약", "accident.html", "care-accident.jpg"),
        ("02", "저칼로리 다이어트", "저칼로리 식단과 원내에서 직접 달이는 개별 맞춤 한약", "diet.html", "care-diet.jpg"),
        ("03", "바른성장 · 초음파 성장 검사", "요골·척골·대퇴골 연골을 분석하는 초음파 검사, 나이·성별 맞춤 상담", "growth.html", "care-growth.jpg"),
        ("04", "산후보약", "출산 후 기력·붓기·관절·수면까지 진찰 후 개인별로 상담", "postpartum.html", "care-postpartum.jpg"),
        ("05", "N약침 · 초음파 가이드 약침", "영상으로 위치를 확인하며 진행하는 약침 시술", "yakchim.html", "care-yakchim.jpg"),
    ]
    rows = "".join(f"""<a class="srow reveal" href="{h}"><span class="sr-n">{n}</span><span class="sr-t"><b>{esc(ti)}</b><small>{esc(d)}</small></span><img src="assets/img/{im}" alt="" loading="lazy" width="1600" height="1244"><span class="sr-go">{ico('arrow')}</span></a>""" for n, ti, d, h, im in services)
    care_cards = [
        ("목·어깨통증", "뒷목·어깨 결림과 팔 저림을 살핍니다", "neck.html", PAIN["neck"]["img"]),
        ("허리통증", "앉고 서고 숙일 때의 허리 불편을 살핍니다", "back.html", PAIN["back"]["img"]),
        ("무릎통증 (연골검사)", "계단과 앉고 일어설 때의 무릎 통증을 살핍니다", "knee.html", PAIN["knee"]["img"]),
        ("교통사고", "사고 후 목·허리 통증과 두통을 살핍니다", "accident.html", "care-accident.jpg"),
        ("다이어트", "저칼로리 식단과 원내에서 달이는 맞춤 한약", "diet.html", "care-diet.jpg"),
        ("바른성장", "방사선 없는 초음파로 뼈나이를 확인합니다", "growth.html", "care-growth.jpg"),
        ("산후보약", "출산 후 기력·붓기·관절·수면을 살핍니다", "postpartum.html", "care-postpartum.jpg"),
        ("N약침", "초음파로 위치를 확인하며 진행하는 약침", "yakchim.html", "care-yakchim.jpg"),
    ]
    care = "".join(f"""<a class="care reveal" href="{h}"><img src="assets/img/{im}" alt="" loading="lazy" width="800" height="600"><span class="care-t"><em>{i:02d}</em><b>{esc(t)}</b><small>{esc(d)}</small></span></a>""" for i, (t, d, h, im) in enumerate(care_cards, 1))
    # 첫 화면 슬라이드 3장 (자동으로 번갈아 나옴). assets/video/slide1.mp4 처럼 동영상을 넣으면 그 장은 동영상 배경이 됩니다.
    slides = [
        dict(img="slide-1.jpg", eyebrow="GUPABAL KYUNGHEE", sub="은평뉴타운 · 3호선 구파발역",
             h1="진찰은 <b>꼼꼼하게</b>.<br>한약은 <b>원내에서 직접</b>.",
             lead="충분히 듣고 원장이 직접 진찰한 뒤, 지금 상태와 치료 방향을 설명해 드립니다.",
             btns=[("네이버 예약", BOOKING, True), (CLINIC["phone"], TEL, False)]),
        dict(img="slide-2.jpg", eyebrow="PAIN CARE", sub="목 · 어깨 · 허리 · 무릎 · 발목 · 팔꿈치",
             h1="아픈 곳을 직접 살피고,<br><b>치료를 조합</b>합니다.",
             lead="침·부항·물리치료, 추나요법, 초음파 가이드 약침, 맞춤 한약 중 필요한 치료를 진찰 후 안내합니다.",
             btns=[("통증 진료 보기", "neck.html", False), ("교통사고 진료", "accident.html", False)]),
        dict(img="slide-3.jpg", eyebrow="GROWTH CHECK", sub="유치원생부터 중·고등학생까지",
             h1="방사선 없는 초음파로<br><b>아이의 뼈나이</b>를 확인합니다.",
             lead="성장판 측정은 약 3분이면 끝납니다. 성장은 시기가 중요하니 걱정되면 일찍 확인해 보세요.",
             btns=[("바른성장 보기", "growth.html", False), ("네이버 예약", BOOKING, True)]),
    ]
    bgs, copies = [], []
    for i, sl in enumerate(slides):
        vid = os.path.join(ROOT, "assets", "video", f"slide{i+1}.mp4")
        lazy = 'fetchpriority="high"' if i == 0 else 'loading="lazy"'
        if os.path.exists(vid):
            bg = (f'<video autoplay muted loop playsinline preload="{"auto" if i == 0 else "none"}" poster="assets/img/{sl["img"]}" aria-hidden="true">'
                  f'<source src="assets/video/slide{i+1}.mp4" type="video/mp4"></video>')
        else:
            bg = f'<img src="assets/img/{sl["img"]}" alt="" {lazy}>'
        bgs.append(f'<div class="hs-bg{" on" if i == 0 else ""}">{bg}</div>')
        btn = "".join(f'<a class="btn {"btn-fill" if j == 0 else "btn-ghost"} btn-lg" href="{h}"{" " + EXT if ext else ""}>{esc(t)}{" " + ico("ext") if ext else ""}</a>'
                      for j, (t, h, ext) in enumerate(sl["btns"]))
        _ov = html.escape(json.dumps({d: v for n in NOTICES for d, v in n.get("days", {}).items()}), quote=True)
        status = f'<span class="status" id="openNow" data-overrides="{_ov}">진료시간 확인</span><span class="sep"></span>' if i == 0 else ""
        copies.append(f'<div class="hs-copy{" on" if i == 0 else ""}" aria-hidden="{"false" if i == 0 else "true"}">'
                      f'<p class="hs-eyebrow">{sl["eyebrow"]}</p><p class="kicker">{status}{sl["sub"]}</p>'
                      f'<h{"1" if i == 0 else "2"} class="hs-h">{sl["h1"]}</h{"1" if i == 0 else "2"}><p class="hs-lead">{sl["lead"]}</p>'
                      f'<div class="btn-row">{btn}</div></div>')
    hero_media = '<div class="hero-bg hs-bgs" aria-hidden="true">' + "".join(bgs) + '</div>'
    hero_copy = "".join(copies)
    hero_ctrl = ('<div class="hs-ctrl"><button type="button" class="hs-prev" aria-label="이전 화면">‹</button>'
                 + "".join(f'<button type="button" class="hs-dot{" on" if i == 0 else ""}" aria-label="{i+1}번째 화면"><i></i></button>' for i in range(len(slides)))
                 + '<button type="button" class="hs-next" aria-label="다음 화면">›</button>'
                 '<button type="button" class="hs-pause" aria-label="자동 넘김 멈춤">일시정지</button></div>')
    body = f"""
<section class="hero hero-a">
  {hero_media}
  <div class="hero-main hs-main" id="heroSlides">
    <div class="hs-copies">{hero_copy}</div>
    {hero_ctrl}
  </div>
</section>

<section class="facts"><div class="container facts-grid">
  <a href="hours-location.html#map">{ico('pin')}<span><b>오시는 길</b><small>은평구 진관4로 47, 상림마을 708동 상가 115호 · 무료 주차</small></span></a>
  <a href="{TEL}">{ico('phone')}<span><b>전화 상담</b><small>{CLINIC['phone']}</small></span></a>
  <a href="{BOOKING}" {EXT}>{ico('cal')}<span><b>네이버 예약</b><small>다이어트 · 성장 상담은 사전 예약 권장</small></span></a>
</div></section>

<section class="sec" id="products">
  <div class="container">
    <div class="sec-head left"><span class="tag">N.O PRESCRIPTIONS</span><h2>엔오처방</h2><p>각각의 처방은 구성과 복용 방법이 다릅니다. 진찰 후 상태에 맞는 것을 안내해 드립니다.</p></div>
    <div class="lineups">{prods}{gong}{patch}</div>
    {disclaimer()}
  </div>
</section>

<section class="sec" id="services">
  <div class="container">
    <div class="sec-head left"><span class="tag">CARE</span><h2>구파발경희한의원 진료 안내</h2><p>증상과 목적에 맞는 진료를 진찰 후 안내해 드립니다.</p></div>
    <div class="care-grid">{care}</div>
  </div>
</section>





<section class="sec proc-sec">
  <div class="container">
    <div class="sec-head left"><span class="tag">PROCESS</span><h2>진료는 이렇게 진행됩니다</h2></div>
    <ol class="proc">
      <li class="reveal"><span class="pn">01</span><b>듣기</b><p>증상과 생활 습관, 걱정되는 점을 먼저 듣습니다.</p></li>
      <li class="reveal"><span class="pn">02</span><b>진찰</b><p>원장이 직접 진찰하고, 필요하면 초음파로 확인합니다.</p></li>
      <li class="reveal"><span class="pn">03</span><b>설명</b><p>지금 상태와 치료 방향, 예상 기간을 설명드립니다.</p></li>
      <li class="reveal"><span class="pn">04</span><b>치료</b><p>상태에 맞는 치료를 진행합니다. 한약은 원내에서 직접 달입니다.</p></li>
      <li class="reveal"><span class="pn">05</span><b>경과 확인</b><p>다음 방문 때 변화를 확인하고 치료를 조정합니다.</p></li>
    </ol>
  </div>
</section>


<section class="sec sec-white">
  <div class="container doc-grid">
    <figure class="doc-photo reveal"><img src="assets/img/doctor.jpg" alt="구파발경희한의원 원장 최솔" width="1024" height="1024" loading="lazy"></figure>
    <div class="reveal">
      <span class="tag">DOCTOR</span>
      <h2>원장&nbsp;&nbsp;최&nbsp;&nbsp;솔</h2>
      <ul class="plain career">{"".join(f"<li>{esc(c)}</li>" for c in CAREER)}</ul>
      <p><a class="btn btn-line" href="about.html">원장이력 보기 {ico('arrow')}</a></p>
    </div>
  </div>
</section>

{col_home_html()}
{blog_section(BLOG_POSTS, "네이버 블로그", note="블로그에 새로 올린 글 가운데 일부를 모았습니다.")}
{faq_block(HOME_FAQ)}
<div class="container narrow more-faq"><a class="btn btn-line" href="faq.html">질문 더 보기 {ico('arrow')}</a></div>

<section class="sec sec-tint" id="visit">
  <div class="container">
    <div class="sec-head left"><span class="tag">VISIT</span><h2>진료시간 · 오시는 길</h2></div>
    <div class="info-grid">
      <div class="panel"><h3>진료시간</h3>
        <table class="hours"><tbody>{hours_rows()}</tbody></table></div>
      <div class="panel"><h3>오시는 길</h3>
        <p class="addr">{CLINIC['address']}</p>
        <p class="muted">지하철 3호선 구파발역 인근 · 708동 지하주차장 무료 주차</p>
        <div class="btn-row"><a class="btn btn-naver" href="{CLINIC['naver']}" target="_blank" rel="noopener">네이버지도</a><a class="btn btn-kakao" href="{CLINIC['kakao']}" target="_blank" rel="noopener">카카오맵</a></div>
        <h4 class="way">대중교통</h4>
        <p class="muted">{TRANSIT}</p></div>
    </div>
    {MAP_EMBED}
  </div>
</section>
{cta_band()}
{popup_html()}
"""
    page("index.html",
         "구파발경희한의원 | 구파발 은평뉴타운 한의원 - 보폐고 안심환 부종환 활력공진단",
         "구파발역 한의원. 보폐고·안심환·부종환 엔오, 활력·해울공진단, 저칼로리 다이어트, 성장판검사, 성장추나, 교통사고 후유증.",
         body, current="index.html", home=True, schema=[faq_schema(HOME_FAQ)])


def category_column_html(category):
    """진료 페이지(다이어트·바른성장 등): FAQ 바로 위에 해당 분류 칼럼의 썸네일 카드(제목만 + 자세히 보기). 게시된 칼럼이 없으면 표시하지 않는다."""
    all_arts = [a for a in ARTICLES if a["category"] == category]
    arts = all_arts[:3]
    if not arts:
        return ""
    more = (f"<a class='col-all' href='column/#{category}'>{esc(COL_CATS[category][0])} 칼럼 {len(all_arts)}편 모두 보기 {ico('arrow')}</a>"
            if len(all_arts) > len(arts) else "")
    rows = "".join(f"<div class='col-row'>{col_row_item(a)}</div>" for a in arts)
    return f"""<section class="sec sec-tint">
  <div class="container narrow">
    <div class="sec-head left"><span class="tag">COLUMN</span><h2>칼럼으로 더 읽어 보세요</h2></div>
    {rows}
    {more}
  </div>
</section>"""


def diet_column_html():
    return category_column_html("diet")


def build_diet():
    body = hero_sub("저칼로리 다이어트", "저칼로리 다이어트,<br>개별 맞춤 한약으로 진행합니다",
                    "저칼로리 식단과 함께, 진찰 후 개인별로 구성한 한약을 구파발경희한의원에서 직접 달여 드립니다.", "care-diet.jpg") + f"""
<section class="sec"><div class="container narrow prose">
  <h2>어떤 프로그램인가요?</h2>
  <p>저칼로리 다이어트는 섭취 열량을 줄이는 식단을 기본으로 합니다. 열량을 줄이는 동안 허기와 기운 저하가 부담될 수 있어, 진찰 후 <b>개인별로 약재를 구성한 맞춤 한약</b>을 함께 처방합니다. 한약은 한의원 안에서 <b>직접 조제하고 달입니다</b>.</p>
  <h2>진행 순서</h2>
  {steps([
    ("상담 · 진찰", "현재 체중과 체성분, 평소 식습관, 복용 중인 약, 과거 병력을 확인합니다."),
    ("처방 구성", "체질과 상태를 바탕으로 한약 구성을 정하고, 저칼로리 식단 방법을 안내합니다."),
    ("원내 탕전", "구성한 한약을 원내에서 직접 조제하고 달입니다."),
    ("경과 확인", "진행 중 컨디션과 체중 변화를 확인하며 식단과 처방을 조정합니다."),
    ("유지 관리", "목표 도달 이후에도 식습관을 유지할 수 있도록 상담합니다."),
  ])}
  <h2>이런 분께 상담을 권합니다</h2>
  {checks(["체중 관리 목표가 있고 식단 조절을 병행할 수 있는 분", "식단을 줄이면 허기와 기운 저하가 걱정되는 분", "이전 체중 관리 후 유지 방법을 고민하시는 분"])}
  {notice("저칼로리 식단은 모든 분께 적합하지 않을 수 있어 사전 진찰이 필요합니다. 임신·수유 중이거나 지병이 있으면 진찰 시 알려 주세요. 감량 폭과 기간은 개인별로 다르며 특정 결과를 약속드리지 않습니다.")}
  {disclaimer()}
</div></section>
{diet_column_html()}
{faq_block([F["diet"], F["inhouse"]], "다이어트 관련 질문")}
{blog_related_html('diet')}
{cta_band()}"""
    page("diet.html", "저칼로리 다이어트 한약 | 구파발경희한의원 (은평구)",
         "구파발경희한의원의 저칼로리 다이어트. 저칼로리 식단과 원내에서 직접 달이는 개별 맞춤 한약으로 진행합니다. 진료 전 상담 필수.",
         body, current="diet.html", crumbs=[("홈", ""), ("저칼로리 다이어트", "diet.html")],
         schema=[faq_schema([F["diet"], F["inhouse"]])], og="care-diet.jpg")


# 처방 페이지 검색용 제목·소개 (제품명 + 불편 + 한의원). 효과·치료 표현 없이 '불편감' 수준으로만 쓴다.
SEO_TITLES = {
    "bopae": dict(
        title="보폐고 엔오 | 콧물·후비루·기침이 오래갈 때 호흡기 한약 | 구파발경희한의원",
        desc="보폐고 엔오는 오래가는 콧물·후비루·기침·목 칼칼함이 있을 때 처방하는 호흡기 한약입니다. 구파발경희한의원에서 약재 구성과 복용 안내를 확인하세요. 비용은 진찰 후 안내해 드립니다."),
    "anshim": dict(
        title="안심환 엔오 | 예민함·긴장·스트레스가 잦을 때 한약 | 구파발경희한의원",
        desc="안심환 엔오는 예민함과 긴장, 스트레스로 불편한 날이 잦을 때 처방하는 한약 환제입니다. 구파발경희한의원에서 약재 구성과 복용 안내를 확인하세요. 비용은 진찰 후 안내해 드립니다."),
    "geonjang": dict(
        title="건장환 엔오 | 변을 힘들게 보거나 무를 때 한약 환제 | 구파발경희한의원",
        desc="건장환 엔오는 변을 힘들게 보는 변비형(비움)과 무른 변이나 설사가 잦고 장이 예민한 설사형(편안)으로 나누어 처방하는 한약 환제입니다. 구파발경희한의원에서 약재 구성과 복용 안내를 확인하세요. 비용은 진찰 후 안내해 드립니다."),
    "bujong": dict(
        title="부종환 엔오 | 종아리가 붓고 당길 때 한약 | 구파발경희한의원",
        desc="부종환 엔오는 붓기와 다리의 당김·뭉침이 잦을 때 처방하는 한약입니다. 구파발경희한의원에서 약재 구성과 복용 안내를 확인하세요. 비용은 진찰 후 안내해 드립니다."),
}

PRODUCTS = {
    "bopae": dict(
        poster="poster-bopae.jpg",
        slug="bopae.html", name="보폐고 엔오", theme="bopae", img="poster-bopae.jpg", tag="호흡기 · 목",
        tagline="숨 쉬는 일상을 위한 처방",
        lead="호흡기와 목의 불편감을 관리하기 위한 한약 처방입니다. 영양제처럼 꾸준히 복용하는 방식으로 상담합니다.",
        extra="엔오(NO, 산화질소)는 말초 혈관을 넓히고 한약 성분의 작용을 보조합니다.",
        feature=["bopae-respiratory-guide"], feature_fill=3, feature_label="호흡기",
        facts=["1박스 45포", "하루 3회 기준 15일분", "꿀 없는 제로 버전도 있음"],
        herbs=["길경", "대청엽", "우방자", "금은화", "연교", "죽엽", "포공영", "박하", "오미자", "사삼", "맥문동", "유근피", "산약", "감초", "건강"],
        herbnote="길경 등은 가래와 염증 관리, 오미자·사삼·맥문동은 기침 관리, 유근피·산약은 소화 부담을 줄이는 데, 감초·건강은 처방의 조화를 위해 구성했습니다.",
        targets=["만성적인 코막힘, 후비루, 축농증 등 코 불편", "기침과 가래가 오래 가는 경우", "목이 칼칼하거나 쉰 목소리, 인후 불편이 잦은 경우", "말을 많이 하는 직업(교사, 강사, 가수 등)으로 목 관리가 필요한 경우", "흡연으로 목이 답답하고 가래가 끼는 느낌이 있는 경우"],
        how=["1포씩, 하루 3회를 기본으로 합니다(1박스 45포 = 15일분).", "증상이 있을 때는 하루 3회, 증상이 심할 때는 하루 3~5회, 증상이 없는 관리 목적이라면 하루 1회로 조절합니다.", "코 증상처럼 오래된 불편은 한 달 이상 꾸준히 복용하며 경과를 살피는 경우가 많습니다."],
        cautions="위염·식도염이 있어 공복에 속쓰림이 나타나면 식후 복용을 상담하세요. 박하(멘톨)에 알레르기가 있으면 복용을 중단하고 알려 주세요. 당뇨 등으로 당 섭취를 조절 중이시면 진찰 시 꼭 알려 주세요. 소아는 연령과 상태에 따라 용량이 달라 진찰 후 안내합니다.",
        variant=("보폐고 엔오 제로", "꿀이 들어가지 않은 제로 버전도 있습니다. 당뇨 등으로 당 섭취가 걱정되시면 진찰 시 알려 주세요."),
        desc="호흡기와 목의 불편감을 관리하기 위한 한약 처방",),
    "anshim": dict(
        poster="poster-anshim.jpg",
        slug="anshim.html", name="안심환 엔오", theme="anshim", img="poster-anshim.jpg", tag="긴장 · 스트레스 · 수면",
        feature=["anshim-guide"], feature_fill=3, feature_label="스트레스·긴장",
        tagline="차분한 하루를 위한 처방",
        lead="신경과민, 불안, 긴장, 스트레스와 관련된 불편감을 관리하기 위한 한약 환제입니다. 오래 사용해 온 탕약 처방을 스틱 포장 환제로 만들어, 쓴 탕약을 꾸준히 먹기 어려운 분도 휴대하며 복용하기 편합니다.",
        extra="특정 진단명에만 한정하지 않고, 예민함과 긴장이 증상에 함께 작용하는지를 폭넓게 살핍니다. 한약 처방이 중심이고 엔오(NO)는 보조 역할입니다.",
        facts=["1포 7g", "1박스 30포", "하루 3회 기준 10일분"],
        herbs=["복령", "시호", "황련", "야교등", "백자인", "합환피", "용골", "모려", "산조인", "원지", "석창포", "용안육", "향부자", "조구등", "유근피", "산약", "건강", "후박"],
        herbnote="",
        targets=["작은 자극에도 예민해지고 긴장이 잘 풀리지 않는 경우", "생각이 많고 스트레스 상황을 계속 떠올리는 경우", "두근거림, 얕아지는 호흡 느낌, 몸의 과도한 긴장이 함께 있는 경우", "스트레스에 따라 통증이 심해지고 근육이 굳거나, 신경성 소화 불편·이 악물기·눈 떨림이 있는 경우", "불안과 긴장 때문에 잠들기 어렵거나 숙면이 어려운 경우"],
        how=["1포는 7g이며, 1회 1포 하루 3회를 기본으로 합니다(1박스 30포 = 10일분).", "처음에는 1박스(10일분)로 복용감과 변화를 살펴봅니다.", "복용 직후의 강한 느낌보다, 예전보다 덜 신경 쓰이고 덜 예민해지는지를 살피며 3개월 정도의 관점으로 경과를 봅니다.", "예민함이 줄어든 뒤에는 하루 1회 유지 관리로 이어가기도 합니다."],
        cautions="복용 초기에 대소변 횟수가 달라지거나 나른할 수 있습니다. 졸림이나 소화 불편이 있으면 1포를 반씩 나누어 드시거나 횟수를 조절할 수 있으니 상담해 주세요. 고카페인 식품(커피, 녹차, 홍차, 콜라, 초콜릿, 에너지 음료)은 신경을 예민하게 할 수 있어 줄이시길 권합니다. 복용 중인 약이 있으면 알려 주세요.",
        desc="신경과민·불안·긴장·스트레스와 관련된 불편감을 관리하기 위한 한약 환제",),
    "bujong": dict(
        poster="poster-bujong.jpg",
        slug="bujong.html", name="부종환 엔오", theme="bujong", img="poster-bujong.jpg", tag="붓기 · 순환",
        tagline="가벼운 하루를 위한 처방",
        lead="붓기와 다리의 당김·뭉침 같은 불편감을 관리하기 위한 한약 처방입니다. 전통 처방인 당귀작약산을 기본으로 하되 약재 비율을 달리하고 산화질소(NO)를 함께 구성했습니다.",
        extra="'서근이수(舒筋利水)', 즉 근육과 인대를 풀고 수분 배출을 돕는다는 한의학적 치료 원칙에 기반한 처방입니다.",
        facts=["10일 체험분 30포", "1개월분 90포", "저녁 늦은 복용 주의"],
        herbs=["당귀", "작약", "창출", "복령", "택사", "오약", "현호색", "산화질소(NO)"],
        herbnote="당귀·작약·창출·복령·택사가 기본 구성이며, 오약과 현호색, 산화질소(NO)를 더했습니다.",
        targets=["오래 서 있거나 앉아서 일하다 보면 다리가 붓는 경우", "종아리가 당기고 뭉치거나 다리가 저린 느낌이 있는 경우", "얼굴이나 몸이 자주 붓는 경우, 산후 붓기 관리가 필요한 경우", "식이 조절과 함께 붓기와 컨디션 관리를 하고 싶은 경우(식욕을 억제하는 처방은 아닙니다)"],
        how=["하루 3회 복용을 기준으로 1개월분은 90포입니다.", "처음에는 10일 체험분(30포)으로 복용감과 변화를 살펴볼 수 있습니다."],
        cautions="이뇨 작용이 있어 저녁 늦게 복용하면 잠자는 동안 소변으로 깰 수 있습니다. 복용 시간은 진찰 시 안내해 드립니다. 신장·심장 질환이 있거나 복용 중인 약이 있으면 알려 주세요. 복용 중 소화 불편이나 알레르기 반응이 있으면 상담해 주세요.",
        desc="붓기와 다리의 당김·뭉침 같은 불편감을 관리하기 위한 한약 처방",),
    "geonjang": dict(
        poster="poster-geonjang.jpg",
        poster_hd="poster-geonjang-hd.jpg",
        slug="geonjang.html", name="건장환 엔오", theme="geonjang", img="poster-geonjang.jpg", tag="장 · 배변",
        feature=["geonjang-guide"], feature_fill=3, feature_label="배변·장",
        tagline="편안한 장을 위한 처방",
        lead="변을 힘들게 보거나, 반대로 묽고 잦아서 불편한 날이 이어질 때 배변 상태에 맞춰 처방하는 한약 환제입니다. 변을 보기 힘든 분께는 '비움', 무른 변이나 설사가 잦고 장이 예민한 분께는 '편안'을 처방합니다.",
        extra="두 처방 모두 발효차전자피를 바탕으로 한약재를 더했고, 엔오(NO, 산화질소)를 함께 구성했습니다. 발효차전자피는 물을 머금어 부푸는 식이섬유인 차전자피를 발효해 쓴 원료입니다.",
        facts=["1포 6g", "1박스 30포", "하루 3회 기준 10일분"],
        herbs=[],
        herbnote="",
        types=[
            dict(name="비움", kind="변비형",
                 herbs=["발효차전자피", "작약", "후박", "마자인", "견우자"],
                 note="변이 단단하고 힘주어 봐야 하는 분을 위해, 변의 양과 부드러움, 장의 움직임을 함께 살피는 방향으로 구성했습니다. 대황은 넣지 않고 구성했습니다.",
                 targets=["변이 딱딱하거나 변을 보기 힘든 경우", "변을 볼 때 힘을 많이 줘야 하는 경우", "변의 양이 적고 배변이 시원하지 않은 경우", "배가 더부룩하고 가스가 자주 차는 경우"]),
            dict(name="편안", kind="설사형",
                 herbs=["발효차전자피", "건강", "백출", "오매", "백두옹"],
                 note="예민한 장을 편안하게 하고 무른 변이 형태를 갖추도록 돕는 방향으로 구성했습니다. 변비와 설사가 번갈아 나타나는 분도 편안을 처방합니다.",
                 targets=["평소 변이 무르거나 설사를 자주 하는 경우", "아침마다 화장실을 여러 번 가게 되는 경우", "배에 가스가 자주 차고 불편한 경우", "음식이나 스트레스에 장이 예민하게 반응하는 경우", "유산균을 꾸준히 드셔도 장이 불편한 경우"]),
        ],
        targets_note=('신경이 예민하고 스트레스를 받으면 장이 불편해지는 분은 <a href="anshim.html">안심환 엔오</a>를 함께 처방하기도 합니다.'),
        targets=[],
        how=["1포는 6g이며, 증상이 있을 때는 식사와 상관없이 1회 1포 하루 3회를 기본으로 합니다(1박스 30포 = 10일분).", "불편이 줄어들면 하루 2회로 줄이고, 안정되면 하루 1포씩 꾸준히 드시는 관리 방식으로 이어가기도 합니다.", "비움은 차전자피가 충분히 부풀 수 있도록 물을 넉넉히 드시길 권합니다. 편안은 물을 일부러 늘릴 필요는 없습니다.", "복용하며 변 상태를 살피고, 필요하면 진찰 때 비움과 편안을 바꿔 조정합니다."],
        cautions="복용 중인 약이나 질환이 있으면 진찰 시 알려 주세요. 복용 중 복통이나 묽은 변이 심해지거나 불편이 이어지면 복용 방법을 상담해 주세요.",
        desc="변을 힘들게 보거나 무른 변이 잦을 때 배변 상태에 맞춰 처방하는 한약 환제",),
}


def build_product(key):
    pr = PRODUCTS[key]
    if pr.get("poster"):
        _hd = pr.get("poster_hd") or pr['poster']
        _hd_px = 2006 if pr.get("poster_hd") else 1080
        hero_visual = f'''<figure class="pp-visual poster-fig"><a href="assets/img/{_hd}" target="_blank" rel="noopener" aria-label="{pr['name']} 안내 이미지 크게 보기"><img class="poster" src="{av(_hd)}" alt="{pr['name']} 안내 이미지" width="{_hd_px}" height="{_hd_px}" fetchpriority="high"></a><figcaption class="pp-cap">이미지를 누르면 크게 볼 수 있습니다.</figcaption></figure>'''
    else:
        hero_visual = f'''<figure class="pp-visual"><img src="assets/img/{pr['img']}" alt="" width="1400" height="1090" fetchpriority="high"><span class="pp-emb">{emblem(key)}</span></figure>'''
    chips = "".join(f"<li>{esc(h)}</li>" for h in pr["herbs"])
    facts = "".join(f"<li>{esc(f)}</li>" for f in pr["facts"])
    variant_html = ""
    if pr.get("variant"):
        vn, vt = pr["variant"]
        variant_html = f"""<section class="sec" style="padding-top:0">
  <div class="container narrow">
    <div class="variant"><span class="tag">ZERO</span><h3>{esc(vn)}</h3><p>{esc(vt)}</p>
</div>
  </div>
</section>"""
    feature_html = ""
    _feat = pr.get("feature") or []
    _feat = [_feat] if isinstance(_feat, str) else _feat   # 여러 칼럼이면 첫 칼럼의 영상 + 칼럼 카드를 위에서 아래로
    _fas = [next((a for a in ARTICLES if a["slug"] == sl), None) for sl in _feat]
    _fas = [a for a in _fas if a]
    if pr.get("feature_fill"):   # 고정 글 뒤를 이 페이지(related)의 최신 칼럼으로 채움. ARTICLES는 최신순
        _more = [a for a in ARTICLES if pr["slug"] in (a.get("related") or "") and a not in _fas]
        _fas = _fas + _more[:max(0, pr["feature_fill"] - len(_fas))]
    fa = _fas[0] if _fas else None
    col_all = ""
    if pr.get("feature_fill"):   # 보이는 편수보다 많으면 '모두 보기'
        _total = sum(1 for a in ARTICLES if pr["slug"] in (a.get("related") or ""))
        if _total > len(_fas):
            col_all = f"<a class='col-all' href='column/#{_fas[0]['category']}'>{pr['feature_label']} 칼럼 {_total}편 모두 보기 {ico('arrow')}</a>"
    if fa:   # 진료 페이지 상단: 칼럼의 1분 영상 + 칼럼 카드
        fv = ""
        if fa.get("video"):
            fvt = esc(fa.get("video_title") or fa["title"])
            fv = (f"<figure class='col-video' style='margin-top:0'><div class='cv-frame'><iframe src='https://www.youtube-nocookie.com/embed/{fa['video']}' title='{fvt}' "
                  f"loading='lazy' allow='accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture' allowfullscreen></iframe></div>"
                  f"<figcaption>1분 요약 영상 · <a href='https://www.youtube.com/watch?v={fa['video']}' target='_blank' rel='noopener'>유튜브에서 보기</a></figcaption></figure>")
        feature_html = f"""<section class="sec sec-tint">
  <div class="container narrow">
    <div class="sec-head left"><span class="tag">VIDEO · COLUMN</span><h2>먼저 보고 읽어 보세요</h2></div>
    {fv}
    {"".join(f"<div class='col-row'>{col_row_item(a)}</div>" for a in _fas)}
    {col_all}
  </div>
</section>
"""
    types_comp = types_for = ""
    if pr.get("types"):   # 처방이 두 가지 유형으로 나뉘는 제품(건장환: 비움·편안)
        types_comp = "<div class='type-grid'>" + "".join(
            f"<div class='type-card'><h3>{esc(t['name'])} <small>{esc(t['kind'])}</small></h3><ul class='herb-chips'>"
            + "".join(f"<li>{esc(h)}</li>" for h in t["herbs"]) + f"</ul><p class='herb-note'>{t['note']}</p></div>" for t in pr["types"]) + "</div>"
        types_for = "<div class='type-grid type-for'>" + "".join(
            f"<div class='type-card'><h3>{esc(t['name'])} <small>{esc(t['kind'])}</small></h3>{checks(t['targets'])}</div>" for t in pr["types"]) + "</div>"
    form_btn = form_note = ""
    if key in ("bopae", "anshim", "geonjang"):
        _form = {"bopae": FORM_BOPAE, "anshim": FORM_ANSHIM, "geonjang": FORM_GEONJANG}[key]
        form_btn = f'<a class="btn btn-honey" href="{_form}" {EXT}>비대면 전화 처방 {ico("ext")}</a>'
        form_note = '<p class="pp-formnote">처방 문의는 접수 후 원장이 확인하고 연락드립니다.</p>'

    body = f"""
<section class="pphero">
  <div class="container pphero-grid">
    <div class="pp-copy">
      {crumb_html(pr['name'])}
      <span class="pp-tag">{emblem(key, 'emb-s')} {pr['tag']}</span>
      <h1>{pr['name']}</h1>
      <p class="pp-tagline">{pr['tagline']}</p>
      <p class="pp-lead">{pr['lead']}</p>
      <ul class="pp-facts">{facts}</ul>
      <div class="btn-row">
        <a class="btn btn-white" href="{BOOKING}" {EXT}>네이버 예약 {ico('ext')}</a>
        <a class="btn btn-ghost" href="{TEL}">{ico('phone')} {CLINIC['phone']}</a>
        {form_btn}
      </div>
      {form_note}
    </div>
    {hero_visual}
  </div>
</section>

{feature_html}
<section class="sec">
  <div class="container narrow">
    <div class="sec-head left"><span class="tag">COMPOSITION</span><h2>구성</h2>{('<p>' + pr['extra'] + '</p>') if pr['extra'] else ''}</div>
    {types_comp}
    {('<ul class="herb-chips">' + chips + '</ul>') if chips else ''}
    {('<p class="herb-note">' + pr['herbnote'] + '</p>') if pr['herbnote'] else ''}
  </div>
</section>

<section class="sec sec-tint">
  <div class="container narrow">
    <div class="sec-head left"><span class="tag">FOR YOU</span><h2>이런 경우 상담해 보세요</h2></div>
    {types_for}
    {checks(pr['targets']) if pr['targets'] else ''}
    {('<p class="type-note">' + pr['targets_note'] + '</p>') if pr.get('targets_note') else ''}
  </div>
</section>

<section class="sec">
  <div class="container narrow">
    <div class="sec-head left"><span class="tag">HOW TO</span><h2>복용 안내</h2></div>
    {checks(pr['how'])}
    {notice(pr['cautions'], '복용 시 참고')}
  </div>
</section>

{variant_html}
<section class="sec sec-tint">
  <div class="container narrow">
    <div class="sec-head left"><span class="tag">GUIDE</span><h2>비용 안내</h2><p>처방의 구성과 복용 기간에 따라 달라져 진찰 후 안내해 드립니다. 전화({CLINIC['phone']}) 또는 네이버 예약으로 문의해 주세요.</p></div>
    {disclaimer()}
  </div>
</section>
{blog_related_html(key)}
{cta_band()}"""
    page(pr["slug"], SEO_TITLES.get(key, {}).get("title") or f"{pr['name']} 복용법 | 구파발경희한의원",
         SEO_TITLES.get(key, {}).get("desc") or f"구파발경희한의원의 {pr['name']}. {pr['desc']}. 약재 구성과 복용 안내를 확인하세요. 비용은 진찰 후 안내해 드립니다.",
         body, current=pr["slug"], crumbs=[("홈", ""), (pr["name"], pr["slug"])],
         og=pr.get("poster") or pr["img"], theme=pr["theme"])


def build_herbal_redirect():
    """예전 주소(herbal.html)는 홈의 처방 영역으로 이동"""
    page("herbal.html", "처방 안내 | 구파발경희한의원", "구파발경희한의원 처방 안내 페이지로 이동합니다.",
         "<section class='sec'><div class='container narrow center'><p class='lead'>처방별 페이지로 이동합니다. 자동으로 이동하지 않으면 아래 링크를 눌러 주세요.</p>"
         "<p><a class='btn btn-ink' href='index.html#products'>처방 보러 가기</a></p></div></section>",
         extra_head='<meta http-equiv="refresh" content="0;url=index.html#products">\n<meta name="robots" content="noindex">\n')


GONG = [
    dict(id="hwal", name="활력공진단",
         herbs=["녹용", "산수유", "당귀", "구기자", "황기", "향부자", "육계", "백출", "건강", "녹차", "감국", "박하"]),
]


def build_gongjindan():
    chips = "".join(f"<li>{esc(h)}</li>" for h in GONG[0]["herbs"])
    body = f"""
<section class="pphero">
  <div class="container pphero-grid">
    <div class="pp-copy">
      {crumb_html("활력 · 해울 공진단")}
      <span class="pp-tag">{emblem('gong', 'emb-s')} 공진단</span>
      <h1>활력공진단</h1>
      <p class="pp-tagline">기운을 뿌리부터 채우는 처방</p>
      <p class="pp-lead">아무리 자도 피곤하고 몸이 무거울 때, 구파발경희한의원은 녹용을 비롯한 12가지 약재와 엔오를 더한 활력공진단을 처방합니다.</p>
      <ul class="pp-facts"><li>12가지 약재 + 엔오</li><li>5일 숙성 · 금박</li><li>1환 5.5g</li></ul>
      <div class="btn-row">
        <a class="btn btn-white" href="{BOOKING}" {EXT}>네이버 예약 {ico('ext')}</a>
        <a class="btn btn-ghost" href="{TEL}">{ico('phone')} {CLINIC['phone']}</a>
      </div>
    </div>
    <figure class="pp-visual poster-fig"><a href="assets/img/gong-card.jpg" target="_blank" rel="noopener" aria-label="활력 · 해울 공진단 안내 이미지 크게 보기"><img class="poster" src="assets/img/gong-card.jpg" alt="활력 · 해울 공진단 안내 이미지" width="1080" height="1080" fetchpriority="high"></a><figcaption class="pp-cap">이미지를 누르면 크게 볼 수 있습니다.</figcaption></figure>
  </div>
</section>

<section class="sec">
  <div class="container narrow story">
    <div class="sec-head left"><span class="tag">STORY</span><h2>피로가 잘 풀리지 않을 때</h2></div>
    <p class="quote">"아무리 자도 몸이 무겁고 집중이 잘 안 돼요."</p>
    <p>요즘 많은 분들이 이렇게 말씀하십니다. 비타민이나 영양제를 챙기고, 커피로 버티고, 힘들 땐 링거를 맞기도 합니다. 하지만 하루 이틀 나아지는 듯하다가도 일을 하고 나면 금세 다시 지치는 느낌이 들기도 합니다.</p>
    <p>구파발경희한의원은 잠깐의 보충보다 <b>기운의 뿌리</b>를 살피는 데 무게를 둡니다. 원기와 영양을 채워 주는 약재를 갖춘 활력공진단을 그래서 권해 드립니다.</p>
    <p>약재는 원장과 가족이 먹는 것과 같은 기준으로 고릅니다.</p>
  </div>
</section>

<section class="sec sec-tint">
  <div class="container narrow">
    <div class="sec-head left"><span class="tag">COMPOSITION</span><h2>12가지 약재와 엔오</h2><p>원기와 영양을 보충하는 약재를 바탕으로 하고, 엔오(NO, 산화질소)를 더했습니다.</p></div>
    <ul class="herb-chips">{chips}<li class="chip-no">엔오(NO)</li></ul>
  </div>
</section>

<section class="sec">
  <div class="container narrow">
    <div class="sec-head left"><span class="tag">PROCESS</span><h2>이렇게 만듭니다</h2></div>
    {steps([("12가지 약재와 엔오", "녹용, 산수유, 당귀 등 12가지 약재에 엔오(NO)를 더해 준비합니다."), ("초미세분말", "약재를 아주 곱게 갈아 입자를 고르게 합니다."), ("꿀 반죽", "곱게 간 약재를 꿀로 반죽해 환을 빚습니다."), ("5일 숙성", "5일간 숙성하는 과정을 거칩니다."), ("금박", "금박을 입혀 완성합니다.")])}
    <p class="muted">초미세분말로 갈아 5일간 숙성하는 방식으로 만듭니다.</p>
  </div>
</section>

<section class="sec sec-tint">
  <div class="container narrow">
    <div class="sec-head left"><span class="tag">FOR YOU</span><h2>이런 분께 상담을 권합니다</h2></div>
    {checks(["잠을 충분히 자도 피로가 잘 풀리지 않는 분", "몸이 무겁고 집중이 잘 안 되는 분", "영양제나 커피로 버티는 날이 많은 분", "수험생, 직장인 등 체력 관리가 필요한 분"])}
  </div>
</section>

<section class="sec haeul" id="haeul">
  <div class="container narrow">
    <div class="sec-head left"><span class="tag">ALTERNATIVE</span><h2>예민하고 스트레스가 많다면, 해울공진단</h2></div>
    <p class="lead-s">스트레스가 심하고 신경이 예민한 분은 활력공진단 대신 <b>해울공진단</b>이라는 대안이 있습니다.</p>
    <div class="alt-card">
      <figure><img src="assets/img/n-gong-haeul.jpg" alt="" loading="lazy" width="1600" height="1244"></figure>
      <div>
        <h3>해울공진단</h3>
        <p>활력공진단과 같은 방식으로 만들되, 기운을 순조롭게 하고 답답함을 풀어 주는 이기해울(理氣解鬱) 약재를 보강한 처방입니다.</p>
        <h4>구성</h4><p class="herbs">공진단 기본 처방(녹용 포함) + 향부자, 진피, 지각(용량 증대)</p>
        <h4>이런 분께 상담을 권합니다</h4>
        {checks(["스트레스가 많고 가슴이 답답한 느낌이 있는 분", "신경이 예민하고 긴장을 많이 하는 분", "긴장을 많이 하는 수험생"])}
        <p class="muted">1환은 5.5g이며, 녹용은 최고급 부위인 분골을 사용합니다.</p>
      </div>
    </div>
  </div>
</section>

<section class="sec sec-tint" id="musk">
  <div class="container narrow">
    <div class="sec-head left"><span class="tag">PREMIUM</span><h2>사향 프리미엄 라인</h2></div>
    <p>활력공진단과 해울공진단에 <b>사향</b>을 더한 프리미엄 제품입니다. 사향활력공진단과 사향해울공진단 두 가지가 있으며, 선택 기준은 기존과 같습니다.</p>
    <ul class="plain"><li>구성: 기존 활력·해울 처방 + 사향 + 엔오(NO) 소량</li><li>1환은 6g으로, 일반 활력·해울(5.5g)보다 큽니다.</li></ul>
  </div>
</section>

<section class="sec">
  <div class="container narrow">
    <div class="sec-head left"><span class="tag">GUIDE</span><h2>비용 안내</h2><p>처방의 구성과 복용 기간에 따라 달라져 진찰 후 안내해 드립니다. 전화({CLINIC['phone']}) 또는 네이버 예약으로 문의해 주세요.</p></div>
    {notice("사향이 들어간 제품은 임신 중이시면 복용 전 반드시 상담해 주세요. 복용 중인 약이나 약재 알레르기가 있으면 진찰 시 알려 주세요.")}
    {disclaimer()}
  </div>
</section>
{blog_related_html('gongjindan')}
{cta_band()}"""
    page("gongjindan.html", "활력공진단·해울공진단 | 피곤하고 기운 없을 때 한약 | 구파발경희한의원",
         "구파발경희한의원의 활력공진단. 녹용 등 12가지 약재와 엔오를 더해 5일 숙성하는 공진단과, 스트레스가 많고 예민한 분을 위한 해울공진단, 사향 프리미엄 라인의 구성을 안내합니다. 비용은 진찰 후 안내해 드립니다.",
         body, current="gongjindan.html", crumbs=[("홈", ""), ("활력 · 해울 공진단", "gongjindan.html")],
         og="p-gong.jpg", theme="gong")


def build_patch():
    body = hero_sub("엔오 리커버리 패치", "엔오 리커버리 패치",
                    "내원하지 않는 날에도 간편하게 사용할 수 있도록 만든 패치입니다.", "n-patch.jpg",
                    poster="n-patch.jpg", poster_alt="엔오 리커버리 패치 안내 이미지", poster_wh=(1600, 1600)) + f"""
<section class="sec"><div class="container narrow prose">
  <h2>제품 소개</h2>
  <p>엔오 리커버리 패치(엔오패치)는 <b>하이드로콜로이드 소재</b>의 패치로, <b>멘톨이 함유</b>되어 있습니다. 진료를 보조하고, 내원하지 않는 날에도 집에서 간편하게 사용할 수 있도록 개발되었습니다.</p>
  <ul class="plain"><li>구성: 2장씩 8포, 1팩 총 16장</li></ul>
  <h2>사용 전 확인해 주세요</h2>
  {checks(["사용 부위와 연령 제한은 제품 사용설명서를 확인해 주세요.", "가려움, 화끈거림 등 자극이 느껴지면 바로 떼어 주세요. 하이드로콜로이드 소재에도 알레르기나 자극이 생길 수 있고, 밀폐와 땀 때문에 피부가 불편해질 수 있습니다.", "멘톨이 함유되어 있어 임신 중에는 사용을 권하지 않습니다.", "상처가 있거나 예민한 피부에는 사용을 피해 주세요.", "사용감과 반응에는 개인차가 있습니다."])}
  {notice("몸에 불편한 증상이 있으시면 먼저 진찰을 받아 보세요. 패치 사용 여부와 부위는 상담 시 안내해 드립니다.")}
</div></section>
{blog_related_html('patch')}
{cta_band()}"""
    page("patch.html", "엔오 리커버리 패치 | 구파발경희한의원",
         "구파발경희한의원의 엔오 리커버리 패치(엔오패치). 하이드로콜로이드 소재, 멘톨 함유 패치 1팩 16장. 사용 전 주의사항을 확인해 주세요.",
         body, current="patch.html", crumbs=[("홈", ""), ("엔오 리커버리 패치", "patch.html")],
         og="n-patch-og.jpg")


def build_yakchim():
    body = hero_sub("N약침 · 초음파 가이드 약침", "N약침(엔오약침)과<br>초음파 가이드 약침",
                    "산화질소(NO) 관련 성분을 함유한 약침과, 초음파 영상으로 위치를 확인하며 진행하는 약침 시술을 상담하실 수 있습니다.", "care-yakchim.jpg") + f"""
<section class="sec" id="n"><div class="container narrow">
  <div class="prose">
    <span class="tag">N-YAKCHIM</span>
    <h2>N약침 (엔오약침)</h2>
    <p>약침은 한약재에서 추출·정제한 약액을 치료 부위에 주입해 침의 자극과 약물의 작용을 함께 활용하는 치료입니다. N약침은 이 가운데 혈관·신경·림프 등과 관련된 신호전달물질인 <b>산화질소(NO) 관련 성분</b>을 함유한 약침입니다.</p>
    <h3>N약침 상담 대상</h3>
    <ul class="checks labeled">
      <li><b>근골격계 통증</b>테니스 엘보, 회전근개 파열·염증, 무릎 퇴행성 관절염 등 인대·힘줄·관절 주변의 통증</li>
      <li><b>신경·정서 관련 증상</b>두통, 어지럼, 잠들기 어려움, 우울감·불안·긴장, 자율신경 불균형과 관련된 불편</li>
      <li><b>순환 관련 증상</b>수족냉증, 혈액순환 저하 등 혈액·림프 순환과 관련된 불편</li>
    </ul>
  </div>
</div></section>
<section class="sec sec-sand" id="us"><div class="container split rev">
  <figure><img src="assets/img/slide-3.jpg" alt="" loading="lazy" width="1600" height="1244"></figure>
  <div class="prose">
    <span class="tag">ULTRASOUND GUIDED</span>
    <h2>초음파 가이드 약침</h2>
    <p>초음파는 방사선을 쓰지 않는 영상 검사입니다. 검사 부위에 젤을 바르고 프로브를 대어 피부 아래 구조물을 실시간 영상으로 확인합니다.</p>
    <p>초음파 가이드 약침은 이 영상을 보면서 <b>치료 부위와 주변 신경·혈관의 위치를 확인한 뒤</b> 약침을 주입하는 방식입니다. 관절과 척추 주변처럼 구조가 복잡한 부위에서 위치를 확인하며 진행할 수 있습니다.</p>
    <h3>진행 방법</h3>
    {steps([("문진 · 진찰", "통증 부위와 경과를 확인합니다."), ("초음파 확인", "영상으로 치료 부위를 확인합니다."), ("약침 시술", "영상을 보며 위치를 잡아 약침을 주입합니다."), ("경과 상담", "시술 후 주의사항과 다음 일정을 안내합니다.")])}
    <p class="muted">위치를 확인하는 과정이 있어 일반 시술보다 시간이 더 걸릴 수 있습니다. 사전 예약을 권해 드립니다.</p>
  </div>
</div></section>
<section class="sec"><div class="container narrow">{notice("출혈 경향이 있거나 항응고제를 복용 중이시거나 약물 알레르기가 있으시면 시술 전 꼭 알려 주세요.")}{disclaimer()}</div></section>
{faq_block([F["nyak"], F["nyak_diff"], F["us"], F["yak_pain"], F["yak_freq"]], "약침 관련 질문")}
{blog_related_html('yakchim')}
{cta_band()}"""
    page("yakchim.html", "N약침(엔오약침) · 초음파 가이드 약침 | 은평구 구파발경희한의원",
         "서울 은평구 구파발경희한의원의 N약침(엔오약침)과 초음파 가이드 약침. 초음파 영상으로 위치를 확인하며 진행하는 약침 시술을 상담합니다.",
         body, current="yakchim.html", crumbs=[("홈", ""), ("N약침 · 초음파 가이드 약침", "yakchim.html")],
         schema=[faq_schema([F["nyak"], F["nyak_diff"], F["us"], F["yak_pain"], F["yak_freq"]])], og="slide-3.jpg")


def build_growth():
    four = [("성조숙증 지연", "2차 성징이 일찍 나타나는 경우, 검사 결과를 바탕으로 진행 속도를 살피며 지연 방향의 치료를 상담합니다."),
            ("맞춤 한약", "나이, 성별, 체질, 소화·수면 상태를 고려해 개인별로 한약을 구성합니다."),
            ("성장침", "아이가 받아들일 수 있는 방식으로 성장과 관련된 혈위를 자극하는 침 치료입니다."),
            ("성장 추나", "자세와 척추·골반 균형을 살피는 수기 치료로, 바른 자세 관리를 돕습니다.")]
    four = [x for x in four if x[0] in ("성조숙증 지연", "성장침")]
    fc = "".join(f"<div class='fcard reveal'><h3>{esc(t)}</h3><p>{esc(d)}</p></div>" for t, d in four)
    feat = ("<div class='feat'>"
            "<a href='assets/img/growth-herb.jpg' target='_blank' rel='noopener'><img src='assets/img/growth-herb.jpg' width='1080' height='1080' loading='lazy' alt='성장 한약. 성장 단계에 맞춰 처방하는 한약. 아이의 나이와 성별, 성장 단계를 고려해 개인별로 한약을 처방합니다.'></a>"
            "<a href='assets/img/growth-chuna.jpg' target='_blank' rel='noopener'><img src='assets/img/growth-chuna.jpg' width='1080' height='1080' loading='lazy' alt='성장 추나요법. 척추 분절 사이를 늘려주는 추나. 구부정한 자세로 눌려 있던 척추와 관절의 정렬을 바로잡아 숨은 키를 찾아주고, 성장 환경을 개선하는 한방 수기 치료입니다. 추나 경력 10년 이상.'></a>"
            "</div>"
            "<div class='feat feat-txt'>"
            "<div><h3>성장 단계에 맞춰 처방하는 한약</h3><p>아이마다 나이와 성별, 성장 단계가 다릅니다. 그래서 같은 한약을 일률적으로 쓰지 않고, 진찰로 현재 상태를 확인한 뒤 아이에게 맞춰 개인별로 처방합니다. 한약은 한의원 안에서 직접 조제하고 달입니다.</p></div>"
            "<div><h3>척추 정렬을 살피는 성장 추나</h3><p>추나요법은 손으로 척추와 관절의 정렬을 살피고 바로잡는 한방 수기 치료입니다. 오래 앉아 있거나 자세가 구부정해지기 쉬운 아이라면, 먼저 진찰로 척추와 자세의 상태를 살핍니다.</p></div>"
            "</div>")
    body = hero_sub("바른성장", "초음파 성장 검사와<br>맞춤 성장 상담",
                    "방사선을 사용하지 않는 초음파 성장 검사로 아이의 현재 성장 상태와 예상키를 확인하고, 나이와 성별에 맞춰 성장 치료를 상담합니다.", "n-growth2.jpg", poster="poster-growth.jpg") + f"""
<section class="sec"><div class="container narrow prose">
  <h2>초음파 성장 검사 (RUF 방식)</h2>
  <p>방사선을 사용하지 않는 초음파 검사로 <b>예상키</b>를 확인합니다. 성장의 주요 뼈인 <b>요골, 척골, 대퇴골</b>의 연골과 골화 비율을 분석해 아이의 현재 성장 상태와 예상키를 안내해 드립니다.</p>
  <div class="fgrid f3 bones">
    <div class="fcard"><h3>요골</h3><p>아래팔에서 엄지손가락 쪽에 있는 뼈입니다.</p></div>
    <div class="fcard"><h3>척골</h3><p>아래팔에서 새끼손가락 쪽에 있는 뼈입니다.</p></div>
    <div class="fcard"><h3>대퇴골</h3><p>허벅지에 있는 가장 큰 뼈입니다.</p></div>
  </div>
  <h3>검사로 확인하는 것</h3>
  {checks(["세 뼈의 연골과 골화 비율로 본 현재 성장 상태", "현재 상태를 바탕으로 한 예상키", "방사선을 사용하지 않아 필요할 때 경과를 확인하기에 부담이 적은 검사"])}
  <p class="muted">예상키는 검사 시점의 성장 상태를 바탕으로 한 추정치이며 확정된 결과가 아닙니다. 영양, 수면, 운동, 사춘기 진행 등에 따라 달라질 수 있습니다.</p>
</div></section>
<section class="sec sec-sand"><div class="container">
  <div class="sec-head"><span class="tag">TREATMENT</span><h2>나이별 · 성별 성장 치료</h2><p>아이의 나이와 성별, 성장 단계에 따라 아래 치료를 조합합니다.</p></div>
  {feat}
  <div class="fgrid fsub">{fc}</div>
  <div class="age-grid">
    <div class="panel"><h3>여아 · 만 8세 미만</h3><p>만 8세가 되기 전(8번째 생일 이전)에 <b>유방이 발달하기 시작</b>하면 성조숙증을 의심합니다. 이후 성장 속도, 뼈 나이, 초경 시기를 함께 살펴 상담합니다.</p></div>
    <div class="panel"><h3>남아 · 만 9세 미만</h3><p>만 9세가 되기 전(9번째 생일 이전)에 <b>고환이 커지기 시작</b>하면(고환 용적 4mL 이상) 성조숙증을 의심합니다. 겉으로 잘 드러나지 않아 놓치기 쉬워 성장 속도 변화를 함께 살펴봅니다.</p></div>
  </div>
  <p class="ref">※ 위 나이는 사춘기가 시작되는 시기에 대한 일반적인 기준(Marshall &amp; Tanner, 1969)이며, 대한소아내분비학회 「2022 중추성 성조숙증 임상진료지침」에서도 같은 기준을 제시합니다. 정확한 진단은 진찰과 뼈 나이, 성호르몬 검사 등으로 이루어지며, 성조숙증이 의심되면 진찰 때 필요한 방법을 안내합니다.<br>참고: Ann Pediatr Endocrinol Metab 2023;28(3):168-177.</p>
</div></section>
<section class="sec"><div class="container narrow prose">
  <h2>진행 순서</h2>
  {steps([("상담", "키·체중 기록, 가족력, 식사·수면·운동 습관을 확인합니다."), ("초음파 성장 검사", "요골·척골·대퇴골의 연골과 골화 비율을 초음파로 분석합니다."), ("결과 상담", "현재 성장 상태와 예상키, 나이·성별을 바탕으로 방향을 설명드립니다."), ("맞춤 치료", "한약, 성장침, 성장 추나 중 필요한 치료를 조합합니다."), ("정기 확인", "성장 속도와 컨디션을 주기적으로 확인합니다.")])}
  {notice("성장에는 유전, 영양, 수면, 운동, 질환 등 여러 요인이 작용합니다. 치료로 키가 얼마나 자랄지 약속드릴 수 없습니다. 검사는 보호자와 함께 내원해 주세요. 검사·시술은 시간이 걸려 사전 예약을 권해 드립니다.")}
  {disclaimer()}
</div></section>
{category_column_html("growth")}
{faq_block([F["growth_us"], F["puberty"]], "성장 관련 질문")}
{blog_related_html('growth')}
{cta_band()}"""
    page("growth.html", "바른성장 · 초음파 성장 검사 (성장클리닉) | 구파발경희한의원",
         "구파발경희한의원 바른성장(성장클리닉). 방사선 없는 RUF 방식 초음파 성장 검사로 요골·척골·대퇴골의 연골과 골화 비율을 분석해 현재 성장 상태와 예상키를 확인합니다. 성조숙증 지연, 맞춤한약, 성장침, 성장추나 상담.",
         body, current="growth.html", crumbs=[("홈", ""), ("바른성장", "growth.html")],
         schema=[faq_schema([F["growth_us"], F["puberty"]])], og="poster-growth.jpg")


def build_postpartum():
    kinds = [("기력과 컨디션", "피로, 무기력, 땀이 많고 으슬으슬한 느낌"),
             ("붓기와 체중", "얼굴·손발·하체 붓기, 체중과 복부 체형의 변화"),
             ("관절·허리·골반", "관절이 시리거나 아픈 느낌, 허리·골반·손목 통증"),
             ("수면·정서·모발", "불면, 예민함, 감정 기복, 머리카락 빠짐")]
    kc = "".join(f"<div class='fcard reveal'><h3>{esc(a)}</h3><p>{esc(b)}</p></div>" for a, b in kinds)
    care = [("맞춤 한약", "산모의 체질과 증상, 수유 여부를 고려해 산후보약을 구성합니다."),
            ("침", "뭉치고 시린 부위와 순환을 살피며 침 치료를 합니다."),
            ("추나요법", "출산 후 틀어지기 쉬운 골반·척추의 균형을 살피는 수기 치료입니다."),
            ("약침", "통증이 이어지는 부위에 약침액을 주입합니다. 필요하면 초음파로 위치를 확인합니다.")]
    cc = "".join(f"<div class='fcard reveal'><h3>{esc(a)}</h3><p>{esc(b)}</p></div>" for a, b in care)
    faqs = [F["pp_when"], F["pp_nursing"], F["pp_cs"], F["pp_late"]]
    body = hero_sub("산후보약", "산후보약,<br>출산 후 회복을 맞춤으로 살핍니다",
                    "출산 후 기력과 붓기, 관절·골반 불편, 수면과 컨디션까지 진찰하고, 산모의 상태에 맞춰 산후보약과 치료를 상담합니다.", "care-postpartum.jpg") + f"""
<section class="sec"><div class="container">
  <div class="sec-head"><span class="tag">AFTER BIRTH</span><h2>출산 후, 몸은 이렇게 달라집니다</h2><p>출산은 몸 전체가 큰 변화를 겪는 시기입니다. 특히 출산 후 6~8주의 산욕기에는 기력과 붓기, 호르몬 변화가 함께 일어나 불편이 여러 곳에서 나타나기도 합니다.</p></div>
  <div class="fgrid">{kc}</div>
  <div class="container narrow" style="padding:0;margin-top:26px">{notice("출산 후 갑작스러운 대량 출혈, 고열, 심한 복통이 있거나 극심한 우울감으로 힘드시면 먼저 산부인과 또는 응급실, 정신건강 전문기관을 이용해 주세요.", "먼저 확인하세요")}</div>
</div></section>
<section class="sec sec-sand"><div class="container narrow prose">
  <h2>산후보약이란</h2>
  <p>산후보약은 출산으로 소모된 기운과 혈(血)을 보충하고 몸의 회복 흐름을 살피는 맞춤 한약입니다. 같은 산후보약이라도 산모의 체질, 불편한 증상, 출산 방식(자연분만·제왕절개), 수유 여부에 따라 구성이 달라집니다.</p>
  <p>구파발경희한의원은 정해진 처방을 일괄로 드리지 않고, 진찰을 마친 뒤 산모 개인에 맞춰 약재를 구성합니다. 한의학에서는 출산 후 정체되기 쉬운 혈(어혈)을 살피고 기혈을 보충하는 방향으로 처방을 구성합니다.</p>
</div></section>
<section class="sec"><div class="container narrow prose">
  <h2>시기에 따라 살핍니다</h2>
  {steps([("출산 직후 ~ 6주 내외 (산욕기)", "몸이 회복되는 시기입니다. 기력과 땀, 붓기, 소화 상태를 살피고 무리하지 않도록 관리 방향을 안내합니다."), ("6주 ~ 3개월", "붓기와 관절·허리·골반 불편, 수유로 인한 피로가 이어지는 시기입니다. 침, 추나요법, 약침 등을 상태에 맞게 더합니다."), ("3개월 ~ 1년", "체력, 체형과 체중, 모발, 수면 등 오래 이어지는 불편을 함께 살펴 관리합니다.")])}
  <p class="muted">시기와 기간은 산모마다 다르며, 출산 후 시간이 지났더라도 상담하실 수 있습니다.</p>
</div></section>
<section class="sec sec-sand"><div class="container">
  <div class="sec-head"><span class="tag">CARE</span><h2>함께 하는 치료</h2></div>
  <div class="fgrid">{cc}</div>
  <div class="container narrow prose" style="padding:0;margin-top:28px">
    <p>붓기가 두드러지면 <a href="bujong.html">부종환 엔오</a>를, 출산 후 체중 관리가 필요하면 수유 여부와 회복 상태를 확인한 뒤 <a href="diet.html">저칼로리 다이어트</a>를 함께 상담할 수 있습니다.</p>
  </div>
</div></section>
<section class="sec"><div class="container narrow prose">
  <h2>이런 분께 상담을 권합니다</h2>
  {checks(["출산 후 피로가 오래 이어지고 기운이 나지 않는 분", "땀이 많거나 몸이 으슬으슬하고 관절이 시린 분", "붓기가 잘 가라앉지 않는 분", "허리·골반·손목 통증으로 아이를 돌보기 힘든 분", "잠들기 어렵거나 감정 기복이 커서 힘드신 분", "출산 후 체형과 체중, 머리카락 빠짐이 걱정되시는 분"])}
  {notice("모유 수유 중이시라면 진찰 시 꼭 알려 주세요. 수유 여부와 처방 구성을 확인한 뒤 복용 가능 여부를 안내해 드립니다.")}
  {disclaimer()}
</div></section>
{faq_block(faqs, "산후보약 관련 질문")}
{blog_related_html('postpartum')}
{cta_band()}"""
    page("postpartum.html", "산후보약 · 산후 회복 한의원 | 은평구 구파발경희한의원",
         "구파발경희한의원 산후보약. 출산 후 기력, 붓기, 관절·골반 불편, 수면까지 진찰하고 산모의 체질과 수유 여부에 맞춰 맞춤 한약과 침·추나·약침 치료를 상담합니다.",
         body, current="postpartum.html", crumbs=[("홈", ""), ("산후보약", "postpartum.html")],
         schema=[faq_schema(faqs)], og="care-postpartum.jpg")


# ------------------------------------------------------------------ 통증 진료 (목·어깨, 허리, 무릎연골, 발목, 팔꿈치)
# 사진은 임시(기존 사진). 실제 사진이 생기면 img만 바꾸면 됩니다.
PAIN = {
    "neck": dict(slug="neck.html", name="목·어깨통증", img="care-neck.jpg",
                 h1="목·어깨통증,<br>뭉친 곳부터 저린 곳까지 살핍니다",
                 lead="뒷목과 어깨가 뻐근하고 결리는 불편을 진찰한 뒤, 침·부항·물리치료, 추나요법, 약침, 맞춤 한약 중 필요한 치료를 조합합니다.",
                 sym=["뒷목이 뻐근하고 어깨가 늘 무겁고 뭉쳐 있다", "고개를 돌리거나 젖힐 때 불편하다", "어깨에서 팔까지 저리거나 당긴다", "목이 굳으면서 두통이 함께 온다"],
                 red=["팔이나 손에 힘이 빠지거나, 저림이 점점 심해진다", "넘어지거나 부딪친 뒤 통증이 시작됐다", "열이 나거나 이유 없이 체중이 줄면서 아프다"],
                 chuna="목과 어깨, 등의 정렬과 움직임을 살피는 수기 치료입니다.",
                 seo="목·어깨통증 한의원 | 은평구 구파발경희한의원",
                 desc="구파발경희한의원 목·어깨통증 진료. 뒷목 뻐근함, 어깨 결림, 팔 저림을 진찰한 뒤 침·부항·물리치료, 추나요법, 초음파 가이드 약침, 맞춤 한약을 상태에 맞게 조합합니다."),
    "back": dict(slug="back.html", name="허리통증", img="care-back.jpg",
                 h1="허리통증,<br>앉고 서고 숙일 때를 살핍니다",
                 lead="오래 앉거나 서 있을 때, 일어나거나 숙일 때의 허리 불편을 진찰한 뒤 필요한 치료를 조합합니다.",
                 sym=["앉았다 일어날 때 허리가 뻣뻣하고 아프다", "오래 서 있거나 앉아 있으면 허리가 무겁다", "엉덩이나 다리까지 저리거나 당긴다", "허리를 숙이거나 돌리기가 불편하다"],
                 red=["다리에 힘이 빠지거나 감각이 둔해진다", "대소변 보기가 갑자기 어려워졌다", "넘어지거나 다친 뒤 심하게 아프다", "열이 나면서 허리가 아프다"],
                 chuna="허리와 골반의 정렬과 움직임을 살피는 수기 치료입니다.",
                 seo="허리통증 한의원 | 은평구 구파발경희한의원",
                 desc="구파발경희한의원 허리통증 진료. 앉았다 일어날 때 통증, 오래 앉거나 설 때의 불편, 다리 저림을 진찰한 뒤 침·부항·물리치료, 추나요법, 초음파 가이드 약침, 맞춤 한약을 조합합니다."),
    "knee": dict(slug="knee.html", name="무릎통증 (연골검사)", img="care-knee.jpg",
                 h1="무릎 통증과 연골,<br>계단과 앉고 일어설 때를 살핍니다",
                 lead="계단을 오르내리거나 앉았다 일어날 때의 무릎 불편을 진찰하고, 필요하면 초음파로 무릎 주변을 확인한 뒤 치료를 조합합니다.",
                 sym=["계단을 오르내릴 때 무릎이 아프다", "앉았다 일어날 때 무릎이 시큰하다", "무릎이 붓거나 뻣뻣하다", "오래 걷고 나면 무릎이 무겁고 아프다"],
                 red=["무릎이 갑자기 크게 붓고 열이 난다", "다친 뒤 체중을 싣고 걷기 어렵다", "무릎이 걸린 듯 펴지거나 굽혀지지 않는다"],
                 chuna="무릎과 주변 관절의 정렬과 움직임을 살피는 수기 치료입니다.",
                 note="닳은 연골이 치료로 다시 생긴다고 말씀드리지 않습니다. 영상 검사가 필요해 보이면 병원 검사를 함께 권해 드립니다.",
                 seo="무릎 통증·무릎연골 한의원 | 은평구 구파발경희한의원",
                 desc="구파발경희한의원 무릎 통증·무릎연골 진료. 계단, 앉았다 일어날 때의 무릎 통증과 붓기를 진찰하고 필요하면 초음파로 확인한 뒤 침·부항·물리치료, 추나요법, 초음파 가이드 약침, 맞춤 한약을 조합합니다."),
    "ankle": dict(slug="ankle.html", name="발목통증", img="care-ankle.jpg",
                  h1="발목통증,<br>삐끗한 뒤부터 자주 접질리는 발목까지",
                  lead="발목을 삐끗한 뒤의 통증과 붓기, 자주 접질리는 발목의 불편을 진찰한 뒤 필요한 치료를 조합합니다.",
                  sym=["발목을 삐끗한 뒤 붓고 아프다", "발목을 자주 접질린다", "오래 걸으면 발목이 시큰하다", "발목을 위아래로 움직이기 불편하다"],
                  red=["발을 딛고 걷기가 어렵다", "복숭아뼈 주변을 누르면 심하게 아프다", "크게 붓고 멍이 들었다(골절 확인을 위해 X-ray가 먼저입니다)"],
                  chuna="발목과 발, 무릎으로 이어지는 관절의 움직임을 살피는 수기 치료입니다.",
                  seo="발목통증 한의원 | 은평구 구파발경희한의원",
                  desc="구파발경희한의원 발목통증 진료. 발목 삠, 붓기, 자주 접질리는 발목을 진찰하고 필요하면 초음파로 확인한 뒤 침·부항·물리치료, 추나요법, 초음파 가이드 약침, 맞춤 한약을 조합합니다."),
    "elbow": dict(slug="elbow.html", name="팔꿈치통증", img="care-elbow.jpg",
                  h1="팔꿈치통증,<br>물건을 들고 비틀 때를 살핍니다",
                  lead="물건을 들거나 손목을 비틀 때 팔꿈치 바깥쪽·안쪽이 아픈 불편을 진찰하고, 필요하면 초음파로 힘줄 주변을 확인한 뒤 치료를 조합합니다.",
                  sym=["물건을 들 때 팔꿈치 바깥쪽이나 안쪽이 아프다", "손목을 비틀거나 행주를 짤 때 아프다", "팔꿈치를 펴고 굽히기가 불편하다", "같은 동작을 반복하고 나면 더 아프다"],
                  red=["넘어진 뒤 붓고 팔을 움직이기 어렵다", "손가락 저림이 계속되거나 힘이 빠진다"],
                  chuna="팔꿈치와 손목, 어깨로 이어지는 관절의 움직임을 살피는 수기 치료입니다.",
                  seo="팔꿈치통증 한의원 | 은평구 구파발경희한의원",
                  desc="구파발경희한의원 팔꿈치통증 진료. 물건을 들거나 손목을 비틀 때의 팔꿈치 통증을 진찰하고 필요하면 초음파로 확인한 뒤 침·부항·물리치료, 추나요법, 초음파 가이드 약침, 맞춤 한약을 조합합니다."),
}


def build_pain(key):
    d = PAIN[key]
    sym = checks(d["sym"])
    treat = [("침 · 부항 · 물리치료", "아픈 부위와 주변의 긴장을 살피며 침을 놓고, 부항과 온열·전기 등 물리치료로 관리합니다."),
             ("추나요법", d["chuna"]),
             ("N약침 · 초음파 가이드 약침", "치료 부위에 약침액을 주입합니다. 필요하면 초음파로 위치를 확인하며 진행합니다."),
             ("맞춤 한약", "통증이 오래되었거나 회복이 더딜 때, 체질과 소화 상태에 맞춰 한약을 구성합니다. 한약은 원내에서 직접 달입니다.")]
    tc = "".join(f"<div class='fcard reveal'><h3>{esc(t)}</h3><p>{esc(x)}</p></div>" for t, x in treat)
    red = "".join(f"<li>{esc(r)}</li>" for r in d["red"])
    note = f"<p class='muted' style='margin-top:14px'>{esc(d['note'])}</p>" if d.get("note") else ""
    faqs = [F["insurance"], F["us"], F["yak_pain"], F["worse"]]
    body = hero_sub(d["name"], d["h1"], d["lead"], d["img"]) + f"""
<section class="sec"><div class="container narrow prose">
  <h2>이런 불편으로 오십니다</h2>
  {sym}
  <h2>진찰은 이렇게 합니다</h2>
  <p>어디가, 언제부터, 어떤 동작에서 아픈지 먼저 여쭙고, 움직임과 아픈 부위를 직접 확인합니다. 필요하면 초음파로 근육·힘줄·인대 주변을 함께 봅니다. 그다음 지금 상태와 치료 방향, 예상 기간을 설명드립니다.</p>
  <aside class="notice pain-red"><b>이럴 때는 병원 검사가 먼저입니다</b><ul class="plain">{red}</ul><p>위와 같은 경우에는 먼저 응급실이나 정형외과 등에서 영상 검사로 확인하세요. 같은 날 한의원 진료를 함께 받으셔도 됩니다.</p></aside>
  {note}
</div></section>
<section class="sec sec-sand"><div class="container">
  <div class="sec-head"><span class="tag">TREATMENT</span><h2>치료 방법</h2><p>진찰 결과에 따라 아래 치료 중 필요한 것을 조합합니다.</p></div>
  <div class="fgrid">{tc}</div>
  <div class="container narrow" style="padding:0">{disclaimer()}</div>
</div></section>
{faq_block(faqs, d['name'] + " 관련 질문")}
{blog_related_html(key)}
{cta_band()}"""
    page(d["slug"], d["seo"], d["desc"], body, current=d["slug"],
         crumbs=[("홈", ""), ("통증", d["slug"]), (d["name"], d["slug"])], schema=[faq_schema(faqs)], og=d["img"])


def build_accident():
    kinds = [("근골격계", "목·어깨·허리 통증, 근육통, 관절 통증, 붓기"),
             ("신경계", "두통, 어지럼증, 이명, 손발 저림, 메스꺼움"),
             ("소화기·내장", "소화불량, 식욕 저하, 가슴 두근거림, 복부 팽만감"),
             ("정신·컨디션", "불안, 우울감, 피로감, 무기력, 수면 장애")]
    kc = "".join(f"<div class='fcard reveal'><h3>{esc(a)}</h3><p>{esc(b)}</p></div>" for a, b in kinds)
    six = [("침", "근육과 관절 주변의 긴장을 살피며 통증 부위에 침을 놓습니다."),
           ("부항", "음압으로 피부와 근육을 부드럽게 당겨, 뭉치고 결리는 부위의 긴장을 풀고 혈액순환을 돕습니다."),
           ("물리치료", "온열·전기 등 물리치료로 통증 부위를 관리합니다."),
           ("추나요법", "목·허리·골반의 균형을 살피는 수기 치료입니다."),
           ("약침", "치료 부위에 약침액을 주입합니다. 필요하면 초음파로 위치를 확인합니다."),
           ("맞춤 한약", "회복 시기와 체력, 소화 상태에 맞춰 한약을 구성합니다.")]
    sc = "".join(f"<div class='fcard reveal'><h3>{esc(t)}</h3><p>{esc(d)}</p></div>" for t, d in six)
    faqs = [F["acc_late"], F["acc_imaging"], F["acc_period"], F["worse"]]
    body = hero_sub("교통사고 후유증", "교통사고 후유증,<br>상태에 맞는 치료를 조합합니다",
                    "침, 부항, 물리치료, 추나요법, 약침, 맞춤 한약을 진찰 후 상태에 맞게 조합해 진행합니다.", "care-accident.jpg") + f"""
<section class="sec"><div class="container">
  <div class="sec-head"><span class="tag">SYMPTOMS</span><h2>교통사고 후유증, 이렇게 나타납니다</h2><p>사고 직후에는 괜찮다가 며칠 뒤부터 불편이 나타나기도 합니다. 영상 검사에서 이상이 없다는 말을 들었더라도 결림과 통증, 두통, 어지럼이 이어질 수 있어, 증상이 있다면 진찰을 받아 보시길 권합니다.</p></div>
  <div class="fgrid">{kc}</div>
  <div class="container narrow" style="padding:0;margin-top:26px">{notice("의식을 잃었거나, 극심한 통증, 팔다리 마비, 호흡 곤란 같은 증상이 있으면 먼저 응급실을 방문해 주세요.", "먼저 확인하세요")}</div>
</div></section>
<section class="sec sec-sand"><div class="container narrow prose">
  <h2>시기에 따라 달라지는 진료</h2>
  {steps([("사고 직후 ~ 2주 내외", "통증과 붓기, 근육 긴장이 두드러지는 시기입니다. 침, 부항, 물리치료 등으로 통증과 긴장을 관리합니다."), ("2주 ~ 3개월", "근육과 인대의 회복이 이어지는 시기입니다. 추나요법과 약침, 맞춤 한약을 상태에 맞게 더합니다."), ("3개월 이후", "불편이 오래 이어지면 자세와 생활 습관, 체력까지 함께 살펴 관리합니다.")])}
  <p class="muted">시기와 기간은 사람마다 다르며, 진찰 후 상태에 맞춰 정합니다.</p>
</div></section>
<section class="sec"><div class="container">
  <div class="sec-head"><span class="tag">TREATMENT</span><h2>치료 방법</h2></div>
  <div class="fgrid f3">{sc}</div>
</div></section>
<section class="sec sec-sand"><div class="container narrow prose">
  <h2>어혈과 편타성 손상</h2>
  <p>한의학에서는 사고의 충격으로 혈액 순환이 정체된 상태를 <b>어혈(瘀血)</b>이라고 봅니다. 어혈이 생기면 결리고 붓거나 감각이 둔해지는 등의 불편이 나타날 수 있다고 이해하며, 침·부항·약침·한약 등으로 순환을 살피는 방향으로 치료를 구성합니다.</p>
  <p>교통사고에서 흔한 <b>편타성 손상</b>은 충돌의 충격으로 목이 앞뒤로 급격히 꺾이며 생기는 손상으로, 목과 어깨의 통증에 두통이나 어지럼이 함께 나타나기도 합니다.</p>
</div></section>
<section class="sec"><div class="container narrow prose">
  <h2>자동차보험으로 진료받으실 때</h2>
  {steps([("보험사에 사고 접수", "가입하신 보험사에 사고를 접수하고 사고번호와 담당자를 확인해 주세요."), ("내원 전 전화 문의", f"전화({CLINIC['phone']})로 접수 방법을 문의해 주세요."), ("진료 접수", "사고 일시, 보험사, 담당자 연락처를 알려 주세요."), ("진료와 비용 처리", "보험사와의 비용 처리 절차는 보험사마다 다를 수 있어 담당자에게 확인하시는 것이 정확합니다.")])}
  <h3>준비해 오시면 좋은 것</h3>
  {checks(["신분증", "사고 일시와 가입 보험사, 담당자 연락처", "다른 병원의 진단서나 X-ray·MRI 자료(있다면)"])}
  {disclaimer()}
</div></section>
{category_column_html("accident")}
{faq_block(faqs, "교통사고 관련 질문")}
{blog_related_html('accident')}
{cta_band()}"""
    page("accident.html", "교통사고 후유증 한의원 | 은평구 구파발경희한의원",
         "구파발경희한의원 교통사고 후유증 진료. 근골격계·신경계·소화기 증상과 어혈, 편타성 손상을 살피고 침, 부항, 물리치료, 추나요법, 약침, 맞춤 한약을 조합합니다. 자동차보험 진료 안내.",
         body, current="accident.html", crumbs=[("홈", ""), ("교통사고 후유증", "accident.html")],
         schema=[faq_schema(faqs)], og="care-accident.jpg")


def build_about():
    career = CAREER
    body = f"""
<section class="phero sec-white"><div class="container phero-grid">
  <div>{crumb_html("원장이력")}<h1>원장&nbsp;&nbsp;최&nbsp;&nbsp;솔</h1>
  <p class="lead">환자 한 분 한 분의 이야기를 듣고, 직접 진찰하고, 쉽게 설명드립니다.</p></div>
  <figure class="phero-img round"><img src="assets/img/doctor.jpg" alt="구파발경희한의원 원장 최솔" width="1024" height="1024"></figure>
</div></section>
<section class="sec"><div class="container narrow prose">
  <h2>약력</h2>
  <ul class="timeline">{"".join(f"<li>{esc(c)}</li>" for c in career)}</ul>
  <div class="xa"><div><small>추나 경력</small><b>10<em>년 이상</em></b></div></div>
  <h2>진료 철학</h2>
  <div class="trio t-flat">
    <div><span class="num">01</span><h3>듣는 진료</h3><p>증상뿐 아니라 생활 습관과 고민까지 충분히 듣겠습니다.</p></div>
    <div><span class="num">02</span><h3>과하지 않은 진료</h3><p>꼭 필요한 치료를 권하고 그 이유를 설명드립니다.</p></div>
    <div><span class="num">03</span><h3>꾸준한 관리</h3><p>치료 이후에도 생활 관리법을 안내해 드립니다.</p></div>
  </div>
</div></section>
<section class="sec sec-sand"><div class="container split"><figure><img src="assets/img/slide-1.jpg" alt="상담실 예시 이미지" loading="lazy" width="1600" height="1244"><figcaption>상담실 예시 이미지 (AI 생성)</figcaption></figure>
  <div class="prose"><h2>구파발경희한의원</h2><p>{CLINIC['address']}에 있습니다. 지하철 3호선 구파발역 인근이며, 저칼로리 다이어트, N약침·초음파 가이드 약침, 성장클리닉, 교통사고 후유증 진료를 하고 있습니다.</p><p><a class="btn btn-line" href="hours-location.html">진료시간 · 오시는 길</a></p></div></div></section>
{cta_band()}"""
    page("about.html", "원장이력 | 구파발경희한의원 원장 최솔",
         "구파발경희한의원 원장 최솔 약력 – 경희대학교 한의과대학 졸업, 횡성군보건소 한방진료과장, 한국한의학연구원 임상연구협력 한의사.",
         body, current="about.html", crumbs=[("홈", ""), ("원장이력", "about.html")], schema=[doctor_schema()], og="doctor.jpg")


def build_visit():
    body = f"""
<section class="phero phero-plain"><div class="container">{crumb_html("진료시간 · 오시는 길")}<h1>진료시간 · 오시는 길</h1><p class="lead">방문 전 확인해 주세요.</p></div></section>
<section class="sec"><div class="container info-grid">
  <div class="panel" id="hours"><h3>진료시간</h3><table class="hours"><tbody>{hours_rows()}</tbody></table>
    <p class="muted">공휴일과 임시 휴진은 달라질 수 있어 전화로 확인해 주세요.</p>
    <p><a class="btn btn-solid" href="{TEL}">{ico('phone')} {CLINIC['phone']}</a></p></div>
  <div class="panel" id="map"><h3>오시는 길</h3><p class="addr">{CLINIC['address']}</p>
    <p class="muted">은평뉴타운 상림마을 아이파크 708동 상가 1층 · 708동 앞 버스정류장 바로 뒤쪽</p>
    <div class="btn-row"><a class="btn btn-naver" href="{CLINIC['naver']}" target="_blank" rel="noopener">네이버지도</a><a class="btn btn-kakao" href="{CLINIC['kakao']}" target="_blank" rel="noopener">카카오맵</a></div>
    <h4 class="way">대중교통</h4>
    <p class="muted">{TRANSIT}</p>
    <h4 class="way">주차</h4>
    <p class="parking">708동 지하주차장 <b>무료 주차</b> 가능</p></div>
</div></section>
<section class="sec" style="padding-top:0"><div class="container">{MAP_EMBED}</div></section>
{cta_band()}"""
    page("hours-location.html", "진료시간 · 오시는 길 | 구파발경희한의원 (은평구 진관4로 47)",
         "구파발경희한의원 진료시간과 오시는 길. 서울 은평구 진관4로 47 은평뉴타운 상림마을 708동 상가 115호, 구파발역 인근, 708동 지하주차장 무료 주차. 월·화·수·금 09:30–20:00, 목 14:00–20:00, 토 09:30–13:00.",
         body, current="hours-location.html", crumbs=[("홈", ""), ("진료시간 · 오시는 길", "hours-location.html")])


def build_faq():
    body = f"""
<section class="phero phero-plain"><div class="container">{crumb_html("자주 묻는 질문")}<h1>자주 묻는 질문</h1><p class="lead">환자분들이 많이 묻는 질문을 모았습니다.</p></div></section>
{faq_block(FAQS, "전체 질문")}
{cta_band()}"""
    page("faq.html", "자주 묻는 질문 | 구파발경희한의원",
         "구파발경희한의원 자주 묻는 질문 – 진료시간, 위치, 저칼로리 다이어트, N약침, 초음파 가이드 약침, 성장 검사, 교통사고 후유증.",
         body, current="faq.html", crumbs=[("홈", ""), ("자주 묻는 질문", "faq.html")], schema=[faq_schema(FAQS)])


def build_reservation():
    body = f"""
<section class="phero phero-plain"><div class="container">{crumb_html("예약 · 문의")}<h1>예약 · 문의</h1><p class="lead">네이버 예약으로 편하게 예약하시거나, 전화로 문의해 주세요.</p></div></section>
<section class="sec"><div class="container info-grid">
  <div class="panel"><h3>네이버 예약</h3>
    <p>원하시는 날짜와 시간을 선택해 예약하실 수 있습니다. 초음파 가이드 약침과 초음파 성장 검사는 확인과 준비에 시간이 더 걸려 사전 예약을 권해 드립니다.</p>
    <p><a class="btn btn-solid" href="{BOOKING}" {EXT}>네이버 예약하러 가기 →</a></p>
    <p class="muted">네이버 예약 페이지로 이동합니다. 예약 가능 시간은 진료시간과 같습니다.</p></div>
  <div class="panel"><h3>전화 상담</h3><p class="bigtel"><a href="{TEL}">{CLINIC['phone']}</a></p>
    <table class="hours"><tbody>{hours_rows()}</tbody></table>
    <p class="muted">공휴일과 임시 휴진은 달라질 수 있어 전화로 확인해 주세요.</p></div>
</div></section>
"""
    page("reservation.html", "예약 · 문의 | 구파발경희한의원 (네이버 예약)",
         "구파발경희한의원 예약·문의. 네이버 예약 또는 전화 02-355-4517. 초음파 가이드 약침·성장 검사는 사전 예약 권장.",
         body, current="reservation.html", crumbs=[("홈", ""), ("예약 · 문의", "reservation.html")])


# 공지사항(휴진 일정): 새 공지는 이 목록에 추가합니다.
#  - "last": 휴진 또는 변경일 중 마지막 날짜 (이 날이 지나면 '지난 공지'로 자동 이동)
#  - "label": 목록에 보일 날짜 표시, "title": 제목, "body": 문단 목록
#  - "days": 그날만 다른 진료시간 {"YYYY-MM-DD": [[시작분, 종료분], ...]} (빈 목록 [] = 휴진). 첫 화면의 '다음 진료' 안내에 쓰입니다. 570=09:30, 780=13:00, 840=14:00, 1200=20:00
NOTICES = [
    {"last": "2026-12-26", "label": "12.25 (금) · 12.26 (토)", "title": "12월 25일 진료 · 26일 휴진 안내",
     "days": {"2026-12-25": [[570, 780]], "2026-12-26": []},
     "body": ["12월 25일(금)은 토요일 진료시간(09:30–13:00)으로 진료합니다.",
              "12월 26일(토)은 휴진합니다.",
              "원래 25일 휴진, 26일 진료였으나 두 날을 서로 바꾸었습니다."]},
    {"last": "2027-01-02", "label": "1.1 (금) · 1.2 (토)", "title": "1월 1일 진료 · 2일 휴진 안내",
     "days": {"2027-01-01": [[570, 780]], "2027-01-02": []},
     "body": ["1월 1일(금)은 토요일 진료시간(09:30–13:00)으로 진료합니다.",
              "1월 2일(토)은 휴진합니다.",
              "원래 1일 휴진, 2일 진료였으나 두 날을 서로 바꾸었습니다."]},
]


def build_notice():
    notices = sorted(NOTICES, key=lambda n: n["last"])  # 가까운 일정부터 (지난 공지는 화면에서 접힘)

    def item(i, n):
        return (f"""<details class="notice-item" data-last="{n['last']}"{' open' if i == 0 else ''}>"""
                f"""<summary><span class="ni-date">{esc(n['label'])}</span><span class="ni-title">{esc(n['title'])}</span></summary>"""
                f"""<div class="ni-body">{''.join(f'<p>{esc(t)}</p>' for t in n['body'])}</div></details>""")

    items = "".join(item(i, n) for i, n in enumerate(notices))
    empty = "<p class='muted'>등록된 공지사항이 없습니다.</p>" if not NOTICES else ""
    body = f"""
<section class="phero phero-plain"><div class="container">{crumb_html("공지사항")}<h1>공지사항</h1><p class="lead">휴진 일정과 진료일 변경을 알려 드립니다.</p></div></section>
<section class="sec"><div class="container narrow">
  <div class="notice-next" id="noticeNext" hidden><span class="nn-tag">다가오는 일정</span><b id="nnTitle"></b><span id="nnDate"></span></div>
  <div class="notice-list" id="noticeList">{items}{empty}</div>
  <details class="notice-past" id="noticePast" hidden><summary>지난 공지</summary><div class="notice-list" id="noticePastList"></div></details>
  <p class="muted" style="margin-top:22px">문의는 전화 {CLINIC['phone']}로 해 주세요.</p></div></section>
{cta_band()}"""
    page("notice.html", "공지사항 | 구파발경희한의원",
         "구파발경희한의원 공지사항. 휴진 일정, 진료일 변경, 진료시간 안내 등 방문 전에 확인하실 소식을 알려 드립니다.",
         body, current="notice.html", crumbs=[("홈", ""), ("공지사항", "notice.html")])


def weather_html():
    """data/weather.json 의 최근 14일을 스레드 형태로 보여 줍니다 (없으면 표시 안 함)."""
    path = os.path.join(ROOT, "data", "weather.json")
    if not os.path.exists(path):
        return ""
    rows = sorted(json.load(open(path, encoding="utf-8")), key=lambda r: r["date"], reverse=True)[:14]
    if not rows:
        return ""
    wd = "월화수목금토일"

    def chips(r):
        out = [r["sky"], f"{r['tmn']}° ~ {r['tmx']}°", f"강수 {r['pop']}%"]
        if r.get("pm10"):
            out.append("미세먼지 " + r["pm10"])
        if r.get("pm25"):
            out.append("초미세먼지 " + r["pm25"])
        return "".join(f"<span>{esc(c)}</span>" for c in out)

    def dlabel(r):
        d = datetime.date.fromisoformat(r["date"])
        return f"{d.month}.{d.day} ({wd[d.weekday()]})"

    today, rest = rows[0], rows[1:]
    thread = "".join(f"<li><span class='wx-d'>{dlabel(r)}</span><div><p class='wx-chips'>{chips(r)}</p><p class='wx-line'>{esc(r['phrase'])}</p></div></li>" for r in rest)
    older = f"<ol class='wx-thread'>{thread}</ol>" if rest else ""
    return f"""<section class="sec wx"><div class="container narrow">
  <div class="sec-head left"><span class="tag">TODAY</span><h2>오늘의 생활 날씨</h2><p>진관동 기준, 매일 아침 7시에 갱신합니다. 기상청 단기예보와 에어코리아(은평구 측정소) 정보를 바탕으로 합니다.</p></div>
  <div class="wx-today"><span class="wx-d">{dlabel(today)}</span><p class="wx-chips">{chips(today)}</p><p class="wx-line">{esc(today['phrase'])}</p></div>
  {older}
  <p class="muted wx-src">예보는 달라질 수 있습니다. 일반적인 생활 안내이며 진단이나 치료를 대신하지 않습니다. 출처: 기상청, 에어코리아(한국환경공단).</p>
</div></section>
"""


def build_lifeguide():
    body = f"""
<section class="phero phero-plain"><div class="container">{crumb_html("생활안내")}<h1>생활안내</h1><p class="lead">매일 아침, 은평구 진관동의 날씨와 생활 한 줄을 알려 드립니다.</p></div></section>
{weather_html()}
{cta_band()}"""
    page("lifeguide.html", "생활안내 | 구파발경희한의원",
         "구파발경희한의원 생활안내. 매일 아침 은평구 진관동의 날씨, 미세먼지와 함께 생활 한 줄을 알려 드립니다.",
         body, current="lifeguide.html", crumbs=[("홈", ""), ("생활안내", "lifeguide.html")])


PRIVACY_DATE = "2026년 11월 17일"


def build_privacy():
    c = CLINIC
    body = f"""
<section class="phero phero-plain"><div class="container">{crumb_html("개인정보처리방침")}<h1>개인정보처리방침</h1><p class="lead">시행일 {PRIVACY_DATE}</p></div></section>
<section class="sec"><div class="container narrow prose privacy">
  <p>{c['name']}(이하 '한의원')은 「개인정보 보호법」 등 관련 법령에 따라 정보주체의 개인정보를 보호하고, 이와 관련한 고충을 신속하고 원활하게 처리할 수 있도록 다음과 같이 개인정보 처리방침을 수립하여 공개합니다.</p>

  <h2>1. 개인정보의 처리 목적, 항목 및 보유기간</h2>
  <p>한의원은 아래 목적에 필요한 최소한의 개인정보를 처리하며, 목적 외의 용도로 이용하지 않습니다.</p>
  <div class="ptable-wrap"><table class="ptable">
    <thead><tr><th>구분</th><th>처리 목적</th><th>처리 항목</th><th>보유기간</th></tr></thead>
    <tbody>
      <tr><td>진료·상담 (내원·전화)</td><td>진료, 처방, 상담, 진료비 수납</td><td>성명, 생년월일, 성별, 연락처, 증상·병력 등 건강에 관한 정보</td><td>「의료법 시행규칙」에 따른 기간 (진료기록부 10년, 처방전 2년 등)</td></tr>
      <tr><td>예약 확인</td><td>예약 확인 및 안내, 진료 준비</td><td>성명, 연락처, 희망 일시, 문의 내용</td><td>목적 달성 후 지체 없이 파기 (진료로 이어진 경우 위 진료기록 기준)</td></tr>
      <tr><td>처방 문의 접수 (온라인, 구글 설문지)</td><td>보폐고 엔오 처방 상담, 결제 확인, 상품 발송</td><td>성명, 연락처, 생년월일, 성별, 배송지 주소, 증상·복용 중인 약·알레르기·임신·수유 여부 등 건강에 관한 정보</td><td>상담·발송이 끝나면 지체 없이 파기 (진료로 이어진 경우 「의료법 시행규칙」에 따른 진료기록 기준)</td></tr>
      <tr><td>보험 청구</td><td>건강보험·자동차보험 진료비 청구</td><td>성명, 주민등록번호(법령에서 허용하는 경우), 보험 관련 정보</td><td>관련 법령에 따른 기간</td></tr>
    </tbody>
  </table></div>
  <p>진료에 관한 정보는 <b>전자의무기록(EMR, 전자차트) 시스템</b>에 저장·관리하며, 종이 서류로 작성한 경우에는 별도로 잠금 보관합니다.</p>
  <p class="muted">건강에 관한 정보는 「개인정보 보호법」상 민감정보에 해당하며, 진료에 필요한 범위에서 정보주체의 동의 또는 법령에 근거하여 처리합니다.</p>

  <h2>2. 홈페이지 이용과 개인정보</h2>
  <ul>
    <li>이 홈페이지는 회원가입과 로그인을 운영하지 않습니다. 다만 <b>보폐고 엔오 처방 문의</b>는 구글 설문지로 접수할 수 있으며, 이 경우에만 이용자가 입력한 개인정보를 한의원이 수집합니다(아래 '처방 문의 접수' 참고). 그 밖에 홈페이지 이용으로는 이용자의 개인정보를 직접 수집하지 않습니다.</li>
    <li>홈페이지를 제공하는 호스팅 서비스(GitHub Pages)와 글꼴 제공 서비스(jsDelivr)에서 서비스 운영을 위해 접속 정보(IP 주소, 브라우저 정보 등)가 처리될 수 있습니다.</li>
    <li>한의원은 홈페이지 이용 현황을 파악하기 위해 <b>방문자 통계 분석 도구(Google Analytics 4)</b>를 사용합니다. 자세한 내용은 아래 '방문자 통계 분석 및 쿠키'를 확인해 주세요. 광고 목적으로 이용자를 추적하거나 맞춤형 광고를 하지 않습니다.</li>
    <li>네이버 예약, 지도 등 외부 서비스로 이동하면 해당 서비스가 쿠키를 사용할 수 있으며, 이는 각 서비스의 개인정보처리방침이 적용됩니다.</li>
    <li>오시는 길의 지도는 <b>구글 지도(Google Maps)</b>를 불러와 보여 줍니다. 지도가 표시될 때 구글이 접속 정보와 쿠키를 처리할 수 있으며, 이에는 구글의 개인정보처리방침이 적용됩니다. 한의원은 지도를 통해 이용자의 개인정보를 수집하지 않습니다.</li>
  </ul>

  <h3>방문자 통계 분석 및 쿠키 (Google Analytics 4)</h3>
  <div class="ptable-wrap"><table class="ptable">
    <tbody>
      <tr><th>사용 목적</th><td>홈페이지 방문 수, 많이 본 페이지, 유입 경로 등 이용 현황을 통계로 파악하여 콘텐츠와 서비스 개선에 활용</td></tr>
      <tr><th>수집 항목</th><td>쿠키로 생성한 임의의 식별값, 방문한 페이지와 체류 시간, 유입 경로, 기기·브라우저·운영체제 정보, IP 주소로 추정한 대략적인 지역. <b>이름, 연락처, 건강에 관한 정보 등 개인을 직접 식별할 수 있는 정보는 수집하지 않습니다.</b></td></tr>
      <tr><th>제공·처리자</th><td>Google LLC (미국 소재). 수집된 정보는 구글의 서버가 있는 미국 등 해외에서 처리·보관될 수 있습니다.</td></tr>
      <tr><th>이전 시기·방법</th><td>홈페이지 이용 시 정보통신망을 통해 수시로 전송</td></tr>
      <tr><th>보유기간</th><td>수집일로부터 14개월 후 자동 삭제되도록 설정하여 운영</td></tr>
      <tr><th>거부 방법 및 거부 시 불이익</th><td>브라우저 설정에서 쿠키 저장을 차단하거나 삭제할 수 있고, 구글이 제공하는 <a href="https://tools.google.com/dlpage/gaoptout" {EXT}>Google Analytics 차단 도구</a>를 설치하여 통계 수집을 거부할 수 있습니다. 거부하셔도 홈페이지 이용에는 불이익이 없습니다.</td></tr>
    </tbody>
  </table></div>
  <ul>
    <li>한의원은 구글 애널리틱스의 광고 기능(Google 신호, 광고 개인 최적화 등)을 사용하지 않으며, 수집한 통계를 광고 목적으로 제3자와 공유하지 않습니다.</li>
    <li>쿠키 설정 방법(Chrome): 설정 → 개인정보 및 보안 → 서드 파티 쿠키 / 쿠키 및 기타 사이트 데이터. 다른 브라우저는 해당 브라우저의 도움말을 확인해 주세요.</li>
  </ul>

  <h3>처방 문의 접수 (Google 설문지)</h3>
  <div class="ptable-wrap"><table class="ptable">
    <tbody>
      <tr><th>수집·이용 목적</th><td>보폐고 엔오 처방 상담, 결제 확인, 상품 발송</td></tr>
      <tr><th>수집 항목</th><td>성명, 연락처, 생년월일, 성별, 배송지 주소, 증상·복용 중인 약·알레르기·임신·수유 여부 등 건강에 관한 정보(민감정보). <b>주민등록번호는 수집하지 않습니다.</b></td></tr>
      <tr><th>보유·이용기간</th><td>상담·발송이 끝나면 지체 없이 파기합니다. 다만 진료로 이어진 경우에는 「의료법 시행규칙」에 따른 기간(진료기록부 10년 등) 동안 보관합니다.</td></tr>
      <tr><th>제공·처리자</th><td>Google LLC (미국 소재). 설문지 응답은 구글의 서버가 있는 미국 등 해외에서 처리·보관될 수 있습니다. 한의원은 응답 내용을 확인하기 위해 구글 설문지·스프레드시트·이메일 알림 기능을 사용합니다.</td></tr>
      <tr><th>이전 시기·방법</th><td>설문지를 제출할 때 정보통신망을 통해 수시로 전송</td></tr>
      <tr><th>동의 거부 권리 및 불이익</th><td>개인정보 수집·이용에 동의하지 않을 수 있으며, 동의하지 않으면 온라인 접수가 어렵습니다. 이 경우 전화({c['phone']}) 또는 내원으로 상담하실 수 있습니다.</td></tr>
    </tbody>
  </table></div>
  <p class="muted">설문지에 입력한 건강에 관한 정보는 「개인정보 보호법」상 민감정보로, 별도의 동의를 받아 처리합니다. 접수 내용은 한의원 직원 중 처방 상담·발송을 맡은 사람만 확인하도록 접근을 제한합니다.</p>

  <h2>3. 네이버 예약 이용 시</h2>
  <p>네이버 예약은 네이버(주)가 제공하는 서비스로, 이용자가 입력한 개인정보는 네이버의 개인정보처리방침에 따라 처리됩니다. 한의원은 예약 확인과 진료 준비를 위해 예약자 정보를 열람합니다.</p>

  <h2>4. 개인정보의 제3자 제공</h2>
  <p>한의원은 정보주체의 개인정보를 원칙적으로 외부에 제공하지 않습니다. 다만 다음의 경우에는 예외로 합니다.</p>
  <ul>
    <li>정보주체가 사전에 동의한 경우</li>
    <li>건강보험·자동차보험 진료비 청구 등 법령에서 정한 절차에 따라 건강보험공단, 건강보험심사평가원, 보험회사 등에 제공해야 하는 경우</li>
    <li>법령에 특별한 규정이 있거나 수사기관이 법령에서 정한 절차에 따라 요청하는 경우</li>
  </ul>

  <h2>5. 개인정보 처리의 위탁</h2>
  <p>한의원은 원활한 업무 처리를 위해 아래와 같이 개인정보 처리업무를 위탁하며, 수탁자가 개인정보를 안전하게 처리하도록 관리·감독합니다.</p>
  <div class="ptable-wrap"><table class="ptable">
    <thead><tr><th>수탁자</th><th>위탁 업무</th></tr></thead>
    <tbody><tr><td>(주)한메디 (OK차트)</td><td>전자차트(전자의무기록, EMR) 시스템의 운영·유지보수 (진료 정보의 저장·관리 시스템)</td></tr><tr><td>Google LLC (미국)</td><td>처방 문의 접수용 구글 설문지·스프레드시트·이메일 알림 서비스 제공 (응답 정보의 저장·관리)</td></tr></tbody>
  </table></div>
  <p class="muted">위탁 업무의 내용이나 수탁자가 바뀌면 이 방침을 통해 알려 드립니다.</p>

  <h2>6. 개인정보의 파기 절차 및 방법</h2>
  <ul>
    <li>보유기간이 지났거나 처리 목적을 달성한 개인정보는 지체 없이 파기합니다. 다만 법령에 따라 보존해야 하는 경우에는 다른 개인정보와 분리하여 보관합니다.</li>
    <li>전자적 파일은 복구할 수 없는 방법으로 영구 삭제하고, 종이 문서는 분쇄하거나 소각합니다.</li>
  </ul>

  <h2>7. 정보주체와 법정대리인의 권리·의무 및 행사 방법</h2>
  <ul>
    <li>정보주체는 한의원에 대해 언제든지 개인정보의 열람, 정정·삭제, 처리정지, 동의 철회를 요구할 수 있습니다.</li>
    <li>요구는 전화({c['phone']}) 또는 내원을 통해 하실 수 있으며, 한의원은 지체 없이 필요한 조치를 합니다. 열람은 요구를 받은 날부터 10일 이내에 처리합니다.</li>
    <li>법령에서 보존하도록 한 개인정보(진료기록 등)는 삭제를 요구하더라도 보존기간 동안 삭제할 수 없습니다.</li>
    <li>만 14세 미만 아동의 개인정보는 법정대리인(보호자)의 동의를 받아 처리하며, 법정대리인이 아동을 대리하여 위 권리를 행사할 수 있습니다.</li>
    <li>권리 행사는 대리인을 통해서도 할 수 있으며, 이 경우 위임장 등 대리 관계를 확인할 수 있는 자료가 필요합니다.</li>
  </ul>

  <h2>8. 개인정보의 안전성 확보 조치</h2>
  <ul>
    <li><b>관리적 조치</b>: 개인정보를 취급하는 직원을 최소한으로 지정하고 교육합니다.</li>
    <li><b>기술적 조치</b>: 전자차트 등 개인정보 처리 시스템의 접근 권한을 관리하고, 비밀번호를 설정하며, 보안 프로그램을 설치·갱신합니다.</li>
    <li><b>물리적 조치</b>: 진료기록 등 개인정보가 담긴 문서와 장비는 잠금장치가 있는 장소에 보관합니다.</li>
  </ul>

  <h2>9. 영상정보처리기기(CCTV) 운영</h2>
  <p>한의원은 시설 안전 및 도난·화재 예방을 위해 아래와 같이 영상정보처리기기(CCTV)를 설치·운영합니다.</p>
  <ul>
    <li><b>설치 근거·목적</b>: 「개인정보 보호법」 제25조에 따라 시설 안전, 도난·화재 예방</li>
    <li><b>설치 장소·촬영 범위</b>: 한의원 내부 접수·대기 공간 및 진료실</li>
    <li><b>녹음</b>: 음성은 녹음하지 않습니다.</li>
    <li><b>보관기간·방법</b>: 촬영 영상은 별도의 저장장치에 보관하며, 보관 기간이 지난 영상은 복구할 수 없는 방법으로 삭제합니다.</li>
    <li><b>관리책임자</b>: 원장 (연락처 {c['phone']})</li>
    <li><b>영상 열람·확인</b>: 정보주체는 본인이 촬영된 영상에 대해 열람을 요구할 수 있으며, 요구는 전화 또는 내원으로 하실 수 있습니다. 다른 사람의 사생활 보호 등 법령에서 정한 경우에는 제한될 수 있습니다.</li>
    <li><b>안전조치</b>: 영상정보에 대한 접근 권한을 최소한으로 제한하고, 임의로 조작하거나 다른 목적으로 사용하지 않습니다.</li>
    <li><b>안내</b>: 설치 장소에 CCTV 안내판을 두었습니다.</li>
  </ul>

  <h2>10. 개인정보 보호책임자</h2>
  <p>한의원은 개인정보 처리에 관한 업무를 총괄하고, 정보주체의 불만 처리와 피해 구제를 위해 아래와 같이 개인정보 보호책임자를 지정합니다.</p>
  <ul>
    <li>성명: {c['doctor']} (원장)</li>
    <li>연락처: <a href="{TEL}">{c['phone']}</a></li>
    <li>주소: {c['address']}</li>
  </ul>

  <h2>11. 권익침해 구제방법</h2>
  <p>정보주체는 개인정보 침해로 인한 구제를 받기 위해 아래 기관에 분쟁 해결이나 상담을 신청할 수 있습니다.</p>
  <ul>
    <li>개인정보분쟁조정위원회: 1833-6972 (www.kopico.go.kr)</li>
    <li>개인정보침해신고센터: 국번 없이 118 (privacy.kisa.or.kr)</li>
    <li>대검찰청: 국번 없이 1301 (www.spo.go.kr)</li>
    <li>경찰청: 국번 없이 182 (ecrm.police.go.kr)</li>
  </ul>

  <h2>12. 개인정보 처리방침의 변경</h2>
  <p>이 방침은 {PRIVACY_DATE}부터 적용됩니다. 내용이 바뀌는 경우 변경 사항을 이 페이지를 통해 알려 드립니다.</p>
  <p class="muted"><b>변경 이력</b><br>2026년 11월 9일: 방문자 통계 분석 도구(Google Analytics 4) 사용에 관한 내용 추가<br>2026년 11월 10일: 오시는 길 구글 지도 표시에 관한 내용 추가<br>2026년 11월 17일: 보폐고 엔오 처방 문의 접수(구글 설문지) 이용에 관한 내용 추가</p>
</div></section>"""
    page("privacy.html", "개인정보처리방침 | 구파발경희한의원", f"{c['name']} 개인정보처리방침. 개인정보의 처리 목적·항목·보유기간, 정보주체의 권리, 개인정보 보호책임자 등을 안내합니다.",
         body, crumbs=[("홈", ""), ("개인정보처리방침", "privacy.html")])


def build_404():
    body = f"""<section class="sec"><div class="container narrow center"><p class="big404">404</p><h1>페이지를 찾을 수 없습니다</h1><p class="lead">주소가 바뀌었거나 삭제된 페이지입니다.</p><p><a class="btn btn-solid" href="/index.html">홈으로 가기</a></p></div></section>"""
    page("404.html", "페이지를 찾을 수 없습니다 | 구파발경희한의원", "요청하신 페이지를 찾을 수 없습니다.", body)



# ------------------------------------------------------------------ 건강칼럼
# 글은 columns/*.md 파일로 씁니다(공개). 초안은 columns/drafts/ (저장소에 올라가지 않음).
# 사용법은 README.md 의 '칼럼 쓰는 법'을 보세요.
# 칼럼 원장 소개 박스의 둘째 약력: 분야별로 바꾼다(홈페이지 원장이력에 있는 항목만 쓴다). 글머리 credential: 로 글마다 지정 가능.
COL_CRED = {
    "no": "대한산화질소한의학회 회원",
    "accident": "대한스포츠한의학회 회원",
    "yakchim": "N약침 초음파 유도하 약침 정규과정 수료",
    "diet": "한방비만학회 회원",
}
COL_CRED_DEFAULT = "경희대학교 침구경락센터 협력 한의사"

COL_CATS = {
    "accident": ("교통사고", "accident.html"),
    "no": ("엔오처방", "index.html#products"),
    "diet": ("다이어트", "diet.html"),
    "growth": ("바른성장", "growth.html"),
    "postpartum": ("산후보약", "postpartum.html"),
    "yakchim": ("N약침", "yakchim.html"),
    "clinic": ("한의원 이야기", "about.html"),
}


def md_inline(s):
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)

    def link(m):
        txt, url = m.group(1), m.group(2)
        ext = url.startswith("http") and DOMAIN not in url
        return f'<a href="{url}"' + (' target="_blank" rel="noopener"' if ext else "") + f">{txt}</a>"
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)


def md_to_html(body):
    """아주 단순한 마크다운: ## ### 제목, - 목록, 1. 번호목록, > 안내상자, **굵게**, [링크](주소)
    '## 자주 묻는 질문'(### 질문 / 답변)과 '## 참고 문헌'(- 항목)은 따로 모아 반환합니다."""
    html_out, faq, sources, plain = [], [], [], []
    mode, buf_list, list_tag, para = None, [], None, []
    cur_q = None

    def flush_para():
        nonlocal para
        if para:
            txt = " ".join(para)
            html_out.append(f"<p>{md_inline(txt)}</p>")
            plain.append(re.sub(r"\*\*|\[([^\]]+)\]\([^)]*\)", lambda m: m.group(1) or "", txt))
            para = []

    def flush_list():
        nonlocal buf_list, list_tag
        if buf_list:
            html_out.append(f"<{list_tag}>" + "".join(f"<li>{md_inline(i)}</li>" for i in buf_list) + f"</{list_tag}>")
            plain.extend("· " + re.sub(r"\*\*", "", i) for i in buf_list)
            buf_list, list_tag = [], None

    for raw in body.split("\n"):
        line = raw.rstrip()
        if line.startswith("## "):
            flush_para(); flush_list()
            title = line[3:].strip()
            if title == "자주 묻는 질문":
                mode = "faq"; continue
            if title == "참고 문헌":
                mode = "src"; continue
            mode = None
            hid = f"s{len([h for h in html_out if h.startswith('<h2')]) + 1}"
            html_out.append(f'<h2 id="{hid}">{md_inline(title)}</h2>'); plain.append("\n[ " + title + " ]")
            continue
        if mode == "faq":
            if line.startswith("### "):
                if cur_q: faq.append(cur_q)
                cur_q = [line[4:].strip(), ""]
            elif line.strip() and cur_q:
                cur_q[1] += (" " if cur_q[1] else "") + line.strip()
            continue
        if mode == "src":
            m = re.match(r"^(?:-|\d+\.)\s+(.*)$", line)
            if m: sources.append(m.group(1))
            continue
        mi = re.match(r"^!\[([^\]]*)\]\(([^)\s]+)\)$", line.strip())
        if mi:   # 이미지 한 줄: ![설명](assets/img/column/파일.jpg) — 설명은 alt와 캡션으로 쓴다
            flush_para(); flush_list()
            alt, src = mi.group(1), mi.group(2)
            wh = ""
            try:
                out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", os.path.join(ROOT, src)], capture_output=True, text=True).stdout
                w, h = re.findall(r"pixel(?:Width|Height): (\d+)", out)[:2]
                wh = f" width='{w}' height='{h}'"
            except Exception:
                pass
            big = re.sub(r"\.jpg$", "-lg.jpg", src)
            big = big if os.path.exists(os.path.join(ROOT, big)) else src   # 확대용 큰 파일(-lg)이 있으면 클릭 때만 불러온다
            html_out.append(f"<figure class='col-fig'><a class='col-zoom' href='/{big}' data-zoom='/{big}' aria-label='이미지 크게 보기: {esc(alt)}'>"
                            f"<img src='{src}' alt='{esc(alt)}'{wh} loading='lazy'></a><figcaption>{esc(alt)} <span class='cz-hint'>(눌러서 크게 보기)</span></figcaption></figure>")
            continue
        if line.startswith("### "):
            flush_para(); flush_list()
            html_out.append(f"<h3>{md_inline(line[4:].strip())}</h3>"); plain.append(line[4:].strip())
        elif re.match(r"^- ", line):
            flush_para()
            if list_tag not in (None, "ul"): flush_list()
            list_tag = "ul"; buf_list.append(line[2:].strip())
        elif re.match(r"^\d+\. ", line):
            flush_para()
            if list_tag not in (None, "ol"): flush_list()
            list_tag = "ol"; buf_list.append(re.sub(r"^\d+\.\s+", "", line))
        elif line.startswith("> "):
            flush_para(); flush_list()
            html_out.append(f"<aside class='notice'><p>{md_inline(line[2:].strip())}</p></aside>")
        elif not line.strip():
            flush_para(); flush_list()
        else:
            flush_list(); para.append(line.strip())
    flush_para(); flush_list()
    if cur_q: faq.append(cur_q)
    return "\n".join(html_out), [tuple(q) for q in faq], sources, "\n".join(plain)


def load_columns(include_drafts=False):
    files = sorted(glob.glob(os.path.join(ROOT, "columns", "*.md")))
    if include_drafts:
        files += sorted(glob.glob(os.path.join(ROOT, "columns", "drafts", "*.md")))
    arts = []
    for f in files:
        name = os.path.basename(f)
        if name.startswith("_"):
            continue
        raw = open(f, encoding="utf-8").read()
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
        if not m:
            print("  [건너뜀] 머리말(---) 형식이 없습니다:", name); continue
        meta = {}
        for ln in m.group(1).split("\n"):
            if ":" in ln:
                k, v = ln.split(":", 1); meta[k.strip()] = v.strip()
        meta.setdefault("status", "published")
        if meta["status"] != "published" and not include_drafts:
            continue
        for k in ("title", "date", "category", "description", "summary"):
            if not meta.get(k):
                print(f"  [건너뜀] '{k}' 항목이 비어 있습니다:", name); meta = None; break
        if meta is None:
            continue
        if meta["category"] not in COL_CATS:
            print(f"  [건너뜀] 분류(category)는 {', '.join(COL_CATS)} 중 하나여야 합니다:", name); continue
        meta["slug"] = re.sub(r"\.md$", "", name)
        meta["updated"] = meta.get("updated") or meta["date"]
        meta["body"] = m.group(2).strip()
        meta["html"], meta["faq"], meta["sources"], meta["plain"] = md_to_html(meta["body"])
        meta["draft"] = "drafts" in f
        arts.append(meta)
    arts.sort(key=lambda a: (a["date"], a["slug"]), reverse=True)
    return arts


ARTICLES = load_columns(False)


def col_url(a):
    return f"column/{a['slug']}.html"


COL_CAT_IMG = {"accident": "care-accident.jpg", "no": "care-no.jpg", "diet": "care-diet.jpg", "growth": "care-growth.jpg",
               "postpartum": "care-postpartum.jpg", "yakchim": "care-yakchim.jpg", "clinic": "slide-1.jpg"}


def col_item(a):
    """건강정보 앨범형 카드. 사진은 글머리의 image: 값, 없으면 분야별 대표 사진."""
    cat = COL_CATS[a["category"]][0]
    img = a.get("card") or a.get("image") or COL_CAT_IMG.get(a["category"], "slide-1.jpg")
    return (f"<a class='col-card reveal' data-cat='{a['category']}' href='{col_url(a)}'>"
            f"<span class='cc-img'><img src='assets/img/{img}' alt='' loading='lazy' width='800' height='600'><em>{esc(cat)}</em></span>"
            f"<span class='cc-body'><b>{esc(a['title'])}</b><small>{esc(a['summary'].replace('**', ''))}</small>"
            f"<span class='cc-date'>{a['date'].replace('-', '.')}</span></span></a>")


def col_row_item(a):
    """진료 페이지용 가로형 칼럼 카드: 정방형 썸네일(thumb) + 제목만. 요약·날짜는 넣지 않는다."""
    h = col_item(a)
    h = re.sub(r"<small>.*?</small>", "", h)
    h = re.sub(r"<span class='cc-date'>.*?</span>", "", h)
    h = h.replace("</b></span></a>", "</b><span class='cc-go'>자세히 보기 <i aria-hidden='true'>→</i></span></span></a>", 1)
    if a.get("thumb"):
        h = h.replace("assets/img/" + (a.get("card") or a.get("image") or ""), "assets/img/" + a["thumb"], 1)
    return h


def col_home_html():
    if not ARTICLES:
        return ""
    items = "".join(col_item(a) for a in ARTICLES[:3])
    return f"""<section class="sec">
  <div class="container">
    <div class="sec-head left"><span class="tag">COLUMN</span><h2>건강정보</h2><p>진료실에서 자주 받는 질문을 정리했습니다.</p></div>
    <div class="col-grid">{items}</div>
    <p style="margin-top:22px"><a class="btn btn-line" href="column/">칼럼 전체 보기 {ico('arrow')}</a></p>
  </div>
</section>"""


def col_tabs(arts):
    """건강정보 분야 탭 (글이 있는 분야만). JS가 없으면 전체 목록이 그대로 보입니다."""
    cats = [k for k in COL_CATS if any(a["category"] == k for a in arts)]
    if len(cats) < 2:
        return ""
    btn = "<button type='button' class='ct on' data-cat='all'>전체</button>" + "".join(
        f"<button type='button' class='ct' data-cat='{k}'>{esc(COL_CATS[k][0])}</button>" for k in cats)
    return f"<div class='col-tabs' role='tablist' aria-label='칼럼 분야'>{btn}</div>"


def build_column_index(arts, preview=False):
    items = "".join(col_item(a) for a in arts) or "<p class='muted'>아직 등록된 칼럼이 없습니다.</p>"
    body = f"""
<section class="phero phero-plain"><div class="container">{crumb_html("건강정보")}<h1>건강정보</h1><p class="lead">진료실에서 자주 받는 질문을 근거와 함께 정리합니다.</p></div></section>
<section class="sec" style="padding-top:20px"><div class="container">{col_tabs(arts)}<div class="col-grid" id="colList">{items}</div>
  <p class="disc">※ 칼럼은 일반적인 건강 정보이며 개인별 진단·치료를 대신하지 않습니다.</p></div></section>
{cta_band()}"""
    page("column/index.html", "건강정보 | 구파발경희한의원",
         "구파발경희한의원 건강정보. 교통사고 후유증, 엔오처방, 다이어트, 바른성장, 산후보약, N약침에 대해 자주 받는 질문을 근거와 함께 정리합니다.",
         body, current="column/", crumbs=[("홈", ""), ("건강정보", "column/")],
         extra_head='<meta name="robots" content="noindex">\n' if preview else "")


def build_column_article(a, preview=False):
    cat_name, cat_link = COL_CATS[a["category"]]
    reviewed = a.get("reviewer") or CLINIC["doctor"]   # 공개되는 글은 모두 원장 감수 완료 글
    meta_line = a['date'].replace('-', '.')   # 맨 위에는 날짜만 표시 (수정일은 표시하지 않음)
    byline = f"작성·감수 {reviewed} 원장"
    src_html = ""
    if a["sources"]:
        src_html = f"<details class='col-src'><summary>참고 문헌 {len(a['sources'])}건 보기</summary><ol>" + "".join(f"<li>{md_inline(s)}</li>" for s in a["sources"]) + "</ol></details>"
    related = []
    for r in (a.get("related") or cat_link).split(","):
        r = r.strip()
        if r:
            related.append(r)
    rel_html = "".join(f"<a class='btn btn-line' href='{r}'>{esc(cat_name)} 진료 안내 {ico('arrow')}</a> " for r in related[:1])
    faq_html = faq_block(a["faq"], "자주 묻는 질문") if a["faq"] else ""
    video_html = ""
    if a.get("video"):   # 머리말 video: 유튜브 영상 주소 끝의 11자리 번호
        vid = a["video"]
        vt = esc(a.get("video_title") or a["title"])
        video_html = (f"<figure class='col-video'><div class='cv-frame'><iframe src='https://www.youtube-nocookie.com/embed/{vid}' title='{vt}' "
                      f"loading='lazy' allow='accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture' allowfullscreen></iframe></div>"
                      f"<figcaption>1분 요약 영상 · <a href='https://www.youtube.com/watch?v={vid}' target='_blank' rel='noopener'>유튜브에서 보기</a></figcaption></figure>")
    blog_html = ""
    if a.get("blog"):    # 머리말 blog: 네이버 블로그 글 주소 → 글 끝 이어 읽기 한 줄
        blog_html = (f"<p class='col-more'><a href='{a['blog']}' target='_blank' rel='noopener'>"
                     f"{esc(a.get('blog_label') or '네이버 블로그에서 연재 이어 읽기')} {ico('arrow')}</a></p>")
    body = f"""
<section class="phero phero-plain"><div class="container narrow">{crumb_html_multi([("건강정보", "column/"), (a['title'], None)])}
  <span class="tag">{esc(cat_name)}</span><h1>{esc(a['title'])}</h1><p class="col-meta">{esc(meta_line)}</p></div></section>
<section class="sec" style="padding-top:20px"><div class="container narrow">
  <aside class="notice col-lead"><b>먼저 결론</b><p>{md_inline(a['summary'])}</p></aside>
  <div class="prose col-body">{a['html']}</div>
  {video_html}{blog_html}
  <aside class="col-author"><img src="assets/img/doctor.jpg" alt="구파발경희한의원 원장 최솔" width="160" height="160" loading="lazy">
    <div><b><span class="ca-title">원장</span> 최&nbsp;&nbsp;솔</b>
    <p>경희대학교 한의과대학 졸업 · {esc(a.get("credential") or COL_CRED.get(a["category"], COL_CRED_DEFAULT))}</p>
    <p class="ca-say">구파발경희한의원은 정직하게 진료합니다.</p>
    <a href="about.html">원장이력 보기 {ico('arrow')}</a></div></aside>
  {src_html}
  <p class="col-by">{esc(byline)}</p>
  <p class="disc" style="margin-top:6px">※ 이 글은 일반적인 건강 정보이며 개인별 진단·치료를 대신하지 않습니다. 증상이 있으시면 진찰을 받아 보세요. 치료 효과와 경과는 개인에 따라 다를 수 있습니다. <a href="editorial-policy.html" style="text-decoration:underline">작성·감수 원칙</a></p>
  <p style="margin-top:18px">{rel_html}</p>
</div></section>
{faq_html}
{cta_band()}"""
    url = f"{DOMAIN}/{col_url(a)}"
    doc = {"@id": DOMAIN + "/#doctor"}
    art_schema = {"@type": ["Article", "MedicalWebPage"], "@id": url + "#article", "name": a["title"], "headline": a["title"],
                  "description": a["description"], "datePublished": a["date"], "dateModified": a["updated"],
                  "inLanguage": "ko-KR", "mainEntityOfPage": url, "image": DOMAIN + "/assets/img/" + (a.get("image") or COL_CAT_IMG.get(a["category"], "slide-1.jpg")),
                  "author": {"@id": DOMAIN + "/#doctor"}, "publisher": {"@id": DOMAIN + "/#clinic"}}
    if reviewed:
        art_schema["reviewedBy"] = doc
    if a["sources"]:
        art_schema["citation"] = [re.sub(r"\*\*|\[([^\]]+)\]\([^)]*\)", lambda m: m.group(1) or "", s) for s in a["sources"]]
    schema = [art_schema] + ([faq_schema(a["faq"])] if a["faq"] else [])
    if a.get("video"):
        schema.append({"@type": "VideoObject", "name": a.get("video_title") or a["title"], "description": a.get("video_desc") or a["description"],
                       "thumbnailUrl": f"https://i.ytimg.com/vi/{a['video']}/maxresdefault.jpg", "uploadDate": f'{a.get("video_date") or a["date"]}T09:00:00+09:00',
                       "embedUrl": f"https://www.youtube.com/embed/{a['video']}", "inLanguage": "ko-KR",
                       "publisher": {"@id": DOMAIN + "/#clinic"}})
    page(col_url(a), a.get("seo_title") or f"{a['title']} | 구파발경희한의원 건강정보", a["description"], body, current="column/",
         crumbs=[("홈", ""), ("건강정보", "column/"), (a["title"], col_url(a))], schema=schema,
         og=(a.get("image") or COL_CAT_IMG.get(a["category"], "slide-1.jpg")), extra_head='<meta name="robots" content="noindex">\n' if preview else "")


def crumb_html_multi(parts):
    out = "<a href='index.html'>홈</a>"
    for name, href in parts:
        out += " <span>›</span> " + (f"<a href='{href}'>{esc(name)}</a>" if href else esc(name))
    return f"<nav class='crumb' aria-label='현재 위치'>{out}</nav>"


def build_columns():
    global OUT
    idx = os.path.join(ROOT, "column", "index.html")
    if not ARTICLES:
        if os.path.exists(idx):
            os.remove(idx)
        ed = os.path.join(ROOT, "editorial-policy.html")
        if os.path.exists(ed):
            os.remove(ed)
        build_feed_only()
        return
    build_column_index(ARTICLES)
    for a in ARTICLES:
        build_column_article(a)
    build_editorial()
    build_feed_only()
    # 네이버 블로그에 옮길 때 쓰는 본문 텍스트 (저장소에는 올리지 않음)
    os.makedirs(os.path.join(ROOT, "blog_out"), exist_ok=True)
    for a in ARTICLES:
        txt = (f"{a['title']}\n\n[핵심 요약]\n{re.sub(r'[*]{2}', '', a['summary'])}\n\n{a['plain']}\n\n"
               f"※ 이 글은 일반적인 건강 정보이며 개인별 진단·치료를 대신하지 않습니다.\n\n"
               f"원문 보기: {DOMAIN}/{col_url(a)}\n구파발경희한의원 | 서울 은평구 진관4로 47 | {CLINIC['phone']}\n")
        open(os.path.join(ROOT, "blog_out", a["slug"] + ".txt"), "w", encoding="utf-8").write(txt)


def build_feed_only():
    items = ""
    for a in ARTICLES[:30]:
        d = datetime.datetime.strptime(a["date"], "%Y-%m-%d").replace(hour=9, tzinfo=datetime.timezone(datetime.timedelta(hours=9)))
        items += (f"<item><title>{esc(a['title'])}</title><link>{DOMAIN}/{col_url(a)}</link><guid>{DOMAIN}/{col_url(a)}</guid>"
                  f"<pubDate>{format_datetime(d)}</pubDate><description>{esc(a['description'])}</description></item>\n")
    now = format_datetime(datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))))
    open(os.path.join(ROOT, "feed.xml"), "w", encoding="utf-8").write(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>구파발경희한의원 건강정보</title><link>{DOMAIN}/column/</link>'
        f'<description>진료실에서 자주 받는 질문을 근거와 함께 정리합니다.</description><language>ko-KR</language><lastBuildDate>{now}</lastBuildDate>\n{items}</channel></rss>\n')


def build_editorial(preview=False):
    c = CLINIC
    body = f"""
<section class="phero phero-plain"><div class="container">{crumb_html("작성·감수 원칙")}<h1>작성·감수 원칙</h1>
<p class="lead">{c['name']} 건강정보는 진료실에서 자주 받는 질문을 바탕으로, 아래 원칙에 따라 작성합니다.</p></div></section>
<section class="sec" style="padding-top:20px"><div class="container narrow prose">
  {steps([
    ("확인할 수 있는 근거를 바탕으로 씁니다", "학회 진료지침, 논문 등 확인 가능한 자료를 바탕으로 쓰고, 글 아래에 참고 문헌을 밝힙니다. 자료로 확인되지 않은 내용은 단정해서 쓰지 않습니다."),
    ("원장이 확인한 글만 올립니다", "사실과 표현을 원장이 확인한 뒤에 공개하며, 모든 글 아래에 “작성·감수 최솔 원장”을 표시합니다."),
    ("쓰지 않는 것이 있습니다", "치료 경험담과 후기, 치료 전후 사진, “최고”·“완치”·“즉시 효과” 같은 효과 단정 표현, 다른 의료기관과의 비교는 쓰지 않습니다."),
    ("진단과 치료를 대신하지 않습니다", "칼럼은 일반적인 건강 정보입니다. 증상이 있으시면 진찰을 받아 보세요. 응급 증상이 있으면 먼저 가까운 응급실을 이용해 주세요."),
    ("자료 정리에 도구를 활용할 수 있습니다", "자료를 정리하는 과정에서 인공지능 도구를 활용할 수 있으며, 공개되는 내용은 모두 원장이 확인한 것입니다."),
    ("잘못된 내용은 확인 후 고칩니다", f"틀린 내용이나 오해를 부를 수 있는 표현을 알려 주시면 확인해서 고칩니다. 전화 {c['phone']} 로 알려 주세요."),
  ])}
  {notice("칼럼의 모든 내용은 일반적인 정보이며, 개인의 증상과 상태에 따른 진단과 치료는 진찰 후 안내해 드립니다. 치료 효과와 경과는 개인에 따라 다를 수 있습니다.", "안내")}
  <p><a class="btn btn-line" href="column/">건강정보 보기 {ico('arrow')}</a></p>
</div></section>
{cta_band()}"""
    page("editorial-policy.html", "작성·감수 원칙 | 구파발경희한의원 건강정보",
         "구파발경희한의원 건강정보의 작성·감수 원칙. 확인 가능한 근거를 바탕으로 쓰고, 원장이 확인한 글만 공개하며, 경험담·효과 단정·비교 표현은 쓰지 않습니다.",
         body, current="about.html", crumbs=[("홈", ""), ("작성·감수 원칙", "editorial-policy.html")],
         extra_head='<meta name="robots" content="noindex">\n' if preview else "")



def build_column_preview():
    """초안까지 포함해 preview/ 폴더에 미리보기 페이지를 만듭니다. (공개·색인되지 않음)"""
    global OUT
    arts = load_columns(True)
    OUT = os.path.join(ROOT, "preview")
    build_column_index(arts, preview=True)
    for a in arts:
        build_column_article(a, preview=True)
    build_editorial(preview=True)
    OUT = ROOT
    print("미리보기:", len(arts), "편 → preview/column/ (서버: python3 -m http.server 8000, 주소: /preview/column/ , /preview/editorial-policy.html)")



PAGES = ["index.html", "diet.html", "bopae.html", "anshim.html", "bujong.html", "geonjang.html", "gongjindan.html", "patch.html", "yakchim.html", "growth.html", "postpartum.html", "accident.html", "neck.html", "back.html", "knee.html", "ankle.html", "elbow.html",
         "about.html", "hours-location.html", "faq.html", "reservation.html", "notice.html", "lifeguide.html", "privacy.html"]


# 외부에 올리는 짧은 주소: gupabalhani.org/blog 처럼 열면 UTM이 붙은 홈페이지로 이동한다.
# 페이지를 고를 때는 /blog?to=accident 처럼 쓴다(허용 목록에 있는 페이지만 이동).
SHORT_LINKS = {"blog": ("naver_blog", "post"), "map": ("naver_place", "map"), "insta": ("instagram", "profile"),
               "yt": ("youtube", "video"), "google": ("google_business", "profile"), "kakao": ("kakao", "message"),
               "qr": ("offline", "qr")}
SHORT_TO = {"accident": "accident.html", "growth": "growth.html", "diet": "diet.html", "neck": "neck.html", "bopae": "bopae.html",
            "anshim": "anshim.html", "bujong": "bujong.html", "geonjang": "geonjang.html", "gongjindan": "gongjindan.html", "patch": "patch.html",
            "yakchim": "yakchim.html", "column": "column/", "reservation": "reservation.html"}


def build_short_links():
    to_js = json.dumps(SHORT_TO, ensure_ascii=False)
    for key, (src, med) in SHORT_LINKS.items():
        d = os.path.join(ROOT, key)
        os.makedirs(d, exist_ok=True)
        home = f"/?utm_source={src}&utm_medium={med}&utm_campaign=home"
        html = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>구파발경희한의원으로 이동합니다</title>
<link rel="canonical" href="{DOMAIN}/">
<noscript><meta http-equiv="refresh" content="0;url={home}"></noscript>
<script>
(function(){{var T={to_js},p=new URLSearchParams(location.search).get("to"),k=T.hasOwnProperty(p)?p:"home",
path=k==="home"?"":T[k];location.replace("/"+path+"?utm_source={src}&utm_medium={med}&utm_campaign="+k);}})();
</script></head>
<body style="font-family:sans-serif;padding:2rem"><p>구파발경희한의원 홈페이지로 이동합니다. 이동하지 않으면 <a href="{home}">여기</a>를 눌러 주세요.</p></body></html>
"""
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html)



def build_meta():
    urls = "".join(f"  <url><loc>{DOMAIN}/{'' if p == 'index.html' else p}</loc><lastmod>{TODAY}</lastmod></url>\n" for p in PAGES)
    if ARTICLES:
        urls += f"  <url><loc>{DOMAIN}/column/</loc><lastmod>{ARTICLES[0]['updated']}</lastmod></url>\n"
        urls += "".join(f"  <url><loc>{DOMAIN}/{col_url(a)}</loc><lastmod>{a['updated']}</lastmod></url>\n" for a in ARTICLES)
        urls += f"  <url><loc>{DOMAIN}/editorial-policy.html</loc><lastmod>{TODAY}</lastmod></url>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    bots = ["GPTBot", "ChatGPT-User", "OAI-SearchBot", "ClaudeBot", "Claude-User", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "Applebot-Extended"]
    hide = "Disallow: /columns/\nDisallow: /blog_out/\nDisallow: /preview/\n" + "".join(f"Disallow: /{k}/\n" for k in SHORT_LINKS)
    robots = "User-agent: *\nAllow: /\n" + hide + "\n" + "".join(f"User-agent: {b}\nAllow: /\n{hide}\n" for b in bots) + f"Sitemap: {DOMAIN}/sitemap.xml\n"
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(robots)
    pain_llms = "".join(f"- [{p['name']}]({DOMAIN}/{p['slug']}): {p['desc'].replace('구파발경희한의원 ', '', 1)}\n" for p in PAIN.values())
    col_llms = "".join(f"- [{a['title']}]({DOMAIN}/{col_url(a)}): {a['description']}\n" for a in ARTICLES)
    llms = f"""# {CLINIC['name']}

> 서울 은평구 구파발역 인근의 한의원입니다. 원장 {CLINIC['doctor']}.
> 주소: {CLINIC['address']} / 전화: {CLINIC['phone']}

## 진료시간
- 월·화·수·금 09:30–20:00
- 목요일 14:00–20:00
- 토요일 09:30–13:00
- 일·공휴일 휴진
- 점심시간 12:30–14:00 (토요일 제외)

## 통증 진료
{pain_llms}
## 진료 프로그램
- [저칼로리 다이어트]({DOMAIN}/diet.html): 저칼로리 식단과 원내에서 직접 달이는 개별 맞춤 한약
- [보폐고 엔오]({DOMAIN}/bopae.html): 호흡기·목 관리 한약 처방. 꿀이 들어가지 않은 제로 버전도 있음
- [안심환 엔오]({DOMAIN}/anshim.html): 긴장·스트레스 관련 한약 환제
- [부종환 엔오]({DOMAIN}/bujong.html): 붓기·순환 관리 한약 처방
- [건장환 엔오]({DOMAIN}/geonjang.html): 변비형(비움)·설사형(편안) 장 관리 한약 환제
- [활력공진단 · 해울공진단]({DOMAIN}/gongjindan.html): 녹용 포함, 활력공진단 중심, 예민한 분께는 해울공진단, 사향 프리미엄 라인
- [엔오 리커버리 패치]({DOMAIN}/patch.html): 1팩 16장
- [산후보약]({DOMAIN}/postpartum.html): 출산 후 기력·붓기·관절·수면 상담, 진찰 후 개인별 맞춤 한약
- [N약침 · 초음파 가이드 약침]({DOMAIN}/yakchim.html)
- [바른성장(성장클리닉) · 초음파 성장 검사]({DOMAIN}/growth.html): RUF 방식(요골·척골·대퇴골 연골과 골화 비율 분석)으로 현재 성장 상태와 예상키 확인, 성조숙증 지연·맞춤한약·성장침·성장추나
- [교통사고 후유증]({DOMAIN}/accident.html): 침, 부항, 물리치료, 추나요법, 약침, 맞춤 한약

## 비용
- 한약·약침 등 비급여 항목의 비용은 진찰 후 안내합니다.

## 예약
- 네이버 예약: {BOOKING}
- 전화: {CLINIC['phone']}
- 주차: 708동 지하주차장 무료 주차 가능
- 지도: {CLINIC['naver']} (네이버), {CLINIC['kakao']} (카카오)

## 건강정보 ({DOMAIN}/column/)
{col_llms}
## 기타
- [원장이력 (원장 최솔)]({DOMAIN}/about.html)
- [진료시간 · 오시는 길]({DOMAIN}/hours-location.html)
- [자주 묻는 질문]({DOMAIN}/faq.html)
- [예약 · 문의]({DOMAIN}/reservation.html)
- [공지사항]({DOMAIN}/notice.html): 휴진 일정과 진료일 변경 안내
- [생활안내]({DOMAIN}/lifeguide.html): 은평구 진관동 기준 날씨·미세먼지 등 생활 정보

치료 효과와 경과는 개인에 따라 다를 수 있으며, 본 정보는 진찰을 대신하지 않습니다.
"""
    open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8").write(llms)


if __name__ == "__main__":
    for fn in (build_home, build_diet, lambda: build_product("bopae"), lambda: build_product("anshim"), lambda: build_product("bujong"), lambda: build_product("geonjang"), build_herbal_redirect, build_gongjindan, build_patch, build_yakchim, build_growth, build_postpartum, build_accident,
               *[ (lambda k=k: build_pain(k)) for k in PAIN ], build_about, build_visit, build_faq, build_reservation, build_notice, build_lifeguide, build_privacy, build_404, build_columns, build_short_links, build_meta):
        fn()
    print("built", len(PAGES) + 1, "pages +", len(ARTICLES), "columns")
    if "--preview" in sys.argv:
        build_column_preview()
