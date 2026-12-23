"""Read the tables "par marche" (one row a member state, three years) and "Exploitation" (one row an item) of CIMA's annual reports."""
import re
import subprocess

MK = [("B[ée]nin", "BEN"), ("Burkina", "BFA"), ("Cameroun", "CMR"), ("Centrafrique|R\\.?C\\.?A|R[ée]publique Centr", "CAF"), ("Congo", "COG"), ("C[ôo]te", "CIV"), ("Gabon", "GAB"), ("Guin[ée]e[- ]+Bissau", "GNB"), ("Guin[ée]e", "GNQ"),
      ("[EÉ]quatoriale", "GNQ"), ("Mali", "MLI"), ("Niger", "NER"), ("S[ée]n[ée]gal", "SEN"), ("Tchad", "TCD"), ("Togo", "TGO"), ("CIMA|TOTAL", "ZONE")]
TOK = re.compile(r"-?\s?\d{1,3}(?: \d{3})*,\d+\s?%|-?\d+,\d+\s?%|-?\d+\s?%|-?\d{1,3}(?: \d{3})+(?!\d)|-?\d+(?!\d)|(?<=\s)-(?=\s|$)")


def tokens(s):
    out = []
    for m in TOK.finditer(s):
        t, g = m[0].replace(" ", ""), m[0].split()
        if "%" not in t and len(g) in (4, 6) and len(g[len(g) // 2]) <= 3:  # two amounts with one space between them
            h = len(g) // 2
            out.append((m.end() - len(" ".join(g[h:])) - 1, float("".join(g[:h]))))
            t = "".join(g[h:])
        out.append((m.end(), None if t == "-" else t if "%" in t else float(t)))
    return out


def tables(pdf):
    """(page, caption, years, [(label, tokens)]) for each captioned table; the list of tables at the front has dots and is skipped."""
    for pn, page in enumerate(subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout.split("\f"), 1):
        L = page.replace("’", "'").replace("‘", "'").replace("\u2010", "-").split("\n")
        i = 0
        while i < len(L):
            if not re.search(r"Tableau\s*(n\s*°)?\s*\d+", L[i]) or "....." in "".join(L[i:i + 3]):
                i += 1
                continue
            cap, j = L[i].strip(), i + 1
            while j < len(L) and not re.findall(r"\b20[012]\d\b(?!/)", re.sub(r"en 20\d\d|20\d\d/20\d\d", "", L[j])) and j < i + 7:
                cap += " " + L[j].strip()
                j += 1
            ys = [int(y) for y in re.findall(r"(?<![/\d])20[012]\d(?![/\d])", L[j])] if j < len(L) else []
            rows, k, pend = [], j + 1, ""
            while k < len(L) and not re.search(r"Tableau\s*(n\s*°|\d)", L[k]):
                m = re.match(r"\s*([A-Za-zÉÈÀÔéèôàçêû'.()/ -]*?)(?=\s{2,}|\s-?\d|\s*$)", L[k]) or re.match(r"\s*()", L[k])
                lab, rest = m[1].strip(), " " * m.end(1) + L[k][m.end(1):]
                tk = tokens(" " + rest + " ")
                if "Evolution" in L[k] or "/20" in L[k]:
                    tk = []
                if tk:
                    rows.append(((lab or pend).strip(), tk))
                    pend = ""
                elif lab:
                    pend = lab if len(lab) < 40 else ""
                k += 1
                if rows and re.match(r"CIMA|TOTAL|R[ée]sultats? nets?", rows[-1][0]) and len(rows) > 5:
                    if not rows[-1][0].startswith("R"):
                        break
            yield pn, re.sub(r"\s+", " ", cap), ys, rows
            i = max(j, i + 1)


def by_country(rows):
    """{iso: [figures of each of the three years]}.  Rows with empty cells are placed by the column positions of the zone's total row."""
    R = {}
    for lab, tk in rows:
        iso = next((i for rx, i in MK if re.match(rx, lab)), None)
        if iso and iso not in R:
            R[iso] = tk
    z = R.get("ZONE", [])
    if len(z) < 6 or len(z) % 3 == 1:
        z = max((t for t in R.values() if len(t) % 3 != 1), key=len, default=[])
    if len(z) < 6:
        return {}
    g, out = (len(z) + 1) // 3, {}
    at = [0, g, 2 * g, 3 * g] if len(z) % 3 == 0 else [0, g - 1, 2 * g - 1, 3 * g - 1]  # some first years have no growth column
    for iso, tk in R.items():
        if len(tk) == len(z):
            v = [x for _, x in tk]
        else:
            v = [None] * len(z)
            for p, x in tk:
                i = min(range(len(z)), key=lambda c: abs(z[c][0] - p))
                if isinstance(x, float) == isinstance(z[i][1], float):  # an amount only under an amount, a percentage only under a percentage
                    v[i] = x
        out[iso] = [v[at[a]:at[a + 1]] for a in range(3)]
    return out
