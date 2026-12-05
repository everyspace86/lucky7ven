
from pathlib import Path
from datetime import date
import html

BASE = Path(__file__).resolve().parents[2]
SITE = BASE / "website"
SITE.mkdir(parents=True, exist_ok=True)

domain = input(
    "Cloudflare Pages 주소 (예: https://lucky7ven.pages.dev), "
    "모르면 Enter: "
).strip().rstrip("/")

if domain and not domain.startswith(("https://", "http://")):
    domain = "https://" + domain

CSS = """
* { box-sizing: border-box; }
body {
  margin: 0; font-family: Arial, sans-serif;
  color: #202735; background: #f7f8fc; line-height: 1.75;
}
header {
  background: #101b35; color: white; padding: 22px 7%;
}
header a { color: white; text-decoration: none; }
.brand { font-size: 25px; font-weight: bold; }
nav { margin-top: 12px; display: flex; gap: 18px; flex-wrap: wrap; }
nav a { font-size: 14px; }
main { max-width: 1050px; margin: 38px auto; padding: 0 20px; }
.hero {
  background: white; padding: 42px; border-radius: 18px;
  border: 1px solid #e5e9f1; margin-bottom: 25px;
}
h1 { font-size: 34px; line-height: 1.35; }
h2 { margin-top: 30px; }
.muted { color: #657087; }
.grid {
  display: grid; grid-template-columns: repeat(auto-fit,minmax(230px,1fr));
  gap: 16px;
}
.card {
  display: block; background: white; padding: 22px;
  border: 1px solid #e5e9f1; border-radius: 14px;
  color: #202735; text-decoration: none;
}
.card:hover { border-color: #7185c5; }
footer {
  margin-top: 60px; padding: 28px 7%; background: #101b35;
  color: white; font-size: 13px;
}
footer a { color: white; margin-right: 15px; }
article {
  background: white; padding: 30px; border-radius: 16px;
  border: 1px solid #e5e9f1;
}
"""

(SITE / "style.css").write_text(CSS, encoding="utf-8")

