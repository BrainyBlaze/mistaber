#!/bin/bash
#
# Mistaber E2E Simulation Setup Script
#
# This script sets up a complete environment for running the E2E simulation
# from a bare machine. It handles all prerequisites, dependencies, and services.
#
# Usage:
#   ./setup.sh                     # Full setup with repo clone
#   ./setup.sh --skip-clone        # Use existing repo (for development)
#   ./setup.sh --repo-path /path   # Use specific repo path
#   ./setup.sh --verbose           # Show detailed output
#   ./setup.sh --dry-run           # Preview without executing
#
# Author: Mistaber Project
# Date: 2026-01-28

set -euo pipefail

# =============================================================================
# Configuration
# =============================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEFAULT_WORKSPACE="$HOME/mistaber-e2e-test"
DEFAULT_REPO_URL="https://github.com/BrainyBlaze/mistaber.git"
TMUX_SESSION="mistaber-e2e"
BACKEND_PORT=8000
FRONTEND_PORT=5173

# Minimum versions
MIN_PYTHON_VERSION="3.10"
MIN_NODE_VERSION="20"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# =============================================================================
# Parse Arguments
# =============================================================================

SKIP_CLONE=false
REPO_PATH=""
WORKSPACE="$DEFAULT_WORKSPACE"
VERBOSE=false
DRY_RUN=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --skip-clone)
            SKIP_CLONE=true
            shift
            ;;
        --repo-path)
            REPO_PATH="$2"
            SKIP_CLONE=true
            shift 2
            ;;
        --workspace)
            WORKSPACE="$2"
            shift 2
            ;;
        --verbose)
            VERBOSE=true
            shift
            ;;
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --help|-h)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --skip-clone        Use existing repo instead of cloning"
            echo "  --repo-path PATH    Path to existing mistaber repo"
            echo "  --workspace PATH    Workspace location (default: ~/mistaber-e2e-test)"
            echo "  --verbose           Show detailed output"
            echo "  --dry-run           Preview without executing"
            echo "  --help, -h          Show this help"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

# If --skip-clone but no --repo-path, use script's directory as repo
if [[ "$SKIP_CLONE" == true && -z "$REPO_PATH" ]]; then
    # Script is in repo root
    REPO_PATH="$SCRIPT_DIR"
fi

# =============================================================================
# Helper Functions
# =============================================================================

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[✓]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_step() {
    echo ""
    echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
}

run_cmd() {
    if [[ "$DRY_RUN" == true ]]; then
        echo "[DRY-RUN] $*"
        return 0
    fi

    if [[ "$VERBOSE" == true ]]; then
        "$@"
    else
        "$@" > /dev/null 2>&1
    fi
}

check_command() {
    local cmd=$1
    local name=${2:-$1}

    if command -v "$cmd" &> /dev/null; then
        return 0
    else
        return 1
    fi
}

version_gte() {
    # Compare versions: returns 0 if $1 >= $2
    printf '%s\n%s\n' "$2" "$1" | sort -V -C
}

# =============================================================================
# Phase 0: System Prerequisites Check
# =============================================================================

