from fastapi import APIRouter, HTTPException
from api.session import get_history, clear_history, all_sessions

router = APIRouter(prefix="/history", tags=["history"])


@router.get("/{session_id}")
def get_session_history(session_id: str):
    history = get_history(session_id)
    return {
        "session_id": session_id,
        "count": len(history),
        "messages": history,
    }


@router.delete("/{session_id}")
def clear_session_history(session_id: str):
    if session_id not in all_sessions():
        raise HTTPException(status_code=404, detail="Session not found")
    clear_history(session_id)
    return {"session_id": session_id, "cleared": True}


@router.get("")
def list_all_sessions():
    sessions = all_sessions()
    return {
        "total_sessions": len(sessions),
        "sessions": sessions,
    }
