"""Read the FANAF yearbooks and market studies into countries/<iso>/reference/figures.csv.  Run: python tools/build_figures.py [ISO ...]"""
import csv
import os
import re
import sys
import unicodedata

import cima
import companies as C
import fanaf_build as F
import kitlib as K

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ED = [(y, f"data/raw/fanaf_yearbook_{y}.pdf") for y in (2007, 2009, 2010, 2011, 2012, 2013, 2014, 2015, 2017, 2018, 2021, 2023, 2024)]
FR = {"BEN": "Bénin", "BFA": "Burkina Faso", "CMR": "Cameroun", "CAF": "Centrafrique", "COG": "Congo", "CIV": "Côte d'Ivoire", "GAB": "Gabon", "MLI": "Mali", "NER": "Niger", "SEN": "Sénégal", "TCD": "Tchad", "TGO": "Togo"}
CLASS = [("Accidents corporels", "nl_accident_health"), ("Automobile", "nl_motor"), ("Incendie", "nl_property"), ("Responsabilité civile", "nl_liability"), ("Transport", "nl_marine_aviation"), ("Autres risques|Acceptations", "nl_other"), ("Autres transports", "nl_marine_aviation")]


def num(s):
    s = re.sub(r"[\s\u202f\xa0*]", "", s).replace(",", ".")
    return float(s) if re.fullmatch(r"-?\d+(\.\d+)?", s) else None


def study(path):
    """Tables of a FANAF market study (markdown): (line number, last text above the table, first header cell, {country name: cells})."""
    L, i, ctx = open(os.path.join(ROOT, path), encoding="utf-8").read().replace("’", "'").split("\n"), 0, ""
    while i < len(L):
        if L[i].startswith("|"):
            j = i
            while j < len(L) and L[j].startswith("|"):
                j += 1
            rows = [[c.strip() for c in x.strip().strip("|").split("|")] for x in L[i:j]]
            yield i + 1, ctx, rows[0], {("Congo" if r[0].startswith("Congo") else r[0]): r[1:] for r in rows[1:]}
            i = j
        else:
            if L[i].strip(" -"):
                ctx = L[i].strip(" *#")
            i += 1


def cell(t, iso, n):
    """The n figures of a country's row; the class tables name the countries by name or by code, in either case."""
    r = t.get(FR[iso]) or t.get(iso) or t.get(iso.lower())
    if not r:
        return None
    return [num(x) for x in (r[1:] if r[0].upper() == iso else r)][:n]


S20, S19 = [list(study(f"data/raw/fanaf_markets_{y}.md")) for y in ("2020_2024", "2019_2023")]
SERIES = [("PRIMES EMISES (en milliards", ["", "life", "non_life"], "gross_premium"), ("PRESTATIONS ECHUES (en milliards", ["life"], "claims"), ("CHARGES DE SINISTRES (en milliards", ["non_life"], "gross_claims"),
          ("Commissions (en milliards", ["life", "non_life"], "commission"), ("Autres charges de l'exercice (en milliards", ["life", "non_life"], "management_expenses"), ("Primes cédées (en milliards", ["life", "non_life"], "ceded_premium"),
          ("PRODUITS FINANCIERS NETS VIE (en milliards", ["life"], "investment_income"), ("PRODUITS FINANCIERS NETS NON VIE (en milliards", ["non_life"], "investment_income")]
TL = {"life": "total", "non_life": "nl_total"}


