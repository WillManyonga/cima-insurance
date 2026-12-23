"""The insurers of each CIMA country: (pattern on the printed name, id, name shown, group).  First match wins.
Renames are joined where consecutive yearbooks print the same premium for the same year under both names; other joins are marked inferred in EVENTS."""
SA = "SanlamAllianz"
SL = ("sanlam|saham|colina", "sanlamallianz", "SanlamAllianz (formerly Colina, Saham, Sanlam)", SA)
AL = ("agf|allianz", "allianz", "Allianz (formerly AGF)", SA)
NS = ("nsia|interafricaine|^!\"#a%cc%", "nsia", "NSIA", "NSIA")
SKIP = "NOUVELLE COMPAGNIE AFRICAINE DE REASS|- RE$|GLOBUS|SCG-R|REASSURANCES? \\(SENRE|CICA ?-?RE|FONDS DE GARANTIE"
COUNTRIES = {
    "BEN": dict(name="Benin", fr="^B[EÉ]NIN", cur="XOF", life=[
        ("afg|atlantique|golfe de guinee", "afg", "AFG Vie (formerly ARGG, Atlantique)", "AFG"), ("avie", "avie", "Avie", ""), ("cif", "cif", "CIF Vie", "CIF"), SL,
        ("africaine vie", "africaine", "L'Africaine Vie", "L'Africaine"), NS, ("sunu|union beninoise", "sunu", "Sunu Vie (formerly UBA Vie)", "Sunu")], non_life=[
        ("afg|atlantique", "afg", "AFG (formerly Atlantique)", "AFG"), ("sunu|agf|allianz", "sunu", "Sunu (formerly AGF, Allianz)", "Sunu"), ("mutuelle agricole", "amab", "Assurance Mutuelle Agricole", ""), ("fedas", "fedas", "FEDAS", ""),
        ("africaine des ass", "africaine", "L'Africaine des Assurances", "L'Africaine"), ("federale|ogar", "federale", "La Federale (OGAR in 2014)", ""), ("generale", "generale", "La Generale des Assurances", ""), ("nobila", "nobila", "Nobila", ""), NS, SL]),
    "BFA": dict(name="Burkina Faso", fr="BURKINA", cur="XOF", life=[
        ("agf|allianz", "allianz", "Allianz Vie (formerly AGF; Sunu in 2018)", ""), ("^!\"#|nationale", "sonar", "SONAR Vie", "SONAR"), ("cif", "cif", "CIF Vie", "CIF"), ("coris", "coris", "Coris Vie", "Coris"), ("^generale", "generale", "Generale des Assurances Vie", ""), SL,
        ("sunu", "sunu", "Sunu Vie", "Sunu"), ("union des", "uab", "UAB Vie", "UAB")], non_life=[
        ("^!\"#|nationale", "sonar", "SONAR", "SONAR"), ("agf|allianz", "sunu", "Sunu (formerly AGF, Allianz)", "Sunu"), SL, ("coris", "coris", "Coris", "Coris"), ("^generale", "generale", "Generale des Assurances", ""), ("jackson", "jackson", "Jackson", ""),
        ("raynal", "raynal", "Raynal (Sunu in 2014 to 2017)", ""), ("sunu", "sunu", "Sunu (formerly AGF, Allianz)", "Sunu"), ("union des", "uab", "UAB", "UAB")]),
    "CMR": dict(name="Cameroon", fr="CAMEROUN", cur="XAF", life=[
        ("^acam", "acam", "ACAM Vie", ""), ("activa", "activa", "Activa Vie", "Activa"), SL, AL, ("beneficial", "prudential", "Prudential Beneficial Life (formerly Beneficial)", "Prudential"), NS, ("saar", "saar", "SAAR Vie", "SAAR"),
        ("sunu|union des", "sunu", "Sunu Vie (formerly UACam Vie)", "Sunu"), ("wafa", "wafa", "Wafa Vie", "Wafa")], non_life=[
        ("^!\"#|saar|societe africaine", "saar", "SAAR", "SAAR"), ("activa", "activa", "Activa", "Activa"), ("sanlam|saham|colina|la citoyenne", "sanlamallianz", "SanlamAllianz (formerly La Citoyenne, Colina, Saham, Sanlam)", SA), AL, ("alpha", "alpha", "Alpha", ""),
        ("area|reassurances africaines", "area", "AREA", ""), ("generales du cam", "agc", "Assurances Generales du Cameroun", ""), ("atlantique", "atlantique", "Atlantique", ""), ("axa", "axa", "AXA", "AXA"), ("beneficial", "beneficial", "Beneficial General", ""),
        ("caminsur", "caminsur", "Cameroon Insurance (CAMINSUR)", ""), ("chanas", "chanas", "Chanas", ""), ("professionnelle", "cpa", "CPA", ""), ("garantie mutuelle", "gmc", "Garantie Mutuelle des Cadres", ""), NS, ("assur ass", "proassur", "Pro-Assur", ""),
        ("onyx", "royalonyx", "Royal Onyx", ""), ("samaritan", "samaritan", "Samaritan", ""), ("samiris", "samiris", "Samiris", ""), ("sunu", "sunu", "Sunu", "Sunu"), ("zenith", "zenithe", "Zenithe", "")]),
    "CAF": dict(name="Central African Republic", fr="CENTRAFRI", cur="XAF", life=[("sunu|union", "sunu", "Sunu Vie", "Sunu")], non_life=[AL, ("sunu|union des", "sunu", "Sunu (formerly UAC)", "Sunu")]),
    "TCD": dict(name="Chad", fr="TCHAD", cur="XAF", life=[("star", "star", "STAR Vie", "STAR")], non_life=[("societe africaine", "saar", "SAAR", "SAAR"), ("star", "star", "STAR Nationale", "STAR")]),
    "COG": dict(name="Congo", fr="^CONGO", cur="XAF", life=[("generales du congo", "agc", "AGC Vie", "AGC"), NS], non_life=[
        AL, ("amc", "amc", "AMC Congo", ""), ("reassurances du congo", "arc", "ARC", ""), ("generales du congo", "agc", "AGC", "AGC"), ("africaine des assurances", "africaine", "L'Africaine des Assurances", "L'Africaine"), NS, SL, ("sunu", "sunu", "Sunu", "Sunu")]),
    "GNQ": dict(name="Equatorial Guinea", fr="GUINEE EQ", cur="XAF", life=[], non_life=[("egico", "egico", "EGICO", ""), ("africaine", "africaine", "L'Africaine des Assurances", "L'Africaine")]),
    "GNB": dict(name="Guinea-Bissau", fr="GUINEE BISSAU", cur="XOF", life=[], non_life=[]),
    "GAB": dict(name="Gabon", fr="GABON", cur="XAF", life=[NS, ("omnium|ogar", "ogar", "OGAR Vie", "OGAR"), SL, ("sunu|union des", "sunu", "Sunu Vie (formerly UAG Vie)", "Sunu")], non_life=[
        ("assurances du gabon", "adg", "Assurances du Gabon", ""), ("industrielles", "assinco", "ASSINCO", ""), ("axa", "axa", "AXA", "AXA"), SL, NS, ("omnium", "ogar", "OGAR", "OGAR"), ("sunu", "sunu", "Sunu", "Sunu")]),
    "MLI": dict(name="Mali", fr="^MALI", cur="XOF", life=[("cif", "cif", "CIF Vie", "CIF"), NS, SL, ("sona", "sonavie", "SONAVIE", ""), ("societe nouvelle", "sonavie", "SONAVIE", "")], non_life=[
        ("^!\"#|sabu", "sabunyuman", "Sabu Nyuman", ""), ("afg|atlantique", "afg", "AFG (formerly Atlantique)", "AFG"), ("agf|allianz mali", "allianz", "Allianz (formerly AGF)", ""), ("lafia", "lafia", "Lafia", ""), ("cnar|caisse nouvelle", "cnar", "Assurances Bleues CNAR", ""), SL,
        ("nouvelle alliance", "nallas", "Nouvelle Alliance (NALLAS)", ""), NS, ("sunu|union des", "sunu", "Sunu (formerly UAM)", "Sunu"), ("takaful", "takaful", "Takaful Mali", "")]),
    "NER": dict(name="Niger", fr="^NIGER$", cur="XOF", life=[("nouvelle d.assurances vie", "cnav", "Compagnie Nouvelle d'Assurances Vie", ""), ("sunu|union generale", "sunu", "Sunu Vie (formerly UGAN Vie)", "Sunu")], non_life=[
        ("^!\"#|societe nigerienne", "snar", "SNAR Leyma", ""), ("colina|saham|sanlam", "sanlamallianz", SL[2], SA), ("compagnie d.assurances et de", "caren", "CAREN", ""), ("la nigerienne", "nia", "La Nigerienne (NIA)", ""), ("mutual benefits", "mba", "Mutual Benefits", ""),
        ("sunu|union generale", "sunu", "Sunu (formerly UGAN)", "Sunu")]),
    "SEN": dict(name="Senegal", fr="S[EÉ]N[EÉ]GAL", cur="XOF", life=[
        AL, ("amsa", "amsa", "AMSA Vie", "AMSA"), ("intercontinental|saar", "saar", "SAAR Vie (formerly ILICO)", "SAAR"), ("senvie|senegalaise de l", "senvie", "SENVIE", ""), NS, ("sonam", "sonam", "SONAM Vie", "SONAM"), ("sunu|union des", "sunu", "Sunu Vie (formerly UASen Vie)", "Sunu"), ("wafa", "wafa", "Wafa Vie", "Wafa")], non_life=[
        SL, AL, ("^alliance|generales d.assurances|sunu", "sunu", "Sunu (formerly CGA)", "Sunu"), ("amsa", "amsa", "AMSA", "AMSA"), ("askia", "askia", "Askia", ""), ("securite senegalaise", "ass", "La Securite Senegalaise (ASS)", ""), ("providence", "providence", "La Providence", ""), ("axa", "axa", "AXA", "AXA"),
        ("cnart", "cnart", "CNART", ""), ("agricole du senegal", "cnaas", "CNAAS (agricultural)", ""), ("finafrica", "finafrica", "Finafrica", ""), ("prevoyance", "prevoyance", "La Prevoyance (PA)", ""), ("agricoles du", "maas", "Mutuelle Agricole (MAAS)", ""), NS, ("saar", "saar", "SAAR", "SAAR"), ("salama", "salama", "Salama", ""),
        ("sonac", "sonac", "SONAC (credit and bonds)", ""), ("sonam (ass.*)?mutuelle", "sonammut", "SONAM Mutuelle", "SONAM"), ("sonam", "sonam", "SONAM Generale", "SONAM"), ("wafa", "wafa", "Wafa", "Wafa")]),
    "TGO": dict(name="Togo", fr="TOGO", cur="XOF", life=[
        ("beneficial", "prudential", "Prudential Beneficial Life (formerly Beneficial)", "Prudential"), ("cif|fuc", "cif", "CIF Vie (formerly MAFUCECTO)", "CIF"), ("groupement|gta", "gta", "GTA Vie", "GTA"), ("la citoyenne", "citoyenne", "La Citoyenne Vie", ""), NS, SL, ("sunu|union des", "sunu", "Sunu Vie (formerly UAT Vie)", "Sunu")], non_life=[
        ("agf|allianz", "allianz", "Allianz (formerly AGF)", ""), SL, ("fidelia", "fidelia", "Fidelia", ""), ("groupement|gta", "gta", "GTA", "GTA"), ("federale|ogar", "ogar", "OGAR (formerly La Federale)", ""), NS, ("sunu|union des", "sunu", "Sunu (formerly UAT)", "Sunu")]),
}
# (country, segment, date, type, from id, to id, what happened)
EVENTS = [
    ("BEN", "non_life", "2018", "rename", "sunu", "sunu", "Allianz Benin is printed as 'Sunu Assurances (ex. Allianz Benin)'"),
    ("BEN", "life", "2016", "rename", "afg", "afg", "ARGG becomes Atlantique Vie, then AFG Vie in 2024; both are printed with the former name"),
    ("BFA", "life", "2018", "rename", "allianz", "allianz", "Allianz Vie is printed as 'Sunu Vie (ex. Allianz)' next to the existing Sunu Vie"),
    ("BFA", "life", "2020", "merger", "allianz", "sunu", "Inferred: the former Allianz Vie stops and Sunu Vie rises from CFAF 4.2bn (2018) to 11.1bn (2020)"),
    ("BFA", "non_life", "2018", "rename", "raynal", "raynal", "Raynal is printed as Sunu for 2013 to 2017 and as Raynal again from 2018, with the same premium under both names; Sunu's name moves to the former Allianz"),
    ("CMR", "life", "2024", "merger", "allianz", "sanlamallianz", "Allianz Vie and Sanlam All Life become SanlamAllianz Vie"),
    ("CMR", "non_life", "2024", "merger", "allianz", "sanlamallianz", "Allianz and Sanlam become SanlamAllianz"),
    ("SEN", "non_life", "2024", "merger", "allianz", "sanlamallianz", "Allianz and Sanlam become SanlamAllianz; the 2024 yearbook prints Allianz's figure alone for 2023"),
    ("COG", "non_life", "2022", "sale", "allianz", "sunu", "Inferred: Allianz last appears for 2021 and Sunu first appears for 2022 with a similar premium"),
    ("MLI", "non_life", "2020", "merger", "allianz", "sunu", "Inferred: Allianz last appears for 2018 (CFAF 4.4bn) and Sunu rises from 2.2bn to 6.3bn"),
    ("TGO", "non_life", "2020", "merger", "allianz", "sunu", "Inferred: Allianz last appears for 2018 (CFAF 1.8bn) and Sunu rises from 5.5bn to 8.2bn"),
    ("CAF", "non_life", "2020", "merger", "allianz", "sunu", "Inferred: Allianz last appears for 2017 (CFAF 2.4bn) and Sunu rises from 2.7bn (2018) to 5.8bn (2020)"),
    ("MLI", "non_life", "2022", "rename", "afg", "afg", "Inferred: Atlantique last appears for 2021 and AFG first for 2022, as in Benin"),
    ("TGO", "life", "2016", "rename", "cif", "cif", "Inferred: MAFUCECTO last appears for 2015 (CFAF 0.95bn) and CIF Vie first for 2016 (0.99bn)"),
    ("SEN", "non_life", "2008", "rename", "sunu", "sunu", "Inferred for Alliance d'Assurances to CGA (2007 to 2008); CGA to Sunu (2013) is printed under both names"),
]
COUNTRIES["CIV"] = dict(name="Côte d'Ivoire", fr="IVOIRE", cur="XOF",
    life=[
        ('sanlam|saham|colina', 'sanlamallianz', 'SanlamAllianz Vie (formerly Colina, Saham, Sanlam)', 'SanlamAllianz'),
        ('agf|allianz (cote|vie)', 'allianz', 'Allianz Vie (formerly AGF Vie; to 2022)', 'SanlamAllianz'),
        ('atlantique|stam', 'atlantique', 'Atlantique Vie (formerly STAM Vie)', 'Atlantique'),
        ('axa', 'axa', 'AXA Vie', 'AXA'),
        ('belife', 'prudential_belife', 'Prudential Belife (formerly Belife)', 'Prudential'),
        ('euro-africaine', 'cea', 'CEA Vie (Compagnie Euro-Africaine)', 'CEA'),
        ('alliance africaine', 'alliance_africaine', "3A Vie (Alliance Africaine d'Assurances Vie)", '3A'),
        ('loyale', 'loyale', 'La Loyale Vie', 'La Loyale'),
        ('yako', 'yako', 'Yako Africa Vie', 'Yako'),
        ('millenium', 'lmai', 'LMAI Vie (Millenium)', 'LMAI'),
        ('leadway', 'leadway', 'Leadway Vie', 'Leadway'),
        ('nsia|interafricaine', 'nsia', 'NSIA Vie', 'NSIA'),
        ('saar', 'saar', 'SAAR Vie', 'SAAR'),
        ('millenaire', 'sma', 'SMA Vie (Societe du Millenaire)', ''),
        ('sonam', 'sonam', 'SONAM Vie', 'SONAM'),
        ('sunu|union des', 'sunu', 'Sunu Vie (formerly UA Vie)', 'Sunu'),
        ('wafa', 'wafa', 'Wafa Vie', 'Wafa')],
    non_life=[
        ('sanlam|saham|colina', 'sanlamallianz', 'SanlamAllianz (formerly Colina, Saham, Sanlam)', 'SanlamAllianz'),
        ('activa', 'activa', 'Activa', 'Activa'),
        ('agf|allianz cote', 'allianz', 'Allianz (formerly AGF; to 2022)', 'SanlamAllianz'),
        ('alliance africaine', 'alliance_africaine', "3A (Alliance Africaine d'Assurances)", '3A'),
        ('amsa', 'amsa', 'AMSA', ''),
        ('comar', 'comar', 'COMAR', 'COMAR'),
        ('atlanta', 'atlantasanad', 'AtlantaSanad (formerly Atlanta)', 'AtlantaSanad'),
        ('atlantique assurances', 'atlantique', 'Atlantique Assurances', 'Atlantique'),
        ('atlantique multi', 'atlantique_multirisques', 'Atlantique Multirisques', ''),
        ('atlas', 'atlas', 'Atlas', ''),
        ('axa', 'axa', 'AXA', 'AXA'),
        ('euro-africaine', 'cea', 'CEA (Compagnie Euro-Africaine)', 'CEA'),
        ('coris', 'coris', 'Coris', 'Coris'),
        ('federale', 'federale', "Federale d'Assurances", ''),
        ('generation nouvelle', 'gna', "GNA (Generation Nouvelle d'Assurances)", ''),
        ('africaine des assurances', '2aci', "2ACI (L'Africaine des Assurances)", ''),
        ('loyale', 'loyale', 'La Loyale', 'La Loyale'),
        ('millenium|sunu', 'sunu', 'Sunu IARD (formerly LMAI IARD)', 'Sunu'),
        ('matca', 'matca', 'MATCA', ''),
        ('mutuelle centrale', 'mca', "Mutuelle Centrale d'Assurances", ''),
        ('interafricaine', 'nsia', 'NSIA', 'NSIA'),
        ('saar', 'saar', 'SAAR', 'SAAR'),
        ('seren', 'serenity', 'Serenity', ''),
        ('smabtp', 'smabtp', 'SMABTP', 'SMABTP'),
        ('internationale d.assurances multi', 'siam', "SIAM (Societe Internationale d'Assurances Multirisques)", ''),
        ('ivoirienne d.assurances mut', 'sidam', 'SIDAM', ''),
        ('solidarite', 'solidarite_africaine', 'Solidarite Africaine', ''),
        ('somat', 'somat', 'SOMAT', ''),
        ('sonam', 'sonam', 'SONAM Generale', 'SONAM'),
        ('sonar|tropical', 'tsa', 'TSA (formerly SONAR-CI)', ''),
        ('stane', 'stane', 'STANE', ''),
        ('wafa', 'wafa', 'Wafa', 'Wafa')])
