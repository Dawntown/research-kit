#!/usr/bin/env bash
# Runs locally as `bash run.sh`, or on a Slurm cluster as `sbatch run.sh`.
# bash reads the #SBATCH lines below as comments, so one file serves both.
#SBATCH --job-name=EXPNAME
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G
#SBATCH --time=00:10:00
#SBATCH --output=logs/%x-%j.out
#SBATCH --error=logs/%x-%j.err

set -euo pipefail

# Resolve paths from this script, never from the caller's cwd.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Replace IDEA_SLUG when copying this template into an idea's experiment.
IDEA_NAME="IDEA_SLUG"
IDEA_ENV_PREFIX="${CONDA_PREFIX:-}"
# Precedence (data.md Rule 7): PY -> activated idea env -> MAMBA_ROOT_PREFIX -> named conda env.
if [[ -n "${PY:-}" ]]; then
    :
elif [[ -n "$IDEA_ENV_PREFIX" && "${IDEA_ENV_PREFIX##*/}" == "$IDEA_NAME" ]]; then
    PY="$IDEA_ENV_PREFIX/bin/python"
elif [[ -n "${MAMBA_ROOT_PREFIX:-}" ]]; then
    PY="$MAMBA_ROOT_PREFIX/envs/$IDEA_NAME/bin/python"
elif command -v conda >/dev/null 2>&1; then
    PY="$(conda run --no-capture-output -n "$IDEA_NAME" python -c 'import sys; print(sys.executable)')"
else
    echo "Activate the $IDEA_NAME conda environment, set MAMBA_ROOT_PREFIX, or set PY to its Python executable." >&2
    exit 1
fi
if [[ ! -x "$PY" ]]; then
    echo "Selected Python executable is unavailable: $PY" >&2
    exit 1
fi

mkdir -p "$HERE/logs"
echo "HERE=$HERE"
echo "PY=$PY"
echo "SLURM_JOB_ID=${SLURM_JOB_ID:-<none: running locally>}"

cd "$HERE"
exec "$PY" run.py "$@"