check_prerequisites() {
    log_step "Phase 0: Checking System Prerequisites"

    local all_ok=true

    # Check Python
    if check_command python3; then
        local py_version=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
        if version_gte "$py_version" "$MIN_PYTHON_VERSION"; then
            log_success "Python $py_version"
        else
            log_error "Python $py_version found, but $MIN_PYTHON_VERSION+ required"
            all_ok=false
        fi
    else
        log_error "Python not found. Install with: sudo apt install python3 python3-venv python3-pip"
        all_ok=false
    fi

    # Check pip
    if check_command pip3; then
        local pip_version=$(pip3 --version | awk '{print $2}')
        log_success "pip $pip_version"
    else
        log_error "pip not found. Install with: sudo apt install python3-pip"
        all_ok=false
    fi

    # Check Node.js
    if check_command node; then
        local node_version=$(node --version | sed 's/v//' | cut -d. -f1)
        if [[ "$node_version" -ge "${MIN_NODE_VERSION}" ]]; then
            log_success "Node.js $(node --version)"
        else
            log_error "Node.js v$node_version found, but v$MIN_NODE_VERSION+ required"
            all_ok=false
        fi
    else
        log_error "Node.js not found. Install with: nvm install 20 or sudo apt install nodejs"
        all_ok=false
    fi

    # Check npm
    if check_command npm; then
        log_success "npm $(npm --version)"
    else
        log_error "npm not found. Install with Node.js"
        all_ok=false
    fi

    # Check git
    if check_command git; then
        log_success "git $(git --version | awk '{print $3}')"
    else
        log_error "git not found. Install with: sudo apt install git"
        all_ok=false
    fi

    # Check tmux
    if check_command tmux; then
        log_success "tmux $(tmux -V | awk '{print $2}')"
    else
        log_error "tmux not found. Install with: sudo apt install tmux"
        all_ok=false
    fi

    # Check Claude CLI
    if check_command claude; then
        log_success "Claude CLI $(claude --version 2>/dev/null || echo 'installed')"
    else
        log_error "Claude CLI not found. Install with: npm install -g @anthropic-ai/claude-code"
        all_ok=false
    fi

    # Check curl (for health checks)
    if check_command curl; then
        log_success "curl $(curl --version | head -1 | awk '{print $2}')"
    else
        log_error "curl not found. Install with: sudo apt install curl"
        all_ok=false
    fi

    if [[ "$all_ok" == false ]]; then
        log_error "Missing prerequisites. Please install missing tools and try again."
        exit 1
    fi

    log_success "All prerequisites satisfied"
}

# =============================================================================
# Phase 1: Repository Setup
# =============================================================================

setup_repository() {
    log_step "Phase 1: Repository Setup"

    if [[ "$SKIP_CLONE" == true ]]; then
        log_info "Using existing repository at: $REPO_PATH"

        if [[ ! -d "$REPO_PATH" ]]; then
            log_error "Repository path does not exist: $REPO_PATH"
            exit 1
        fi

        # Verify repo structure
        if [[ ! -d "$REPO_PATH/mistaber" || ! -d "$REPO_PATH/dashboard" || ! -d "$REPO_PATH/mistaber-skills" ]]; then
            log_error "Invalid repository structure. Expected directories: mistaber/, dashboard/, mistaber-skills/"
            exit 1
        fi

        log_success "Repository structure verified"
    else
        log_info "Cloning repository from: $DEFAULT_REPO_URL"

        REPO_PATH="$WORKSPACE/mistaber"

        if [[ -d "$REPO_PATH" ]]; then
            log_warn "Repository already exists at $REPO_PATH, pulling latest..."
            run_cmd git -C "$REPO_PATH" pull
        else
            run_cmd git clone "$DEFAULT_REPO_URL" "$REPO_PATH"
        fi

        log_success "Repository cloned to $REPO_PATH"
    fi
}

# =============================================================================
# Phase 2: Create Workspace Structure
# =============================================================================

create_workspace() {
    log_step "Phase 2: Creating Workspace Structure"

    log_info "Workspace location: $WORKSPACE"

    # Create main directories
    run_cmd mkdir -p "$WORKSPACE/workspace/encoding/sources"
    run_cmd mkdir -p "$WORKSPACE/workspace/encoding/corpus"
    run_cmd mkdir -p "$WORKSPACE/workspace/encoding/asp"
    run_cmd mkdir -p "$WORKSPACE/workspace/encoding/tests"
    run_cmd mkdir -p "$WORKSPACE/artifacts/screenshots"
    run_cmd mkdir -p "$WORKSPACE/artifacts/logs"
    run_cmd mkdir -p "$WORKSPACE/artifacts/exports"
    run_cmd mkdir -p "$WORKSPACE/scripts"

    log_success "Created directory structure"

    # Initialize git in workspace for encoding commits
    if [[ ! -d "$WORKSPACE/workspace/.git" ]]; then
        run_cmd git -C "$WORKSPACE/workspace" init
        log_success "Initialized git repository in workspace"
    fi
}

# =============================================================================
# Phase 3: Python Environment Setup
# =============================================================================

