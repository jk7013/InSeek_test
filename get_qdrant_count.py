import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.http import models

load_dotenv()

client = QdrantClient(url=os.getenv("QDRANT_URL"), api_key=os.getenv("QDRANT_API_KEY"))
collection = os.getenv("QDRANT_COLLECTION", "youngin")

try:
    count = client.count(collection, exact=True).count
    print(f"youngin 컬렉션 현재 포인트 수: {count}")
except Exception as e:
    print(f"카운트 조회 실패: {e}")