def market_study(B, iso, have):
    if iso not in FR:
        return
    # classes, 2019 (previous study) and 2020-2024: written and earned premium, incurred claims
    for tabs, path, years, use in ((S19, "data/raw/fanaf_markets_2019_2023.md", range(2019, 2024), {2019}), (S20, "data/raw/fanaf_markets_2020_2024.md", range(2020, 2025), set(range(2020, 2025)))):
        acc = {}
        for ln, ctx, h, t in tabs:
            if not h[-1].startswith("Charges de sinistres 2") or len(h) != 16:
                continue
            v = cell(t, iso, 15)
            line = next(x for rx, x in CLASS if re.match(rx, ctx)) if not ctx.startswith("Autres transports") else "nl_marine_aviation"
            if v is None:
                sys.exit(f"{path}:{ln} no row for {iso}")
            for k, m in enumerate(("gross_premium", "gross_earned_premium", "gross_claims")):
                for y, x in zip(years, v[5 * k:5 * k + 5]):
                    if x is not None and y in use:
                        a = acc.setdefault((y, line, m), [0.0, ctx, ln])
                        a[0] += x
                        a[1] = ctx if ctx in a[1] else a[1] + " + " + ctx
        for (y, line, m), (x, ctx, ln) in sorted(acc.items()):
            B.add(y, y, "non_life", "_market", "", ctx, line, m, x * 1e9, path, f"line {ln}", "FANAF market study, section 2.3: table by class")
        for y in use:
            for m in ("gross_premium", "gross_claims"):
                tot = have.get((y, "non_life", m))
                s = sum(v[0] for k, v in acc.items() if k[0] == y and k[2] == m) * 1e9
                if tot and s:
                    B.check(f"{iso} {y} market {m}: classes in the study against the yearbook total", s, tot, 0.02, 2e7)
    # 2019 is in no yearbook on FANAF's site, and a few market pages are missing: totals from the studies, in billions
    for tabs, path, y0, use in ((S19, "data/raw/fanaf_markets_2019_2023.md", 2019, [2019]), (S20, "data/raw/fanaf_markets_2020_2024.md", 2020, range(2020, 2025))):
        for title, segs, m in SERIES:
            hits = [(ln, t) for ln, _, h, t in tabs if h[0].startswith(title)]
            assert len(hits) == len(segs), (path, title, len(hits))
            for seg, (ln, t) in zip(segs, hits):
                v = cell(t, iso, 10)
                for y in use if seg and v else ():
                    x = v[2 * (y - y0)]
                    if x and (y, seg, "gross_premium" if y > 2019 else m) not in have:
                        B.add(y, y, seg, "_market", "", title.split(" (")[0].capitalize(), TL[seg], m, x * 1e9, path, f"line {ln}", "FANAF market study: total, direct business")


# ---------- CIMA, the regulator: market totals and classes by member state, and accounts by class for the whole zone ----------
IND, COL = "assurances individuelles", "assurances? collectives?"
CIMA_TABLES = [  # caption pattern -> (segment, line, measure of the first column, measure of the second column)
    ("primes [ée]mises en assurances non vie par march", "non_life", "nl_total", "gross_premium", None), ("charges de sinistres.{0,3} en assurances (non vie|dommage) par march", "non_life", "nl_total", "gross_claims", "gross_earned_premium"),
    ("produits financiers nets en assurances non vie par", "non_life", "nl_total", "investment_income", None), ("commissions en assurances non vie par", "non_life", "nl_total", "commission", None), ("autres charges nettes en assurances non vie par", "non_life", "nl_total", "management_expenses", None),
    ("affaires de la branche.*Accidents", "non_life", "nl_accident_health", "gross_premium", None), ("affaires de la branche.*Automobile", "non_life", "nl_motor", "gross_premium", None), ("affaires de la branche.*Incendie", "non_life", "nl_property", "gross_premium", None),
    ("affaires de la branche.*Responsabilit", "non_life", "nl_liability", "gross_premium", None), ("affaires de la branche.*Transport", "non_life", "nl_marine_aviation", "gross_premium", None), ("affaires de la branche.*(Autres risques|Acceptations non vie)", "non_life", "nl_other", "gross_premium", None),
    ("Evolution (des primes|du chiffre d.affaires) en assurances vie et capitalisation par", "life", "total", "gross_premium", None), ("prestations et provisions en assurances vie", "life", "total", "benefits", None), ("produits financiers nets en assurances vie", "life", "total", "investment_income", None),
    ("commissions en assurances vie", "life", "total", "commission", None), ("autres charges nettes en assurances vie", "life", "total", "management_expenses", None),
    (f"primes [ée]mises de la branche.*(cas de vie|cas de d[ée]c|Mixte|Compl[ée]ment).*{IND}", "life", "individual_life", "gross_premium", None), (f"primes [ée]mises de la branche.*(Epargne|Titre).*{IND}", "life", "investments", "gross_premium", None),
    ("primes [ée]mises de la branche.*Acceptations vie", "life", "other_life", "gross_premium", None), ("primes [ée]mises de la branche.*(Epargne|Titre)", "life", "pensions", "gross_premium", None), ("primes [ée]mises de la branche.*(cas de vie|cas de d[ée]c|Mixte|Compl[ée]ment)", "life", "group_life", "gross_premium", None),
    ("couvertures? ?\\(?.*dans les march|couvertures? en assurances (non vie|dommage) par march", "non_life", "nl_total", "regulated_liabilities", "admitted_assets"), ("couvertures? en assurances vie et capitalisation par march", "life", "total", "regulated_liabilities", "admitted_assets")]
