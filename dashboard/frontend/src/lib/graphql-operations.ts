/**
 * GraphQL queries and mutations matching the Strawberry backend schema.
 *
 * Each operation is typed to match the backend GraphQL types.
 */

// =============================================================================
// GraphQL Types (matching backend schema)
// =============================================================================

export type Phase =
  | "CORPUS_PREP"
  | "HLL_ENCODE"
  | "VALIDATE"
  | "REVIEW"
  | "COMMIT";

export type SessionStatus =
  | "INITIALIZING"
  | "READY"
  | "ACTIVE"
  | "PAUSED"
  | "COMPLETED"
  | "ERROR";

export interface Checkpoint {
  phase: Phase;
  completed: boolean;
  completedAt: string | null;
}

export interface Artifact {
  path: string;
  type: string;
  size: number;
}

export type CheckpointStatusEnum =
  | "NOT_STARTED"
  | "IN_PROGRESS"
  | "PENDING_REVIEW"
  | "APPROVED"
  | "TESTS_FAILED"
  | "COMPILE_FAILED"
  | "TESTS_PASSED"
  | "COMPLETE";

export interface CheckpointDetail {
  id: string;
  phase: string;
  status: CheckpointStatusEnum;
  approvedBy: string | null;
  completedAt: string | null;
  artifacts: unknown | null;
  testResults: unknown | null;
  compileResults: unknown | null;
  metadata: unknown | null;
}

export interface SourceChainEntry {
  id: string;
  tool: string;
  reference: string;
  category: string | null;
  fetched: boolean;
  timestamp: string;
}

export interface SessionNote {
  id: string;
  phase: string;
  note: string;
  timestamp: string;
}

export interface GqlSession {
  id: string;
  name: string;
  seif: string;
  phase: Phase;
  status: SessionStatus;
  checkpoints: Checkpoint[];
  artifacts: Artifact[];
  createdAt: string;
  // Git worktree info
  branchName: string | null;
  worktreePath: string | null;
  // Terminal info
  terminalId: string | null;
  terminalActive: boolean;
  // Agent info
  agentPid: number | null;
  agentActive: boolean;
  // Error info
  errorMessage: string | null;
  // Health tracking
  health:
    | "HEALTHY"
    | "STALE"
    | "MISSING_WORKTREE"
    | "MISSING_BRANCH"
    | "UNRECOVERABLE"
    | "DELETED";
  healthDetail?: string | null;
  lastHealthCheck?: string | null;
  deletedAt?: string | null;
  deletionReason?: string | null;
  // Workflow fields
  targetSeif: string | null;
  complexityScore: number;
  complexityFactors: Record<string, number> | null;
  questionsPending: number;
  questionsResolved: number;
  dependenciesData: unknown | null;
  metrics: unknown | null;
  started: string | null;
  lastActivity: string | null;
  // Relationship fields
  checkpointDetails: CheckpointDetail[];
  sourceChain: SourceChainEntry[];
  notes: SessionNote[];
}

export interface GqlPredicate {
  name: string;
  arity: number;
  domain: string;
  signature: string;
  description: string | null;
}

export interface CoverageMetric {
  percentage: number;
  covered: number;
  total: number;
  uncoveredItems: string[];
}

export interface CoverageReport {
  code: CoverageMetric;
  feature: CoverageMetric;
  api: CoverageMetric;
  aggregate: number;
}

export interface HealthStatus {
  status: string;
  version: string;
}

export interface Atom {
  predicate: string;
  arguments: string[];
  world: string | null;
}

export interface QueryResult {
  atoms: Atom[];
  groundingTime: number;
  solveTime: number;
  warnings: string[];
}

export interface SefariaLink {
  targetRef: string;
  type: string;
  snippet: string | null;
}

// =============================================================================
// Corpus Coverage Types (from corpus-manifest.yaml)
// =============================================================================

export interface EncodedSeif {
  reference: string;
  siman: number;
  seif: number | null;
  file: string;
  description: string;
  status: string;
  rulesCount: number | null;
  makorCount: number | null;
  testsPassed: number | null;
  testsTotal: number | null;
  encodedDate: string | null;
  sessionId: string | null;
}

