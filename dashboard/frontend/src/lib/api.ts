/**
 * API client for MistaberEngine dashboard.
 *
 * Provides typed interfaces and methods matching the FastAPI backend.
 */

const API_BASE = import.meta.env.VITE_API_BASE || window.location.origin;

// ============================================================================
// Query Types
// ============================================================================

export interface QueryRequest {
  pattern: string;
  world?: string | null;
  policy?: Record<string, string> | null;
}

export interface QueryResponse {
  results: Record<string, unknown>[];
  count: number;
  world?: string | null;
}

// ============================================================================
// Compare Types
// ============================================================================

export interface CompareRequest {
  pattern: string;
  worlds?: string[] | null;
}

export interface CompareResponse {
  results: Record<string, Record<string, unknown>[]>;
  pattern: string;
}

// ============================================================================
// Analyze Types
// ============================================================================

export interface AnalyzeRequest {
  scenario: string;
  world?: string;
  filter_pattern?: string | null;
}

export interface AnalyzeResponse {
  world: string;
  atoms: string[];
  filtered?: string[] | null;
  scenario: string;
}

// ============================================================================
// Explain Types
// ============================================================================

export interface ExplainRequest {
  atom: string;
  world?: string;
  additional_facts?: string;
}

export interface DerivationNode {
  atom: string;
  rule?: string | null;
  children: DerivationNode[];
}

export interface ExplainResponse {
  atom: string;
  holds: boolean;
  world: string;
  tree?: Record<string, unknown> | null;
  method: string;
}

// ============================================================================
// Ask (Boolean Query) Types
// ============================================================================

export interface AskRequest {
  atom: string;
  world?: string | null;
}

export interface AskResponse {
  atom: string;
  holds: boolean;
}

// ============================================================================
// World Types
// ============================================================================

export interface World {
  id: string;
  name: string;
  parent: string | null;
  children: string[];
  assertion_count: number;
  override_count: number;
}

export interface WorldsResponse {
  worlds: World[];
}

// ============================================================================
// Ontology Types
// ============================================================================

export interface Predicate {
  name: string;
  arity: number;
  category: "normative" | "definitional" | "world" | "metadata";
  signature: string[];
  cwa: boolean;
  description: string;
}

export interface Sort {
  name: string;
  values: string[];
}

export interface PredicatesResponse {
  predicates: Predicate[];
  sorts: Sort[];
}

// ============================================================================
// Health Types
// ============================================================================

export interface HealthResponse {
  status: "ok" | "degraded" | "error";
  service: string;
  engine_loaded: boolean;
  ontology_path: string | null;
  atom_count: number | null;
  error: string | null;
}

// ============================================================================
// Artifact Types
// ============================================================================

export interface EncodingFile {
  name: string;
  content: string;
  path: string;
}

export interface ExtractedRule {
  text: string;
  head: string;
  body: string | null;
  type: "rule" | "fact";
}

export interface EncodingResponse {
  reference: string;
  exists: boolean;
  files: EncodingFile[];
  rules: ExtractedRule[];
  predicates_used: string[];
}

export interface SourceTextResponse {
  reference: string;
  sefaria_reference: string;
  sefaria_url: string;
  mechaber: { hebrew: string | null; english: string | null } | null;
  rema: { hebrew: string | null; english: string | null } | null;
  commentaries: Array<{
    name: string;
    code: string;
    has_encoding: boolean;
    sefaria_ref?: string;
    sefaria_url?: string;
  }>;
  metadata?: {
    he_title?: string;
    en_title?: string;
    api_error?: string;
  };
}

export interface CorpusReference {
  reference: string;
  directory: string;
  file_count: number;
  files: string[];
}

// ============================================================================
// Test Types
// ============================================================================

export interface TestExpected {
  holds?: string | string[];
  not_holds?: string | string[];
  count?: number;
}

export interface TestActual {
  error?: string;
  query_matches?: Record<string, unknown>[];
  query_error?: string;
  atoms?: unknown[];
}

