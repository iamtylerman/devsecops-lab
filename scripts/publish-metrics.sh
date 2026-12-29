#!/usr/bin/env bash
# Replace only this collector's file, and only after receipt validation.
set -euo pipefail
umask 077
if [[ $# != 3 || ! -d $1 || ! -f $2 || ! -d $3 ]]; then
  echo 'Usage: publish-metrics.sh RUN RECEIPT_INDEX TEXTFILE_DIRECTORY' >&2
  exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd -P)
dir=$(cd "$3" && pwd -P)
[[ "$dir/" != "$root/"* ]] || exit 2
exec 9>>"$dir/.the-eye.lock"
flock -n 9
tmp=$(mktemp "$dir/.the-eye.XXXXXXXX")
trap 'unlink "$tmp"' EXIT
python3 "$root/scripts/the_eye.py" "$1" --receipts "$2" --prometheus > "$tmp"
if [[ -e "$dir/the-eye.prom" ]]; then
  previous=$(awk '$1 == "the_eye_scan_timestamp_seconds" { print $2 }' "$dir/the-eye.prom")
  incoming=$(awk '$1 == "the_eye_scan_timestamp_seconds" { print $2 }' "$tmp")
  [[ "$previous" =~ ^[0-9]+$ && "$incoming" =~ ^[0-9]+$ ]] || exit 1
  if (( incoming < previous )); then
    echo 'Refusing to replace newer metrics with older evidence.' >&2
    exit 1
  fi
fi
chmod 0640 "$tmp"
mv -T -- "$tmp" "$dir/the-eye.prom"
trap - EXIT
