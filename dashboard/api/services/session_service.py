"""Session service for validation workflow management.

This service provides:
- Session creation and retrieval
- Checklist generation and management
- Sign-off tracking with timestamps
- Session approval/rejection workflow
"""

import logging
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

logger = logging.getLogger(__name__)

# Default checklist structure per design document
DEFAULT_CHECKLIST = [
    # Halachic Accuracy (H1-H5)
    {
        "id": "H1",
        "category": "halachic",
        "label": "Ruling Accuracy",
        "description": "Main ruling encoded correctly matches Mechaber/Rema text",
    },
    {
        "id": "H2",
        "category": "halachic",
        "label": "Conditions Complete",
        "description": "All conditions and qualifications from source are encoded",
    },
    {
        "id": "H3",
        "category": "halachic",
        "label": "Exceptions Encoded",
        "description": "All exceptions mentioned in source are properly represented",
    },
    {
        "id": "H4",
        "category": "halachic",
        "label": "Madrega Correct",
        "description": "Severity levels (d'oraita, d'rabanan, minhag) correctly assigned",
    },
    {
        "id": "H5",
        "category": "halachic",
        "label": "Machloket Positions",
        "description": "All dispute positions correctly encoded with proper world assignments",
    },
    # Technical Accuracy (T1-T3)
    {
        "id": "T1",
        "category": "technical",
        "label": "Predicates Correct",
        "description": "All predicates used correctly per ontology definitions",
    },
    {
        "id": "T2",
        "category": "technical",
        "label": "Variables Scoped",
        "description": "Variables properly scoped and not inadvertently bound",
    },
    {
        "id": "T3",
        "category": "technical",
        "label": "World Inheritance",
        "description": "Kripke world inheritance correctly leveraged",
    },
    # Testing (TE1-TE2)
    {
        "id": "TE1",
        "category": "testing",
        "label": "Automated Tests Pass",
        "description": "All automated behavioral tests pass",
    },
    {
        "id": "TE2",
        "category": "testing",
        "label": "Edge Cases Verified",
        "description": "Edge cases and boundary conditions manually verified",
    },
    # Quality (Q1-Q2)
    {
        "id": "Q1",
        "category": "quality",
        "label": "Makor Chain Complete",
        "description": "Full source chain documented (Torah → Gemara → SA)",
    },
    {
        "id": "Q2",
        "category": "quality",
        "label": "No Regressions",
        "description": "Changes don't break other encoded seifim",
    },
]