ITEMS = [("Primes [ée]mises", "gross_premium"), ("Primes acquises", "gross_earned_premium"), ("Charges de sinistres|Charges de$|Charges de prestations", "charge"), ("Produits financiers", "investment_income"), ("R[ée]sultats? nets?", "underwriting_result")]
ZCLASS = [("individuelle", "cas de vie|cas de d[ée]c|Mixte|Compl", "individual_life"), ("individuelle", "Epargne|Titre", "investments"), ("collective", "cas (de )?vie|cas de d[ée]c|Mixte|Compl", "group_life"), ("collective", "Epargne|Titre", "pensions"), ("", "Acceptations vie", "other_life"),
          ("", "Accidents", "nl_accident_health"), ("", "Automobile", "nl_motor"), ("", "Incendie", "nl_property"), ("", "Responsabilit", "nl_liability"), ("", "Transport", "nl_marine_aviation"), ("", "Autres risques|Acceptations non vie", "nl_other")]


def read_cima():
    """rows[iso] = list of Book.add arguments; the zone's own accounts by class are under ZONE.  Branches that share a line are added up."""
    acc, log = {}, K.Book()
    for rep in range(2010, 2023):
        path = f"data/raw/cima_report_{rep}.pdf"
        for page, cap, ys, rows in cima.tables(os.path.join(ROOT, path)):
            if ys != [rep - 2, rep - 1, rep]:
                continue

            def put(iso, y, seg, line, m, x):
                a = acc.setdefault((iso, rep, y, seg, line, m), [0.0, path, page, re.sub(r"\s*\(en mill.*", "", cap)[:150], 0])
                a[0] += x
                a[4] += 1

            if "xploitation" in cap:  # the zone's accounts: totals and classes
                whole = re.search("Exploitation des assurances (non vie|vie et cap)", cap)
                if whole:
                    lines = ["nl_total" if whole[1] == "non vie" else "total"]
                elif "branche" in cap and "ssurance dans" not in cap:
                    lines = [x for sub, rx, x in ZCLASS if sub in cap.lower() and re.search(rx, cap)][:1]
                    if rep == 2010 and lines == ["other_life"]:
                        continue
                    if lines == ["group_life"] and re.search("cas de d", cap):
                        lines.append("group_death")
                else:
                    continue
                got = set()
                for lab, tk in rows:
                    m = next((m for rx, m in ITEMS if re.match(rx, lab)), None)
                    v = [x for _, x in tk if isinstance(x, float)]
                    if not m or m in got or len(v) != 3:
                        continue
                    got.add(m)
                    for line in lines:
                        seg = "non_life" if line.startswith("nl_") else "life"
                        if m == "gross_earned_premium" and seg == "life":
                            continue
                        if m == "gross_premium" and line in ("total", "nl_total"):
                            continue  # taken from the table by member state
                        for y, x in zip(ys, v):
                            put("ZONE", y, seg, line, {"charge": "gross_claims" if seg == "non_life" else "benefits"}.get(m, m), x)
                continue
            hit = next((h for h in CIMA_TABLES if re.search(h[0], cap)), None)
            if not hit:
                continue
            _, seg, line, m1, m2 = hit
            T = cima.by_country(rows)
            if rep == 2010 and line == "other_life":  # the 2010 report has no other life class by country
                continue
            for k, y in enumerate(ys):
                z = T.get("ZONE", [[None]] * 3)[k][0]
                s = sum(v[k][0] for i, v in T.items() if i != "ZONE" and isinstance(v[k][0], float))
                if isinstance(z, float):
                    log.check(f"CIMA {rep} p{page} {line} {m1} {y}: member states against the zone total", s, z, 0.005, 10)
                    if abs(s - z) > max(3000, 0.1 * abs(z)):  # a table that cannot be read or does not add up is left out
                        continue
                for iso, v in T.items():
                    if iso == "ZONE" and (m1, line) not in (("gross_premium", "nl_total"), ("gross_premium", "total"), ("commission", "nl_total"), ("commission", "total"), ("management_expenses", "nl_total"), ("management_expenses", "total")):
                        continue  # the zone's premium comes from its accounts
                    for m, x in ((m1, v[k][0]), (m2, v[k][1] if len(v[k]) > 1 else None)):
                        if m and isinstance(x, float):
                            put(iso, y, seg, line, m, x)
                            if line == "group_life" and re.search("cas de d", cap):
                                put(iso, y, seg, "group_death", m, x)
    out = {}
    for (iso, rep, y, seg, line, m), (x, path, page, cap, n) in acc.items():
        out.setdefault(iso, []).append((rep, y, seg, line, m, x * 1e6, path, page, cap + (f" and {n - 1} other table(s)" if n > 1 else "")))
    bad = [t for t in log.log if not t[3]]
    print(f"CIMA: {len(log.log) - len(bad)} of {len(log.log)} zone totals agree with the member states")
    return out


