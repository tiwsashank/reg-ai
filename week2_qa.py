# week2_qa.py — RAG-powered Q&A on regulatory guidance
import os
import json
from openai import OpenAI
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def answer_regulatory_question(question, context_docs=None):
    """Answer a regulatory question using live search + GPT-4o."""
    try:
        # Search for relevant information
        print(f"  Searching for: {question[:60]}...")
        search_results = tavily.search(
            f"FDA EMA regulatory {question}",
            max_results=5,
            search_depth="basic"
        )

        # Build context from search results
        context = ""
        sources = []
        for r in search_results.get("results", []):
            context += f"\nSource: {r.get('title','')}\n{r.get('content','')[:400]}\n"
            sources.append({"title": r.get("title",""), "url": r.get("url","")})

        # Add any provided context docs
        if context_docs:
            for doc in context_docs[:3]:
                context += f"\nDocument: {doc.get('title','')}\n{doc.get('summary','')}\n"

        prompt = f"""You are a regulatory affairs expert with deep knowledge of FDA and EMA guidelines.

Answer this question based on the provided context and your knowledge:

QUESTION: {question}

CONTEXT FROM RECENT REGULATORY SOURCES:
{context}

Provide a clear, accurate answer. Return JSON with:
- answer: detailed answer to the question (3-5 sentences)
- confidence: HIGH / MEDIUM / LOW
- key_references: list of relevant regulations or guidelines mentioned
- caveats: any important limitations or caveats
- follow_up: one suggested follow-up question

Return ONLY valid JSON."""

        response = client.chat.completions.create(
            model="gpt-4o",
            temperature=0,
            messages=[{"role": "user", "content": prompt}]
        )
        content = response.choices[0].message.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        result = json.loads(content)
        result['sources'] = sources
        return result
    except Exception as e:
        print(f"Q&A error: {e}")
        return {"answer": f"Error: {e}", "confidence": "LOW", "sources": []}

def compare_fda_ema(topic):
    """Compare FDA and EMA positions on a regulatory topic."""
    try:
        prompt_fda = f"FDA position requirements on {topic} clinical trials 2025 2026"
        prompt_ema = f"EMA European Medicines Agency requirements on {topic} clinical trials 2025 2026"

        fda_search = tavily.search(prompt_fda, max_results=3)
        ema_search = tavily.search(prompt_ema, max_results=3)

        fda_context = "\n".join([r.get("content","")[:300] for r in fda_search.get("results",[])])
        ema_context = "\n".join([r.get("content","")[:300] for r in ema_search.get("results",[])])

        prompt = f"""Compare FDA and EMA regulatory requirements on: {topic}

FDA SOURCES:
{fda_context}

EMA SOURCES:
{ema_context}

Return JSON with:
- topic: string
- fda_position: 2-3 sentence summary of FDA requirements
- ema_position: 2-3 sentence summary of EMA requirements
- key_differences: list of main differences
- harmonized_areas: list of areas where FDA and EMA agree
- recommendation: practical advice for a global trial team

Return ONLY valid JSON."""

        response = client.chat.completions.create(
            model="gpt-4o",
            temperature=0,
            messages=[{"role": "user", "content": prompt}]
        )
        content = response.choices[0].message.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        return json.loads(content)
    except Exception as e:
        print(f"Compare error: {e}")
        return {"topic": topic, "fda_position": "Error", "ema_position": "Error"}

if __name__ == "__main__":
    print("Testing Regulatory Q&A...")

    q1 = "What are the FDA requirements for DSMB in oncology trials?"
    print(f"\nQ: {q1}")
    result = answer_regulatory_question(q1)
    print(f"A: {result.get('answer','')[:200]}")
    print(f"Confidence: {result.get('confidence','')}")

    print("\nTesting FDA vs EMA comparison...")
    comparison = compare_fda_ema("informed consent procedures")
    print(f"Key differences: {comparison.get('key_differences',[])[:2]}")