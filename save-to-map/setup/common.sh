# shellcheck shell=bash
# Shared helpers for the setup scripts. Source, don't run.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="$ROOT/secrets.env"

die() { echo "error: $*" >&2; exit 1; }
need() { command -v "$1" >/dev/null 2>&1 || die "$1 is not installed. $2"; }

load_env() {
  [ -f "$ENV_FILE" ] || die "secrets.env not found. cp secrets.env.example secrets.env and fill it in."
  set -a; # shellcheck disable=SC1090
  . "$ENV_FILE"; set +a
}

# set_env KEY VALUE: writes or replaces KEY in secrets.env
set_env() {
  local key="$1" val="$2"
  if grep -q "^$key=" "$ENV_FILE"; then
    local tmp; tmp="$(mktemp)"
    awk -v k="$key" -v v="$val" 'BEGIN{FS=OFS="="} $1==k{print k"="v; next} {print}' "$ENV_FILE" > "$tmp" && mv "$tmp" "$ENV_FILE"
  else
    printf '%s=%s\n' "$key" "$val" >> "$ENV_FILE"
  fi
  export "$key=$val"
}

random_token() { openssl rand -hex 24; }
