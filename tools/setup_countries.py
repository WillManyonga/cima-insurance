"""Write config/ and the reference tables of each country (names, renames, notes, exchange rates).  Run by run_all.sh."""
import hashlib
import json
import os

import companies as C
from setup_ref import setup, w

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FX = dict(zip(range(2005, 2026), (527.2584, 522.4256, 478.6337, 446, 470.2934, 494.7943, 471.2486, 510.5563, 493.8996, 493.7573, 591.2117, 592.6056, 580.6567, 555.4465, 585.9110, 575.5860, 554.5307, 623.7597, 606.5698, 606.3453, 581.9285)))  # XOF and XAF: both pegged at 655.957 a euro
LABEL = {"individual_life": "Individual life: death, life, endowment and riders", "group_life": "Group life: death, life, endowment and riders", "group_death": "of which group death cover", "investments": "Individual savings and capitalisation", "pensions": "Group savings (retirement and end-of-service)",
         "other_life": "Inward reinsurance and other", "nl_accident_health": "Accident and health", "nl_property": "Fire and other property damage", "nl_marine_aviation": "Transport", "nl_other": "Other risks and inward reinsurance"}
SOURCES = "the annual reports of CIMA, the regional regulator, and the yearbooks and market studies of FANAF, the insurers' federation"
MARKET = ["Market figures for 2008 to 2022 come from CIMA's annual reports: premium (total and by class), non-life claims and earned premium, commission, expenses, financial income, assets and commitments. FANAF supplies 2006, 2007, 2023 and 2024, claims by non-life class from 2019, reinsurance, and everything by insurer.",
          "The two sources agree on market premium within 2% in most years. Where they differ, CIMA's figure is used and the gap is listed when tools/build_figures.py runs.",
          "Group death cover ('contrats collectifs en cas de deces') is the closest line to group risk. It is part of group life and is also shown on its own. Credit life is not reported separately, so it is probably inside the group or individual death lines.",
          "Loss ratio for life classes: benefits paid in the year divided by gross premium, for the insurers that filed with FANAF (shown when they make up at least half of the market). It is a paid ratio, gross of reinsurance.",
          "Benefits and provisions ratio (CIMA): benefits plus the change in provisions, divided by premium. For death cover this is an incurred ratio. CIMA prints it by class for the zone only; by country it covers all life business, where savings push it to 70% to 85%.",
          "Non-life claims are incurred claims (charges de sinistres). Net claims, net earned premium and the net ratios use FANAF's reinsurance figures.",
          "Class premium for 2006, 2007, 2023 and 2024 that no source prints for the market is the sum of insurers, shown only when they make up at least 90% of the market."]
INSURERS = ["For 2006 to 2008 the yearbooks split life into three broad classes only (grande branche, group, capitalisation), so group life then includes group savings.",
            "Insurer figures come from FANAF's yearbooks. 2019 has none (that yearbook is not online), and some insurers do not file every year, so a missing year does not mean the insurer had stopped.",
            "Renamed insurers are one line where consecutive yearbooks print the same premium under both names. Joins marked 'Inferred' in the corporate events rest on size and timing only."]
OWN = {"SEN": ["FANAF filings are thin for 2020 and 2021 (Allianz, AMSA Vie and Wafa Vie among others are missing) and Sanlam has no page for 2020 to 2023."],
       "CMR": ["Many insurers are missing from the 2018 and 2023 yearbooks: only about a third of the market has insurer figures for 2018, 2022 and 2023."],
       "GAB": ["Only one or two insurers filed for 2022 to 2024 (NSIA and, to 2023, ASSINCO and AXA)."],
       "COG": ["ARC, the largest insurer, has no page for 2016, 2017, 2020 or from 2022.", "2016 premium differs widely between the sources: CFAF 88.3bn (CIMA) against 60.1bn (FANAF)."],
       "GNQ": ["Two insurers filed with FANAF, for 2009 to 2015 only. Market figures come from CIMA. No life business is reported."],
       "GNB": ["Market figures only, from CIMA, for the years it reports (non-life; no life business). No insurer files with FANAF."],
       "CAF": ["CIMA reports no life business. FANAF gives life premium of about CFAF 0.7bn to 1.1bn a year from 2020."],
       "CIV": ["SanlamAllianz's 2023 is Sanlam plus Allianz, as the 2024 yearbook prints it. To 2022 the two are separate."],
       "MLI": ["Group death claims of SONAVIE in 2017 are CFAF 8.5bn on CFAF 2.0bn of premium. It is a real, heavily reinsured loss: reinsurers' share of claims is CFAF 7.8bn, and CIMA's figures for Mali show the same jump."], "BFA": ["Sunu's name moved in 2018: see the corporate events for Raynal and Allianz."]}