setup_python_env() {
    log_step "Phase 3: Python Environment Setup"

    local venv_path="$WORKSPACE/venv"

    # Create venv
    if [[ ! -d "$venv_path" ]]; then
        log_info "Creating Python virtual environment..."

        # Try python3 -m venv first
        if python3 -m venv "$venv_path" 2>/dev/null; then
            log_success "Created venv at $venv_path"
        # Fallback to virtualenv if available
        elif command -v virtualenv &>/dev/null; then
            log_info "python3-venv not available, trying virtualenv..."
            virtualenv -p python3 "$venv_path"
            log_success "Created venv using virtualenv at $venv_path"
        # Try pip install virtualenv and use it
        elif pip3 install --user virtualenv &>/dev/null; then
            log_info "Installed virtualenv, creating venv..."
            ~/.local/bin/virtualenv -p python3 "$venv_path"
            log_success "Created venv using virtualenv at $venv_path"
        else
            log_error "Cannot create virtual environment."
            log_error "Please install python3-venv: sudo apt install python3.10-venv"
            log_error "Or install virtualenv: pip3 install virtualenv"
            exit 1
        fi
    else
        log_info "Venv already exists at $venv_path"
    fi

    # Activate venv
    if [[ "$DRY_RUN" == true ]]; then
        echo "[DRY-RUN] source $venv_path/bin/activate"
    else
        source "$venv_path/bin/activate"
    fi
    log_success "Activated venv"

    # Upgrade pip
    log_info "Upgrading pip..."
    run_cmd pip install --upgrade pip
    log_success "pip upgraded"

    # Install mistaber from repo with all extras
    log_info "Installing mistaber package with all dependencies..."
    run_cmd pip install -e "$REPO_PATH[dev,dashboard,explain]"
    log_success "Installed mistaber with dev, dashboard, and explain extras"

    # Install PyYAML for plugin hooks
    log_info "Installing PyYAML..."
    run_cmd pip install pyyaml
    log_success "Installed PyYAML"

    # Verify installations
    if [[ "$DRY_RUN" == true ]]; then
        log_info "[DRY-RUN] Would verify: mistaber, PyYAML, clingo"
        return 0
    fi

    log_info "Verifying installations..."

    if python -c "import mistaber" 2>/dev/null || command -v mistaber &>/dev/null; then
        log_success "mistaber package OK"
    else
        log_warn "mistaber import failed, but may still work via CLI"
    fi

    if python -c "import yaml" 2>/dev/null; then
        log_success "PyYAML OK"
    else
        log_error "PyYAML import failed"
        exit 1
    fi

    if command -v clingo &>/dev/null; then
        log_success "clingo $(clingo --version | head -1)"
    else
        log_info "Installing clingo..."
        run_cmd pip install clingo
        log_success "Installed clingo"
    fi
}

# =============================================================================
# Phase 4: Node.js Environment Setup
# =============================================================================

setup_node_env() {
    log_step "Phase 4: Node.js Environment Setup"

    local frontend_path="$REPO_PATH/dashboard/frontend"

    if [[ ! -d "$frontend_path" ]]; then
        log_error "Frontend directory not found: $frontend_path"
        exit 1
    fi

    if [[ "$DRY_RUN" == true ]]; then
        echo "[DRY-RUN] cd $frontend_path"
        echo "[DRY-RUN] npm install"
        echo "[DRY-RUN] npm run build"
        log_success "npm dependencies would be installed"
        log_success "Frontend build would be verified"
        return 0
    fi

    cd "$frontend_path"

    # Install dependencies
    if [[ ! -d "node_modules" ]]; then
        log_info "Installing npm dependencies..."
        run_cmd npm install
        log_success "npm dependencies installed"
    else
        log_info "node_modules exists, checking for updates..."
        run_cmd npm install
        log_success "npm dependencies updated"
    fi

    # Verify build works
    log_info "Verifying frontend build..."
    if run_cmd npm run build; then
        log_success "Frontend build OK"
    else
        log_error "Frontend build failed"
        exit 1
    fi

    cd - > /dev/null
}

