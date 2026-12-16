
"""External search, URL summarization, image search, weather and currency."""

import asyncio
import ipaddress
import socket
from urllib.parse import urlparse

import httpx
from html.parser import HTMLParser


TIMEOUT = 20.0


class PageTextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "nav", "footer", "header"):
            self.skip = True

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "nav", "footer", "header"):
            self.skip = False

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.parts.append(data.strip())


# --------------------------------------------------
# WEB SEARCH
# --------------------------------------------------

async def search_web(query: str):
    async with httpx.AsyncClient(
        timeout=TIMEOUT,
        follow_redirects=True
    ) as client:

        response = await client.get(
            "https://api.duckduckgo.com/",
            params={
                "q": query,
                "format": "json",
                "no_html": 1,
                "skip_disambig": 1,
            },
            headers={"User-Agent": "NovaAI/1.0"},
        )

        response.raise_for_status()
        data = response.json()

    results = []

    if data.get("AbstractText"):
        results.append({
            "title": data.get("Heading", query),
            "snippet": data["AbstractText"],
            "url": data.get("AbstractURL", ""),
        })

    def collect(items):
        for item in items:
            if item.get("Text") and item.get("FirstURL"):
                results.append({
                    "title": item["Text"][:120],
                    "snippet": item["Text"],
                    "url": item["FirstURL"],
                })

            collect(item.get("Topics", []))

    collect(data.get("RelatedTopics", []))

    return {
        "query": query,
        "results": results[:10],
        "source": "DuckDuckGo",
        "note": "Some searches may return limited results."
    }


# --------------------------------------------------
# IMAGE SEARCH
# --------------------------------------------------

async def search_images(query: str):

    if not query.strip():
        raise ValueError("Please enter an image search query.")

    headers = {
        "User-Agent": "NovaAI/1.0 (image search)",
        "Accept": "application/json",
    }

    async with httpx.AsyncClient(
        timeout=TIMEOUT,
        follow_redirects=True,
        headers=headers,
    ) as client:

        # OPENVERSE IMAGE SEARCH
        async def search_openverse():

            try:
                response = await client.get(
                    "https://api.openverse.org/v1/images/",
                    params={
                        "q": query,
                        "page_size": 20,
                    },
                )

                response.raise_for_status()
                data = response.json()

                results = []

                for item in data.get("results", []):

                    image_url = (
                        item.get("thumbnail")
                        or item.get("url")
                    )

                    if image_url:
                        results.append({
                            "title": item.get("title") or "Image",
                            "image": image_url,
                            "source": (
                                item.get("foreign_landing_url")
                                or item.get("detail_url")
                                or item.get("url", "")
                            ),
                            "provider": "Openverse",
                            "license": item.get("license", ""),
                        })

                print("OPENVERSE RESULTS:", len(results))

                return results

            except Exception as e:
                print("Openverse search error:", str(e))
                return []

        # WIKIMEDIA IMAGE SEARCH
        async def search_wikimedia():

            try:
                response = await client.get(
                    "https://commons.wikimedia.org/w/api.php",
                    params={
                        "action": "query",
                        "generator": "search",
                        "gsrsearch": query,
                        "gsrnamespace": 6,
                        "gsrlimit": 20,
                        "prop": "imageinfo",
                        "iiprop": "url",
                        "iiurlwidth": 500,
                        "format": "json",
                    },
                )

                response.raise_for_status()
                data = response.json()

                results = []

                pages = (
                    data.get("query", {})
                    .get("pages", {})
                    .values()
                )

                for page in pages:

                    info = page.get("imageinfo", [{}])[0]

                    image_url = (
                        info.get("thumburl")
                        or info.get("url", "")
                    )

                    if image_url:
                        results.append({
                            "title": page.get("title", ""),
                            "image": image_url,
                            "source": info.get("descriptionurl", ""),
                            "provider": "Wikimedia Commons",
                            "license": "",
                        })

                print("WIKIMEDIA RESULTS:", len(results))

                return results

            except Exception as e:
                print("Wikimedia search error:", str(e))
                return []

        # SEARCH BOTH PROVIDERS AT THE SAME TIME
        openverse_results, wikimedia_results = await asyncio.gather(
            search_openverse(),
            search_wikimedia(),
        )

    # COMBINE RESULTS
    combined_results = openverse_results + wikimedia_results

    # REMOVE DUPLICATE IMAGES
    unique_results = []
    seen_images = set()

    for item in combined_results:

        image_url = item.get("image", "")

        if image_url and image_url not in seen_images:

            seen_images.add(image_url)
            unique_results.append(item)

    print("IMAGE SEARCH QUERY:", query)
    print("OPENVERSE RESULTS:", len(openverse_results))
    print("WIKIMEDIA RESULTS:", len(wikimedia_results))
    print("TOTAL UNIQUE IMAGES:", len(unique_results))

    return {
        "query": query,
        "results": unique_results,
        "total": len(unique_results),
        "source": "Openverse + Wikimedia Commons",
    }


