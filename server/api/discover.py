from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from services.database import get_articles, get_article_by_id
import logging

router = APIRouter(prefix="/discover", tags=["发现"])
logger = logging.getLogger(__name__)

@router.get("/articles")
async def get_articles_list(
    category: Optional[str] = Query(None),
    page: int = Query(1, ge=1)
):
    articles = await get_articles(category, page)
    return {"articles": articles}

@router.get("/articles/{article_id}")
async def get_article(article_id: str):
    article = await get_article_by_id(article_id)
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    return {"article": article}