export interface CorpusSection {
  id: string;
  name: string;
  nameHebrew: string;
  simanRange: string;
  simanStart: number;
  simanEnd: number;
  totalSimanim: number;
  encodedSimanim: number;
  totalSeifim: number;
  encodedSeifim: number;
  percent: number;
}

export interface CorpusProgress {
  totalSimanimStarted: number;
  totalSeifimEncoded: number;
  totalRules: number;
  totalMakor: number;
  percentComplete: number;
}

export interface CorpusCoverage {
  version: string;
  lastUpdated: string;
  progress: CorpusProgress;
  sections: CorpusSection[];
  encodedSeifim: EncodedSeif[];
}

export interface SefariaText {
  reference: string;
  hebrew: string;
  english: string | null;
  links: SefariaLink[];
}

// =============================================================================
// File System Types
// =============================================================================

export type FileType = "FILE" | "DIRECTORY";

export interface OntologyFile {
  name: string;
  path: string;
  fileType: FileType;
  size: number | null;
  extension: string | null;
  children: OntologyFile[] | null;
}

export interface TestFile {
  id: string;
  name: string;
  path: string;
  module: string;
  testCount: number | null;
}

export interface TestResult {
  testId: string;
  name: string;
  passed: boolean;
  durationMs: number;
  errorMessage: string | null;
  output: string | null;
}

export interface TestSuiteResult {
  total: number;
  passed: number;
  failed: number;
  durationMs: number;
  results: TestResult[];
}

// =============================================================================
// Session Test Types
// =============================================================================

export type SessionTestType = "QUERY" | "QUERY_HLL" | "TEST";

export interface SessionTestResult {
  passed: boolean;
  output: string;
  durationMs: number;
  atoms: string[] | null;
  error: string | null;
  ranAt: string;
}

export interface SessionTestFile {
  name: string;
  filename: string;
  type: SessionTestType;
  lastResult: SessionTestResult | null;
}

// =============================================================================
// Ontology Graph Types (for Visualizer)
// =============================================================================

export type OntologyDomainType = "physical" | "normative" | "classification";

export interface OntologySortNode {
  id: string;
  name: string;
  domain: string;
  iri: string | null;
  description: string | null;
  parent: string | null;
  cwa: boolean;
  sourceFile: string | null;
  encodingNote: string | null;
}

export interface OntologyPredicateNode {
  id: string;
  name: string;
  arity: number;
  signature: string[];
  cwa: boolean;
  isFunctional: boolean;
  worldSensitive: boolean;
  description: string | null;
  hebrew: string | null;
  mandatory: boolean;
  derived: boolean;
  sourceFile: string | null;
  encodingNote: string | null;
  domainSort: string;
  rangeSorts: string[];
}

export interface OntologyEnumNode {
  id: string;
  name: string;
  values: string[];
  parentSort: string | null;
}

export interface OntologyWorldNode {
  id: string;
  name: string;
  era: string | null;
  endorsementMode: string | null;
  awareOf: string[];
  encodingNote: string | null;
}

export interface OntologyConstraintNode {
  id: string;
  name: string;
  constraintType: string;
  description: string | null;
}

export interface ProvenanceEntry {
  proposition: string;
  world: string;
  mode: string;
  sourceWorld: string | null;
  strength: string | null;
}

export interface OntologyGraphEdge {
  source: string;
  target: string;
  edgeType: string;
  label: string | null;
}

export interface OntologyStatistics {
  sortCount: number;
  predicateCount: number;
  enumTypeCount: number;
  enumValueCount: number;
  constraintCount: number;
  worldCount: number;
  edgeCount: number;
}

export interface OntologyGraph {
  sorts: OntologySortNode[];
  predicates: OntologyPredicateNode[];
  enums: OntologyEnumNode[];
  worlds: OntologyWorldNode[];
  constraints: OntologyConstraintNode[];
  provenance: ProvenanceEntry[];
  edges: OntologyGraphEdge[];
  vizHints: Record<string, Record<string, string>>;
  statistics: OntologyStatistics;
  version: string;
}

