"""The committed outputs must hold together, country by country."""
import csv
import json
import os

import pandas as pd
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CODES = sorted(os.listdir(os.path.join(ROOT, "countries")))
SPOT = list(csv.DictReader(open(os.path.join(ROOT, "tests", "spot_figures.csv"), encoding="utf-8")))


def P(c, *a):
    return os.path.join(ROOT, "countries", c, *a)


def std(c):
    return pd.read_csv(P(c, "data", "processed", "life_standard.csv.gz"), keep_default_na=False)


@pytest.mark.parametrize("c", CODES)
def test_country(c):
    cfg = json.load(open(P(c, "config", "country.json"), encoding="utf-8"))
    assert open(P(c, "validation", "unmapped_names.csv")).read().count("\n") <= 1
    k = pd.read_csv(P(c, "validation", "checks.csv"))
    bad = {f"{r.check}: {r.item}" + (f" {r.where}" if r.check != "totals" else "") for r in k[k.ok == 0].itertuples()}
    assert bad <= set(cfg["known_exceptions"]), bad - set(cfg["known_exceptions"])
    s = std(c)
    assert not s.duplicated(["company_id", "period_type", "year", "quarter", "line", "measure"]).any()
    d = json.load(open(os.path.join(ROOT, "site", "data", f"{c}.json"), encoding="utf-8"))
    assert d["country"] == cfg["name"] and len(d["rows"]) >= 50 and {str(y) for y in s.year} <= set(d["periods"])


@pytest.mark.parametrize("r", SPOT, ids=lambda r: f"{r['country']}-{r['company_id']}-{r['year']}-{r['line']}")
def test_spot_figures(r):
    s = std(r["country"])
    v = s[(s.company_id == r["company_id"]) & (s.year == int(r["year"])) & (s.line == r["line"]) & (s.measure == r["measure"])].value_local.astype(float)
    assert len(v) == 1 and abs(v.iloc[0] - float(r["value"])) <= 0.005 * abs(float(r["value"])), list(v)


def test_member_states_add_up_to_the_zone():
    s = std("zone")
    s["v"] = pd.to_numeric(s.value_local)
    for line in ("total", "nl_total"):
        x = s[(s.line == line) & (s.measure == "gross_premium") & s.year.between(2008, 2024)]
        z = x[x.company_id == "_market"].set_index("year").v
        c = x[x.company_id != "_market"].groupby("year").v.sum()
        assert len(z) == 17 and ((c - z).abs() / z).max() < 0.01, ((c - z) / z).to_dict()
