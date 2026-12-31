#!/usr/bin/env bash
set -euo pipefail
BIN="${1:-./build/strata}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
cat > "$TMP/lineitem.tbl" <<'DATA'
1|10|1|1|10|100|0.06|0.05|N|O|1994-06-01|1994-06-02|1994-06-03|DELIVER IN PERSON|AIR|sample|
2|20|1|1|25|200|0.05|0.02|R|F|1995-09-15|1995-09-16|1995-09-17|DELIVER IN PERSON|AIR|sample|
3|10|1|1|12|50|0.07|0.01|N|O|1998-08-01|1998-08-02|1998-08-03|DELIVER IN PERSON|AIR|sample|
4|10|1|1|5|100|0.10|0.02|N|O|1995-09-15|1995-09-16|1995-09-17|DELIVER IN PERSON|AIR|sample|
5|20|1|1|5|100|0.00|0.02|N|O|1995-09-16|1995-09-17|1995-09-18|DELIVER IN PERSON|AIR|sample|
DATA
cat > "$TMP/part.tbl" <<'DATA'
10|part|mfgr|brand|PROMO BRASS|type|size|container|100.00|comment|
20|part|mfgr|brand|STANDARD COPPER|type|size|container|100.00|comment|
DATA
Q6="$("$BIN" --query Q6 --data-dir "$TMP" --threads 2)"
grep -q '^6$' <<< "$Q6"
Q1="$("$BIN" --query Q1 --data-dir "$TMP")"
grep -q 'returnflag|linestatus' <<< "$Q1"
Q14="$("$BIN" --query Q14 --data-dir "$TMP")"
grep -q 'promo_revenue_percentage' <<< "$Q14"
grep -q '^23.6842105263158$' <<< "$Q14"