# =============================================================================
# Phase 5: Configure MCP and Plugin
# =============================================================================

configure_mcp_and_plugin() {
    log_step "Phase 5: Configuring MCP and Plugin"

    local workspace_dir="$WORKSPACE/workspace"
    local plugin_source="$REPO_PATH/mistaber-skills"
    local plugin_target="$workspace_dir/.claude/mistaber-skills"

    if [[ "$DRY_RUN" == true ]]; then
        log_info "[DRY-RUN] Would create $workspace_dir/.mcp.json"
        log_info "[DRY-RUN] Would symlink $plugin_target -> $plugin_source"
        log_success "MCP and plugin would be configured"
        return 0
    fi

    # Create .mcp.json
    log_info "Creating MCP configuration..."
    cat > "$workspace_dir/.mcp.json" << 'EOF'
{
  "mcpServers": {
    "sefaria-texts": {
      "type": "sse",
      "url": "https://mcp.sefaria.org/sse"
    }
  }
}
EOF
    log_success "Created .mcp.json"

    # Create .claude directory and symlink plugin
    log_info "Setting up mistaber-skills plugin..."
    mkdir -p "$workspace_dir/.claude"

    if [[ -L "$plugin_target" ]]; then
        rm "$plugin_target"
    fi

    ln -sf "$plugin_source" "$plugin_target"
    log_success "Symlinked plugin: $plugin_target -> $plugin_source"

    # Validate plugin structure
    log_info "Validating plugin structure..."
    if [[ -f "$plugin_source/.claude-plugin/plugin.json" ]]; then
        log_success "Plugin structure valid"
    else
        log_error "Plugin structure invalid: missing .claude-plugin/plugin.json"
        exit 1
    fi
}

# =============================================================================
# Phase 6: Start Services
# =============================================================================

start_services() {
    log_step "Phase 6: Starting Services"

    # Kill existing tmux session if exists
    if tmux has-session -t "$TMUX_SESSION" 2>/dev/null; then
        log_info "Killing existing tmux session..."
        tmux kill-session -t "$TMUX_SESSION"
    fi

    # Kill any processes on the ports we need
    log_info "Cleaning up ports $BACKEND_PORT and $FRONTEND_PORT..."
    for port in $BACKEND_PORT $FRONTEND_PORT; do
        local pids=$(lsof -ti ":$port" 2>/dev/null || true)
        if [[ -n "$pids" ]]; then
            echo "$pids" | xargs -r kill 2>/dev/null || true
            log_info "Killed processes on port $port"
        fi
    done
    sleep 1

    # Create new tmux session
    log_info "Creating tmux session: $TMUX_SESSION"
    tmux new-session -d -s "$TMUX_SESSION" -n services

    # Start backend in pane 0
    log_info "Starting backend on port $BACKEND_PORT..."
    tmux send-keys -t "$TMUX_SESSION:services.0" "cd $REPO_PATH/dashboard && source $WORKSPACE/venv/bin/activate && uvicorn api.main:app --host 0.0.0.0 --port $BACKEND_PORT --reload" Enter

    # Split and start frontend in pane 1
    tmux split-window -h -t "$TMUX_SESSION:services"
    log_info "Starting frontend on port $FRONTEND_PORT..."
    tmux send-keys -t "$TMUX_SESSION:services.1" "cd $REPO_PATH/dashboard/frontend && npm run dev -- --port $FRONTEND_PORT" Enter

    # Create new window for Claude
    tmux new-window -t "$TMUX_SESSION" -n claude
    log_info "Created Claude window"

    # Wait for services to start
    log_info "Waiting for services to initialize (15 seconds)..."
    sleep 15

    log_success "Services started in tmux session: $TMUX_SESSION"
}

# =============================================================================
# Phase 7: Health Check
# =============================================================================