export interface TestCase {
  id: string;
  name: string;
  category: string;
  setup_facts: string[];
  query: string;
  expected: TestExpected;
  world: string;
  reference?: string;
}

export interface TestResult {
  test_id: string;
  passed: boolean;
  expected: TestExpected;
  actual: TestActual;
  diagnosis: string | null;
  derivation: Record<string, unknown> | null;
}

export interface TestSuiteResponse {
  total: number;
  passed: number;
  failed: number;
  skipped: number;
  results: TestResult[];
  pass_rate: number;
}

// ============================================================================
// Session Types
// ============================================================================

export interface ChecklistItem {
  id: string;
  category: string;
  label: string;
  description: string;
  signed: boolean;
  signed_at: string | null;
  evidence: string | null;
}

export interface Session {
  id: string;
  reference: string;
  created_at: string;
  updated_at: string;
  status: "in_progress" | "approved" | "rejected";
  checklist: ChecklistItem[];
  notes: string | null;
}

// ============================================================================
// Coverage Types
// ============================================================================

export interface OverallProgress {
  simanim_encoded: number;
  simanim_total: number;
  seifim_encoded: number;
  seifim_total: number;
  percent_complete: number;
  encoded_references: string[];
}

export interface SectionProgress {
  id: string;
  name: string;
  name_hebrew: string;
  siman_range: string;
  seifim_encoded: number;
  seifim_total: number;
  percent: number;
}

export interface SeifStatus {
  seif: number;
  reference: string;
  status: "approved" | "in_review" | "in_progress" | "queued" | "not_started";
  has_encoding: boolean;
  session_id: string | null;
}

export interface SimanDetails {
  siman: number;
  chelek: string;
  seifim: SeifStatus[];
  total_seifim: number;
  encoded_count: number;
  approved_count: number;
}

export interface HeatmapSiman {
  siman: number;
  seifim: Array<{ seif: number; status: string }>;
  encoded_ratio: number;
  approved_ratio: number;
}

export interface QualityMetrics {
  test_coverage_percent: number;
  avg_tests_per_seif: number;
  machloket_per_seif: number;
  avg_review_time_min: number;
  total_approved: number;
  total_in_progress: number;
  total_rejected: number;
  avg_checklist_completion: number;
}

export interface TimelineEntry {
  date: string;
  created: number;
  updated: number;
  approved: number;
}

// ============================================================================
// Regression Types
// ============================================================================

export interface RegressionComparison {
  has_baseline: boolean;
  has_regressions: boolean;
  new_failures: string[];
  new_passes: string[];
  unchanged: string[];
  baseline_pass_rate: number | null;
  current_pass_rate: number;
  baseline_timestamp?: string;
  message?: string;
}

export interface TestHistoryRecord {
  reference: string;
  timestamp: string;
  results: TestSuiteResponse;
}

// ============================================================================
// World Diff Types
// ============================================================================

export interface WorldDiffResponse {
  world_a: string;
  world_b: string;
  pattern: string;
  only_in_a: string[];
  only_in_b: string[];
  shared: string[];
  total_a: number;
  total_b: number;
  shared_count: number;
  similarity_pct: number;
  machloket_related: string[];
}

// ============================================================================
// API Error Handling
// ============================================================================

export class ApiError extends Error {
  status: number;
  detail?: string;

  constructor(message: string, status: number, detail?: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
  }
}

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let detail: string | undefined;
    try {
      const body = await res.json();
      detail = body.detail;
    } catch {
      // Response body not JSON
    }
    throw new ApiError(
      `API request failed: ${res.status} ${res.statusText}`,
      res.status,
      detail,
    );
  }
  return res.json();
}

// ============================================================================
// API Client
// ============================================================================

