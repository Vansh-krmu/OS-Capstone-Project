#!/usr/bin/env bash
# Project-local entry point for the OS Resource Management Simulator.
set -Eeuo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
VENV_DIR="${PROJECT_DIR}/.venv"
VENV_PYTHON="${VENV_DIR}/bin/python"
REQUIREMENTS_FILE="${PROJECT_DIR}/requirements.txt"

usage() {
    cat <<'EOF'
Usage: ./run.sh [COMMAND]

Commands:
  (none)    Launch the interactive simulator
  --demo    Run all sample simulations
  --test    Run the automated unittest suite
  --report  Generate analytical reports from saved results
  --help    Display this help message
EOF
}

COMMAND=""
case "${1:-}" in
    "")
        ;;
    --demo|--test|--report)
        COMMAND="$1"
        ;;
    --help|-h)
        usage
        exit 0
        ;;
    *)
        printf 'Error: unknown command: %s\n\n' "$1" >&2
        usage >&2
        exit 2
        ;;
esac

if ! command -v python3 >/dev/null 2>&1; then
    printf 'Error: Python 3 is required but was not found in PATH.\n' >&2
    exit 127
fi

if [[ ! -x "${VENV_PYTHON}" ]]; then
    printf 'Creating Python virtual environment at %s...\n' "${VENV_DIR}"
    if ! python3 -m venv "${VENV_DIR}"; then
        printf 'Error: could not create the Python virtual environment.\n' >&2
        printf 'Install the Python venv package for your distribution and try again.\n' >&2
        exit 1
    fi
fi

if [[ ! -f "${REQUIREMENTS_FILE}" ]]; then
    printf 'Error: requirements file not found: %s\n' "${REQUIREMENTS_FILE}" >&2
    exit 1
fi

if ! "${VENV_PYTHON}" -c 'import matplotlib, tabulate' >/dev/null 2>&1; then
    printf 'Installing project dependencies in the virtual environment...\n'
    if ! "${VENV_PYTHON}" -m pip install -r "${REQUIREMENTS_FILE}"; then
        printf 'Error: dependency installation failed. No global packages were changed.\n' >&2
        exit 1
    fi
fi

if ! mkdir -p "${PROJECT_DIR}/output/charts" "${PROJECT_DIR}/output/results" "${PROJECT_DIR}/logs"; then
    printf 'Error: could not create output or logging directories.\n' >&2
    exit 1
fi

if [[ -n "${COMMAND}" ]]; then
    exec "${VENV_PYTHON}" "${PROJECT_DIR}/main.py" "${COMMAND}"
else
    exec "${VENV_PYTHON}" "${PROJECT_DIR}/main.py"
fi

