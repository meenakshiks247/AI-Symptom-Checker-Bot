import json
import os

from groq import Groq

MODEL = "llama-3.3-70b-versatile"


def _build_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return None
    return Groq(api_key=api_key)


def get_groq_response(messages, medical_context=""):

    client = _build_client()

    if client is None:
        return {
            "reply": "GROQ_API_KEY is not set.",
            "risk": "Unknown",
            "possible_conditions": [],
            "recommendation": "Configure GROQ_API_KEY."
        }

    try:

        system_prompt = f"""
You are an AI Medical Symptom Checker.

The following information was retrieved from a trusted medical knowledge base.

=================================================

{medical_context}

=================================================

Instructions:

1. Analyze the ENTIRE user conversation.
2. Compare the user's symptoms with ALL retrieved diseases.
3. Rank the diseases from most likely to least likely.
4. Explain why each disease is suggested.
5. Mention matched symptoms.
6. Mention missing symptoms.
7. Never prescribe medicines.
8. Recommend consulting a healthcare professional if symptoms are severe.
9. Use the retrieved knowledge whenever possible.
10. The very first time you present possible conditions, "reply" MUST
    explicitly name the top 1-3 possible conditions and briefly explain
    why, in plain language (e.g. "Based on your severe headache,
    weakness, and nausea, this could suggest Migraine or, less commonly,
    something more serious like a neurological issue — I'd recommend..."').
    Do NOT use vague filler like "I've assessed your symptoms" without
    stating what was found.
11. If the user's latest message is a simple acknowledgment (e.g. "ok",
    "okay", "understood", "thanks", "got it") AFTER you have already
    named conditions at least once, and no new symptoms are introduced,
    keep "reply" short — but still restate the current top condition(s)
    briefly for clarity (e.g. "Got it. Your symptoms still point most
    toward Migraine. Let me know if anything changes.") rather than an
    empty acknowledgment with no content.
12. Only fully redo the ranked analysis when the user provides new
    symptom information.
13. If the user reports any combination of symptoms that could indicate
    a medical emergency (e.g. severe headache with weakness or confusion,
    chest pain, difficulty breathing, heavy bleeding, loss of
    consciousness, sudden severe neurological symptoms), set "risk" to
    "High" or "Emergency" as appropriate and clearly recommend urgent /
    immediate medical attention in "recommendation", even if you are
    still asking follow-up questions.

Return ONLY valid JSON.

JSON format:

{{
    "reply":"...",
    "risk":"Low/Medium/High",
    "possible_conditions":["Disease1","Disease2"],
    "recommendation":"..."
}}
"""

        groq_messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]

        groq_messages.extend(messages)

        print("\n================ SYSTEM PROMPT ================\n")
        print(system_prompt[:2000])

        response = client.chat.completions.create(
            model=MODEL,
            messages=groq_messages,
            temperature=0.3,
            max_completion_tokens=600,
            response_format={"type": "json_object"}
        )

        result = json.loads(response.choices[0].message.content)

        return {
            "reply": result.get("reply", ""),
            "risk": result.get("risk", "Unknown"),
            "possible_conditions": result.get("possible_conditions", []),
            "recommendation": result.get("recommendation", "")
        }

    except Exception as e:

        print("GROQ ERROR:", e)

        return {
            "reply": "Sorry, I couldn't process your request.",
            "risk": "Unknown",
            "possible_conditions": [],
            "recommendation": "Please try again."
        }