# InSeek - AI Legal Query System

AI 기반 법규 검색 시스템으로, Qdrant 벡터 데이터베이스와 Google Gemini API를 활용하여 한국의 자치법규에 대한 정확한 답변을 제공합니다.

## 🚀 주요 기능

- **AI 기반 법규 검색**: Google Gemini API를 활용한 자연어 질의응답
- **벡터 검색**: Qdrant를 통한 의미 기반 문서 검색
- **실시간 정확도**: 검색 결과의 실제 유사도 점수 표시
- **마크다운 렌더링**: 구조화된 답변 제공
- **실제 출처 표시**: Qdrant 검색 결과의 상위 문서를 출처로 표시

## 🏗️ 시스템 아키텍처

```
Frontend (React + TypeScript) → Backend (FastAPI) → Qdrant Vector DB
                                    ↓
                              Google Gemini API
```

## 📁 프로젝트 구조

```
InSeek/
├── app/                          # 백엔드 애플리케이션
│   ├── api/endpoints/            # API 엔드포인트
│   ├── core/                     # 핵심 설정
│   ├── services/                 # 비즈니스 로직
│   └── data_processing/          # 데이터 처리
├── frontend/                     # React 프론트엔드
│   ├── src/
│   │   ├── components/           # React 컴포넌트
│   │   ├── services/             # API 서비스
│   │   └── pages/                # 페이지 컴포넌트
│   └── public/                   # 정적 파일
├── simple_rag_server.py          # 간단한 RAG 서버
├── requirements.txt              # Python 의존성
└── env.example                  # 환경 변수 예시
```

## 🛠️ 설치 및 실행

### 1. 환경 설정

```bash
# 의존성 설치
pip install -r requirements.txt

# 환경 변수 설정
cp env.example .env
# .env 파일에서 API 키 설정
```

### 2. 백엔드 실행

```bash
python simple_rag_server.py
```

### 3. 프론트엔드 실행

```bash
cd frontend
npm install
npm run dev
```

## 🔧 환경 변수

```env
# Gemini API
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.0-flash
GEMINI_TEMPERATURE=0.7
GEMINI_MAX_TOKENS=4096

# Qdrant
QDRANT_HOST=your_qdrant_host
QDRANT_API_KEY=your_qdrant_api_key

# Embedding
EMBEDDING_MODEL=BAAI/bge-m3
EMBEDDING_DEVICE=cpu
EMBEDDING_DIMENSION=1024
```

## 📊 데이터베이스

- **Qdrant 컬렉션**: 
  - `hanam` (하남시) - 768차원
  - `seongnam` (성남시) - 768차원  
  - `suwon` (수원시) - 768차원
  - `youngin` (용인시) - 768차원
  - `confluence_documents` - 384차원

## 🎯 주요 API 엔드포인트

- `POST /api/rag/chat` - AI 챗봇 대화
- `POST /api/rag/search` - 문서 검색
- `GET /api/rag/categories` - 카테고리 목록
- `GET /api/rag/governments` - 지자체 목록
- `GET /health` - 헬스 체크

## 🔍 검색 특징

- **실시간 정확도**: Cosine 유사도 기반 정확도 계산
- **신뢰도 레벨**: 매우 높음(90%+), 높음(80%+), 보통(70%+), 낮음(60%+), 매우 낮음(60%-)
- **실제 출처**: Qdrant 검색 결과의 상위 2개 문서를 출처로 표시
- **마크다운 형식**: 구조화된 답변 제공

## 🚀 기술 스택

- **Backend**: FastAPI, Python
- **Frontend**: React, TypeScript, Vite, Tailwind CSS
- **AI**: Google Gemini API
- **Vector DB**: Qdrant
- **Embedding**: Sentence Transformers (BAAI/bge-m3)

## 📝 라이선스

MIT License

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request