"""Stack the countries into data/processed: every value, the market by country, and the insurers by country."""
import json
import os

import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "data", "processed")
os.makedirs(OUT, exist_ok=True)
S = []
for d in sorted(os.listdir(os.path.join(ROOT, "countries"))):
    if d == "zone":
        continue
    c = json.load(open(os.path.join(ROOT, "countries", d, "config", "country.json"), encoding="utf-8"))
    x = pd.read_csv(os.path.join(ROOT, "countries", d, "data", "processed", "life_standard.csv.gz"), keep_default_na=False)
    x["country"], x["iso3"] = c["name"], c["iso3"]
    S.append(x)
s = pd.concat(S, ignore_index=True)
s["segment"] = s.line.map(lambda l: "non_life" if l.startswith("nl_") else "life")
s.to_csv(os.path.join(OUT, "cima_standard.csv.gz"), index=False)
s["value_local"] = pd.to_numeric(s.value_local)
for name, part in (("cima_market.csv", s[s.company_id == "_market"]), ("cima_insurers.csv", s[s.company_id != "_market"])):
    k = ["iso3", "country", "segment"] + ([] if name == "cima_market.csv" else ["company_id", "display_name"]) + ["year", "line"]
    t = part.pivot_table(index=k, columns="measure", values="value_local", aggfunc="first").reset_index()
    t.to_csv(os.path.join(OUT, name), index=False, float_format="%.10g")
    print(name, len(t), "rows")
