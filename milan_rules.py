	# -*- coding: utf-8 -*-
# ============================================================
#  milan_rules.py  —  अष्टकूट मिलान : 8 गुणों के नियम
#  अधिकतम अंक : 36
# ============================================================


# ------------------------------------------------------------
# 1. वर्ण मिलान  (अधिकतम 1 अंक)
# ------------------------------------------------------------
VARNA_ORDER = {
    "ब्राह्मण" : 4,
    "क्षत्रिय" : 3,
    "वैश्य"    : 2,
    "शूद्र"    : 1,
}

def varna_score(ladka, ladki):
    v1 = VARNA_ORDER.get(ladka.get("varna", ""), 0)
    v2 = VARNA_ORDER.get(ladki.get("varna", ""), 0)
    return 1 if v1 >= v2 else 0


# ------------------------------------------------------------
# 2. वश्य मिलान  (अधिकतम 2 अंक)
# ------------------------------------------------------------
VASHYA_AKARSHAN = {
    "नर"      : ["चतुष्पद"],
    "चतुष्पद" : ["नर"],
    "जलचर"   : ["चतुष्पद"],
    "वनचर"   : ["नर"],
    "कीट"    : [],
}

def _normalize_vashya(v):
    v = v.strip()
    if "नर" in v:
        return "नर"
    return v

def vashya_score(ladka, ladki):
    v1 = _normalize_vashya(ladka.get("vashya", ""))
    v2 = _normalize_vashya(ladki.get("vashya", ""))
    if v1 == v2:
        return 2
    if v2 in VASHYA_AKARSHAN.get(v1, []):
        return 1
    return 0


# ------------------------------------------------------------
# 3. तारा मिलान  (अधिकतम 3 अंक)
# ------------------------------------------------------------
# नोट: नक्षत्र-नाम और नक्षत्र-नंबर अब dictionary.py में हर entry के
# साथ ही (nakshatra, nakshatra_num field) उपलब्ध है। पहले यहाँ एक
# अलग AKSHAR_NAKSHATRA टेबल थी जो dictionary.py से sync नहीं थी
# (जैसे "shi" वहाँ "उत्तर फाल्गुनी" था जबकि dictionary.py में वह
# "शतभिषा" है) — उसे हटाकर अब dictionary.py को ही single source of
# truth बना दिया गया है, ताकि भविष्य में दोनों जगह डेटा अलग-अलग
# (out of sync) होने का bug दोबारा न हो।

# तारा नाम (1 से 9)
TARA_NAAM = {
    1: "जन्म",
    2: "सम्पत",
    3: "विपत",
    4: "क्षेम",
    5: "प्रत्यरि",
    6: "साधक",
    7: "वध",
    8: "मित्र",
    9: "अति मित्र",
}

# शुभ तारा — केवल 3(विपत), 5(प्रत्यरि), 7(वध) अशुभ हैं; बाकी सभी
# (1-जन्म, 2-सम्पत, 4-क्षेम, 6-साधक, 8-मित्र, 9-अतिमित्र) शुभ हैं।
SHUBH_TARA = {1, 2, 4, 6, 8, 9}
ASHUBH_TARA = {3, 5, 7}

def _tara_number(num_ladka, num_ladki):
    """लड़की के नक्षत्र-नंबर से लड़के का तारा नंबर निकालें (1 से 9 के बीच)"""
    tara = (num_ladka - num_ladki) % 27
    if tara == 0:
        tara = 27
    tara = ((tara - 1) % 9) + 1
    return tara

def tara_score(ladka, ladki, ladka_naam="", ladki_naam=""):
    """
    ladka_naam/ladki_naam अब केवल legacy-compatibility के लिए parameter
    में रखे गए हैं (पुराने main.py calls न टूटें इसलिए) — असल calculation
    अब ladka/ladki dict में मौजूद 'nakshatra' और 'nakshatra_num' field
    से होता है, dictionary.py से सीधे आया हुआ डेटा, अलग टेबल से नहीं।
    """
    nk_ladka = ladka.get("nakshatra")
    nk_ladki = ladki.get("nakshatra")
    num_ladka = ladka.get("nakshatra_num")
    num_ladki = ladki.get("nakshatra_num")

    if not nk_ladka or not nk_ladki or num_ladka is None or num_ladki is None:
        return 1.5, "अज्ञात", "अज्ञात", "अज्ञात", "अज्ञात", 0.75, 0.75

    tara_ladka_num = _tara_number(num_ladka, num_ladki)
    tara_ladki_num = _tara_number(num_ladki, num_ladka)

    tara_ladka_naam = TARA_NAAM.get(tara_ladka_num, "अज्ञात")
    tara_ladki_naam = TARA_NAAM.get(tara_ladki_num, "अज्ञात")

    ladka_shubh = tara_ladka_num in SHUBH_TARA
    ladki_shubh = tara_ladki_num in SHUBH_TARA

    ladka_score = 1.5 if ladka_shubh else 0
    ladki_score = 1.5 if ladki_shubh else 0
    score = ladka_score + ladki_score

    return score, nk_ladka, nk_ladki, tara_ladka_naam, tara_ladki_naam, ladka_score, ladki_score


