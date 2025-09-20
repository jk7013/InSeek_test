# InSeek Frontend

React + TypeScript 기반의 InSeek 프론트엔드 애플리케이션입니다.

## 🚀 빠른 시작

### 로컬 개발 환경

```bash
# 의존성 설치
npm install

# 개발 서버 실행
npm start

# 브라우저에서 http://localhost:3000 접속
```

### Docker 환경

```bash
# Docker 이미지 빌드 및 실행
docker-compose up frontend

# 또는 전체 서비스 실행
docker-compose up -d
```

## 🛠️ 개발 도구

### 사용 기술

- **React 18** - 사용자 인터페이스
- **TypeScript** - 타입 안전성
- **Tailwind CSS** - 스타일링
- **React Router** - 라우팅
- **Axios** - HTTP 클라이언트
- **Recharts** - 차트 라이브러리

### 주요 기능

- 📊 **대시보드** - 시스템 현황 및 통계
- 🔍 **자치법규 검색** - RAG 기반 지능형 검색
- 🤖 **AI 챗봇** - 자연어 질의응답
- 🔔 **알림 관리** - 시스템 알림 및 스케줄링
- 📈 **워크플로우** - 업무 프로세스 관리
- ⚙️ **설정** - 시스템 설정 관리

## 📁 프로젝트 구조

```
frontend/
├── 📁 public/                 # 정적 파일
├── 📁 src/                    # 소스 코드
│   ├── 📁 components/         # 공통 컴포넌트
│   │   └── 📄 Layout.tsx      # 메인 레이아웃
│   ├── 📁 pages/              # 페이지 컴포넌트
│   │   ├── 📄 Dashboard.tsx   # 대시보드
│   │   ├── 📄 RAGSearch.tsx   # 검색 페이지
│   │   ├── 📄 Chatbot.tsx     # 챗봇 페이지
│   │   ├── 📄 Notifications.tsx # 알림 페이지
│   │   ├── 📄 Workflow.tsx    # 워크플로우 페이지
│   │   └── 📄 Settings.tsx    # 설정 페이지
│   ├── 📁 services/           # API 서비스
│   │   └── 📄 api.ts          # 백엔드 API 통신
│   ├── 📁 types/              # TypeScript 타입 정의
│   ├── 📄 App.tsx             # 메인 앱 컴포넌트
│   ├── 📄 index.tsx           # 진입점
│   └── 📄 index.css           # 전역 스타일
├── 📄 package.json            # 의존성 관리
├── 📄 tsconfig.json           # TypeScript 설정
├── 📄 tailwind.config.js      # Tailwind CSS 설정
└── 📄 Dockerfile              # Docker 설정
```

## 🔧 개발 명령어

```bash
# 개발 서버 실행
npm start

# 프로덕션 빌드
npm run build

# 타입 체크
npm run type-check

# 테스트 실행
npm test

# 린트 검사
npm run lint
```

## 🌐 환경 변수

```bash
# .env 파일 생성
REACT_APP_API_URL=http://localhost:8000/api/v1
```

## 📱 반응형 디자인

- **모바일 우선** 접근법
- **Tailwind CSS** 기반 반응형 레이아웃
- **사이드바** 토글 기능 (모바일)
- **그리드 시스템** 기반 레이아웃

## 🔗 백엔드 연동

- **FastAPI** 백엔드와 REST API 통신
- **Axios** 인터셉터를 통한 인증 처리
- **에러 핸들링** 및 사용자 피드백
- **로딩 상태** 관리

## 🎨 UI/UX 특징

- **모던한 디자인** - 깔끔하고 직관적인 인터페이스
- **일관된 색상 체계** - Primary/Secondary 컬러 팔레트
- **아이콘 시스템** - Heroicons 기반 아이콘
- **애니메이션** - 부드러운 전환 효과
- **접근성** - 키보드 네비게이션 지원

