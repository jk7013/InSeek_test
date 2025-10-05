# 📚 컨플루언스 PDF 업로더 - 팀원용 가이드

728개의 AI/머신러닝 논문 PDF를 컨플루언스에 자동으로 업로드하는 도구입니다.

## 🚀 빠른 시작 (5분 설정)

### 1. Python 설치 확인

```bash
python --version  # Python 3.7 이상 필요
```

### 2. 필요한 패키지 설치

```bash
pip install requests pathlib
```

### 3. 설정 파일 생성

```bash
copy confluence_config.py confluence_config_local.py
```

### 4. 설정 파일 수정

`confluence_config_local.py` 파일을 메모장으로 열어서 수정:

```python
# Confluence 서버 정보
CONFLUENCE_BASE_URL = "https://your-domain.atlassian.net"
CONFLUENCE_USERNAME = "your-email@example.com"  # 본인 이메일
CONFLUENCE_API_TOKEN = "your-api-token"  # 발급받은 API 토큰
CONFLUENCE_SPACE_KEY = "INSEEK"

# 업로드 설정
PDF_FOLDER = "../pdf_collection/downloaded_pdfs"
MAX_FILES = 5  # 테스트용: 처음 5개만
UPLOAD_DELAY = 2

# 페이지 설정
PARENT_PAGE_ID = "3342376"  # 공공행정 폴더 ID
```

### 5. 실행

```bash
python confluence_upload_auto.py
```

---

## 🔑 API 토큰 발급 방법

### 1. Atlassian 계정 설정 접속

[Atlassian 계정 설정](https://id.atlassian.com/manage-profile/security/api-tokens)에 접속

### 2. API 토큰 생성

1. **"Create API token"** 클릭
2. 토큰 이름 입력: `Confluence PDF Uploader`
3. **"Create"** 클릭
4. 생성된 토큰을 **안전한 곳에 복사** (한 번만 표시됨)

---

## ⚙️ 설정 값 확인 방법

### 1. 서버 URL

- 컨플루언스 로그인 후 브라우저 주소창 확인
- 예: `https://your-domain.atlassian.net`

### 2. 스페이스 키

- INSEEK 스페이스 사용 (고정값)

### 3. 부모 페이지 ID

- 공공행정 폴더 ID: `3342376` (고정값)

---

## 🧪 테스트 및 전체 업로드

### 테스트 모드 (권장)

```python
MAX_FILES = 5  # 처음 5개 파일만 업로드
```

### 전체 업로드

```python
MAX_FILES = None  # 모든 파일 업로드
```

---

## 📊 업로드 결과

각 PDF 파일마다:

- **페이지 생성**: 논문 제목으로 새 페이지 생성
- **첨부파일**: PDF를 페이지에 첨부
- **메타데이터**: 업로드 시간, 파일명 등 포함

---

## ⚠️ 주의사항

### 보안

- `confluence_config_local.py` 파일은 절대 Git에 커밋하지 마세요
- API 토큰이 노출되면 즉시 재생성하세요

### 권한

- INSEEK 스페이스에 대한 **쓰기 권한**이 필요합니다
- **첨부파일 업로드 권한**이 필요합니다

### API 제한

- 기본적으로 요청 간 2초 대기
- 필요시 `UPLOAD_DELAY`를 늘려주세요

---

## 🔧 문제 해결

### 연결 실패

- URL, 사용자명, API 토큰 확인
- 네트워크 연결 확인

### 권한 오류

- 스페이스 권한 확인
- API 토큰 유효성 확인

### 첨부파일 업로드 실패

- 첨부파일 업로드 권한 확인
- 페이지별 권한 확인

---

## 📞 지원

문제가 발생하면:

1. 설정 파일의 값들이 올바른지 확인
2. 권한 설정 확인
3. 팀 리더에게 문의

---

## 📈 예상 소요 시간

- **테스트 (5개 파일)**: 약 1-2분
- **전체 업로드 (728개 파일)**: 약 24분

---

**이제 컨플루언스에 PDF 파일들을 자동으로 업로드할 수 있습니다! 🚀**
