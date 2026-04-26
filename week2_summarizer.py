# week2_summarizer.py — AI summarization + impact analysis
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def summarize_guidance(document, agency="FDA"):
    """Summarize a regulatory guidance document using GPT-4o."""
    try:
        content = f"""Title: {document.get('title', 'N/A')}
Date: {document.get('date', 'N/A')}
Abstract/Summary: {document.get('abstract') or document.get('summary', 'N/A')}
Type: {document.get('type', 'N/A')}"""

        prompt = f"""You are a regulatory affairs expert. Summarize this {agency} regulatory document for a clinical trial team.

DOCUMENT:
{content}

Return JSON with exactly these fields:
- title: string
- agency: FDA or EMA
- date: string
- therapeutic_areas: list of strings (e.g. ["Oncology", "Cardiology"])
- document_type: string (e.g. "Guidance", "Advisory Committee", "Drug Approval", "Safety Alert")
- key_points: list of 3-5 most important points
- impact_on_trials: list of 2-3 specific impacts on clinical trial teams
- urgency: HIGH / MEDIUM / LOW
- summary: 2-3 sentence plain English summary
- action_required: YES / NO / REVIEW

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
        print(f"Summarization error: {e}")
        return {"title": document.get('title', 'N/A'), "summary": "Could not summarize", "urgency": "LOW"}

def analyze_trial_impact(guidance_summary, trial_profile):
    """Analyze how a guidance document impacts a specific trial."""
    try:
        prompt = f"""You are a regulatory affairs expert. Analyze how this regulatory guidance impacts the given clinical trial.

GUIDANCE SUMMARY:
{json.dumps(guidance_summary, indent=2)}

TRIAL PROFILE:
{json.dumps(trial_profile, indent=2)}

Return JSON with:
- impact_level: HIGH / MEDIUM / LOW / NONE
- affected_sections: list of trial sections affected (e.g. ["Protocol", "Informed Consent", "Safety Reporting"])
- required_actions: list of specific actions the trial team must take
- deadline: string (if mentioned, otherwise "No specific deadline")
- reasoning: 2-3 sentence explanation of why this guidance affects the trial
- recommendation: one specific actionable recommendation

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
        print(f"Impact analysis error: {e}")
        return {"impact_level": "LOW", "reasoning": "Could not analyze impact"}

def batch_summarize(documents, agency="FDA"):
    """Summarize multiple documents."""
    summaries = []
    for i, doc in enumerate(documents):
        print(f"  Summarizing {i+1}/{len(documents)}: {doc.get('title','')[:50]}...")
        summary = summarize_guidance(doc, agency)
        summary['url'] = doc.get('url', '')
        summaries.append(summary)
    return summaries

if __name__ == "__main__":
    from week1_fda import get_fda_latest

    print("Testing AI summarization...")
    docs = get_fda_latest(limit=2)

    if docs:
        print(f"\nSummarizing: {docs[0]['title'][:60]}")
        summary = summarize_guidance(docs[0], "FDA")
        print(f"Summary: {summary.get('summary','')}")
        print(f"Urgency: {summary.get('urgency','')}")
        print(f"Key points: {summary.get('key_points',[])}")
        print(f"Impact on trials: {summary.get('impact_on_trials',[])}")

        # Test impact analysis
        print("\nTesting trial impact analysis...")
        trial = {
            "trial_name": "Phase 2 Oncology Study",
            "therapeutic_area": "Oncology",
            "phase": "Phase 2",
            "indication": "Non-Small Cell Lung Cancer",
            "sponsor": "Example Pharma",
            "status": "Ongoing"
        }
        impact = analyze_trial_impact(summary, trial)
        print(f"Impact Level: {impact.get('impact_level','')}")
        print(f"Reasoning: {impact.get('reasoning','')}")
        print(f"Actions: {impact.get('required_actions',[])}")