// =============================================================================
// Queries
// =============================================================================

export const HEALTH_QUERY = `
  query Health {
    health {
      status
      version
    }
  }
`;

export const SESSIONS_QUERY = `
  query Sessions {
    sessions {
      id
      name
      seif
      phase
      status
      checkpoints {
        phase
        completed
        completedAt
      }
      artifacts {
        path
        type
        size
      }
      createdAt
      branchName
      worktreePath
      terminalId
      terminalActive
      agentPid
      agentActive
      errorMessage
      health
      healthDetail
      lastHealthCheck
      deletedAt
      deletionReason
      targetSeif
      complexityScore
      complexityFactors
      questionsPending
      questionsResolved
      dependenciesData
      metrics
      started
      lastActivity
      checkpointDetails {
        id
        phase
        status
        approvedBy
        completedAt
        artifacts
        testResults
        compileResults
        metadata
      }
      sourceChain {
        id
        tool
        reference
        category
        fetched
        timestamp
      }
      notes {
        id
        phase
        note
        timestamp
      }
    }
  }
`;

export const SESSION_QUERY = `
  query Session($id: String!) {
    session(id: $id) {
      id
      name
      seif
      phase
      status
      checkpoints {
        phase
        completed
        completedAt
      }
      artifacts {
        path
        type
        size
      }
      createdAt
      branchName
      worktreePath
      terminalId
      terminalActive
      agentPid
      agentActive
      errorMessage
      targetSeif
      complexityScore
      complexityFactors
      questionsPending
      questionsResolved
      dependenciesData
      metrics
      started
      lastActivity
      checkpointDetails {
        id
        phase
        status
        approvedBy
        completedAt
        artifacts
        testResults
        compileResults
        metadata
      }
      sourceChain {
        id
        tool
        reference
        category
        fetched
        timestamp
      }
      notes {
        id
        phase
        note
        timestamp
      }
    }
  }
`;

export const ACTIVE_SESSION_QUERY = `
  query ActiveSession {
    activeSession {
      id
      name
      seif
      phase
      status
      checkpoints {
        phase
        completed
        completedAt
      }
      artifacts {
        path
        type
        size
      }
      createdAt
      branchName
      worktreePath
      terminalId
      terminalActive
      agentPid
      agentActive
      errorMessage
      targetSeif
      complexityScore
      complexityFactors
      questionsPending
      questionsResolved
      dependenciesData
      metrics
      started
      lastActivity
      checkpointDetails {
        id
        phase
        status
        approvedBy
        completedAt
        artifacts
        testResults
        compileResults
        metadata
      }
      sourceChain {
        id
        tool
        reference
        category
        fetched
        timestamp
      }
      notes {
        id
        phase
        note
        timestamp
      }
    }
  }
`;

export const PREDICATES_QUERY = `
  query Predicates($domain: String, $search: String) {
    predicates(domain: $domain, search: $search) {
      name
      arity
      domain
      signature
      description
    }
  }
`;

export const PREDICATE_QUERY = `
  query Predicate($name: String!) {
    predicate(name: $name) {
      name
      arity
      domain
      signature
      description
    }
  }
`;

export const COVERAGE_QUERY = `
  query Coverage($worktreePath: String) {
    coverage(worktreePath: $worktreePath) {
      code {
        percentage
        covered
        total
        uncoveredItems
      }
      feature {
        percentage
        covered
        total
        uncoveredItems
      }
      api {
        percentage
        covered
        total
        uncoveredItems
      }
      aggregate
    }
  }
`;

export const SEFARIA_TEXT_QUERY = `
  query SefariaText($reference: String!) {
    sefariaText(reference: $reference) {
      reference
      hebrew
      english
      links {
        targetRef
        type
        snippet
      }
    }
  }
`;

export const CORPUS_COVERAGE_QUERY = `
  query CorpusCoverage($worktreePath: String) {
    corpusCoverage(worktreePath: $worktreePath) {
      version
      lastUpdated
      progress {
        totalSimanimStarted
        totalSeifimEncoded
        totalRules
        totalMakor
        percentComplete
      }
      sections {
        id
        name
        nameHebrew
        simanRange
        simanStart
        simanEnd
        totalSimanim
        encodedSimanim
        totalSeifim
        encodedSeifim
        percent
      }
      encodedSeifim {
        reference
        siman
        seif
        file
        description
        status
        rulesCount
        makorCount
        testsPassed
        testsTotal
        encodedDate
        sessionId
      }
    }
  }
`;