run_health_check() {
    log_step "Phase 7: Running Health Check"

    if [[ "$DRY_RUN" == true ]]; then
        log_info "[DRY-RUN] Would run health checks for:"
        log_info "  - Python venv activation"
        log_info "  - Backend on port $BACKEND_PORT"
        log_info "  - Frontend on port $FRONTEND_PORT"
        log_info "  - Sefaria MCP endpoint"
        log_info "  - Plugin symlink"
        return 0
    fi

    local all_ok=true

    # Check venv
    if [[ "$(which python)" == *"$WORKSPACE/venv"* ]]; then
        log_success "Python venv active"
    else
        log_error "Python venv not active"
        all_ok=false
    fi

    # Check backend
    log_info "Checking backend health..."
    local backend_tries=0
    local backend_ok=false
    while [[ $backend_tries -lt 5 ]]; do
        if curl -s "http://localhost:$BACKEND_PORT/api/health" | grep -q '"status":"ok"'; then
            backend_ok=true
            break
        fi
        sleep 2
        backend_tries=$((backend_tries + 1))
    done

    if [[ "$backend_ok" == true ]]; then
        log_success "Backend responding on port $BACKEND_PORT"
    else
        log_error "Backend not responding on port $BACKEND_PORT"
        all_ok=false
    fi

    # Check frontend
    log_info "Checking frontend health..."
    local frontend_tries=0
    local frontend_ok=false
    while [[ $frontend_tries -lt 5 ]]; do
        if curl -s "http://localhost:$FRONTEND_PORT" | grep -q 'doctype\|html'; then
            frontend_ok=true
            break
        fi
        sleep 2
        frontend_tries=$((frontend_tries + 1))
    done

    if [[ "$frontend_ok" == true ]]; then
        log_success "Frontend responding on port $FRONTEND_PORT"
    else
        log_error "Frontend not responding on port $FRONTEND_PORT"
        all_ok=false
    fi

    # Check MCP endpoint
    log_info "Checking Sefaria MCP endpoint..."
    if curl -s --max-time 10 "https://mcp.sefaria.org/sse" > /dev/null 2>&1; then
        log_success "Sefaria MCP reachable"
    else
        log_warn "Sefaria MCP not reachable (may still work)"
    fi

    # Check plugin
    log_info "Checking plugin..."
    if [[ -L "$WORKSPACE/workspace/.claude/mistaber-skills" ]]; then
        log_success "Plugin symlink exists"
    else
        log_error "Plugin symlink missing"
        all_ok=false
    fi

    # Print summary
    echo ""
    echo "═══════════════════════════════════════════════════════════════"
    echo "                 MISTABER E2E SETUP COMPLETE"
    echo "═══════════════════════════════════════════════════════════════"
    echo ""
    echo "  Workspace:     $WORKSPACE/workspace"
    echo "  Artifacts:     $WORKSPACE/artifacts"
    echo "  Repository:    $REPO_PATH"
    echo ""
    echo "  Backend:       http://localhost:$BACKEND_PORT"
    echo "  Frontend:      http://localhost:$FRONTEND_PORT"
    echo "  tmux session:  $TMUX_SESSION"
    echo ""
    echo "  To attach to tmux:  tmux attach -t $TMUX_SESSION"
    echo "  To start Claude:    cd $WORKSPACE/workspace && claude"
    echo ""
    echo "═══════════════════════════════════════════════════════════════"

    if [[ "$all_ok" == false ]]; then
        log_error "Some health checks failed. Check logs above."
        exit 1
    fi

    log_success "All health checks passed!"
}

# =============================================================================
# Main
# =============================================================================

main() {
    echo ""
    echo "═══════════════════════════════════════════════════════════════"
    echo "           MISTABER E2E SIMULATION SETUP"
    echo "═══════════════════════════════════════════════════════════════"
    echo ""
    echo "  Workspace:   $WORKSPACE"
    echo "  Skip clone:  $SKIP_CLONE"
    echo "  Repo path:   ${REPO_PATH:-'(will clone)'}"
    echo "  Verbose:     $VERBOSE"
    echo "  Dry run:     $DRY_RUN"
    echo ""

    check_prerequisites
    setup_repository
    create_workspace
    setup_python_env
    setup_node_env
    configure_mcp_and_plugin

    if [[ "$DRY_RUN" == false ]]; then
        start_services
        run_health_check
    else
        log_info "[DRY-RUN] Would start services and run health check"
    fi
}

main "$@"