def suffix(seg):
    return "life" if seg == "life" else "nl"


for iso, c in C.COUNTRIES.items():
    k, seen, comp = iso.lower(), set(), []
    for seg in ("life", "non_life"):
        for _, i, name, grp in c[seg]:
            if (i, seg) not in seen:
                seen.add((i, seg))
                comp.append((f"{i}_{suffix(seg)}_{k}", name, seg, grp, "", ""))
    ev = [[d, t, f"{a}_{suffix(seg)}_{k}", f"{b}_{suffix(seg)}_{k}", f"{b}_{suffix(seg)}_{k}", what, "FANAF yearbooks"] for i, seg, d, t, a, b, what in C.EVENTS if i == iso]
    sa = [x[0] for x in comp if x[0].startswith("sanlamallianz")]
    cfg = {"name": c["name"], "iso3": iso, "regulator": "CIMA", "regulator_url": "https://cima-afrique.org", "currency": c["cur"], "unit_multiplier": 1, "strict": True, "partial_insurers": True, "gross_base": ["life"], "detail_lines": ["group_death"],
           "highlight_company": sa[0] if sa else "", "line_labels": LABEL, "source_label": SOURCES, "amounts_note": f"In CFA francs ({c['cur']}).", "notes": OWN.get(iso, []) + MARKET + (INSURERS if comp else []), "coverage": ["Market 2006 to 2024; insurers 2006 to 2024 except 2019."] if comp else [], "known_exceptions": []}
    root = os.path.join(ROOT, "countries", k)
    old = os.path.join(root, "config", "country.json")
    if os.path.exists(old):
        cfg["known_exceptions"] = json.load(open(old, encoding="utf-8")).get("known_exceptions", [])
    os.makedirs(os.path.join(root, "config"), exist_ok=True)
    os.makedirs(os.path.join(root, "reference"), exist_ok=True)
    setup(root, comp, ev, cfg, [[y, FX[y], "World Bank PA.NUS.FCRF, period average"] for y in range(2006, 2025)])

root = os.path.join(ROOT, "countries", "zone")
os.makedirs(os.path.join(root, "config"), exist_ok=True)
comp = [(f"{i.lower()}_{suffix(seg)}", c["name"], seg, "CEMAC" if c["cur"] == "XAF" else "WAEMU", "", "") for i, c in C.COUNTRIES.items() for seg in ("life", "non_life")]
old = os.path.join(root, "config", "country.json")
cfg = {"name": "the CIMA zone", "iso3": "CIMA", "regulator": "CIMA", "regulator_url": "https://cima-afrique.org", "currency": "CFAF", "unit_multiplier": 1, "strict": True, "partial_insurers": True, "member_states": True, "gross_base": ["life"], "detail_lines": ["group_death"], "highlight_company": "civ_life", "line_labels": LABEL,
       "source_label": SOURCES, "amounts_note": "In CFA francs; the West African (XOF) and Central African (XAF) francs have the same value.",
       "notes": ["The zone view compares the 14 member states. Pick a country above to see its insurers.", "Zone totals and classes for 2008 to 2022 are CIMA's own. 2023 and 2024 are the sum of the 12 countries FANAF covers; Equatorial Guinea and Guinea-Bissau, about 2% of non-life premium, are missing in those years."] + ["The zone's paid ratio for group death in 2017 (38%) is lifted by one large reinsured loss in Mali (SONAVIE, CFAF 8.5bn)."] + MARKET + ["The zone starts in 2008, because not every country has figures before then."],
       "coverage": ["14 member states, 2008 to 2024. Each country also has its own page, from 2006."], "known_exceptions": json.load(open(old, encoding="utf-8")).get("known_exceptions", []) if os.path.exists(old) else []}
