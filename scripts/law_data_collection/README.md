# 법령 데이터 수집 및 컨플루언스 업로드 시스템

국가법령센터에서 조례 데이터를 수집하고 컨플루언스에 자동으로 업로드하는 통합 시스템입니다.

## 📁 디렉토리 구조

```
law_data_collection/
├── pdf_collection/              # PDF 수집 및 변환
│   ├── xml_to_pdf_converter.py  # 법령정보센터 API → PDF 변환기
│   ├── test_single.py           # 단일 파일 테스트
│   ├── test_mst_extraction.py   # MST 번호 추출 테스트
│   ├── requirements.txt         # PDF 변환 관련 패키지
│   └── 용인시_조례/            # 생성된 PDF 파일들 (709개)
├── confluence_upload/           # 컨플루언스 업로드
│   ├── confluence_upload_auto.py # 자동 업로드 스크립트
│   ├── confluence_config_local.py # 설정 파일
│   ├── requirements.txt         # 업로드 관련 패키지
│   └── README_팀원용_가이드.md # 사용 가이드
└── README.md                    # 이 파일
```

## 🚀 주요 기능

### 1. 법령 데이터 수집 (`pdf_collection/`)

- **법령정보센터 API 연동**: 용인시 조례 목록 자동 수집
- **XML → PDF 변환**: 조례 데이터를 PDF로 변환
- **MST 번호 추출**: 법령정보센터 고유 식별자 추출
- **파일명 자동 생성**: `법령명_MST번호.pdf` 형식

### 2. 컨플루언스 업로드 (`confluence_upload/`)

- **자동 페이지 생성**: 각 조례마다 별도 페이지 생성
- **PDF 첨부**: 조례 PDF를 페이지에 첨부
- **메타데이터 포함**: 업로드 시간, 파일명 등 정보 포함
- **배치 처리**: 709개 파일 일괄 업로드 지원

## 📋 사용법

### 1. PDF 수집 및 변환

```bash
cd pdf_collection
pip install -r requirements.txt
python xml_to_pdf_converter.py
```

### 2. 컨플루언스 업로드

```bash
cd confluence_upload
pip install -r requirements.txt

# 설정 파일 수정
cp confluence_config.py confluence_config_local.py
# confluence_config_local.py에서 실제 값으로 수정

# 업로드 실행
python confluence_upload_auto.py
```

## ⚙️ 설정

### PDF 수집 설정

- **대상 지자체**: 용인시 (URL에서 변경 가능)
- **출력 형식**: PDF
- **파일명 형식**: `법령명_MST번호.pdf`

### 컨플루언스 설정

- **서버**: `https://your-domain.atlassian.net`
- **스페이스**: `INSEEK`
- **부모 페이지**: 설정 가능
- **업로드 딜레이**: 2초 (API 제한 방지)

## 📊 성능

### PDF 수집 성능

- **총 조례 수**: 709개
- **수집 시간**: 약 30분
- **성공률**: 100%

### 컨플루언스 업로드 성능

- **업로드 시간**: 약 1시간 3분
- **성공률**: 99.9% (708/709)
- **파일당 평균**: 5.3초

## 🔧 기술 스택

### PDF 수집

- **Python 3.7+**
- **requests**: HTTP 요청
- **beautifulsoup4**: HTML 파싱
- **reportlab**: PDF 생성
- **lxml**: XML 파싱

### 컨플루언스 업로드

- **Python 3.7+**
- **requests**: Confluence API 호출
- **base64**: 인증 처리

## 📈 확장 가능성

### 다른 지자체 지원

- URL 변경으로 다른 지자체 조례 수집 가능
- 설정 파일에서 쉽게 변경

### 다양한 출력 형식

- Word 문서 지원
- HTML 형태 지원
- JSON 데이터 추출

### 자동화 개선

- 스케줄링 기능
- 변경 감지 및 업데이트
- 알림 기능

## 🆘 문제 해결

### 일반적인 문제

1. **폰트 오류**: Windows 맑은 고딕 폰트 확인
2. **API 제한**: 업로드 딜레이 조정
3. **권한 오류**: Confluence 스페이스 권한 확인

### 디버깅

- `test_single.py`: 단일 파일 테스트
- `test_mst_extraction.py`: MST 번호 추출 테스트
- `test_connection.py`: Confluence 연결 테스트

## 📝 라이선스

이 프로젝트는 교육 및 연구 목적으로 제작되었습니다.

---

**최종 업데이트**: 2025-09-20
**총 처리 파일**: 709개 용인시 조례
**상태**: 완료 ✅
