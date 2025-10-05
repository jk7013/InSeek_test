-- InSeek PostgreSQL 초기화 스크립트

-- PGVector 확장 활성화
CREATE EXTENSION IF NOT EXISTS vector;

-- 문서 테이블 생성
CREATE TABLE IF NOT EXISTS documents (
    id SERIAL PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    content TEXT NOT NULL,
    government VARCHAR(100),
    category VARCHAR(100),
    url VARCHAR(500),
    date DATE,
    embedding vector(1024),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 사용자 테이블 생성
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    department VARCHAR(100),
    role VARCHAR(100),
    email VARCHAR(200),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 검색 로그 테이블 생성
CREATE TABLE IF NOT EXISTS search_logs (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100),
    query TEXT NOT NULL,
    results_count INTEGER,
    search_time FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 알림 테이블 생성
CREATE TABLE IF NOT EXISTS notifications (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL,
    notification_type VARCHAR(50) NOT NULL,
    message TEXT NOT NULL,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'sent'
);

-- 워크플로우 테이블 생성
CREATE TABLE IF NOT EXISTS workflows (
    id SERIAL PRIMARY KEY,
    workflow_id VARCHAR(100) UNIQUE NOT NULL,
    user_id VARCHAR(100) NOT NULL,
    task_type VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    priority VARCHAR(20) DEFAULT 'medium',
    status VARCHAR(20) DEFAULT 'created',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 인덱스 생성
CREATE INDEX IF NOT EXISTS idx_documents_government ON documents(government);
CREATE INDEX IF NOT EXISTS idx_documents_category ON documents(category);
CREATE INDEX IF NOT EXISTS idx_documents_date ON documents(date);
CREATE INDEX IF NOT EXISTS idx_search_logs_user_id ON search_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_search_logs_created_at ON search_logs(created_at);
CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON notifications(user_id);
CREATE INDEX IF NOT EXISTS idx_workflows_user_id ON workflows(user_id);

-- 샘플 데이터 삽입
INSERT INTO documents (title, content, government, category, url, date) VALUES
('서울시 행정조직 및 정원에 관한 조례', '서울특별시의 행정조직과 정원에 관한 조례입니다...', '서울', '행정일반', 'http://example.com/seoul-org', '2024-01-01'),
('부산시 복지정책 기본조례', '부산광역시의 복지정책 기본조례입니다...', '부산', '복지보건', 'http://example.com/busan-welfare', '2024-01-02'),
('대구시 환경보전 조례', '대구광역시의 환경보전에 관한 조례입니다...', '대구', '환경안전', 'http://example.com/daegu-env', '2024-01-03'),
('인천시 도시계획 조례', '인천광역시의 도시계획에 관한 조례입니다...', '인천', '도시계획', 'http://example.com/incheon-plan', '2024-01-04'),
('광주시 경제발전 조례', '광주광역시의 경제발전에 관한 조례입니다...', '광주', '경제산업', 'http://example.com/gwangju-econ', '2024-01-05');

-- 샘플 사용자 데이터
INSERT INTO users (user_id, name, department, role, email) VALUES
('user001', '김철수', '행정과', '주무관', 'kim@example.com'),
('user002', '이영희', '복지과', '팀장', 'lee@example.com'),
('user003', '박민수', '환경과', '사무관', 'park@example.com');

-- 업데이트 트리거 함수
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 업데이트 트리거 생성
CREATE TRIGGER update_documents_updated_at BEFORE UPDATE ON documents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_workflows_updated_at BEFORE UPDATE ON workflows
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

