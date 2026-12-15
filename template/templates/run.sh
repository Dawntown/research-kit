#!/usr/bin/env bash
# Runs locally as `bash run.sh`, or on a Slurm cluster as `sbatch run.sh`.
# bash reads the #SBATCH lines below as comments, so one file serves both.
#SBATCH --job-name=exp
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G
#SBATCH --time=00:10:00
#SBATCH --output=logs/%x-%j.out
#SBATCH --error=logs/%x-%j.err

set -euo pipefail

# Resolve paths from this script, never from the caller's cwd.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

_yaml_name() {
    sed -n 's/^[[:space:]]*name:[[:space:]]*["'\'']\{0,1\}\([^"'\''#[:space:]]*\)["'\'']\{0,1\}.*/\1/p' "$1" | head -n 1
}

# Prefer idea-level environment.yml if present; otherwise use root environment.yml.
ENV_NAME=""
if [[ -f "$HERE/../environment.yml" ]]; then
    ENV_NAME="$(_yaml_name "$HERE/../environment.yml")"
else
    SEARCH_DIR="$HERE"
    for _ in 1 2 3 4; do
        SEARCH_DIR="$(dirname "$SEARCH_DIR")"
        if [[ -f "$SEARCH_DIR/environment.yml" ]]; then
            ENV_NAME="$(_yaml_name "$SEARCH_DIR/environment.yml")"
            break
        fi
    done
fi
if [[ -z "$ENV_NAME" ]]; then
    ENV_NAME="$(basename "$(dirname "$HERE")")"
fi

_resolve_conda_py() {
    local base candidate line
    base="$(conda info --base 2>/dev/null || true)"
    if [[ -n "$base" && -x "$base/envs/$ENV_NAME/bin/python" ]]; then
        printf '%s\n' "$base/envs/$ENV_NAME/bin/python"
        return 0
    fi
    while IFS= read -r line; do
        candidate="${line##* }"
        if [[ -x "$candidate/bin/python" ]]; then
            printf '%s\n' "$candidate/bin/python"
            return 0
        fi
    done < <(conda env list 2>/dev/null | awk -v env="$ENV_NAME" '$1 == env {print $0}')
    candidate="$(conda run --no-capture-output -n "$ENV_NAME" python -c 'import sys; print(sys.executable)' 2>/dev/null | tail -n 1 || true)"
    if [[ -n "$candidate" && -x "$candidate" ]]; then
        printf '%s\n' "$candidate"
        return 0
    fi
    return 1
}

_resolve_mamba_py() {
    local base candidate
    if [[ -n "${MAMBA_ROOT_PREFIX:-}" && -x "$MAMBA_ROOT_PREFIX/envs/$ENV_NAME/bin/python" ]]; then
        printf '%s\n' "$MAMBA_ROOT_PREFIX/envs/$ENV_NAME/bin/python"
        return 0
    fi
    if command -v micromamba >/dev/null 2>&1; then
        base="$(micromamba info --base 2>/dev/null || true)"
        if [[ -n "$base" && -x "$base/envs/$ENV_NAME/bin/python" ]]; then
            printf '%s\n' "$base/envs/$ENV_NAME/bin/python"
            return 0
        fi
        candidate="$(micromamba run -n "$ENV_NAME" python -c 'import sys; print(sys.executable)' 2>/dev/null | tail -n 1 || true)"
        if [[ -n "$candidate" && -x "$candidate" ]]; then
            printf '%s\n' "$candidate"
            return 0
        fi
    fi
    return 1
}

# Precedence (data.md Rule 7): PY -> activated matching CONDA_PREFIX -> conda -> micromamba.
IDEA_ENV_PREFIX="${CONDA_PREFIX:-}"
if [[ -n "${PY:-}" ]]; then
    :
elif [[ -n "$IDEA_ENV_PREFIX" && "${IDEA_ENV_PREFIX##*/}" == "$ENV_NAME" && -x "$IDEA_ENV_PREFIX/bin/python" ]]; then
    PY="$IDEA_ENV_PREFIX/bin/python"
elif command -v conda >/dev/null 2>&1 && PY="$(_resolve_conda_py)"; then
    :
elif PY="$(_resolve_mamba_py)"; then
    :
else
    echo "Environment '$ENV_NAME' not found. Create it from root environment.yml (or ideas/<slug>/environment.yml) with conda or micromamba, activate it, or set PY." >&2
    exit 1
fi
if [[ ! -x "$PY" ]]; then
    echo "Selected Python executable is unavailable: $PY" >&2
    exit 1
fi

mkdir -p "$HERE/logs"
echo "HERE=$HERE"
echo "ENV_NAME=$ENV_NAME"
echo "PY=$PY"
echo "SLURM_JOB_ID=${SLURM_JOB_ID:-<none: running locally>}"

cd "$HERE"
exec "$PY" run.py "$@"
