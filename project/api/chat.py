from fastapi import APIRouter
from api.models import ChatRequest, ChatResponse
from api.session import get_history, append_history
from nlp.task_extractor import extract_tasks
from nlp.time_parser import bind_times
from core.priority_engine import rank_tasks
from core.memory import add_tasks

router = APIRouter(prefix="/chat", tags=["chat"])


def _build_reply(tasks: list[dict]) -> str:
    if not tasks:
        return "I couldn't find any tasks in your message. Try: 'I have an exam tomorrow'."
    lines = []
    for t in tasks:
        deadline = t.get("deadline") or "no deadline"
        label = t.get("priority_label", "LOW")
        lines.append(f"• {t['task']} — {label} priority, due {deadline}")
    return "Got it! Here's what I found:\n" + "\n".join(lines)


@router.post("", response_model=ChatResponse)
def chat(req: ChatRequest):
    tasks = extract_tasks(req.message)
    tasks = bind_times(tasks)
    tasks = rank_tasks(tasks)
    add_tasks(tasks)

    reply = _build_reply(tasks)
    entry = {"role": "user", "message": req.message}
    bot_entry = {"role": "bot", "message": reply}
    append_history(req.session_id, entry)
    append_history(req.session_id, bot_entry)

    return ChatResponse(
        session_id=req.session_id,
        message=req.message,
        tasks_extracted=tasks,
        reply=reply,
    )


@router.get("/sessions", tags=["chat"])
def list_sessions():
    from api.session import all_sessions
    return {"sessions": all_sessions()}