setup(root, comp, [], cfg, [[y, FX[y], "World Bank PA.NUS.FCRF, period average"] for y in range(2006, 2025)])

FA, CU = "https://fanaf.org/article_ressources/file/", "https://cima-afrique.org/wp-content/uploads/"
Y = {2007: FA + "annuaire-societes_membres_FANAF_2007.pdf", 2009: FA + "annuaire_fanaf_2009_18eme_edition.pdf", 2010: FA + "annuaire_fanaf_2010_19eme_edition.pdf", 2011: FA + "annuaire_fanaf_2011.pdf", 2012: FA + "annuaire_fanaf_donnees-2012.pdf", 2013: FA + "ANNUAIRE_FANAF_2015.pdf", 2014: FA + "2016_annuaire-fanaf.pdf", 2015: FA + "annuaire_fanaf_2017_ok.pdf",
     2017: FA + "Documents%20fanaf%202019/ANNUAIRE_FANAF_2017_26e_Edition.pdf", 2018: FA + "2020_ANNUAIRE_FANAF_2018_27e_Edition.pdf", 2021: "https://fanaf.org/wp-content/uploads/2023/02/ANNUAIRE_FANAF_2021_30e_Edition.pdf", 2023: "https://fanaf.org/wp-content/uploads/2025/04/ANNUAIRE_FANAF_2023_32e_Edition.pdf", 2024: "https://fanaf.org/wp-content/uploads/2026/04/FANAF-ANNUAIRE-MARCHES-2026.pdf"}
R = {**{y: CU + f"2018/10/rapport-annuel-CIMA-{y}.pdf" for y in range(2010, 2017)}, 2017: CU + "2020/09/rapport-annuel-2017.pdf", 2018: CU + "2020/09/rapport-annuel-2018.pdf", 2019: CU + "2022/02/rapport-annuel-cima-2019-1.pdf", 2020: CU + "2022/03/rapport-annuel-CIMA-2020.pdf", 2021: CU + "2024/06/rapport-CIMA-2021.def_.pdf", 2022: CU + "2024/10/rapport-des-marches-CIMA-2022.pdf"}
rows = [("cima_report", y, f"cima_report_{y}.pdf", u) for y, u in R.items()] + [("fanaf_yearbook", y, f"fanaf_yearbook_{y}.pdf", u) for y, u in Y.items()] + [
    ("fanaf_markets", 2023, "fanaf_markets_2019_2023.md", "https://fanaf.org/wp-content/uploads/2025/04/Brochure-sur-les-marchees-2019-2023-1-1.pdf"), ("fanaf_markets", 2024, "fanaf_markets_2020_2024.md", "https://fanaf.org/wp-content/uploads/2026/04/FANAF-BROCHURE-MARCHES-2026-v4.pdf")]
out = []
for kind, y, f, u in rows:
    b = open(os.path.join(ROOT, "data", "raw", f), "rb").read()
    out.append([kind, y, 4, "ok", f, len(b), hashlib.sha256(b).hexdigest(), u])
w(os.path.join(ROOT, "data", "raw", "manifest.csv"), ["kind", "year", "quarter", "status", "path", "bytes", "sha256", "url"], out)
os.makedirs(os.path.join(ROOT, "site", "data"), exist_ok=True)
json.dump([["zone", "CIMA zone (14 countries)"]] + sorted([[i.lower(), c["name"]] for i, c in C.COUNTRIES.items()], key=lambda x: x[1]), open(os.path.join(ROOT, "site", "data", "countries.json"), "w", encoding="utf-8"), ensure_ascii=False)
