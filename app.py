from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import uuid

from rag.rag_service import retrieve_by_query
from services.groq_service import get_groq_response
from services.session_manager import (
    create_session,
    session_exists,
    get_history,
    add_user_message,
    add_assistant_message
)

load_dotenv()

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    session_id = data.get("sessionId")
    message = (data.get("message") or "").strip()

    if not message:
        return jsonify({
            "error": "Message is required."
        }), 400

    # Create new session if needed
    if not session_id or not session_exists(session_id):
        session_id = str(uuid.uuid4())
        create_session(session_id)

    # Save current user message
    add_user_message(session_id, message)

    # Get full conversation history
    history = get_history(session_id)

    # --------------------------------------------
    # Build query from all user messages
    # --------------------------------------------

    from services.symptom_extractor import extract_symptoms

    symptoms = extract_symptoms(history)

    print("Extracted Symptoms:", symptoms)

    conversation_text = ", ".join(symptoms)

    print("\n==============================")
    print("USER QUERY")
    print("==============================")
    print(conversation_text)

    # --------------------------------------------
    # Retrieve relevant medical documents
    # --------------------------------------------

    try:
        retrieved_docs = retrieve_by_query(
            conversation_text,
            n_results=3
        )

        print("\n==============================")
        print("RETRIEVED DOCUMENTS")
        print("==============================")

        for i, doc in enumerate(retrieved_docs, start=1):
            print(f"\nDocument {i}")
            print(doc[:500])
            print("----------------------------------")

        formatted_context = ""

        for i, doc in enumerate(retrieved_docs, start=1):
            formatted_context += f"""
        =========================
        Retrieved Disease {i}
        =========================

        {doc}

        --------------------------------------------

        """

        medical_context = formatted_context

    except Exception as e:

        print("RAG ERROR:", e)

        medical_context = ""

    print("\n==============================")
    print("CONTEXT SENT TO GROQ")
    print("==============================")
    print(medical_context[:1000])

    # --------------------------------------------
    # Generate AI response
    # --------------------------------------------

    response = get_groq_response(
        history,
        medical_context
    )
    print("Response from Groq:", response)
    # Save assistant reply
    add_assistant_message(
        session_id,
        response["reply"]
    )

    return jsonify({
        "sessionId": session_id,
        "reply": response["reply"],
        "risk": response["risk"],
        "possible_conditions": response["possible_conditions"],
        "recommendation": response["recommendation"]
    })


if __name__ == "__main__":
    app.run(debug=True)