EVENTS += [
    ('CIV', 'life', '2008', 'rename', 'allianz', 'allianz', 'AGF Vie appears as Allianz Vie from the 2009 yearbook'),
    ('CIV', 'non_life', '2008', 'rename', 'allianz', 'allianz', 'AGF appears as Allianz from the 2009 yearbook'),
    ('CIV', 'life', '2013', 'rename', 'sanlamallianz', 'sanlamallianz', 'Colina Vie becomes Saham Assurance Vie; its 2012 premium is printed under both names'),
    ('CIV', 'non_life', '2013', 'rename', 'sanlamallianz', 'sanlamallianz', 'Colina becomes Saham Assurance; its 2012 premium is printed under both names'),
    ('CIV', 'non_life', '2020', 'rename', 'sanlamallianz', 'sanlamallianz', 'Saham becomes Sanlam between the 2018 and 2021 yearbooks'),
    ('CIV', 'life', '2020', 'rename', 'sanlamallianz', 'sanlamallianz', 'Saham Vie becomes Sanlam Vie between the 2018 and 2021 yearbooks'),
    ('CIV', 'life', '2024', 'merger', 'allianz', 'sanlamallianz', "The 2024 yearbook prints SanlamAllianz Vie's 2023 premium as exactly Sanlam Vie plus Allianz Vie"),
    ('CIV', 'non_life', '2024', 'merger', 'allianz', 'sanlamallianz', "The 2024 yearbook prints SanlamAllianz's 2023 premium as exactly Sanlam plus Allianz"),
    ('CIV', 'life', '2014', 'rename', 'sunu', 'sunu', 'UA Vie becomes Sunu Assurances Vie; its 2013 premium is printed under both names'),
    ('CIV', 'non_life', '2014', 'rename', 'sunu', 'sunu', 'LMAI IARD becomes Sunu Assurances IARD; its 2013 premium is printed under both names'),
    ('CIV', 'life', '2015', 'merger', 'lmai', 'sunu', 'LMAI Vie stops in 2014 (CFAF 14.1bn) and Sunu Vie rises from 24.6bn to 39.5bn in 2015: probably absorbed (to confirm)'),
    ('CIV', 'life', '2014', 'rename', 'atlantique', 'atlantique', 'STAM Vie becomes Atlantique Assurances Vie; its 2013 premium is printed under both names'),
    ('CIV', 'non_life', '2012', 'rename', 'tsa', 'tsa', "SONAR-CI becomes Tropical Societe d'Assurances (TSA); its 2011 premium is printed under both names"),
    ('CIV', 'life', '2018', 'rename', 'prudential_belife', 'prudential_belife', 'Belife becomes Prudential Belife; its 2017 premium is printed under both names'),
]