def best(rows, pick):
    """One value for each key: the figure printed for its own year wins over a later comparative."""
    got, out = {}, {}
    for r in rows:  # an insurer's line can hold several printed products (death, endowment, riders): they add up
        g = got.setdefault((pick(r), int(r["report"]) != int(r["year"]), -int(r["report"])), {})
        g.setdefault(r["product"] if r["company_id"] != "_market" else "", float(r["value"]))
    for (k, _, _), g in sorted(got.items(), key=lambda x: x[0][1:]):
        out.setdefault(k, sum(g.values()))
    return out


LIFE_LINES, NL_LINES = ["individual_life", "group_life", "group_death", "investments", "pensions", "other_life"], sorted({x for _, x in CLASS})


def derived(B, iso):
    """Market lines worked out from the insurers that filed: paid loss ratios of life classes, and class premium in years that neither CIMA nor FANAF prints."""
    ins = best([r for r in B.rows if r["company_id"] != "_market"], lambda r: (r["company_id"], r["segment"], r["line"], r["measure"], int(r["year"])))
    mk = best([r for r in B.rows if r["company_id"] == "_market"], lambda r: (r["segment"], r["line"], r["measure"], int(r["year"])))
    for y in range(2006, 2025):
        for seg, tl, lines in (("life", "total", LIFE_LINES), ("non_life", "nl_total", NL_LINES)):
            tot = mk.get((seg, tl, "gross_premium", y))
            filed = [k[0] for k in ins if k[1:] == (seg, tl, "gross_premium", y)]
            classed = [c for c in filed if any((c, seg, x, "gross_premium", y) in ins for x in lines)]
            cover = sum(ins[c, seg, tl, "gross_premium", y] for c in classed) / tot if tot else 0
            for x in lines:
                p = sum(ins.get((c, seg, x, "gross_premium", y), 0) for c in classed)
                q = sum(ins.get((c, seg, x, "claims", y), 0) for c in classed if (c, seg, x, "gross_premium", y) in ins)
                if p > 0 and cover >= 0.9 and (seg, x, "gross_premium", y) not in mk:
                    B.add(y, y, seg, "_market", "", "sum of insurers", x, "gross_premium", p, "several", "", f"derived: sum of the insurers that filed ({min(cover, 1):.0%} of the market)")
                if seg == "life" and p > 0 and q > 0 and cover >= 0.5:
                    B.add(y, y, seg, "_market", "", "claims paid / premium", x, "loss_ratio_pct", 100 * q / p, "several", "", f"derived: benefits paid over premium, insurers that filed ({min(cover, 1):.0%} of the market)")


