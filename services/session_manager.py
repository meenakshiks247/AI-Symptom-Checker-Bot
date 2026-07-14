from prompts.system_prompt import SYSTEM_PROMPT

# In-memory chat sessions keyed by session ID.
sessions = {}


def create_session(session_id):
    sessions[session_id] = [{"role": "system", "content": SYSTEM_PROMPT}]


def session_exists(session_id):
    return session_id in sessions


def get_history(session_id):
    return sessions.get(session_id, [])


def add_user_message(session_id, message):
    sessions[session_id].append({"role": "user", "content": message})


def add_assistant_message(session_id, message):
    sessions[session_id].append({"role": "assistant", "content": message})


def clear_session(session_id):
    if session_id in sessions:
        del sessions[session_id]


def get_all_sessions():
    return sessions
