"""setup_ref(root, companies, events, config, fx) writes the reference and config files of one country."""
import csv, json, os
def w(p, f, rows):
    with open(p, "w", newline="", encoding="utf-8") as h:
        c = csv.writer(h); c.writerow(f); c.writerows(rows)
def setup(root, companies, events, cfg, fx):
    r, c = os.path.join(root, "reference"), os.path.join(root, "config")
    w(os.path.join(r, "companies.csv"), ["company_id", "display_name", "stream_id", "segment", "group", "status", "notes"],
      [[i, n, i, s, g, st, no] for i, n, s, g, st, no in companies])
    w(os.path.join(r, "name_patterns.csv"), ["order", "pattern", "company_id", "valid_from", "valid_to", "notes"],
      [[(k + 1) * 10, "^" + x[0].upper().replace("_", " ") + "$", x[0], "", "", "ids are resolved in tools/build_figures.py"] for k, x in enumerate(companies)])
    w(os.path.join(r, "table_map.csv"), ["order", "title_pattern", "source_kind", "table_key", "kind", "layout", "measure", "line", "unit_multiplier", "notes"], [])
    w(os.path.join(r, "label_map.csv"), ["order", "table_key", "label_pattern", "line_std", "measure", "notes"], [])
    w(os.path.join(r, "corporate_events.csv"), ["effective_date", "event_type", "from_company_id", "to_company_id", "stream_id", "description", "source_url"], events)
    w(os.path.join(c, "fx_usd.csv"), ["year", "lcu_per_usd", "source"], fx)
    json.dump(cfg, open(os.path.join(c, "country.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
def manifest(root, rows):
    import hashlib
    out = []
    for kind, y, q, path, url in rows:
        b = open(os.path.join(root, "data/raw", path), "rb").read()
        out.append([kind, y, q, "ok", path, len(b), hashlib.sha256(b).hexdigest(), url])
    w(os.path.join(root, "data/raw/manifest.csv"), ["kind", "year", "quarter", "status", "path", "bytes", "sha256", "url"], out)