def tidy(B):
    """Two quirks of the yearbooks' insurer pages."""
    new = {(r["company_id"], r["year"]) for r in B.rows if r["segment"] == "life" and re.match("Individuelles|Collectives:", r["product"])}
    # to 2009 life has only three broad classes; where a later yearbook prints the detailed classes for the year, those are used alone
    B.rows = [r for r in B.rows if not (r["segment"] == "life" and r["line"] != "total" and (r["company_id"], r["year"]) in new and not re.match("Individuelles|Collectives:|Acceptations", r["product"]))]
    # an insurer whose individual and group business are printed on two pages: the totals are added up
    pages = {}
    for r in B.rows:
        if r["segment"] == "life" and r["line"] != "total" and r["measure"] == "gross_premium":
            pages.setdefault((r["company_id"], r["report"], r["year"]), {}).setdefault(r["page"], set()).add(r["product"][:3])
    split = {k for k, v in pages.items() if len(v) == 2 and sorted(map(sorted, v.values())) == [["Col"], ["Ind"]]}
    first = {}
    for r in list(B.rows):
        k = (r["company_id"], r["report"], r["year"])
        if k in split and r["line"] == "total":
            a = first.setdefault(k + (r["measure"],), r)
            if a is not r:
                if a["value"] != r["value"]:
                    a["value"], a["table"] = a["value"] + r["value"], a["table"] + f" (individual and group pages added, p{a['page']} and p{r['page']})"
                B.rows.remove(r)
    if split:
        print("  two pages added up:", sorted({(k[0], k[1]) for k in split}))


def build(iso, CI):
    c, B = C.COUNTRIES[iso], K.Book()

    def ids(name, seg, rep):
        n = "".join(x for x in unicodedata.normalize("NFKD", name.lower()) if not unicodedata.combining(x)).replace("’", "'")
        if re.search(C.SKIP, name.upper()):
            return None
        if iso == "BFA" and seg == "non_life" and "sunu" in n and "allianz" not in n and rep <= 2017:
            n = "raynal"  # printed as Sunu in the 2014 to 2017 yearbooks, with Raynal's premium
        for rx, i, *_ in c[seg]:
            if re.search(rx, n):
                return f"{i}_{'life' if seg == 'life' else 'nl'}_{iso.lower()}"
        sys.exit(f"no id: {iso} {seg} {name}")

    def skip(cid, rep, y):  # merged insurers: one page prints the sum, or only one of the two
        return (iso == "CIV" and rep == 2023 and y == 2023 and re.match("sanlamallianz|allianz", cid)) or (iso == "SEN" and rep == 2024 and y == 2023 and cid == "sanlamallianz_nl_sen")

    seen = F.insurers(B, ROOT, ED, c["fr"], ids, skip=skip)
    tidy(B)
    F.market(B, ROOT, ED, c["fr"])
    have = {}
    for r in B.rows:
        r = r if isinstance(r, dict) else dict(zip(K.COLS, r))
        if r["company_id"] == "_market" and r["line"] in ("total", "nl_total"):
            have[int(r["year"]), r["segment"], r["measure"]] = float(r["value"])
    market_study(B, iso, have)
    mine = {(y, seg, line, m) for _, y, seg, line, m, *_ in CI.get(iso, [])}
    fan = best([r for r in B.rows if r["company_id"] == "_market"], lambda r: (int(r["year"]), r["segment"], r["line"], r["measure"]))
    B.rows = [r for r in B.rows if r["company_id"] != "_market" or (int(r["year"]), r["segment"], r["line"], r["measure"]) not in mine]
    for rep, y, seg, line, m, x, path, page, cap in CI.get(iso, []):
        B.add(rep, y, seg, "_market", "", cap.split(":")[0].strip(), line, m, x, path, page, cap)
        if rep == y and m in ("gross_premium", "gross_claims") and line in ("total", "nl_total") and (y, seg, line, m) in fan:
            B.check(f"{iso} {y} {seg} {m}: CIMA against FANAF", x, fan[y, seg, line, m], 0.02, 2e7)
    derived(B, iso)
    print(iso, end=": ")
    B.save(os.path.join(ROOT, "countries", iso.lower(), "reference", "figures.csv"))
    return seen


