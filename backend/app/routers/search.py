from fastapi import APIRouter, Query, HTTPException
from pydantic import BaseModel
import httpx
import os

router = APIRouter(prefix="/api/search", tags=["search"])


class SearchResult(BaseModel):
    title: str
    link: str
    snippet: str
    displayLink: str = ""


class SearchResponse(BaseModel):
    query: str
    totalResults: int
    results: list[SearchResult]


@router.get("/google", response_model=SearchResponse)
async def google_search(
    q: str = Query(..., description="검색 질의"),
    num: int = Query(10, ge=1, le=10, description="결과 수")
):
    """
    구글 검색 API 호출

    - **q**: 검색어 (필수)
    - **num**: 반환할 결과 수 (1~10, 기본값: 10)

    ## 설정 방법
    1. API 키 발급: https://console.cloud.google.com/apis/credentials
    2. Search Engine ID 생성: https://programmablesearchengine.google.com/controlpanel/all
    3. .env 파일에 다음 추가:
       - GOOGLE_API_KEY=your_api_key_here
       - GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id_here

    ## 할당량
    - 무료: 하루 100회 쿼리
    - 초과 시: 429 에러 반환
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    search_engine_id = os.getenv("GOOGLE_SEARCH_ENGINE_ID")

    # API 키 유효성 검사 (플레이스홀더 체크)
    if not api_key or not search_engine_id or \
       api_key == "your_api_key_here" or search_engine_id == "your_search_engine_id_here":
        # API 키가 없으면 더미 데이터 반환 (개발용)
        return SearchResponse(
            query=q,
            totalResults=0,
            results=[]
        )

    # Google Custom Search API 호출
    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": api_key,
        "cx": search_engine_id,
        "q": q,
        "num": num,
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            data = response.json()

        # 결과 파싱
        items = data.get("items", [])
        results = [
            SearchResult(
                title=item.get("title", ""),
                link=item.get("link", ""),
                snippet=item.get("snippet", ""),
                displayLink=item.get("displayLink", "")
            )
            for item in items
        ]

        total = int(data.get("searchInformation", {}).get("totalResults", 0))

        return SearchResponse(
            query=q,
            totalResults=total,
            results=results
        )

    except httpx.HTTPStatusError as e:
        if e.response.status_code == 429:
            raise HTTPException(
                status_code=429,
                detail="일일 할당량을 초과했습니다. Google Custom Search API는 무료로 하루 100회 쿼리를 제공합니다."
            )
        elif e.response.status_code == 403:
            raise HTTPException(
                status_code=403,
                detail="API 키가 유효하지 않거나 권한이 없습니다."
            )
        raise HTTPException(
            status_code=500,
            detail=f"검색 API 오류가 발생했습니다: {str(e)}"
        )
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="검색 요청 시간이 초과되었습니다."
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"예기치 않은 오류가 발생했습니다: {str(e)}"
        )