const FILE_FIELDS = `
  name
  path
  fileType
  size
  extension
`;

function nestChildren(depth: number): string {
  if (depth <= 0) return FILE_FIELDS;
  return `${FILE_FIELDS}\nchildren {\n${nestChildren(depth - 1)}\n}`;
}

export const ONTOLOGY_FILES_QUERY = `
  query OntologyFiles($subpath: String) {
    ontologyFiles(subpath: $subpath) {
      ${nestChildren(10)}
    }
  }
`;

export const FILE_CONTENT_QUERY = `
  query FileContent($path: String!) {
    fileContent(path: $path)
  }
`;

export const TEST_FILES_QUERY = `
  query TestFiles($module: String) {
    testFiles(module: $module) {
      id
      name
      path
      module
      testCount
    }
  }
`;

export const TEST_MODULES_QUERY = `
  query TestModules {
    testModules
  }
`;

export const SESSION_TESTS_QUERY = `
  query SessionTests($sessionId: String!) {
    sessionTests(sessionId: $sessionId) {
      name
      filename
      type
      lastResult {
        passed
        output
        durationMs
        atoms
        error
        ranAt
      }
    }
  }
`;

// =============================================================================
// Mutations
// =============================================================================

export const CREATE_SESSION_MUTATION = `
  mutation CreateSession($name: String!) {
    createSession(name: $name) {
      id
      name
      seif
      phase
      status
      checkpoints {
        phase
        completed
        completedAt
      }
      artifacts {
        path
        type
        size
      }
      createdAt
      branchName
      worktreePath
      terminalId
      terminalActive
      agentPid
      agentActive
      errorMessage
      targetSeif
      complexityScore
      complexityFactors
      questionsPending
      questionsResolved
      dependenciesData
      metrics
      started
      lastActivity
      checkpointDetails {
        id
        phase
        status
        approvedBy
        completedAt
        artifacts
        testResults
        compileResults
        metadata
      }
      sourceChain {
        id
        tool
        reference
        category
        fetched
        timestamp
      }
      notes {
        id
        phase
        note
        timestamp
      }
    }
  }
`;

export const SYNC_SESSION_MUTATION = `
  mutation SyncSession($sessionId: String!) {
    syncSession(sessionId: $sessionId) {
      id
      name
      seif
      phase
      status
      checkpoints { phase completed completedAt }
      artifacts { path type size }
      createdAt
      branchName
      worktreePath
      terminalId
      terminalActive
      agentPid
      agentActive
      errorMessage
      targetSeif
      complexityScore
      complexityFactors
      questionsPending
      questionsResolved
      dependenciesData
      metrics
      started
      lastActivity
      checkpointDetails { id phase status approvedBy completedAt artifacts testResults compileResults metadata }
      sourceChain { id tool reference category fetched timestamp }
      notes { id phase note timestamp }
    }
  }
`;

export const PUBLISH_SESSION_MUTATION = `
  mutation PublishSession($sessionId: String!) {
    publishSession(sessionId: $sessionId) {
      id
      name
      seif
      phase
      status
      checkpoints { phase completed completedAt }
      artifacts { path type size }
      createdAt
      branchName
      worktreePath
      terminalId
      terminalActive
      agentPid
      agentActive
      errorMessage
      targetSeif
      complexityScore
      complexityFactors
      questionsPending
      questionsResolved
      dependenciesData
      metrics
      started
      lastActivity
      checkpointDetails { id phase status approvedBy completedAt artifacts testResults compileResults metadata }
      sourceChain { id tool reference category fetched timestamp }
      notes { id phase note timestamp }
    }
  }
`;

