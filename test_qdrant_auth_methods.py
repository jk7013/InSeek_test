#!/usr/bin/env python3
"""
Qdrant 인증 방식 테스트 스크립트
"""
import os
import requests
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_different_auth_methods():
    """다양한 인증 방식 테스트"""
    
    qdrant_url = os.getenv("QDRANT_URL")
    qdrant_api_key = os.getenv("QDRANT_API_KEY")
    
    if not qdrant_url or not qdrant_api_key:
        logger.error("❌ 환경변수가 설정되지 않았습니다!")
        return False
    
    logger.info(f"📍 URL: {qdrant_url}")
    logger.info(f"🔑 API Key: {qdrant_api_key[:20]}...")
    
    # 다양한 인증 방식 테스트
    auth_methods = [
        {
            "name": "Authorization Bearer",
            "headers": {
                "Authorization": f"Bearer {qdrant_api_key}",
                "Content-Type": "application/json"
            }
        },
        {
            "name": "api-key 헤더",
            "headers": {
                "api-key": qdrant_api_key,
                "Content-Type": "application/json"
            }
        },
        {
            "name": "X-API-Key 헤더",
            "headers": {
                "X-API-Key": qdrant_api_key,
                "Content-Type": "application/json"
            }
        },
        {
            "name": "Authorization Basic",
            "headers": {
                "Authorization": f"Basic {qdrant_api_key}",
                "Content-Type": "application/json"
            }
        }
    ]
    
    for method in auth_methods:
        logger.info(f"\n🧪 {method['name']} 방식 테스트 중...")
        
        try:
            response = requests.get(
                f"{qdrant_url}/collections",
                headers=method['headers'],
                timeout=10
            )
            
            logger.info(f"  상태 코드: {response.status_code}")
            
            if response.status_code == 200:
                logger.info(f"✅ {method['name']} 방식 성공!")
                return method
            elif response.status_code == 401:
                logger.warning(f"⚠️ {method['name']} 방식: 인증 실패")
            elif response.status_code == 403:
                logger.warning(f"⚠️ {method['name']} 방식: 권한 없음")
            else:
                logger.warning(f"⚠️ {method['name']} 방식: {response.status_code} - {response.text}")
                
        except Exception as e:
            logger.error(f"❌ {method['name']} 방식 오류: {e}")
    
    return None

def test_qdrant_cloud_specific():
    """Qdrant Cloud 특화 테스트"""
    qdrant_url = os.getenv("QDRANT_URL")
    qdrant_api_key = os.getenv("QDRANT_API_KEY")
    
    logger.info("\n☁️ Qdrant Cloud 특화 테스트...")
    
    # Qdrant Cloud는 보통 /api/v1 경로를 사용
    api_endpoints = [
        f"{qdrant_url}/collections",
        f"{qdrant_url}/api/v1/collections",
        f"{qdrant_url}/api/collections"
    ]
    
    for endpoint in api_endpoints:
        logger.info(f"\n🔍 엔드포인트 테스트: {endpoint}")
        
        try:
            response = requests.get(
                endpoint,
                headers={
                    "api-key": qdrant_api_key,
                    "Content-Type": "application/json"
                },
                timeout=10
            )
            
            logger.info(f"  상태 코드: {response.status_code}")
            if response.status_code != 404:
                logger.info(f"  응답: {response.text[:200]}...")
                
        except Exception as e:
            logger.error(f"❌ 엔드포인트 오류: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("🔐 Qdrant 인증 방식 테스트")
    print("=" * 60)
    
    # 1. 다양한 인증 방식 테스트
    working_method = test_different_auth_methods()
    
    if working_method:
        print(f"\n✅ 작동하는 인증 방식: {working_method['name']}")
    else:
        print("\n❌ 모든 인증 방식 실패")
    
    # 2. Qdrant Cloud 특화 테스트
    test_qdrant_cloud_specific()



