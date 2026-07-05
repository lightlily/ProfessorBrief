from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv
import requests
import anthropic
from openai import OpenAI
import os
from datetime import datetime
import xml.etree.ElementTree as ET
from io import BytesIO

from fastapi.responses import StreamingResponse

from reportlab.platypus import SimpleDocTemplate, Paragraph

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from reportlab.lib.styles import getSampleStyleSheet

# 환경변수 로드
load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
client = anthropic.Anthropic(
    api_key=ANTHROPIC_API_KEY
)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

openai_client = OpenAI(
    api_key=OPENAI_API_KEY
)

# FastAPI 생성
app = FastAPI(title="Professor Brief")

pdfmetrics.registerFont(
    TTFont(
        "Malgun",
        r"C:\Windows\Fonts\malgun.ttf"
    )
)

# API KEY
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

# static 폴더 연결
app.mount("/static", StaticFiles(directory="static"), name="static")


# 메인 페이지
@app.get("/")
def home():
    return FileResponse("static/index.html")


# ----------------------------
# 뉴스 가져오기
# ----------------------------
def fetch_news(field):

    search_keywords = {

    "AI": (
        '"Artificial Intelligence" OR '
        '"Machine Learning" OR '
        '"Generative AI" OR '
        'OpenAI OR Anthropic OR NVIDIA'
    ),

    "Network": (
        '"Computer Network" OR '
        '"Network Security" OR '
        'Cisco OR Cloudflare OR '
        '"5G" OR TCP/IP'
    ),

    "Database": (
        'PostgreSQL OR MySQL OR Oracle OR '
        'MongoDB OR SQL OR '
        '"Database Management System"'
    ),

    "Economics": (
        '"Financial Market" OR '
        'Economy OR Inflation OR '
        '"Interest Rate" OR GDP'
    ),

    "Biology": (
        'Biotechnology OR Genetics OR '
        '"Genome Editing" OR CRISPR OR '
        'Medicine'
    ),

    "Education": (
        '"Education Technology" OR '
        'EdTech OR '
        '"Artificial Intelligence in Education" OR '
        '"Higher Education"'
    )

}

    query = search_keywords.get(field, field)

    url = "https://newsapi.org/v2/everything"

    params = {
        "q": query,
        "language": "en",
        "sortBy": "relevancy",
        "pageSize": 3,
        "apiKey": NEWS_API_KEY
    }

    try:

        response = requests.get(url, params=params, timeout=10)

        data = response.json()

        articles = []

        for article in data.get("articles", []):

            articles.append({
                "title": article.get("title", "제목 없음"),
                "url": article.get("url", "#")
            })

        return articles

    except Exception as e:

        print("뉴스 오류:", e)

        return []


# ----------------------------
# 논문 가져오기(arXiv)
# ----------------------------
def fetch_papers(field):

    url = f"http://export.arxiv.org/api/query?search_query=all:{field}&start=0&max_results=3"

    try:

        response = requests.get(url, timeout=10)

        root = ET.fromstring(response.content)

        ns = "{http://www.w3.org/2005/Atom}"

        papers = []

        for entry in root.findall(f"{ns}entry"):

            papers.append({
                "title": entry.find(f"{ns}title").text.strip(),
                "url": entry.find(f"{ns}id").text.strip()
            })

        return papers

    except Exception as e:

        print("논문 오류:", e)

        return []

# ----------------------------
# Claude AI 요약
# ----------------------------
def summarize(field, articles, papers):

    if len(articles) == 0 and len(papers) == 0:
        return "브리핑할 자료가 없습니다."

    news_text = ""

    for article in articles:
        news_text += f"- {article['title']}\n"

    paper_text = ""

    for paper in papers:
        paper_text += f"- {paper['title']}\n"

    prompt = f"""
당신은 대학 교수의 AI 연구비서입니다.

교수님의 전공 분야는 '{field}'입니다.

최신 뉴스
{news_text}

최신 논문
{paper_text}

위 내용을 분석하여 반드시 한국어로 아래 형식으로 작성하세요.

📌 오늘의 핵심
(3~5줄)

🔥 가장 중요한 이슈
(1~2줄)

📚 강의 활용 아이디어
(2줄)

🔬 연구 활용 아이디어
(2줄)

💬 학생들과 토론하면 좋은 질문
(1개)
"""

    response = openai_client.responses.create(
        model="gpt-4.1-mini",
        input=prompt
    )

    return response.output_text

# ----------------------------
# 브리핑 API
# ----------------------------
@app.get("/api/briefing")
def briefing(
    field: str,
    professor: str = "교수님"
):

    articles = fetch_news(field)

    papers = fetch_papers(field)

    summary = summarize(field, articles, papers)
    
    today = datetime.now().strftime("%Y년 %m월 %d일")

    return {
        "field": field,
        "professor": professor,
        "date": today,
        "summary": summary,
        "articles": articles,
        "papers": papers
    }

@app.get("/api/pdf")
def download_pdf(
    field: str,
    professor: str = "교수님"
):

    articles = fetch_news(field)
    papers = fetch_papers(field)
    summary = summarize(field, articles, papers)

    buffer = BytesIO()

    doc = SimpleDocTemplate(buffer)

    styles = getSampleStyleSheet()

    style = styles["Normal"]
    style.fontName = "Malgun"

    story = []

    story.append(Paragraph(f"<b>{professor} 교수님 브리핑</b>", style))
    story.append(Paragraph("<br/>", style))

    for line in summary.split("\n"):
        story.append(Paragraph(line, style))

    doc.build(story)

    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
            f'attachment; filename="{professor}_ProfessorBrief.pdf"'
        }
    )