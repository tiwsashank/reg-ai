# week1_ema.py — Fetch EMA guidance using Tavily search
import os
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def get_ema_guidance(therapeutic_area="oncology", limit=5):
    """Search EMA for latest guidance documents."""
    try:
        query = f"EMA European Medicines Agency guidance {therapeutic_area} 2025 2026"
        results = tavily.search(query, max_results=limit, search_depth="basic")
        docs = []
        for r in results.get("results", []):
            if "ema.europa.eu" in r.get("url", "") or "european" in r.get("content", "").lower():
                docs.append({
                    "title": r.get("title", "N/A"),
                    "summary": r.get("content", "")[:400],
                    "url": r.get("url", "N/A"),
                    "source": "EMA",
                    "date": "Recent"
                })
        return docs
    except Exception as e:
        print(f"EMA Tavily error: {e}")
        return []

def get_ema_news():
    """Get latest EMA regulatory news."""
    try:
        results = tavily.search(
            "EMA European Medicines Agency regulatory news approval 2026",
            max_results=5,
            search_depth="basic"
        )
        docs = []
        for r in results.get("results", []):
            docs.append({
                "title": r.get("title", "N/A"),
                "summary": r.get("content", "")[:300],
                "url": r.get("url", "N/A"),
                "source": "EMA",
                "date": "Recent"
            })
        return docs
    except Exception as e:
        print(f"EMA news error: {e}")
        return []

if __name__ == "__main__":
    print("Testing EMA via Tavily...")
    docs = get_ema_guidance("oncology")
    for d in docs[:3]:
        print(f"  {d['title'][:80]}")
    print("\nEMA news:")
    news = get_ema_news()
    for d in news[:3]:
        print(f"  {d['title'][:80]}")