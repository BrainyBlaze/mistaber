# dashboard/backend/app/graphql/schema.py
"""GraphQL schema definition."""

from typing import List, Optional

import strawberry
from graphql import GraphQLError
from strawberry.extensions import SchemaExtension
from strawberry.types import Info

from app.graphql.resolvers.auth import resolve_login, resolve_me, resolve_register
from app.graphql.resolvers.corpus import get_corpus_coverage as _get_corpus_coverage
from app.graphql.resolvers.coverage import get_coverage as _get_coverage
from app.graphql.resolvers.files import get_file_content as _get_file_content
from app.graphql.resolvers.files import get_ontology_files as _get_ontology_files
from app.graphql.resolvers.ontology import (
    get_ontology_graph,
    get_ontology_predicate_node,
    get_ontology_sort,
    get_predicate,
    get_predicates,
)
from app.graphql.resolvers.query import execute_file as _execute_file
from app.graphql.resolvers.query import execute_query as _execute_query
from app.graphql.resolvers.query import explain_atom as _explain_atom
from app.graphql.resolvers.sefaria import get_sefaria_text as _get_sefaria_text
from app.graphql.resolvers.session import (
    advance_phase as _advance_phase,
)
from app.graphql.resolvers.session import (
    commit_session as _commit_session,
)
from app.graphql.resolvers.session import (
    create_session as _create_session,
)
from app.graphql.resolvers.session import (
    delete_session as _delete_session,
)
from app.graphql.resolvers.session import (
    get_active_session as _get_active_session,
)
from app.graphql.resolvers.session import (
    get_my_deleted_sessions as _get_my_deleted_sessions,
)
from app.graphql.resolvers.session import (
    get_session as _get_session,
)
from app.graphql.resolvers.session import (
    get_sessions as _get_sessions,
)
from app.graphql.resolvers.session import (
    hard_delete_session as _hard_delete_session,
)
from app.graphql.resolvers.session import (
    merge_session as _merge_session,
)
from app.graphql.resolvers.session import (
    publish_session as _publish_session,
)
from app.graphql.resolvers.session import (
    restore_deleted_session as _restore_deleted_session,
)
from app.graphql.resolvers.session import (
    session_git_audit as _session_git_audit,
)
from app.graphql.resolvers.session import (
    sync_session as _sync_session,
)
from app.graphql.resolvers.session_tests import (
    get_session_tests as _get_session_tests,
)
from app.graphql.resolvers.session_tests import (
    run_session_test as _run_session_test,
)
from app.graphql.types.auth import AuthPayload, RegisterResult
from app.graphql.types.auth import User as AuthUser
from app.graphql.types.corpus import CorpusCoverage
from app.graphql.types.coverage import CoverageReport
from app.graphql.types.files import OntologyFile
from app.graphql.types.ontology import (
    OntologyGraph,
    Predicate,
    PredicateNodeGQL,
    SortNode,
)
from app.graphql.types.query import ExplainResult, QueryResult
from app.graphql.types.sefaria import SefariaText
from app.graphql.types.session import GitOperationLogEntry, Session
from app.graphql.types.session_tests import SessionTestFile, SessionTestResult


@strawberry.type
class HealthStatus:
    """Health check status response."""

    status: str
    version: str = "1.0.0"


