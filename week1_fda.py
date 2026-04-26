# week1_fda.py — Fetch FDA and EMA guidance documents
import requests
import feedparser
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

def get_federal_register_guidance(query="clinical trial", days_back=60, limit=10):
    """Fetch FDA guidance from Federal Register."""
    try:
        end_date = datetime.now().strftime("%Y-%m-%d")
        start_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
        url = "https://www.federalregister.gov/api/v1/documents.json"
        params = {
            "conditions[agencies][]": "food-and-drug-administration",
            "conditions[publication_date][gte]": start_date,
            "conditions[publication_date][lte]": end_date,
            "fields[]": ["title", "abstract", "publication_date", "html_url", "document_number", "type"],
            "per_page": limit,
            "order": "newest"
        }
        if query:
            params["conditions[term]"] = query
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        results = []
        for doc in data.get("results", []):
            results.append({
                "title": doc.get("title", "N/A"),
                "abstract": doc.get("abstract", "")[:500] if doc.get("abstract") else "",
                "date": doc.get("publication_date", "N/A"),
                "url": doc.get("html_url", "N/A"),
                "type": doc.get("type", "N/A"),
                "source": "FDA"
            })
        return results
    except Exception as e:
        print(f"Federal Register error: {e}")
        return []

def get_fda_latest(limit=10):
    """Fetch latest FDA documents regardless of topic."""
    try:
        url = "https://www.federalregister.gov/api/v1/documents.json"
        params = {
            "conditions[agencies][]": "food-and-drug-administration",
            "fields[]": ["title", "abstract", "publication_date", "html_url", "type"],
            "per_page": limit,
            "order": "newest"
        }
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        results = []
        for doc in data.get("results", []):
            results.append({
                "title": doc.get("title", "N/A"),
                "abstract": doc.get("abstract", "")[:500] if doc.get("abstract") else "",
                "date": doc.get("publication_date", "N/A"),
                "url": doc.get("html_url", "N/A"),
                "type": doc.get("type", "N/A"),
                "source": "FDA"
            })
        return results
    except Exception as e:
        print(f"FDA latest error: {e}")
        return []

def get_ema_guidance():
    """Fetch EMA guidance via RSS feed."""
    try:
        # Try multiple EMA RSS feeds
        feeds = [
            "https://www.ema.europa.eu/en/rss-feeds/scientific-guidelines-rss.xml",
            "https://www.ema.europa.eu/en/rss-feeds/press-releases-rss.xml",
            "https://www.ema.europa.eu/en/rss-feeds/news-rss.xml"
        ]
        results = []
        for rss_url in feeds:
            try:
                feed = feedparser.parse(rss_url)
                for entry in feed.entries[:5]:
                    results.append({
                        "title": entry.get("title", "N/A"),
                        "summary": entry.get("summary", "")[:400] if entry.get("summary") else "",
                        "date": entry.get("published", "N/A"),
                        "url": entry.get("link", "N/A"),
                        "source": "EMA"
                    })
                if results:
                    break
            except:
                continue
        return results
    except Exception as e:
        print(f"EMA RSS error: {e}")
        return []

def get_fda_drug_approvals(limit=5):
    """Fetch recent FDA drug approvals."""
    try:
        url = "https://api.fda.gov/drug/drugsfda.json"
        params = {"limit": limit, "sort": "submissions.submission_status_date:desc"}
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        results = []
        for item in data.get("results", []):
            brand_names = item.get("openfda", {}).get("brand_name", ["Unknown"])
            generic_names = item.get("openfda", {}).get("generic_name", [""])
            results.append({
                "title": f"{brand_names[0]} ({generic_names[0] if generic_names else 'N/A'})",
                "sponsor": item.get("sponsor_name", "N/A"),
                "application": item.get("application_number", "N/A"),
                "source": "FDA Drug Approval",
                "date": "Recent"
            })
        return results
    except Exception as e:
        print(f"FDA drug approval error: {e}")
        return []

def fetch_document_content(url):
    """Fetch full content of a document URL."""
    try:
        from bs4 import BeautifulSoup
        response = requests.get(url, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        # Remove scripts and styles
        for tag in soup(['script', 'style', 'nav', 'footer', 'header']):
            tag.decompose()
        text = soup.get_text(separator=' ', strip=True)
        # Clean up whitespace
        import re
        text = re.sub(r'\s+', ' ', text)
        return text[:5000]
    except Exception as e:
        return f"Could not fetch content: {e}"

if __name__ == "__main__":
    print("=" * 50)
    print("TESTING FDA + EMA DATA SOURCES")
    print("=" * 50)

    print("\n1. FDA Latest Documents:")
    docs = get_fda_latest(limit=5)
    for d in docs:
        print(f"  [{d['date']}] {d['title'][:80]}")

    print("\n2. FDA Guidance — Clinical Trials:")
    guidance = get_federal_register_guidance("guidance clinical trial", days_back=90)
    for d in guidance[:3]:
        print(f"  [{d['date']}] {d['title'][:80]}")

    print("\n3. EMA Documents:")
    ema = get_ema_guidance()
    for d in ema[:3]:
        print(f"  {d['title'][:80]}")

    print("\n4. FDA Drug Approvals:")
    approvals = get_fda_drug_approvals()
    for d in approvals[:3]:
        print(f"  {d['title'][:60]} — {d['sponsor']}")