export const api = {
  /**
   * Execute a pattern query against the ontology.
   *
   * @param request - Query pattern with optional world context and policy
   * @returns Variable bindings for each match
   */
  async query(request: QueryRequest): Promise<QueryResponse> {
    const res = await fetch(`${API_BASE}/query`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
    return handleResponse<QueryResponse>(res);
  },

  /**
   * Boolean query - check if an atom holds.
   *
   * @param request - Ground atom to check with optional world
   * @returns Whether the atom holds
   */
  async ask(request: AskRequest): Promise<AskResponse> {
    const res = await fetch(`${API_BASE}/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
    return handleResponse<AskResponse>(res);
  },

  /**
   * Compare query results across multiple worlds.
   *
   * @param request - Pattern and optional world list
   * @returns Results grouped by world
   */
  async compare(request: CompareRequest): Promise<CompareResponse> {
    const res = await fetch(`${API_BASE}/compare`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
    return handleResponse<CompareResponse>(res);
  },

  /**
   * Analyze a scenario (push mode).
   *
   * @param request - ASP scenario with optional world and filter
   * @returns Derived atoms and optional filtered results
   */
  async analyze(request: AnalyzeRequest): Promise<AnalyzeResponse> {
    const res = await fetch(`${API_BASE}/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
    return handleResponse<AnalyzeResponse>(res);
  },

  /**
   * Get derivation explanation for an atom.
   *
   * @param request - Atom to explain with optional world and facts
   * @returns Explanation with derivation tree if available
   */
  async explain(request: ExplainRequest): Promise<ExplainResponse> {
    const res = await fetch(`${API_BASE}/explain`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
    return handleResponse<ExplainResponse>(res);
  },

  /**
   * Get all worlds with relationships and statistics.
   *
   * @returns World hierarchy with assertion/override counts
   */
  async getWorlds(): Promise<WorldsResponse> {
    const res = await fetch(`${API_BASE}/ontology/worlds`);
    return handleResponse<WorldsResponse>(res);
  },

  /**
   * Get predicate registry with sorts.
   *
   * @returns All predicates and sort definitions
   */
  async getPredicates(): Promise<PredicatesResponse> {
    const res = await fetch(`${API_BASE}/ontology/predicates`);
    return handleResponse<PredicatesResponse>(res);
  },

  /**
   * Health check with detailed engine status.
   *
   * @returns Engine load state, atom count, and any errors
   */
  async health(): Promise<HealthResponse> {
    const res = await fetch(`${API_BASE}/health`);
    return handleResponse<HealthResponse>(res);
  },

  // ==========================================================================
  // Artifact Methods
  // ==========================================================================

  /**
   * List all available corpus references.
   *
   * @returns Directory listing with file counts
   */
  async listArtifacts(): Promise<CorpusReference[]> {
    const res = await fetch(`${API_BASE}/artifacts`);
    return handleResponse<CorpusReference[]>(res);
  },

  /**
   * Get encoding files for a reference.
   *
   * @param reference - Reference string (e.g., 'YD 87' or 'yd_87')
   * @returns LP files with extracted rules and predicates
   */
  async getEncoding(reference: string): Promise<EncodingResponse> {
    const res = await fetch(
      `${API_BASE}/artifacts/${encodeURIComponent(reference)}/encoding`,
    );
    return handleResponse<EncodingResponse>(res);
  },

  /**
   * Get source text for a reference.
   *
   * @param reference - Reference string (e.g., 'YD 87:3')
   * @returns Hebrew source text and Sefaria reference
   */
  async getSourceText(reference: string): Promise<SourceTextResponse> {
    const res = await fetch(
      `${API_BASE}/artifacts/${encodeURIComponent(reference)}/source`,
    );
    return handleResponse<SourceTextResponse>(res);
  },

  // ==========================================================================
  // Test Methods
  // ==========================================================================

  /**
   * List available tests.
   *
   * @param reference - Optional reference filter
   * @returns Tests list with count
   */
  async listTests(
    reference?: string,
  ): Promise<{ tests: TestCase[]; count: number }> {
    const url = reference
      ? `${API_BASE}/tests?reference=${encodeURIComponent(reference)}`
      : `${API_BASE}/tests`;
    const res = await fetch(url);
    return handleResponse(res);
  },

  /**
   * Run test suite.
   *
   * @param reference - Optional reference filter
   * @returns Test suite results
   */
  async runTests(reference?: string): Promise<TestSuiteResponse> {
    const url = reference
      ? `${API_BASE}/tests/run?reference=${encodeURIComponent(reference)}`
      : `${API_BASE}/tests/run`;
    const res = await fetch(url, { method: "POST" });
    return handleResponse<TestSuiteResponse>(res);
  },

  /**
   * Run a single test by ID.
   *
   * @param testId - Test identifier
   * @returns Individual test result
   */
  async runSingleTest(testId: string): Promise<TestResult> {
    const res = await fetch(
      `${API_BASE}/tests/${encodeURIComponent(testId)}/run`,
      { method: "POST" },
    );
    return handleResponse<TestResult>(res);
  },

  // ==========================================================================
  // Session Methods
  // ==========================================================================

  /**
   * Create a new validation session.
   *
   * @param reference - Reference to validate
   * @returns Created session
   */
  async createSession(reference: string): Promise<Session> {
    const res = await fetch(`${API_BASE}/session`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ reference }),
    });
    return handleResponse<Session>(res);
  },

  /**
   * List all sessions.
   *
   * @param reference - Optional reference filter
   * @returns Sessions list
   */
  async listSessions(reference?: string): Promise<Session[]> {
    const url = reference
      ? `${API_BASE}/session?reference=${encodeURIComponent(reference)}`
      : `${API_BASE}/session`;
    const res = await fetch(url);
    return handleResponse<Session[]>(res);
  },

  /**
   * Get session by ID.
   *
   * @param sessionId - Session identifier
   * @returns Session details
   */
  async getSession(sessionId: string): Promise<Session> {
    const res = await fetch(`${API_BASE}/session/${sessionId}`);
    return handleResponse<Session>(res);
  },

  /**
   * Update a checklist item.
   *
   * @param sessionId - Session identifier
   * @param itemId - Checklist item ID
   * @param signed - Whether to sign off
   * @param evidence - Optional evidence/notes
   * @returns Updated session
   */
  async updateChecklist(
    sessionId: string,
    itemId: string,
    signed: boolean,
    evidence?: string,
  ): Promise<Session> {
    const res = await fetch(
      `${API_BASE}/session/${sessionId}/checklist/${itemId}`,
      {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ signed, evidence }),
      },
    );
    return handleResponse<Session>(res);
  },

  /**
   * Approve a session.
   *
   * @param sessionId - Session identifier
   * @param notes - Optional approval notes
   * @returns Updated session
   */
  async approveSession(sessionId: string, notes?: string): Promise<Session> {
    const url = notes
      ? `${API_BASE}/session/${sessionId}/approve?notes=${encodeURIComponent(notes)}`
      : `${API_BASE}/session/${sessionId}/approve`;
    const res = await fetch(url, { method: "POST" });
    return handleResponse<Session>(res);
  },

  /**
   * Reject a session.
   *
   * @param sessionId - Session identifier
   * @param notes - Optional rejection notes
   * @returns Updated session
   */
  async rejectSession(sessionId: string, notes?: string): Promise<Session> {
    const url = notes
      ? `${API_BASE}/session/${sessionId}/reject?notes=${encodeURIComponent(notes)}`
      : `${API_BASE}/session/${sessionId}/reject`;
    const res = await fetch(url, { method: "POST" });
    return handleResponse<Session>(res);
  },

  // ==========================================================================
  // Coverage Methods
  // ==========================================================================

  /**
   * Get overall encoding progress.
   *
   * @returns Progress counts and percentages
   */
  async getCoverageProgress(): Promise<OverallProgress> {
    const res = await fetch(`${API_BASE}/coverage/progress`);
    return handleResponse<OverallProgress>(res);
  },

  /**
   * Get progress by section.
   *
   * @returns Section progress list
   */
  async getCoverageSections(): Promise<SectionProgress[]> {
    const res = await fetch(`${API_BASE}/coverage/sections`);
    return handleResponse<SectionProgress[]>(res);
  },

  /**
   * Get detailed status for a siman.
   *
   * @param siman - Siman number
   * @returns Siman details with seif statuses
   */
  async getSimanDetails(siman: number): Promise<SimanDetails> {
    const res = await fetch(`${API_BASE}/coverage/siman/${siman}`);
    return handleResponse<SimanDetails>(res);
  },

  /**
   * Get heatmap data for visualization.
   *
   * @param section - Optional section filter
   * @returns Heatmap data for all simanim
   */
  async getHeatmapData(section?: string): Promise<HeatmapSiman[]> {
    const url = section
      ? `${API_BASE}/coverage/heatmap?section=${encodeURIComponent(section)}`
      : `${API_BASE}/coverage/heatmap`;
    const res = await fetch(url);
    return handleResponse<HeatmapSiman[]>(res);
  },

  /**
   * Get quality metrics.
   *
   * @returns Quality metrics across all encodings
   */
  async getQualityMetrics(): Promise<QualityMetrics> {
    const res = await fetch(`${API_BASE}/coverage/metrics`);
    return handleResponse<QualityMetrics>(res);
  },

  /**
   * Get activity timeline.
   *
   * @param days - Number of days to look back
   * @returns Daily activity entries
   */
  async getActivityTimeline(days?: number): Promise<TimelineEntry[]> {
    const url = days
      ? `${API_BASE}/coverage/timeline?days=${days}`
      : `${API_BASE}/coverage/timeline`;
    const res = await fetch(url);
    return handleResponse<TimelineEntry[]>(res);
  },

  // ==========================================================================
  // Regression Methods
  // ==========================================================================

  async saveTestResults(
    reference: string,
    results: TestSuiteResponse,
  ): Promise<{ path: string; timestamp: string }> {
    const res = await fetch(
      `${API_BASE}/regression/save?reference=${encodeURIComponent(reference)}`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(results),
      },
    );
    return handleResponse<{ path: string; timestamp: string }>(res);
  },

  async saveTestBaseline(
    reference: string,
    results: TestSuiteResponse,
  ): Promise<{ path: string; timestamp: string }> {
    const res = await fetch(
      `${API_BASE}/regression/baseline?reference=${encodeURIComponent(reference)}`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(results),
      },
    );
    return handleResponse<{ path: string; timestamp: string }>(res);
  },

  async compareWithBaseline(
    reference: string,
    results: TestSuiteResponse,
  ): Promise<RegressionComparison> {
    const res = await fetch(
      `${API_BASE}/regression/compare?reference=${encodeURIComponent(reference)}`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(results),
      },
    );
    return handleResponse<RegressionComparison>(res);
  },

  async getTestHistory(
    reference: string,
    limit?: number,
  ): Promise<TestHistoryRecord[]> {
    const url = limit
      ? `${API_BASE}/regression/history/${encodeURIComponent(reference)}?limit=${limit}`
      : `${API_BASE}/regression/history/${encodeURIComponent(reference)}`;
    const res = await fetch(url);
    return handleResponse<TestHistoryRecord[]>(res);
  },

  // ==========================================================================
  // World Diff Methods
  // ==========================================================================

  /**
   * Compute semantic diff between two worlds.
   *
   * @param worldA - First world ID
   * @param worldB - Second world ID
   * @param pattern - Query pattern (default: "holds(X, W)")
   * @returns Diff with only-in-A, only-in-B, shared, and machloket atoms
   */
  async diffWorlds(
    worldA: string,
    worldB: string,
    pattern?: string,
  ): Promise<WorldDiffResponse> {
    const res = await fetch(`${API_BASE}/diff/worlds`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        world_a: worldA,
        world_b: worldB,
        pattern: pattern || "holds(X, W)",
      }),
    });
    return handleResponse<WorldDiffResponse>(res);
  },
};

export default api;
