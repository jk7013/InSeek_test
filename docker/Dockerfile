# =============================================================================
# InSeek Dockerfile
# 크로스 플랫폼 호환성 (Windows/Mac) + 하이브리드 LLM 지원
# =============================================================================

# 베이스 이미지 (Python 3.11)
FROM python:3.11-slim as base

# 시스템 패키지 업데이트 및 필수 패키지 설치
RUN apt-get update && apt-get install -y \
    curl \
    wget \
    git \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 작업 디렉토리 설정
WORKDIR /app

# Python 환경 설정
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# =============================================================================
# 개발 스테이지
# =============================================================================
FROM base as development

# 개발 도구 설치
RUN pip install --no-cache-dir --upgrade pip

# 의존성 파일 복사 및 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 개발 도구 설치
RUN pip install --no-cache-dir \
    black \
    isort \
    flake8 \
    mypy \
    pytest \
    pytest-asyncio

# 소스 코드 복사
COPY . .

# 개발 서버 포트
EXPOSE 8000

# 개발 서버 실행 (기본값)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# =============================================================================
# 프로덕션 스테이지
# =============================================================================
FROM base as production

# 프로덕션 의존성만 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 소스 코드 복사
COPY . .

# 프로덕션 서버 포트
EXPOSE 8000

# 프로덕션 서버 실행
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]

# =============================================================================
# 로컬 LLM 스테이지 (Qwen 2.5 32B 지원)
# =============================================================================
FROM base as local-llm

# CUDA 지원을 위한 추가 패키지 (선택적)
ARG CUDA_SUPPORT=false
RUN if [ "$CUDA_SUPPORT" = "true" ]; then \
        apt-get update && apt-get install -y \
        nvidia-cuda-toolkit \
        && rm -rf /var/lib/apt/lists/*; \
    fi

# 로컬 LLM 관련 패키지 설치
RUN pip install --no-cache-dir --upgrade pip

# 의존성 파일 복사 및 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 로컬 LLM 추가 패키지
RUN pip install --no-cache-dir \
    torch \
    transformers \
    accelerate \
    bitsandbytes \
    optimum

# 소스 코드 복사
COPY . .

# 로컬 LLM 서버 포트
EXPOSE 8000

# 로컬 LLM 서버 실행
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