class SessionService:
    """Service for managing validation sessions."""

    def __init__(self, storage_path: Optional[Path] = None):
        """Initialize session service.

        Args:
            storage_path: Path to store session files (default: .mistaber-sessions/)
        """
        self._storage_path = storage_path or Path(".mistaber-sessions")
        self._storage_path.mkdir(parents=True, exist_ok=True)
        self._sessions: Dict[str, Dict[str, Any]] = {}
        self._load_sessions()

        logger.info(f"SessionService initialized with storage at {self._storage_path}")

    def _load_sessions(self) -> None:
        """Load existing sessions from storage."""
        for session_file in self._storage_path.glob("*.yaml"):
            try:
                with open(session_file, "r", encoding="utf-8") as f:
                    session = yaml.safe_load(f)
                    if session and "id" in session:
                        self._sessions[session["id"]] = session
            except Exception as e:
                logger.warning(f"Failed to load session {session_file}: {e}")

    def _save_session(self, session: Dict[str, Any]) -> None:
        """Save session to storage."""
        session_id = session["id"]
        session_file = self._storage_path / f"{session_id}.yaml"
        with open(session_file, "w", encoding="utf-8") as f:
            yaml.safe_dump(session, f, default_flow_style=False, allow_unicode=True)

    def create_session(self, reference: str) -> Dict[str, Any]:
        """Create a new validation session.

        Args:
            reference: Reference to validate (e.g., 'YD 87:3')

        Returns:
            Created session dict
        """
        session_id = str(uuid.uuid4())
        now = datetime.utcnow().isoformat() + "Z"

        # Generate checklist with default items
        checklist = []
        for item in DEFAULT_CHECKLIST:
            checklist.append({
                **item,
                "signed": False,
                "signed_at": None,
                "evidence": None,
            })

        session = {
            "id": session_id,
            "reference": reference,
            "created_at": now,
            "updated_at": now,
            "status": "in_progress",
            "checklist": checklist,
            "notes": None,
        }

        self._sessions[session_id] = session
        self._save_session(session)

        logger.info(f"Created session {session_id} for reference {reference}")
        return session

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session by ID.

        Args:
            session_id: Session identifier

        Returns:
            Session dict or None if not found
        """
        return self._sessions.get(session_id)

    def list_sessions(self, reference: Optional[str] = None) -> List[Dict[str, Any]]:
        """List all sessions.

        Args:
            reference: Optional reference filter

        Returns:
            List of session dicts
        """
        sessions = list(self._sessions.values())

        if reference:
            sessions = [s for s in sessions if s["reference"] == reference]

        # Sort by updated_at descending
        sessions.sort(key=lambda s: s["updated_at"], reverse=True)

        return sessions

    def update_checklist_item(
        self,
        session_id: str,
        item_id: str,
        signed: bool,
        evidence: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """Update a checklist item.

        Args:
            session_id: Session identifier
            item_id: Checklist item ID (e.g., 'H1')
            signed: Whether item is signed off
            evidence: Optional evidence/notes

        Returns:
            Updated session or None if not found
        """
        session = self._sessions.get(session_id)
        if not session:
            return None

        now = datetime.utcnow().isoformat() + "Z"

        # Find and update the checklist item
        for item in session["checklist"]:
            if item["id"] == item_id:
                item["signed"] = signed
                item["signed_at"] = now if signed else None
                if evidence is not None:
                    item["evidence"] = evidence
                break

        session["updated_at"] = now
        self._save_session(session)

        logger.info(f"Updated checklist item {item_id} in session {session_id}")
        return session

    def approve_session(
        self, session_id: str, notes: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Approve a session.

        Verifies all checklist items are signed before allowing approval.

        Args:
            session_id: Session identifier
            notes: Optional approval notes

        Returns:
            Updated session or None if not found

        Raises:
            ValueError: If not all checklist items are signed
        """
        session = self._sessions.get(session_id)
        if not session:
            return None

        # Verify all items signed
        unsigned = [item["id"] for item in session["checklist"] if not item["signed"]]
        if unsigned:
            raise ValueError(
                f"Cannot approve: unsigned items remain: {', '.join(unsigned)}"
            )

        now = datetime.utcnow().isoformat() + "Z"
        session["status"] = "approved"
        session["updated_at"] = now
        if notes:
            session["notes"] = notes

        self._save_session(session)

        logger.info(f"Approved session {session_id}")
        return session

    def reject_session(
        self, session_id: str, notes: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Reject a session.

        Args:
            session_id: Session identifier
            notes: Optional rejection notes

        Returns:
            Updated session or None if not found
        """
        session = self._sessions.get(session_id)
        if not session:
            return None

        now = datetime.utcnow().isoformat() + "Z"
        session["status"] = "rejected"
        session["updated_at"] = now
        if notes:
            session["notes"] = notes

        self._save_session(session)

        logger.info(f"Rejected session {session_id}")
        return session

    def get_progress(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session progress statistics.

        Args:
            session_id: Session identifier

        Returns:
            Progress dict or None if not found
        """
        session = self._sessions.get(session_id)
        if not session:
            return None

        checklist = session["checklist"]
        total = len(checklist)
        signed = sum(1 for item in checklist if item["signed"])

        # Calculate by category
        by_category: Dict[str, Dict[str, int]] = {}
        for item in checklist:
            cat = item["category"]
            if cat not in by_category:
                by_category[cat] = {"total": 0, "signed": 0}
            by_category[cat]["total"] += 1
            if item["signed"]:
                by_category[cat]["signed"] += 1

        return {
            "session_id": session_id,
            "total": total,
            "signed": signed,
            "percent": round((signed / total * 100) if total > 0 else 0, 1),
            "by_category": by_category,
            "ready_for_approval": signed == total,
        }

    def delete_session(self, session_id: str) -> bool:
        """Delete a session.

        Args:
            session_id: Session identifier

        Returns:
            True if deleted, False if not found
        """
        if session_id not in self._sessions:
            return False

        del self._sessions[session_id]
        session_file = self._storage_path / f"{session_id}.yaml"
        if session_file.exists():
            session_file.unlink()

        logger.info(f"Deleted session {session_id}")
        return True
