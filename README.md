# InSeek - AI 기반 통합 사무지원 시스템

InSeek은 AI 기술을 활용하여 자치법규 검색, 워크플로우 자동화, 지능형 알림 등을 제공하는 통합 사무지원 시스템입니다.

## 🚀 주요 기능

- **RAG 기반 자치법규 검색**: 벡터 데이터베이스를 활용한 정확한 법령 검색
- **AI 에이전트**: 개인화된 업무 지원 및 자동화
- **통합 워크플로우**: RAG와 AI 에이전트를 결합한 업무 프로세스 자동화
- **법령 데이터 수집**: 국가법령센터 API를 통한 자동 조례 수집 및 PDF 변환
- **Confluence 자동 업로드**: 수집된 법령 데이터를 Confluence에 자동 업로드
- **데이터 전처리**: 다양한 파일 형식의 자동 전처리 및 변환
- **실시간 알림**: 상황별 맞춤형 알림 시스템

## 🏗️ 아키텍처

### Backend

- **FastAPI**: 고성능 Python 웹 프레임워크
- **PostgreSQL + PGVector**: 관계형 데이터베이스 및 벡터 검색
- **Redis**: 캐싱 및 세션 관리
- **Qdrant**: 벡터 데이터베이스
- **LangGraph**: AI 워크플로우 관리

### Frontend

- **React + TypeScript**: 현대적인 사용자 인터페이스
- **Tailwind CSS**: 유틸리티 기반 CSS 프레임워크
- **Recharts**: 데이터 시각화

### AI/ML

- **OpenAI GPT-4**: 대화형 AI 모델
- **BGE-M3**: 다국어 임베딩 모델
- **LangChain**: LLM 애플리케이션 프레임워크

## 📋 개발 가이드라인

### 네이밍 규칙

#### Frontend

- **컴포넌트**: `PascalCase` (예: `ChatMessage.tsx`, `SidebarMenu.tsx`)
- **훅**: `useCamelCase` (예: `useChatHistory.ts`)
- **상태 관리**: `xxxStore.ts` (예: `chatStore.ts`)
- **타입/인터페이스**: `PascalCase` + 접미사 (예: `UserProps`, `ChatMessageDTO`)
- **API 함수**: `Verb + Noun` 패턴 (예: `fetchUserChats()`, `postAgentResponse()`)

#### Backend

- **테이블**: `snake_case` + 복수형 (예: `users`, `chat_sessions`, `agent_logs`)
- **컬럼**: `snake_case` (예: `user_id`, `created_at`)
- **조인 테이블**: `a_b` 패턴 (예: `user_agent`)
- **Redis 키**: `namespace:entity:id` 패턴 (예: `cache:chat:12345`)
- **Qdrant Collection**: `snake_case_plural` (예: `chat_embeddings`, `document_vectors`)

#### Agent

- **노드**: `verb_noun_node` (예: `parse_input_node`, `generate_response_node`)
- **워크플로우 파일**: `kebab-case` (예: `chat-agent.graph.ts`)
- **프롬프트 템플릿**: `snake_case` (예: `summarize_prompt.txt`)
- **메모리 핸들러**: `CamelCase` (예: `ChatMemoryHandler`)

### API 설계 규칙

- **RESTful 기반**: GraphQL 확장 가능
- **엔드포인트**: 복수형, kebab-case 사용
  - 예: `GET /api/users/:id/chats`, `POST /api/agents/:id/respond`
- **DTO**: PascalCase 타입 정의
  - 예: `ChatRequestDTO`, `AgentResponseDTO`

### 환경변수 네이밍

- **DB**: `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_USER`
- **Redis**: `REDIS_URL`, `REDIS_TTL`
- **Qdrant**: `QDRANT_HOST`, `QDRANT_API_KEY`
- **Agent**: `OPENAI_API_KEY`, `LANGCHAIN_TRACING`

## 🛠️ 설치 및 실행

### 사전 요구사항

- Docker & Docker Compose
- Python 3.9+
- Node.js 18+

### 1. 저장소 클론

```bash
git clone https://github.com/your-username/inseek.git
cd inseek
```

### 2. 환경변수 설정

```bash
cp env.example .env
# .env 파일을 편집하여 필요한 API 키와 설정을 입력
```

### 3. Docker로 실행

```bash
docker-compose up -d
```

### 4. 개발 모드로 실행

```bash
# Backend
cd app
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
npm start
```

## 📚 API 문서

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 주요 API 엔드포인트

- **RAG**: `/api/rag/*` - 문서 검색 및 채팅
- **Agent**: `/api/agents/*` - AI 에이전트 기능
- **Workflow**: `/api/workflows/*` - 워크플로우 관리
- **Law Workflow**: `/api/law-workflows/*` - 법령 워크플로우
- **Data Processing**: `/api/data-processing/*` - 데이터 전처리

## 📋 법령 데이터 수집 시스템

### 개요

국가법령센터에서 조례 데이터를 자동으로 수집하고 Confluence에 업로드하는 통합 시스템입니다.

### 주요 기능

- **자동 조례 수집**: 용인시 조례 709개 자동 수집
- **PDF 변환**: XML 데이터를 PDF로 변환 (MST 번호 포함)
- **Confluence 업로드**: 수집된 데이터를 Confluence에 자동 업로드
- **배치 처리**: 대량 데이터 일괄 처리 지원

### 사용법

```bash
# PDF 수집 및 변환
cd scripts/law_data_collection/pdf_collection
python xml_to_pdf_converter.py

# Confluence 업로드
cd scripts/law_data_collection/confluence_upload
python confluence_upload_auto.py
```

### 성능

- **수집 성공률**: 100% (709/709)
- **업로드 성공률**: 99.9% (708/709)
- **총 소요 시간**: 약 1시간 33분

## 🔧 개발 도구

### Backend 개발

```bash
# 의존성 설치
pip install -r requirements.txt

# 코드 포맷팅
black app/
isort app/

# 린팅
flake8 app/
mypy app/

# 테스트 실행
pytest
```

### Frontend 개발

```bash
# 의존성 설치
npm install

# 개발 서버 실행
npm start

# 빌드
npm run build

# 테스트
npm test
```

## 📁 프로젝트 구조

```
inseek/
├── app/                    # Backend 애플리케이션
│   ├── api/              # API 엔드포인트
│   ├── core/             # 핵심 설정 및 유틸리티
│   ├── data_processing/  # 데이터 전처리 모듈
│   ├── services/         # 비즈니스 로직 서비스
│   └── main.py           # 애플리케이션 진입점
├── frontend/              # React 프론트엔드
│   ├── src/
│   │   ├── components/   # 재사용 가능한 컴포넌트
│   │   ├── pages/        # 페이지 컴포넌트
│   │   └── services/     # API 서비스
│   └── package.json
├── scripts/               # 배치 처리 스크립트
│   ├── data_preprocessing/ # 데이터 전처리 스크립트
│   └── law_data_collection/ # 법령 데이터 수집 및 컨플루언스 업로드
├── docker/                # Docker 설정
├── data/                  # 데이터 파일
├── notebooks/             # Jupyter 노트북
└── docker-compose.yml     # 서비스 오케스트레이션
```

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다. 자세한 내용은 `LICENSE` 파일을 참조하세요.

## 📞 문의

- **프로젝트 관리자**: [이메일 주소]
- **기술 지원**: [이메일 주소]
- **이슈 리포트**: [GitHub Issues 링크]

## 🙏 감사의 말

- OpenAI의 GPT 모델
- LangChain 팀의 훌륭한 프레임워크
- FastAPI 커뮤니티
- React 및 Tailwind CSS 팀