export const COMMIT_SESSION_MUTATION = `
  mutation CommitSession($sessionId: String!, $message: String!) {
    commitSession(sessionId: $sessionId, message: $message) {
      id
      name
      seif
      phase
      status
      checkpoints { phase completed completedAt }
      artifacts { path type size }
      createdAt
      branchName
      worktreePath
      terminalId
      terminalActive
      agentPid
      agentActive
      errorMessage
      targetSeif
      complexityScore
      complexityFactors
      questionsPending
      questionsResolved
      dependenciesData
      metrics
      started
      lastActivity
      checkpointDetails { id phase status approvedBy completedAt artifacts testResults compileResults metadata }
      sourceChain { id tool reference category fetched timestamp }
      notes { id phase note timestamp }
    }
  }
`;

export const MERGE_SESSION_MUTATION = `
  mutation MergeSession($sessionId: String!) {
    mergeSession(sessionId: $sessionId) {
      id
      name
      seif
      phase
      status
      checkpoints { phase completed completedAt }
      artifacts { path type size }
      createdAt
      branchName
      worktreePath
      terminalId
      terminalActive
      agentPid
      agentActive
      errorMessage
      targetSeif
      complexityScore
      complexityFactors
      questionsPending
      questionsResolved
      dependenciesData
      metrics
      started
      lastActivity
      checkpointDetails { id phase status approvedBy completedAt artifacts testResults compileResults metadata }
      sourceChain { id tool reference category fetched timestamp }
      notes { id phase note timestamp }
    }
  }
`;

export const DELETE_SESSION_MUTATION = `
  mutation DeleteSession($sessionId: String!) {
    deleteSession(sessionId: $sessionId)
  }
`;

export const HARD_DELETE_SESSION_MUTATION = `
  mutation HardDeleteSession($sessionId: String!) {
    hardDeleteSession(sessionId: $sessionId)
  }
`;

export const ADVANCE_PHASE_MUTATION = `
  mutation AdvancePhase($sessionId: String!) {
    advancePhase(sessionId: $sessionId) {
      id
      name
      seif
      phase
      status
      checkpoints {
        phase
        completed
        completedAt
      }
      artifacts {
        path
        type
        size
      }
      createdAt
      branchName
      worktreePath
      terminalId
      terminalActive
      agentPid
      agentActive
      errorMessage
      targetSeif
      complexityScore
      complexityFactors
      questionsPending
      questionsResolved
      dependenciesData
      metrics
      started
      lastActivity
      checkpointDetails {
        id
        phase
        status
        approvedBy
        completedAt
        artifacts
        testResults
        compileResults
        metadata
      }
      sourceChain {
        id
        tool
        reference
        category
        fetched
        timestamp
      }
      notes {
        id
        phase
        note
        timestamp
      }
    }
  }
`;

export const EXECUTE_QUERY_MUTATION = `
  mutation ExecuteQuery($pattern: String!, $world: String) {
    executeQuery(pattern: $pattern, world: $world) {
      atoms {
        predicate
        arguments
        world
      }
      groundingTime
      solveTime
      warnings
    }
  }
`;

export const EXECUTE_FILE_MUTATION = `
  mutation ExecuteFile($path: String!) {
    executeFile(path: $path) {
      atoms {
        predicate
        arguments
        world
      }
      groundingTime
      solveTime
      warnings
    }
  }
`;

export const RUN_TEST_MUTATION = `
  mutation RunTest($path: String!) {
    runTest(path: $path) {
      testId
      name
      passed
      durationMs
      errorMessage
      output
    }
  }
`;

export const RUN_TEST_MODULE_MUTATION = `
  mutation RunTestModule($module: String!) {
    runTestModule(module: $module) {
      total
      passed
      failed
      durationMs
      results {
        testId
        name
        passed
        durationMs
        errorMessage
        output
      }
    }
  }
`;

export const RUN_SESSION_TEST_MUTATION = `
  mutation RunSessionTest($sessionId: String!, $filename: String!, $timeoutSeconds: Int) {
    runSessionTest(sessionId: $sessionId, filename: $filename, timeoutSeconds: $timeoutSeconds) {
      passed
      output
      durationMs
      atoms
      error
      ranAt
    }
  }
`;