def zone(CI):
    """The zone as a dataset of its own: each member state stands where an insurer stands in a country's data."""
    B, IC, IM = K.Book(), {}, {}
    for iso in C.COUNTRIES:
        f = os.path.join(ROOT, "countries", iso.lower(), "reference", "figures.csv")
        rows = list(csv.DictReader(open(f, encoding="utf-8")))
        key = lambda r: (r["segment"], r["line"], r["measure"], int(r["year"]))  # noqa: E731
        for r in rows:
            if r["company_id"] == "_market" and int(r["year"]) >= 2008:
                B.add(int(r["report"]), int(r["year"]), r["segment"], f"{iso.lower()}_{'life' if r['segment'] == 'life' else 'nl'}", C.COUNTRIES[iso]["name"], r["product"], r["line"], r["measure"], float(r["value"]), r["file"], r["page"], r["table"])
        IM[iso] = best([r for r in rows if r["company_id"] == "_market"], key)
        for k, v in best([r for r in rows if r["company_id"] != "_market" and r["segment"] == "life" and r["measure"] in ("gross_premium", "claims")], lambda r: (r["company_id"],) + key(r)).items():
            IC[(iso,) + k] = v
    mine = set()
    for rep, y, seg, line, m, x, path, page, cap in CI["ZONE"]:
        mine.add((seg, line, m, y))
        B.add(rep, y, seg, "_market", "", cap.split(":")[0].strip(), line, m, x, path, page, cap)
    keys = {k for d in IM.values() for k in d if k[2] != "loss_ratio_pct" and k[3] >= 2008}
    for seg, line, m, y in sorted(keys - mine):
        big = [i for i, d in IM.items() if d.get((seg, "total" if seg == "life" else "nl_total", "gross_premium", y))]
        have = [i for i in big if (seg, line, m, y) in IM[i]]
        share = sum(IM[i][seg, "total" if seg == "life" else "nl_total", "gross_premium", y] for i in have) / sum(IM[i][seg, "total" if seg == "life" else "nl_total", "gross_premium", y] for i in big) if big else 0
        if share >= 0.9:
            B.add(y, y, seg, "_market", "", "sum of member states", line, m, sum(IM[i][seg, line, m, y] for i in have), "several", "", f"derived: sum of {len(have)} member states ({share:.0%} of the zone's premium)")
    for y in range(2008, 2025):
        z = sum(d.get(("life", "total", "gross_premium", y), 0) for d in IM.values())
        for line in LIFE_LINES:
            c = {k[:2] for k in IC if k[2:] == ("life", line, "gross_premium", y)}
            p, q = sum(IC[k + ("life", line, "gross_premium", y)] for k in c), sum(IC.get(k + ("life", line, "claims", y), 0) for k in c)
            t = sum(v for k, v in IC.items() if k[2:] == ("life", "total", "gross_premium", y))
            if p > 0 and q > 0 and z and t / z >= 0.5:
                B.add(y, y, "life", "_market", "", "claims paid / premium", line, "loss_ratio_pct", 100 * q / p, "several", "", f"derived: benefits paid over premium, insurers that filed ({min(1, t / z):.0%} of the zone)")
    print("ZONE", end=": ")
    os.makedirs(os.path.join(ROOT, "countries", "zone", "reference"), exist_ok=True)
    B.save(os.path.join(ROOT, "countries", "zone", "reference", "figures.csv"))


if __name__ == "__main__":
    CI = read_cima()
    for k in [a.upper() for a in sys.argv[1:]] or sorted(C.COUNTRIES):
        os.makedirs(os.path.join(ROOT, "countries", k.lower(), "reference"), exist_ok=True)
        build(k, CI)
    zone(CI)