@strawberry.type
class Query:
    """Root query type."""

    @strawberry.field
    def health(self) -> HealthStatus:
        """Check API health status."""
        return HealthStatus(status="ok")

    @strawberry.field
    def predicates(
        self,
        info: Info,
        domain: Optional[str] = None,
        search: Optional[str] = None,
        worktree_path: Optional[str] = None,
    ) -> List[Predicate]:
        """
        Query predicates from the ontology.

        Args:
            domain: Filter by domain (first sort in signature)
            search: Search term for predicate names
            worktree_path: Optional worktree path for session-aware lookups

        Returns:
            List of predicates matching the filters
        """
        if not info.context.get("token"):
            return []
        return get_predicates(domain, search, worktree_path)

    @strawberry.field
    def predicate(
        self, info: Info, name: str, worktree_path: Optional[str] = None
    ) -> Optional[Predicate]:
        """
        Get a single predicate by name.

        Args:
            name: The predicate name
            worktree_path: Optional worktree path for session-aware lookups

        Returns:
            The predicate if found, None otherwise
        """
        if not info.context.get("token"):
            return None
        return get_predicate(name, worktree_path)

    @strawberry.field
    async def sessions(self, info: Info) -> List[Session]:
        """
        Get all encoding sessions for the current user.

        Returns:
            List of all sessions (empty if not authenticated)
        """
        return await _get_sessions(info)

    @strawberry.field
    async def my_deleted_sessions(self, info: Info) -> List[Session]:
        """Owner-scoped list of the caller's soft-deleted sessions."""
        return await _get_my_deleted_sessions(info)

    @strawberry.field
    async def session_git_audit(
        self,
        info: Info,
        session_id: str,
    ) -> List[GitOperationLogEntry]:
        """Owner-scoped git_operations_log entries for a session."""
        return await _session_git_audit(info, session_id)

    @strawberry.field
    async def session(
        self,
        info: Info,
        id: str,
        refresh_health: bool = False,
    ) -> Optional[Session]:
        """
        Get a session by ID (only if owned by current user).
        Optionally refreshes health if stale or requested.
        """
        return await _get_session(info, id, refresh_health=refresh_health)

    @strawberry.field
    async def active_session(self, info: Info) -> Optional[Session]:
        """
        Get the most recent active (non-committed) session for current user.

        Returns:
            The active session if one exists, None otherwise
        """
        return await _get_active_session(info)

    @strawberry.field
    def sefaria_text(self, info: Info, reference: str) -> Optional[SefariaText]:
        """
        Fetch text from Sefaria API.

        Args:
            reference: Text reference (e.g., "Genesis 1:1", "Berakhot 2a")

        Returns:
            SefariaText if successful, None if API unavailable or error
        """
        if not info.context.get("token"):
            return None
        return _get_sefaria_text(reference)

    @strawberry.field
    def coverage(self, info: Info, worktree_path: Optional[str] = None) -> Optional[CoverageReport]:
        """
        Get coverage report with code, feature, and API metrics.

        Args:
            worktree_path: Optional worktree path for session-aware lookups

        Returns:
            CoverageReport with aggregate coverage data, or None if not authenticated
        """
        if not info.context.get("token"):
            return None
        return _get_coverage(worktree_path)

    @strawberry.field
    def corpus_coverage(
        self, info: Info, worktree_path: Optional[str] = None
    ) -> Optional[CorpusCoverage]:
        """
        Get corpus encoding coverage from corpus-manifest.yaml.

        Args:
            worktree_path: Optional worktree path for session-aware lookups

        Returns:
            CorpusCoverage with sections, progress, and encoded seifim, or None if not authenticated
        """
        if not info.context.get("token"):
            return None
        return _get_corpus_coverage(worktree_path)

    # =========================================================================
    # File System Queries
    # =========================================================================

    @strawberry.field
    def ontology_files(self, info: Info, subpath: Optional[str] = None) -> List[OntologyFile]:
        """
        Get files as a tree structure from the project.

        Args:
            subpath: Optional root to list (e.g., "ontology", "dsl", "engine")

        Returns:
            List of OntologyFile nodes representing the file tree
        """
        if not info.context.get("token"):
            return []
        return _get_ontology_files(subpath)

    @strawberry.field
    def file_content(self, info: Info, path: str) -> Optional[str]:
        """
        Get content of a file by path.

        Args:
            path: Relative path within the project

        Returns:
            File content as string, or None if not found
        """
        if not info.context.get("token"):
            return None
        return _get_file_content(path)

    # =========================================================================
    # Session Test Queries
    # =========================================================================

    @strawberry.field
    async def session_tests(self, info: Info, session_id: str) -> List[SessionTestFile]:
        """
        Get test/query files from a session's artifacts.

        Args:
            session_id: The session ID

        Returns:
            List of test files with last run results
        """
        if not info.context.get("token"):
            return []
        return await _get_session_tests(session_id)

    # =========================================================================
    # Ontology Graph Queries (for Visualizer)
    # =========================================================================

    @strawberry.field
    def ontology_graph(
        self, info: Info, worktree_path: Optional[str] = None
    ) -> Optional[OntologyGraph]:
        """
        Get the complete ontology graph for visualization.

        Args:
            worktree_path: Optional worktree path for session-aware lookups

        Returns:
            OntologyGraph with sorts, predicates, enums, edges, and statistics,
            or None if not authenticated.
        """
        if not info.context.get("token"):
            return None
        return get_ontology_graph(worktree_path)

    @strawberry.field
    def ontology_sort(
        self, info: Info, name: str, worktree_path: Optional[str] = None
    ) -> Optional[SortNode]:
        """
        Get a single sort by name.

        Args:
            name: The sort name (e.g., "food", "vessel")
            worktree_path: Optional worktree path for session-aware lookups

        Returns:
            SortNode if found, None otherwise.
        """
        if not info.context.get("token"):
            return None
        return get_ontology_sort(name, worktree_path)

    @strawberry.field
    def ontology_predicate_node(
        self, info: Info, name: str, worktree_path: Optional[str] = None
    ) -> Optional[PredicateNodeGQL]:
        """
        Get a single predicate node for graph visualization.

        Args:
            name: The predicate name
            worktree_path: Optional worktree path for session-aware lookups

        Returns:
            PredicateNodeGQL if found, None otherwise.
        """
        if not info.context.get("token"):
            return None
        return get_ontology_predicate_node(name, worktree_path)

    # =========================================================================
    # Auth Queries
    # =========================================================================

    @strawberry.field
    async def me(self, info: Info) -> Optional[AuthUser]:
        """Get current authenticated user."""
        token = info.context.get("token")
        return await resolve_me(token)


