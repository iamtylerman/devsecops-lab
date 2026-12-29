#!/usr/bin/env bash
# Single-candidate review. Never promotes a candidate to a deployed run.
set -euo pipefail
umask 077
if [[ $# != 3 || ! -f $1 || ! -d $2 || -e $3 || -L $3 ]]; then
  echo 'Usage: scan.sh IMAGE_ARCHIVE MANIFEST_DIRECTORY NEW_OUTPUT_DIRECTORY' >&2
  exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd -P)
out=$(realpath -m -- "$3")
if [[ "$out/" == "$root/"* ]]; then
  echo 'Use a private output directory outside this checkout.' >&2
  exit 2
fi
mkdir -- "$out"
trivy image --input "$1" --scanners vuln --offline-scan --skip-db-update \
  --disable-telemetry --no-progress --format json --output "$out/image.json" 2>"$out/image.log"
trivy config --misconfig-scanners kubernetes --skip-check-update --disable-telemetry \
  --format json --output "$out/config.json" -- "$2" 2>"$out/config.log"
jq -e '(.Metadata.ImageConfig | .os=="linux" and .architecture=="arm64")
       and (.Results | type=="array" and length>0)' "$out/image.json" >/dev/null
jq -e '(.Results | type=="array" and length>0)' "$out/config.json" >/dev/null
jq -n --slurpfile img "$out/image.json" --slurpfile cfg "$out/config.json" '
  [$img[0].Results[].Vulnerabilities[]?] as $v |
  {occurrences: ($v|length),
   unique_cves: ([$v[].VulnerabilityID | select(test("^CVE-[0-9]{4}-[0-9]{4,}$"))] | unique | length),
   failed_checks: ([$cfg[0].Results[].Misconfigurations[]? | select(.Status=="FAIL")] | length)}
' > "$out/candidate.json"
cat "$out/candidate.json"