export const EXPLAIN_ATOM_MUTATION = `
  mutation ExplainAtom($atom: String!, $world: String, $worktreePath: String) {
    explainAtom(atom: $atom, world: $world, worktreePath: $worktreePath) {
      atom
      world
      holds
      usingXclingo
      tree
      textTree
      method
      error
    }
  }
`;

export const ONTOLOGY_GRAPH_QUERY = `
  query OntologyGraph($worktreePath: String) {
    ontologyGraph(worktreePath: $worktreePath) {
      sorts {
        id
        name
        domain
        iri
        description
        parent
        cwa
        sourceFile
        encodingNote
      }
      predicates {
        id
        name
        arity
        signature
        cwa
        isFunctional
        worldSensitive
        description
        hebrew
        mandatory
        derived
        sourceFile
        encodingNote
        domainSort
        rangeSorts
      }
      enums {
        id
        name
        values
        parentSort
      }
      worlds {
        id
        name
        era
        endorsementMode
        awareOf
        encodingNote
      }
      constraints {
        id
        name
        constraintType
        description
      }
      provenance {
        proposition
        world
        mode
        sourceWorld
        strength
      }
      edges {
        source
        target
        edgeType
        label
      }
      vizHints
      statistics {
        sortCount
        predicateCount
        enumTypeCount
        enumValueCount
        constraintCount
        worldCount
        edgeCount
      }
      version
    }
  }
`;

// =============================================================================
// Response Types
// =============================================================================

export interface HealthQueryResponse {
  health: HealthStatus;
}

export interface SessionsQueryResponse {
  sessions: GqlSession[];
}

export interface SessionQueryResponse {
  session: GqlSession | null;
}

export interface ActiveSessionQueryResponse {
  activeSession: GqlSession | null;
}

export interface PredicatesQueryResponse {
  predicates: GqlPredicate[];
}

export interface PredicateQueryResponse {
  predicate: GqlPredicate | null;
}

export interface CoverageQueryResponse {
  coverage: CoverageReport;
}

export interface SefariaTextQueryResponse {
  sefariaText: SefariaText | null;
}

export interface CorpusCoverageQueryResponse {
  corpusCoverage: CorpusCoverage;
}

export interface CreateSessionMutationResponse {
  createSession: GqlSession;
}

export interface SyncSessionMutationResponse {
  syncSession: GqlSession | null;
}

export interface PublishSessionMutationResponse {
  publishSession: GqlSession | null;
}

export interface CommitSessionMutationResponse {
  commitSession: GqlSession | null;
}

export interface MergeSessionMutationResponse {
  mergeSession: GqlSession | null;
}

export interface DeleteSessionMutationResponse {
  deleteSession: boolean;
}

export interface HardDeleteSessionMutationResponse {
  hardDeleteSession: boolean;
}

export interface AdvancePhaseMutationResponse {
  advancePhase: GqlSession | null;
}

export interface ExecuteQueryMutationResponse {
  executeQuery: QueryResult;
}

export interface ExecuteFileMutationResponse {
  executeFile: QueryResult;
}

export interface OntologyFilesQueryResponse {
  ontologyFiles: OntologyFile[];
}

export interface FileContentQueryResponse {
  fileContent: string | null;
}

export interface TestFilesQueryResponse {
  testFiles: TestFile[];
}

export interface TestModulesQueryResponse {
  testModules: string[];
}

export interface RunTestMutationResponse {
  runTest: TestResult;
}

export interface RunTestModuleMutationResponse {
  runTestModule: TestSuiteResult;
}

export interface SessionTestsQueryResponse {
  sessionTests: SessionTestFile[];
}

export interface RunSessionTestMutationResponse {
  runSessionTest: SessionTestResult;
}

// Explain types
export interface ExplainResult {
  atom: string;
  world: string;
  holds: boolean;
  usingXclingo: boolean;
  tree: Record<string, unknown> | null;
  textTree: string | null;
  method: string;
  error: string | null;
}

export interface ExplainAtomMutationResponse {
  explainAtom: ExplainResult;
}

export interface OntologyGraphQueryResponse {
  ontologyGraph: OntologyGraph;
}
