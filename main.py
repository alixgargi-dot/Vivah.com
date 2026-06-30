# -*- coding: utf-8 -*-
import sys
import io

# Windows ke PowerShell/CMD ka default encoding (cp1252) Hindi/Devanagari
# characters print nahi कर सकता, jiski wajah se "UnicodeEncodeError: 'charmap'
# codec can't encode characters" crash hota tha jab bhi Hindi text print
# hota (chahe naam kuch bhi ho). Yeh fix terminal output ko force-UTF-8 kar
# deta hai taaki Hindi text hamesha sahi print ho, crash na ho.
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from dictionary import find_avakhada_details
from milan_rules import (
    varna_score, vashya_score, tara_score,
    yoni_score, graha_maitri_score, gan_score,
    bhakoot_score, nadi_score
)

def print_details(naam, details, gender):
    label = "वर (लड़का)" if gender == "ladka" else "वधू (लड़की)"
    print(f"\n{'='*40}")
    print(f"  {label} : {naam.capitalize()}")
    print(f"{'='*40}")
    print(f"  वर्ण   : {details.get('varna', 'अज्ञात')}")
    print(f"  वश्य   : {details.get('vashya', 'अज्ञात')}")
    print(f"  योनि   : {details.get('yoni', 'अज्ञात')}")
    print(f"  ग्रह    : {details.get('graha', 'अज्ञात')}")
    print(f"  गण     : {details.get('gan', 'अज्ञात')}")
    print(f"  भकूट   : {details.get('bhakoot', 'अज्ञात')}")
    print(f"  नाड़ी   : {details.get('nadi', 'अज्ञात')}")
    print(f"{'='*40}")

def _short_yoni(y):
    """Display ke liye yoni ka clean naam — '(alias)' hatao"""
    return y.split("(")[0].strip()

def print_table(ladka_naam, ladki_naam, ladka, ladki, tara_result):
    tara_ank, nk_ladka, nk_ladki, tara_l_naam, tara_lk_naam, l_tscore, lk_tscore = tara_result

    rows = [
        ("वर्ण",   ladka.get("varna",   "अज्ञात"), ladki.get("varna",   "अज्ञात"), 1,  varna_score(ladka, ladki)),
        ("वश्य",   ladka.get("vashya",  "अज्ञात"), ladki.get("vashya",  "अज्ञात"), 2,  vashya_score(ladka, ladki)),
        ("तारा",   f"{nk_ladka} ({tara_l_naam})",  f"{nk_ladki} ({tara_lk_naam})", 3,  tara_ank),
        ("योनि",   _short_yoni(ladka.get("yoni", "अज्ञात")), _short_yoni(ladki.get("yoni", "अज्ञात")), 4, yoni_score(ladka, ladki)),
        ("ग्रह",   ladka.get("graha",   "अज्ञात"), ladki.get("graha",   "अज्ञात"), 5,  graha_maitri_score(ladka, ladki)),
        ("गण",     ladka.get("gan",     "अज्ञात"), ladki.get("gan",     "अज्ञात"), 6,  gan_score(ladka, ladki)),
        ("भकूट",   ladka.get("bhakoot", "अज्ञात"), ladki.get("bhakoot", "अज्ञात"), 7,  bhakoot_score(ladka, ladki)),
        ("नाड़ी",  ladka.get("nadi",    "अज्ञात"), ladki.get("nadi",    "अज्ञात"), 8,  nadi_score(ladka, ladki)),
    ]

    kul = sum(r[4] for r in rows)

    # --- Header ---
    print(f"\n{'='*78}")
    print(f"{'अष्टकूट मिलान परिणाम':^78}")
    print(f"{'='*78}")
    hdr = f"  {'गुण':<8}  {'लड़का ('+ladka_naam.capitalize()+')':<22}  {'लड़की ('+ladki_naam.capitalize()+')':<22}  {'अधिकतम':^8}  {'प्राप्त':^6}"
    print(hdr)
    print(f"  {'-'*74}")

    for guna, v_ladka, v_ladki, maxi, prapt in rows:
        print(f"  {guna:<8}  {v_ladka:<22}  {v_ladki:<22}  {maxi:^8}  {prapt:^6}")

    print(f"  {'-'*74}")
    print(f"  {'कुल':<8}  {'':22}  {'':22}  {'36':^8}  {kul:^6}")
    print(f"{'='*78}")

    # --- Nirdesh ---
    print()
    if kul >= 28:
        nirdesh = "अत्युत्तम मिलान — विवाह अत्यंत शुभ है।"
    elif kul >= 21:
        nirdesh = "उत्तम मिलान — विवाह शुभ है।"
    elif kul >= 18:
        nirdesh = "मध्यम मिलान — विचार करके निर्णय लें।"
    else:
        nirdesh = "निम्न मिलान — किसी विद्वान पंडित से परामर्श करें।"

    print(f"  निर्णय  :  {nirdesh}")
    print()

def main():
    print("\n" + "="*45)
    print("       अष्टकूट मिलान कैलकुलेटर")
    print("     लड़का + लड़की  |  कुल 36 गुण")
    print("="*45)

    while True:
        print()

        ladka_naam = input("  लड़के का नाम दर्ज करें (बाहर निकलने के लिए q) : ").strip()
        if ladka_naam.lower() == 'q':
            print("\n  प्रोग्राम बंद हो रहा है। धन्यवाद।\n")
            break

        ladki_naam = input("  लड़की का नाम दर्ज करें (बाहर निकलने के लिए q) : ").strip()
        if ladki_naam.lower() == 'q':
            print("\n  प्रोग्राम बंद हो रहा है। धन्यवाद।\n")
            break

        ladka_data = find_avakhada_details(ladka_naam)
        ladki_data = find_avakhada_details(ladki_naam)

        if not ladka_data:
            print(f"\n  त्रुटि : '{ladka_naam}' के शुरुआती अक्षर का डेटा नहीं मिला।")
            continue

        if not ladki_data:
            print(f"\n  त्रुटि : '{ladki_naam}' के शुरुआती अक्षर का डेटा नहीं मिला।")
            continue

        print_details(ladka_naam, ladka_data, "ladka")
        print_details(ladki_naam, ladki_data, "ladki")

        tara_result = tara_score(ladka_data, ladki_data, ladka_naam, ladki_naam)

        print_table(ladka_naam, ladki_naam, ladka_data, ladki_data, tara_result)

        print("\n" + "-"*45)
        dobara = input("  क्या दूसरा मिलान करना है? (हाँ / नहीं) : ").strip().lower()
        if dobara not in ['हाँ', 'han', 'ha', 'yes', 'y', 'h']:
            print("\n  प्रोग्राम बंद हो रहा है। धन्यवाद।\n")
            break

# यह लाइन प्रोग्राम को शुरू करने के लिए बहुत ज़रूरी है:
if __name__ == "__main__":
    main()