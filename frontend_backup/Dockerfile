# =============================================================================
# InSeek React 프론트엔드 Dockerfile
# =============================================================================

# 베이스 이미지 (Node.js 18)
FROM node:18-alpine

# 작업 디렉토리 설정
WORKDIR /app

# 시스템 패키지 업데이트
RUN apk update && apk add --no-cache git

# package.json과 package-lock.json 복사
COPY package*.json ./

# 의존성 설치
RUN npm ci --only=production

# 소스 코드 복사
COPY . .

# React 앱 빌드
RUN npm run build

# 개발 서버 실행을 위한 의존성 설치
RUN npm install

# 포트 노출
EXPOSE 3000

# 개발 서버 실행
CMD ["npm", "start"]

