from typing import List, Dict, Any
import httpx
from app.config import settings

class LLMAnalystBriefGenerator:
    """
    Generates natural-language analyst briefs explaining security alerts.
    Calls OpenAI GPT API when configured, with a guaranteed, zero-latency
    deterministic rule-based fallback template engine.
    """

    def generate_brief(
        self,
        entity_id: str,
        anomaly_type: str,
        risk_score: float,
        top_factors: List[Dict[str, Any]],
        event_details: Dict[str, Any],
        cold_start_info: Dict[str, Any] = None
    ) -> str:
        
        # 1. Try OpenAI / LLM call if enabled & API key set
        if settings.ENABLE_LLM_BRIEF and settings.OPENAI_API_KEY:
            try:
                llm_response = self._call_openai(entity_id, anomaly_type, risk_score, top_factors, event_details, cold_start_info)
                if llm_response:
                    return llm_response
            except Exception as e:
                print(f"Warning: LLM Brief generation failed ({e}), switching to rule-based fallback.")

        # 2. Structured Rule-Based Brief Fallback
        return self._rule_based_fallback(entity_id, anomaly_type, risk_score, top_factors, event_details, cold_start_info)

    def _call_openai(
        self,
        entity_id: str,
        anomaly_type: str,
        risk_score: float,
        top_factors: List[Dict[str, Any]],
        event_details: Dict[str, Any],
        cold_start_info: Dict[str, Any] = None
    ) -> str:
        cold_note = ""
        if cold_start_info and cold_start_info.get("cold_start_blended"):
            evt_cnt = cold_start_info.get("event_count", 0)
            cold_note = f"\nNote: Limited history ({evt_cnt} events) — score blended with population baseline."

        prompt = f"""
You are a Senior Cybersecurity Incident Responder. Write a concise 3-bullet SOC analyst brief for an anomaly alert:
Entity ID: {entity_id}
Threat Category: {anomaly_type}
Calibrated Risk Score: {risk_score:.1f} / 100.0
Top Contributing Feature Factors: {top_factors}
Event Context: {event_details}{cold_note}

Format as exactly 3 concise bullet points:
- Bullet 1: What occurred (Entity, location, timing, auth method).
- Bullet 2: Why it is anomalous (Specific baseline deviation metrics).
- Bullet 3: Recommended SOC Analyst Action.
Keep total response under 100 words.
"""
        headers = {
            "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": settings.LLM_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
            "max_tokens": 150
        }

        with httpx.Client(timeout=4.0) as client:
            resp = client.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)
            if resp.status_code == 200:
                data = resp.json()
                return data["choices"][0]["message"]["content"].strip()
        return None

    def _rule_based_fallback(
        self,
        entity_id: str,
        anomaly_type: str,
        risk_score: float,
        top_factors: List[Dict[str, Any]],
        event_details: Dict[str, Any],
        cold_start_info: Dict[str, Any] = None
    ) -> str:
        factor_desc = ", ".join([f"{f['feature']} ({f['value']})" for f in top_factors[:2]])
        source_ip = event_details.get("source_ip", "Unknown IP")
        geo = event_details.get("geo_location", "Unknown Location")
        resource = event_details.get("resource_accessed", "system endpoint")

        cold_note = ""
        if cold_start_info and cold_start_info.get("cold_start_blended"):
            evt_cnt = cold_start_info.get("event_count", 0)
            cold_note = f" Note: Limited history ({evt_cnt} events) — score blended with population baseline."

        bullet1 = f"• Incident Detection: Entity '{entity_id}' triggered a high-severity {anomaly_type} alert (Risk Score: {risk_score:.1f}/100) while accessing {resource} from {geo} ({source_ip})."
        bullet2 = f"• Behavioral Anomaly: Dominant baseline deviation factors include {factor_desc}.{cold_note}"
        bullet3 = f"• Recommended SOC Action: Revoke active session tokens for '{entity_id}', challenge auth via OOB MFA, and review recent egress logs."

        return f"{bullet1}\n{bullet2}\n{bullet3}"
