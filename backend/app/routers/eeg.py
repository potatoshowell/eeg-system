import csv
import json
import io
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.database import get_db
from app.models.eeg_session import EEGSession
from app.models.user import User
from app.schemas import EEGSessionCreate, EEGSessionResponse, EEGSessionList
from app.auth import get_current_user

router = APIRouter(prefix="/eeg", tags=["Sesje EEG"])


@router.post("/sessions", response_model=EEGSessionResponse, status_code=status.HTTP_201_CREATED)
def create_session(
    data: EEGSessionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = EEGSession(
        user_id=current_user.id,
        **data.model_dump()
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("/sessions", response_model=EEGSessionList)
def list_sessions(
    analysis_type: Optional[str] = Query(None, description="focus / relaxation / anomaly"),
    classification_result: Optional[str] = Query(None, description="focused / relaxed / anomaly_detected"),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(EEGSession).filter(EEGSession.user_id == current_user.id)

    if analysis_type:
        query = query.filter(EEGSession.analysis_type == analysis_type)
    if classification_result:
        query = query.filter(EEGSession.classification_result == classification_result)
    if date_from:
        query = query.filter(EEGSession.created_at >= date_from)
    if date_to:
        query = query.filter(EEGSession.created_at <= date_to)

    total = query.count()
    sessions = query.order_by(EEGSession.created_at.desc()).offset(skip).limit(limit).all()

    return EEGSessionList(total=total, sessions=sessions)


@router.get("/sessions/{session_id}", response_model=EEGSessionResponse)
def get_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = db.query(EEGSession).filter(
        EEGSession.id == session_id,
        EEGSession.user_id == current_user.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Sesja nie znaleziona")
    return session


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = db.query(EEGSession).filter(
        EEGSession.id == session_id,
        EEGSession.user_id == current_user.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Sesja nie znaleziona")
    db.delete(session)
    db.commit()


# ─── Eksport ─────────────────────────────────────────────────────────────────

def get_user_sessions(db, user_id):
    return db.query(EEGSession).filter(EEGSession.user_id == user_id).order_by(EEGSession.created_at.desc()).all()


@router.get("/export/csv")
def export_csv(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sessions = get_user_sessions(db, current_user.id)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "title", "analysis_type", "status", "duration_seconds",
                     "classification_result", "confidence_score", "notes", "created_at"])
    for s in sessions:
        writer.writerow([s.id, s.title, s.analysis_type, s.status, s.duration_seconds,
                         s.classification_result, s.confidence_score, s.notes, s.created_at])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=eeg_sessions.csv"}
    )


@router.get("/export/json")
def export_json(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sessions = get_user_sessions(db, current_user.id)
    data = [
        {
            "id": s.id, "title": s.title, "analysis_type": s.analysis_type,
            "status": s.status, "duration_seconds": s.duration_seconds,
            "classification_result": s.classification_result,
            "confidence_score": s.confidence_score, "notes": s.notes,
            "created_at": s.created_at.isoformat() if s.created_at else None,
        }
        for s in sessions
    ]
    output = json.dumps(data, ensure_ascii=False, indent=2)
    return StreamingResponse(
        iter([output]),
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=eeg_sessions.json"}
    )
