# Confluence API 설정
# 이 파일을 confluence_config_local.py로 복사하고 실제 값으로 수정하세요

# Confluence 서버 정보
CONFLUENCE_BASE_URL = "https://your-domain.atlassian.net"  # 실제 Confluence URL로 변경
CONFLUENCE_USERNAME = "your-email@example.com"  # 실제 이메일로 변경
CONFLUENCE_API_TOKEN = "your-api-token"  # 실제 API 토큰으로 변경
CONFLUENCE_SPACE_KEY = "TEAM"  # 실제 스페이스 키로 변경

# 업로드 설정
PDF_FOLDER = "../pdf_collection/downloaded_pdfs"
MAX_FILES = None  # None이면 모든 파일 업로드, 숫자면 해당 개수만 업로드
UPLOAD_DELAY = 2  # API 호출 간 대기 시간 (초)

# 페이지 설정
PARENT_PAGE_ID = None  # 부모 페이지 ID (선택사항)
PAGE_TEMPLATE = """
<p><strong>논문 정보:</strong></p>
<ul>
    <li><strong>제목:</strong> {title}</li>
    <li><strong>파일:</strong> {filename}</li>
    <li><strong>업로드 시간:</strong> {upload_time}</li>
</ul>

<p><strong>첨부파일:</strong></p>
<p>아래 첨부파일에서 PDF를 확인하실 수 있습니다.</p>
"""