# ------------------------------------------------------------
# 4. योनि मिलान  (अधिकतम 4 अंक)
# ------------------------------------------------------------
YONI_MITRA = [
    {"अश्व",    "गज"},
    {"मेष",     "गौ"},
    {"मृग",     "सर्प"},
    {"श्वान",   "मार्जार"},
    {"मूषक",    "महिष"},
    {"व्याघ्र", "मर्कट"},
    {"सिंह",    "नकुल"},
    # दूसरी App मार्जार और मेष(घग) को भी मित्र मान रही है (3 अंक के लिए)
    {"मार्जार", "मेष"}
]

YONI_SHATRU = [
    {"अश्व", "महिष"}, {"गज", "सिंह"}, {"मेष", "मर्कट"},
    {"सर्प", "नकुल"}, {"श्वान", "मृग"}, {"मार्जार", "मूषक"},
    {"गौ", "व्याघ्र"},
]

def _normalize_yoni(y):
    y = y.split("(")[0].strip()
    # 'घग' असल में 'मेष' योनि का ही दूसरा नाम है
    if y == "घग": 
        return "मेष"
    return y

def yoni_score(ladka, ladki):
    y1 = _normalize_yoni(ladka.get("yoni", ""))
    y2 = _normalize_yoni(ladki.get("yoni", ""))
    pair = {y1, y2}
    
    if y1 == y2:
        return 4          # स्वयोनि (परम मित्र)
    for shatru in YONI_SHATRU:
        if pair == shatru:
            return 0      # परम शत्रु (वैर)
    for mitra in YONI_MITRA:
        if pair == mitra:
            return 3      # मित्र योनि
            
    # अगर न शत्रु है, न मित्र है तो सम (Neutral) माना जाता है
    return 2
# ------------------------------------------------------------
# 5. ग्रह मैत्री  (अधिकतम 5 अंक)
# ------------------------------------------------------------
GRAHA_MAITRI = {
    "सूर्य"  : {"मित्र": ["चन्द्र", "मंगल", "गुरु"],    "सम": ["शनि"],          "शत्रु": ["शुक्र", "बुध"]},
    "चन्द्र" : {"मित्र": ["सूर्य", "बुध"],               "सम": ["मंगल", "गुरु", "शुक्र", "शनि"], "शत्रु": []},
    "मंगल"  : {"मित्र": ["सूर्य", "चन्द्र", "गुरु"],    "सम": ["शुक्र", "शनि"], "शत्रु": ["बुध"]},
    "बुध"   : {"मित्र": ["सूर्य", "शुक्र"],              "सम": ["मंगल", "गुरु", "शनि"], "शत्रु": ["चन्द्र"]},
    "गुरु"  : {"मित्र": ["सूर्य", "चन्द्र", "मंगल"],    "सम": ["शनि"],          "शत्रु": ["बुध", "शुक्र"]},
    "शुक्र" : {"मित्र": ["बुध", "शनि"],                  "सम": ["मंगल", "गुरु"], "शत्रु": ["सूर्य", "चन्द्र"]},
    "शनि"  : {"मित्र": ["बुध", "शुक्र"],                 "सम": ["गुरु"],         "शत्रु": ["सूर्य", "चन्द्र", "मंगल"]},
}

def _graha_relation(g1, g2):
    # Same graha = swagrihi = hamesha mitra
    if g1 == g2:
        return "मित्र"
    data = GRAHA_MAITRI.get(g1, {})
    if g2 in data.get("मित्र", []):
        return "मित्र"
    if g2 in data.get("सम", []):
        return "सम"
    return "शत्रु"

def graha_maitri_score(ladka, ladki):
    g1 = ladka.get("graha", "")
    g2 = ladki.get("graha", "")
    r1 = _graha_relation(g1, g2)
    r2 = _graha_relation(g2, g1)
    combo = {r1, r2}
    if combo == {"मित्र"}:
        return 5
    if "मित्र" in combo and "सम" in combo:
        return 4
    if combo == {"सम"}:
        return 3
    if "मित्र" in combo and "शत्रु" in combo:
        return 1
    if "सम" in combo and "शत्रु" in combo:
        return 0.5
    return 0


# ------------------------------------------------------------
# 6. गण मिलान  (अधिकतम 6 अंक)
# ------------------------------------------------------------
GAN_SCORE_TABLE = {
    ("देव",    "देव")    : 6,
    ("मानव",   "मानव")   : 6,
    ("राक्षस", "राक्षस") : 6,
    ("देव",    "मानव")   : 5,
    ("मानव",   "देव")    : 6,
    ("मानव",   "राक्षस") : 0,
    ("राक्षस", "मानव")   : 3,
    ("देव",    "राक्षस") : 1,
    ("राक्षस", "देव")    : 1,
}