def page(title, description, content):
    canonical = (
        f'<link rel="canonical" href="{domain}/{title.lower().replace(" ", "-")}.html">'
        if domain else ""
    )
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} | Lucky7ven</title>
<meta name="description" content="{html.escape(description)}">
{canonical}
<link rel="stylesheet" href="style.css">
</head>
<body>
<header>
<a class="brand" href="index.html">LUCKY7VEN</a>
<nav>
<a href="index.html">홈</a>
<a href="about.html">소개</a>
<a href="privacy.html">개인정보처리방침</a>
<a href="contact.html">문의</a>
<a href="disclosure.html">광고·제휴 안내</a>
</nav>
</header>
<main>
{content}
</main>
<footer>
<p>LUCKY7VEN | 생활과 기술을 위한 정보 플랫폼</p>
<a href="about.html">사이트 소개</a>
<a href="privacy.html">개인정보처리방침</a>
<a href="contact.html">문의</a>
<a href="disclosure.html">광고·제휴 안내</a>
<p>© {date.today().year} Lucky7ven. All rights reserved.</p>
</footer>
</body>
</html>"""

categories = {
    "10대": ["공부와 진로", "게임과 e스포츠", "패션과 뷰티", "스마트폰과 IT", "취미와 자기계발"],
    "20대": ["취업과 커리어", "재테크 기초", "여행과 맛집", "패션과 라이프스타일", "IT와 AI"],
    "30대": ["직장생활과 이직", "재테크와 절약", "육아와 가족", "건강과 운동", "생활정보와 가전"],
    "40대": ["자산관리 기초", "건강관리", "자녀교육", "주거생활", "경력관리"],
    "50대": ["은퇴 준비", "건강과 생활", "연금과 절세 기초", "여행과 취미", "재취업과 창업"],
    "60대": ["건강한 생활", "연금과 복지", "국내여행", "디지털 활용", "취미와 여가"]
}

cards = ""
for age, items in categories.items():
    links = "".join(f"<li>{html.escape(item)}</li>" for item in items)
    cards += (
        f'<section class="card"><h2>{age} 관심 분야</h2>'
        f'<ul>{links}</ul></section>'
    )

home = f"""
<section class="hero">
<h1>일상에 필요한 정보를 더 쉽게, Lucky7ven</h1>
<p class="muted">연령대별 관심 분야를 중심으로 생활, 기술, 자기계발 정보를 정리하는 콘텐츠 플랫폼입니다.</p>
<p>관심 있는 분야를 살펴보고 필요한 정보를 찾아보세요.</p>
</section>
<h2>연령대별 콘텐츠 분야</h2>
<div class="grid">{cards}</div>
<section class="hero">
<h2>콘텐츠 운영 원칙</h2>
<p>정보의 정확성과 독창성을 중요하게 생각합니다. 정책·가격·건강·금융 등 변경될 수 있는 정보는 공식 자료를 확인하고 게시합니다.</p>
<p>각 콘텐츠는 주제별 자료 확인과 편집 과정을 거쳐 순차적으로 업데이트됩니다.</p>
</section>
"""

about = """
<article>
<h1>Lucky7ven 소개</h1>
<p>Lucky7ven은 다양한 연령대의 독자가 일상에서 활용할 수 있는 정보를 제공하기 위해 운영하는 콘텐츠 플랫폼입니다.</p>
<h2>주요 콘텐츠</h2>
<ul>
<li>생활 및 소비 정보</li><li>IT·디지털 기술</li>
<li>취업·자기계발</li><li>여행·취미·라이프스타일</li>
<li>재테크 기초 및 제도 안내</li>
</ul>
<h2>콘텐츠 품질 원칙</h2>
<p>정보의 출처와 기준 시점을 확인하고, 사실과 의견을 구분하며, 독자에게 실질적인 도움이 되는 콘텐츠를 지향합니다.</p>
<p>운영자 정보와 실제 운영 이력은 사이트 공개 전에 보완해야 합니다.</p>
</article>
"""

privacy = """
<article>
<h1>개인정보처리방침</h1>
<p>시행일: 사이트 공개일에 맞춰 운영자가 확정해야 합니다.</p>
<p>Lucky7ven(이하 '사이트')은 이용자의 개인정보를 중요하게 생각합니다. 아래 내용은 사이트 운영 방식에 맞춰 확정·수정한 후 공개해야 하는 정책 초안입니다.</p>
<h2>1. 수집하는 정보</h2>
<p>문의 기능을 운영하는 경우 이용자가 자발적으로 제공하는 이름, 이메일, 문의 내용을 처리할 수 있습니다. 실제 수집 항목은 운영 방식에 맞게 기재해야 합니다.</p>
<h2>2. 쿠키 및 접속 기록</h2>
<p>웹사이트 운영 및 보안, 방문 통계, 광고 서비스를 위해 쿠키 또는 유사 기술이 사용될 수 있습니다. 실제 설치한 분석·광고 도구와 설정을 공개해야 합니다.</p>
<h2>3. 제3자 서비스</h2>
<p>Google AdSense 등 외부 광고 서비스를 도입하는 경우 해당 서비스의 데이터 처리 및 쿠키 정책을 확인하고 필요한 고지와 동의 절차를 마련합니다.</p>
<h2>4. 개인정보 보유 및 삭제</h2>
<p>실제 문의 시스템과 서버 로그의 보유 기간 및 삭제 절차를 운영 정책에 맞춰 명시해야 합니다.</p>
<h2>5. 문의</h2>
<p>개인정보 관련 문의 담당자와 연락처를 사이트 공개 전에 기재해야 합니다.</p>
<p><strong>주의:</strong> 이 페이지는 정책 초안입니다. 실제 수집 항목, 처리 목적, 보유 기간, 제3자 제공 및 위탁 여부를 확인해 확정해야 합니다.</p>
</article>
"""

contact = """
<article>
<h1>문의하기</h1>
<p>사이트 콘텐츠에 대한 오류 제보, 수정 요청, 제휴 및 일반 문의를 접수할 수 있는 연락 창구입니다.</p>
<h2>문의 방법</h2>
<p>운영자의 실제 연락 이메일 주소를 이 페이지에 기재한 후 공개하세요.</p>
<p>이 페이지에는 아직 문의 접수 기능이 연결되어 있지 않습니다. 실제 이메일 또는 문의 양식을 연결하기 전까지 접수가 가능한 것처럼 안내하지 않습니다.</p>
</article>
"""

disclosure = """
<article>
<h1>광고 및 제휴 안내</h1>
<p>Lucky7ven은 향후 광고 및 제휴 마케팅을 통해 운영 수익을 얻을 수 있습니다.</p>
<h2>광고</h2>
<p>Google AdSense 등 광고 서비스를 도입할 경우 광고가 표시되는 위치와 관련 안내를 명확하게 제공합니다.</p>
<h2>제휴 링크</h2>
<p>제휴 링크를 통한 구매가 발생하면 사이트 운영자에게 수수료가 지급될 수 있습니다. 해당 콘텐츠에는 독자가 이해하기 쉬운 방식으로 경제적 이해관계를 표시합니다.</p>
<h2>콘텐츠 독립성</h2>
<p>광고 또는 제휴 관계가 콘텐츠의 사실관계와 평가를 왜곡하지 않도록 운영합니다.</p>
</article>
"""

pages = {
    "index.html": page("홈", "Lucky7ven 연령대별 생활, 기술, 자기계발 정보", home),
    "about.html": page("사이트 소개", "Lucky7ven 사이트 소개와 운영 원칙", about),
    "privacy.html": page("개인정보처리방침", "Lucky7ven 개인정보 처리 안내", privacy),
    "contact.html": page("문의", "Lucky7ven 문의 안내", contact),
    "disclosure.html": page("광고 제휴 안내", "Lucky7ven 광고 및 제휴 안내", disclosure),
}

for filename, content in pages.items():
    (SITE / filename).write_text(content, encoding="utf-8")

robots = "User-agent: *\nAllow: /\n"
if domain:
    robots += f"Sitemap: {domain}/sitemap.xml\n"
(SITE / "robots.txt").write_text(robots, encoding="utf-8")

if domain:
    urls = [
        "index.html", "about.html", "privacy.html",
        "contact.html", "disclosure.html"
    ]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for item in urls:
        xml += f"<url><loc>{domain}/{item}</loc></url>\n"
    xml += "</urlset>\n"
    (SITE / "sitemap.xml").write_text(xml, encoding="utf-8")

print("\nLUCKY7VEN WEBSITE CREATED")
print("Website folder:", SITE)
for file in sorted(SITE.iterdir()):
    print("-", file.name)
print("\nBefore public launch:")
print("1. Confirm operator/contact details.")
print("2. Finalize privacy policy based on actual services.")
print("3. Add original, useful articles.")
print("4. Verify domain and sitemap.")
