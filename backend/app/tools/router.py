"""Nova AI web and live-information tools."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from ..deps import get_current_user
from ..models import User
from . import service

router = APIRouter(prefix="/tools", tags=["tools"])


class SearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=300)


class URLRequest(BaseModel):
    url: str = Field(min_length=8, max_length=2000)


class WeatherRequest(BaseModel):
    location: str = Field(min_length=2, max_length=100)


class CurrencyRequest(BaseModel):
    base: str = "USD"
    target: str = "INR"


@router.post("/search")
async def web_search(
    body: SearchRequest,
    user: User = Depends(get_current_user)
):
    try:
        return await service.search_web(body.query)
    except Exception as e:
        raise HTTPException(502, f"Search failed: {str(e)}")


@router.post("/summarize")
async def summarize_url(
    body: URLRequest,
    user: User = Depends(get_current_user)
):
    try:
        return await service.summarize_url(body.url)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(502, f"URL reading failed: {str(e)}")


@router.post("/images")
async def search_images(
    body: SearchRequest,
    user: User = Depends(get_current_user)
):
    try:
        return await service.search_images(body.query)
    except Exception as e:
        raise HTTPException(502, f"Image search failed: {str(e)}")


@router.post("/weather")
async def get_weather(
    body: WeatherRequest,
    user: User = Depends(get_current_user)
):
    try:
        return await service.get_weather(body.location)
    except ValueError as e:
        raise HTTPException(404, str(e))
    except Exception as e:
        raise HTTPException(502, f"Weather lookup failed: {str(e)}")


@router.post("/currency")
async def get_currency(
    body: CurrencyRequest,
    user: User = Depends(get_current_user)
):
    try:
        return await service.get_currency(body.base, body.target)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(502, f"Currency lookup failed: {str(e)}")