def gan_score(ladka, ladki):
    g1 = ladka.get("gan", "").strip()
    g2 = ladki.get("gan", "").strip()
    return GAN_SCORE_TABLE.get((g1, g2), 0)

# ------------------------------------------------------------
# 7. भकूट मिलान  (अधिकतम 7 अंक)
# ------------------------------------------------------------
RASHI_ORDER = {
    "मेष":1, "वृष":2, "मिथुन":3, "कर्क":4, "सिंह":5, "कन्या":6,
    "तुला":7, "वृश्चिक":8, "धनु":9, "मकर":10, "कुम्भ":11, "मीन":12,
}

def bhakoot_score(ladka, ladki):
    r1 = RASHI_ORDER.get(ladka.get("bhakoot", ""), 0)
    r2 = RASHI_ORDER.get(ladki.get("bhakoot", ""), 0)
    
    if r1 == 0 or r2 == 0:
        return 0
        
    # अगर एक ही राशि है (स्व-राशि), तो शुभ है (7 अंक)
    if r1 == r2:
        return 7

    # ज्योतिष की गणना 1 से शुरू होती है (Inclusive)
    # r1 से r2 का स्थान
    pos_r2_from_r1 = ((r2 - r1) % 12) + 1
    # r2 से r1 का स्थान
    pos_r1_from_r2 = ((r1 - r2) % 12) + 1

    # अशुभ भकूट दोष के स्थान: 
    # 2-12 (द्वि-द्वादश), 5-9 (नवपंचम), 6-8 (षडाष्टक)
    ashubh_positions = {2, 12, 5, 9, 6, 8}

    # अगर दोनों में से कोई भी दिशा अशुभ स्थान पर आती है तो 0 अंक
    if pos_r2_from_r1 in ashubh_positions or pos_r1_from_r2 in ashubh_positions:
        return 0
        
    # बाकी सब (जैसे 3-11, 4-10, 1-7) शुभ होते हैं
    return 7


# ------------------------------------------------------------
# 8. नाड़ी मिलान  (अधिकतम 8 अंक)
# ------------------------------------------------------------
def nadi_score(ladka, ladki):
    n1 = ladka.get("nadi", "").strip()
    n2 = ladki.get("nadi", "").strip()
    return 0 if n1 == n2 else 8


# ------------------------------------------------------------
# मुख्य फ़ंक्शन
# ------------------------------------------------------------
def calculate_milan_score(ladka, ladki, ladka_naam="", ladki_naam=""):
    tara_ank, nk_ladka, nk_ladki, tara_ladka_naam, tara_ladki_naam, ladka_tara_score, ladki_tara_score = tara_score(ladka, ladki, ladka_naam, ladki_naam)

    scores = {
        "वर्ण  (अधिकतम 1)"  : varna_score(ladka, ladki),
        "वश्य  (अधिकतम 2)"  : vashya_score(ladka, ladki),
        "तारा  (अधिकतम 3)"  : tara_ank,
        "योनि  (अधिकतम 4)"  : yoni_score(ladka, ladki),
        "ग्रह   (अधिकतम 5)" : graha_maitri_score(ladka, ladki),
        "गण    (अधिकतम 6)"  : gan_score(ladka, ladki),
        "भकूट  (अधिकतम 7)"  : bhakoot_score(ladka, ladki),
        "नाड़ी  (अधिकतम 8)"  : nadi_score(ladka, ladki),
    }

    kul_ank = sum(scores.values())

    print(f"\n{'='*50}")
    print(f"           अष्टकूट मिलान परिणाम")
    print(f"{'='*50}")
    for guna, ank in scores.items():
        if "तारा" in guna:
            print(f"  {guna:<28}    लड़का: {tara_ladka_naam:<10}  लड़की: {tara_ladki_naam:<10}  :  {ank}")
        else:
            print(f"  {guna:<28} :  {ank}")
    print(f"{'='*50}")
    print(f"  कुल प्राप्त अंक                        :  {kul_ank} / 36")
    print(f"{'='*50}")

    print()
    if kul_ank >= 28:
        print("  निर्णय  :  अत्युत्तम मिलान — विवाह अत्यंत शुभ है।")
    elif kul_ank >= 21:
        print("  निर्णय  :  उत्तम मिलान — विवाह शुभ है।")
    elif kul_ank >= 18:
        print("  निर्णय  :  मध्यम मिलान — विचार करके निर्णय लें।")
    else:
        print("  निर्णय  :  निम्न मिलान — किसी विद्वान पंडित से परामर्श करें।")
    print()