@strawberry.type
class Mutation:
    """Root mutation type."""

    @strawberry.mutation
    def execute_query(
        self,
        info: Info,
        pattern: str,
        world: Optional[str] = None,
    ) -> QueryResult:
        """
        Execute a Clingo query pattern.

        Args:
            pattern: ASP atom pattern like "world(X)" or "waiting_hours(W, H)"
            world: Optional world context for the query

        Returns:
            QueryResult with atoms, timing, and any warnings
        """
        if not info.context.get("token"):
            raise GraphQLError("Authentication required")
        return _execute_query(pattern, world)

    @strawberry.mutation
    def execute_file(self, info: Info, path: str) -> QueryResult:
        """
        Execute queries from a .lp file.

        Args:
            path: Path to the .lp file to execute

        Returns:
            QueryResult with atoms from file execution
        """
        if not info.context.get("token"):
            raise GraphQLError("Authentication required")
        return _execute_file(path)

    @strawberry.mutation
    async def create_session(self, info: Info, name: str) -> Optional[Session]:
        """
        Create a new encoding session.

        Args:
            name: Session name (e.g., "YD 87:3" or any descriptive name)

        Returns:
            The newly created session, or None if not authenticated
        """
        return await _create_session(info, name)

    @strawberry.mutation
    async def advance_phase(self, info: Info, session_id: str) -> Optional[Session]:
        """
        Advance a session to the next phase (only if owned by current user).

        Args:
            session_id: The session ID to advance

        Returns:
            The updated session, or None if session not found/not owned
        """
        return await _advance_phase(info, session_id)

    @strawberry.mutation
    def explain_atom(
        self,
        info: Info,
        atom: str,
        world: Optional[str] = None,
        worktree_path: Optional[str] = None,
    ) -> ExplainResult:
        """
        Explain why an atom holds using xclingo derivation traces.

        Args:
            atom: The atom to explain (e.g., "holds(issur(achiila,X),mechaber)")
            world: Optional world context (defaults to "base")
            worktree_path: Optional worktree path for session-aware ontology

        Returns:
            ExplainResult with derivation tree and metadata
        """
        if not info.context.get("token"):
            raise GraphQLError("Authentication required")
        return _explain_atom(atom, world, worktree_path)

    # =========================================================================
    # Session Test Mutations
    # =========================================================================

    @strawberry.mutation
    async def run_session_test(
        self,
        info: Info,
        session_id: str,
        filename: str,
        timeout_seconds: Optional[int] = None,
    ) -> SessionTestResult:
        """
        Run a test/query file from a session's artifacts.

        Args:
            session_id: The session ID
            filename: The test file name (e.g., "scenario_pos_87_3.lp")
            timeout_seconds: Optional override for execution timeout

        Returns:
            SessionTestResult with output, pass/fail, and duration
        """
        if not info.context.get("token"):
            raise GraphQLError("Authentication required")
        return await _run_session_test(session_id, filename, timeout_seconds=timeout_seconds)

    # =========================================================================
    # Session Lifecycle Mutations
    # =========================================================================

    @strawberry.mutation
    async def sync_session(self, info: Info, session_id: str) -> Optional[Session]:
        """
        Sync a session's worktree from remote, restoring if missing.

        Args:
            session_id: The session ID to sync

        Returns:
            The updated session, or None if not found/not owned
        """
        return await _sync_session(info, session_id)

    @strawberry.mutation
    async def publish_session(self, info: Info, session_id: str) -> Optional[Session]:
        """
        Push a session's worktree branch to remote origin.

        Args:
            session_id: The session ID to publish

        Returns:
            The updated session, or None if not found/not owned
        """
        return await _publish_session(info, session_id)

    @strawberry.mutation
    async def commit_session(self, info: Info, session_id: str, message: str) -> Optional[Session]:
        """
        Stage all changes, commit, and push in a session's worktree.

        Args:
            session_id: The session ID to commit
            message: The commit message

        Returns:
            The updated session, or None if not found/not owned
        """
        return await _commit_session(info, session_id, message)

    @strawberry.mutation
    async def merge_session(self, info: Info, session_id: str) -> Optional[Session]:
        """
        Merge a session's branch into main and push.

        Args:
            session_id: The session ID to merge

        Returns:
            The updated session, or None if not found/not owned
        """
        return await _merge_session(info, session_id)

    @strawberry.mutation
    async def delete_session(self, info: Info, session_id: str) -> bool:
        """
        Delete a session, cleaning up PTY, worktree, and remote branch.

        Args:
            session_id: The session ID to delete

        Returns:
            True if deleted successfully
        """
        return await _delete_session(info, session_id)

    @strawberry.mutation
    async def restore_deleted_session(self, info: Info, session_id: str) -> Optional[Session]:
        """Undo soft-delete for a session the caller owns."""
        return await _restore_deleted_session(info, session_id)

    @strawberry.mutation
    async def hard_delete_session(self, info: Info, session_id: str) -> bool:
        """Permanently delete a session row (only for unrecoverable /
        already-soft-deleted rows owned by the caller)."""
        return await _hard_delete_session(info, session_id)

    # =========================================================================
    # Auth Mutations
    # =========================================================================

    @strawberry.mutation
    async def register(
        self, username: str, email: str, password: str, captcha_token: str = ""
    ) -> RegisterResult:
        """Register a new user account (admin must activate)."""
        return await resolve_register(username, email, password, captcha_token)

    @strawberry.mutation
    async def login(self, username: str, password: str, captcha_token: str = "") -> AuthPayload:
        """Login and get access token."""
        return await resolve_login(username, password, captcha_token)

    @strawberry.mutation
    async def logout(self, info: Info) -> bool:
        """Logout current user — revokes all refresh tokens."""
        user_data = info.context.get("current_user")
        if not user_data:
            return False
        user_id = user_data.get("sub")
        if not user_id:
            return False

        from app.db.database import AsyncSessionLocal
        from app.services.auth_service import revoke_user_tokens

        async with AsyncSessionLocal() as db:
            await revoke_user_tokens(db, user_id)
        return True


class IntrospectionControl(SchemaExtension):
    """Block GraphQL introspection for unauthenticated requests."""

    def on_operation(self):
        query = self.execution_context.query or ""
        if "__schema" in query or "__type" in query:
            context = self.execution_context.context or {}
            if not context.get("token"):
                raise GraphQLError("Authentication required for introspection")
        yield


schema = strawberry.Schema(
    query=Query,
    mutation=Mutation,
    extensions=[IntrospectionControl],
)