# --------------------------------------------------
# URL VALIDATION
# --------------------------------------------------

def validate_public_url(url: str):

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("Enter a valid public HTTP or HTTPS URL.")

    try:
        addresses = socket.getaddrinfo(parsed.hostname, None)

        for address in addresses:

            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                raise ValueError("Private or local URLs are not allowed.")

    except socket.gaierror:
        raise ValueError("Website address could not be found.")


# --------------------------------------------------
# URL SUMMARIZATION
# --------------------------------------------------

async def summarize_url(url: str):

    validate_public_url(url)

    async with httpx.AsyncClient(
        timeout=TIMEOUT,
        follow_redirects=False,
        headers={"User-Agent": "Mozilla/5.0 NovaAI/1.0"},
    ) as client:

        response = await client.get(url)
        response.raise_for_status()

    content_type = response.headers.get("content-type", "")

    if "text/html" not in content_type:
        raise ValueError("This link does not contain a readable HTML page.")

    parser = PageTextParser()
    parser.feed(response.text)

    text = " ".join(parser.parts)

    if not text:
        raise ValueError("No readable text was found on this page.")

    return {
        "url": url,
        "title": response.url.host,
        "content": text[:12000],
        "note": "Page text extracted. This is not yet an AI-generated summary."
    }


# --------------------------------------------------
# WEATHER
# --------------------------------------------------

async def get_weather(location: str):

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:

        geo = await client.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={
                "name": location,
                "count": 1,
                "language": "en",
                "format": "json",
            }
        )

        geo.raise_for_status()

        places = geo.json().get("results", [])

        if not places:
            raise ValueError("Location not found.")

        place = places[0]

        weather = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": (
                    "temperature_2m,relative_humidity_2m,"
                    "apparent_temperature,precipitation,"
                    "weather_code,wind_speed_10m"
                ),
                "daily": (
                    "temperature_2m_max,temperature_2m_min,"
                    "precipitation_probability_max"
                ),
                "timezone": "auto",
                "forecast_days": 3,
            }
        )

        weather.raise_for_status()

    weather_data = weather.json()

    return {
        "location": f'{place["name"]}, {place.get("country", "")}',
        "current": weather_data.get("current", {}),
        "forecast": weather_data.get("daily", {}),
        "source": "Open-Meteo",
        "source_url": "https://open-meteo.com/"
    }


# --------------------------------------------------
# CURRENCY CONVERSION
# --------------------------------------------------

async def get_currency(base: str, target: str):

    base = base.upper().strip()
    target = target.upper().strip()

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:

        response = await client.get(
            "https://api.frankfurter.app/latest",
            params={
                "from": base,
                "to": target,
            }
        )

        response.raise_for_status()
        data = response.json()

    rate = data.get("rates", {}).get(target)

    if rate is None:
        raise ValueError("Currency code not supported.")

    return {
        "base": base,
        "target": target,
        "rate": rate,
        "date": data.get("date"),
        "source": "Frankfurter (ECB reference rates)",
        "source_url": "https://www.frankfurter.app/"
    }
