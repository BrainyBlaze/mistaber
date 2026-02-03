# dashboard/backend/app/services/session_service.py
"""Session management service with SQLAlchemy persistence."""

from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Session, SessionEvent, User


class SessionService:
    """Service for managing encoding sessions."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_session(
        self,
        user_id: str,
        name: str,
        seif: str,
        branch_name: Optional[str] = None,
        worktree_path: Optional[str] = None,
    ) -> Session:
        """Create a new session."""
        session = Session(
            user_id=user_id,
            name=name,
            seif=seif,
            branch_name=branch_name,
            worktree_path=worktree_path,
            status="initializing",
        )
        self.db.add(session)
        await self.db.commit()
        await self.db.refresh(session)

        # Log creation event
        await self._log_event(session.id, "CREATED", new_value={"name": name, "seif": seif})

        return session

    async def get_session(self, session_id: str) -> Optional[Session]:
        """Get session by ID."""
        result = await self.db.execute(
            select(Session)
            .where(Session.id == session_id)
            .options(selectinload(Session.events))
        )
        return result.scalar_one_or_none()

    async def get_user_sessions(self, user_id: str) -> List[Session]:
        """Get all sessions for a user."""
        result = await self.db.execute(
            select(Session)
            .where(Session.user_id == user_id)
            .order_by(Session.created_at.desc())
        )
        return list(result.scalars().all())

    async def update_session(
        self,
        session_id: str,
        **kwargs
    ) -> Optional[Session]:
        """Update session fields."""
        session = await self.get_session(session_id)
        if not session:
            return None

        old_values = {}
        new_values = {}

        for key, value in kwargs.items():
            if hasattr(session, key):
                old_values[key] = getattr(session, key)
                setattr(session, key, value)
                new_values[key] = value

        session.updated_at = datetime.now(timezone.utc)
        await self.db.commit()
        await self.db.refresh(session)

        # Log update event
        if new_values:
            event_type = "STATUS_CHANGED" if "status" in new_values else "UPDATED"
            if "phase" in new_values:
                event_type = "PHASE_CHANGED"
            await self._log_event(session_id, event_type, old_value=old_values, new_value=new_values)

        return session

    async def update_terminal_info(
        self,
        session_id: str,
        terminal_pid: Optional[int] = None,
        claude_session_id: Optional[str] = None,
    ) -> Optional[Session]:
        """Update terminal-related fields."""
        return await self.update_session(
            session_id,
            terminal_pid=terminal_pid,
            claude_session_id=claude_session_id,
        )

    async def set_session_ready(self, session_id: str) -> Optional[Session]:
        """Mark session as ready."""
        return await self.update_session(session_id, status="ready")

    async def set_session_error(self, session_id: str, error_message: str) -> Optional[Session]:
        """Mark session as error with message."""
        return await self.update_session(session_id, status="error", error_message=error_message)

    async def delete_session(self, session_id: str) -> bool:
        """Delete a session."""
        session = await self.get_session(session_id)
        if not session:
            return False

        await self.db.delete(session)
        await self.db.commit()
        return True

    async def _log_event(
        self,
        session_id: str,
        event_type: str,
        old_value: Optional[dict] = None,
        new_value: Optional[dict] = None,
        event_metadata: Optional[dict] = None,
    ) -> SessionEvent:
        """Log a session event."""
        event = SessionEvent(
            session_id=session_id,
            event_type=event_type,
            old_value=old_value,
            new_value=new_value,
            event_metadata=event_metadata,
        )
        self.db.add(event)
        await self.db.commit()
        return event

    async def log_terminal_event(
        self,
        session_id: str,
        event_type: str,
        event_metadata: Optional[dict] = None,
    ) -> SessionEvent:
        """Log terminal-related event (STARTED, CRASHED, RESTARTED, etc.)."""
        return await self._log_event(session_id, f"TERMINAL_{event_type}", event_metadata=event_metadata)
