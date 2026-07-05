# 🎓 Professor Brief

Professor Brief는 AI를 활용하여 교수님의 전공 분야에 맞는 최신 뉴스와 논문을 자동으로 수집하고, 맞춤형 연구 브리핑을 생성하는 웹 서비스입니다.

## ✨ 주요 기능

- 👨‍🏫 교수님 성함 입력
- 📚 관심 분야 선택
- 📰 최신 뉴스 자동 수집 (NewsAPI)
- 📄 최신 논문 자동 수집 (arXiv)
- 🤖 OpenAI GPT 기반 한국어 브리핑 생성
- 💡 강의 활용 아이디어 제공
- 🔬 연구 활용 아이디어 제공
- 💬 학생 토론 질문 생성
- 📅 브리핑 날짜 표시
- 📄 PDF 다운로드

---

## 🛠 기술 스택

- Python
- FastAPI
- HTML / CSS / JavaScript
- OpenAI API
- NewsAPI
- arXiv API

---

## 🚀 실행 방법

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

브라우저에서

```
http://127.0.0.1:8000
```

접속하면 서비스를 사용할 수 있습니다.

---

## 📷 프로젝트 화면

- 교수 맞춤 브리핑 생성
- 최신 뉴스 및 논문 제공
- AI 요약 및 활용 아이디어 제공
- PDF 저장 기능

---

## 🌱 향후 발전 방향

- 이메일 자동 브리핑 발송
- 연구 트렌드 시각화
- 교수별 브리핑 이력 관리
- 다국어 지원
