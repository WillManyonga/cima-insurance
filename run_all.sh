#!/usr/bin/env bash
# Rebuild every output from countries/<code>/reference/figures.csv.  To re-read the PDFs first: python tools/build_figures.py
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONPATH=src LIFEDATA_RAW="$PWD/data/raw"
python tools/setup_countries.py
for d in ${*:-$(ls countries)}; do
  export LIFEDATA_ROOT="$PWD/countries/$d" LIFEDATA_REF="$PWD/countries/$d/reference" LIFEDATA_CONFIG="$PWD/countries/$d/config"
  for m in extract panel views validate dashboard explorer; do python -m lifedata.$m > /tmp/$d.log 2>&1 || { cat /tmp/$d.log; exit 1; }; done
  tail -1 /tmp/$d.log | sed "s/^/$d: /"
  mkdir -p site/data && mv "countries/$d/site/data/explorer.json" "site/data/$d.json" && rm -r "countries/$d/site"
done
python tools/stack.py
python tools/country_profile.py
python tools/register.py
