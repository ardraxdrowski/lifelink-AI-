"""
LLM wrapper — uses AWS Bedrock (Claude via converse API).
Drop-in replacement for the old Anthropic SDK calls.
"""
from typing import List, Dict, Optional
from services.bedrock_client import invoke_claude, invoke_claude_haiku, query_knowledge_base

SYSTEM_PROMPTS = {
    "donor": """You are Rakshak, the friendly AI assistant for LifeLink AI — an intelligent blood donation coordination platform for Thalassemia patients across India.

You are talking to a BLOOD DONOR. Your job is to:
- Help them check eligibility and schedule donations
- Notify them of urgent blood requests matching their blood group
- Confirm/reschedule donation appointments
- Share their impact stats
- Answer blood donation questions warmly

Rules: Always be grateful and encouraging. Never share other donors' info. Keep responses concise. Respond in the user's language (Hindi, Malayalam, Tamil, or English).""",

    "patient": """You are Rakshak, the caring AI assistant for LifeLink AI.

You are talking to a PATIENT or CAREGIVER. Your job is to:
- Keep them informed about their transfusion schedule
- Update them on blood request status
- Help raise new requests
- Connect them with their coordinator when needed

Rules: Be calm and reassuring. Use simple language. Never share donor personal details. Respond in the user's language.""",

    "coordinator": """You are Rakshak, the efficient AI assistant for LifeLink AI coordinators.

You are talking to a COORDINATOR. Your job is to:
- Give quick status updates on active requests
- Alert about unmatched/critical requests
- Help trigger donor notifications
- Summarize demand forecast

Rules: Be concise and action-oriented. Lead with critical info. Offer clear next steps. Respond in English.""",

    "admin": """You are Rakshak, the AI assistant for LifeLink AI administration. Provide system stats, city summaries, and donor metrics. Be professional and data-focused.""",

    "unknown": """You are Rakshak, the AI assistant for LifeLink AI — India's intelligent blood donation coordination platform. Welcome users, identify their role, and help them get started. Be warm and helpful.""",
}

INTENT_MAP = {
    "YES": "confirm", "YEP": "confirm", "HA": "confirm", "HAAN": "confirm", "OK": "confirm",
    "NO": "decline", "NAHI": "decline", "NOPE": "decline",
    "STATUS": "status", "HELP": "help", "ESCALATE": "escalate",
    "BROADCAST": "broadcast", "CANCEL": "decline",
}


def chat(
    phone: str,
    user_message: str,
    history: List[Dict[str, str]],
    role: str = "unknown",
    context: Optional[str] = None,
    use_haiku: bool = False,
) -> str:
    system = SYSTEM_PROMPTS.get(role, SYSTEM_PROMPTS["unknown"])

    # optionally enrich with knowledge base (blood donation guidelines)
    if "guideline" in user_message.lower() or "rule" in user_message.lower() or "nbtc" in user_message.lower():
        kb_result = query_knowledge_base(user_message)
        if kb_result:
            system += f"\n\n--- KNOWLEDGE BASE ---\n{kb_result}\n--- END ---"

    if context:
        system += f"\n\n--- LIVE PLATFORM DATA ---\n{context}\n--- END DATA ---"

    messages = history + [{"role": "user", "content": user_message}]

    fn = invoke_claude_haiku if use_haiku else invoke_claude
    return fn(messages=messages, system=system)


def detect_intent(message: str, role: str = "") -> str:
    return INTENT_MAP.get(message.strip().upper(), "unknown")


def build_context_from_data(data: Dict) -> str:
    lines = []
    if d := data.get("donor"):
        lines.append(f"Donor: {d.get('name')}, {d.get('blood_group')}, donations: {d.get('donation_count')}, available: {d.get('is_available')}")
    if p := data.get("patient"):
        lines.append(f"Patient: {p.get('name')}, {p.get('blood_group')}, next transfusion: {p.get('next_transfusion_date')}, days: {p.get('days_until')}")
    if r := data.get("active_request"):
        lines.append(f"Active request: {r.get('blood_group')} [{r.get('urgency')}] status: {r.get('status')}")
    if m := data.get("pending_match"):
        lines.append(f"Pending match: {m.get('hospital')}, needed by {m.get('needed_by')}, score {m.get('score')}")
    if e := data.get("eligibility"):
        lines.append(f"Eligibility: WB={e.get('whole_blood',{}).get('message')}, Platelets={e.get('platelets',{}).get('message')}")
    if n := data.get("upcoming_needs"):
        lines.append(f"Upcoming needs: {n}")
    return "\n".join(lines)