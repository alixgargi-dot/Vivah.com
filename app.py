import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from flask import Flask, jsonify, render_template, request

from dictionary import find_avakhada_details
from milan_rules import (
    bhakoot_score,
    gan_score,
    graha_maitri_score,
    nadi_score,
    tara_score,
    varna_score,
    vashya_score,
    yoni_score,
)

app = Flask(__name__)


def build_milan_result(ladka_naam, ladki_naam):
    ladka_name = (ladka_naam or "").strip()
    ladki_name = (ladki_naam or "").strip()

    if not ladka_name or not ladki_name:
        raise ValueError("दोनों नाम दर्ज करें")

    ladka_data = find_avakhada_details(ladka_name)
    ladki_data = find_avakhada_details(ladki_name)

    if not ladka_data:
        raise LookupError(f"'{ladka_name}' के लिए डेटा नहीं मिला")
    if not ladki_data:
        raise LookupError(f"'{ladki_name}' के लिए डेटा नहीं मिला")

    tara_ank, nk_ladka, nk_ladki, tara_ladka_naam, tara_ladki_naam, _, _ = tara_score(
        ladka_data, ladki_data, ladka_name, ladki_name
    )

    rows = [
        {
            "name": "वर्ण",
            "ladka": ladka_data.get("varna", "अज्ञात"),
            "ladki": ladki_data.get("varna", "अज्ञात"),
            "max": 1,
            "score": varna_score(ladka_data, ladki_data),
        },
        {
            "name": "वश्य",
            "ladka": ladka_data.get("vashya", "अज्ञात"),
            "ladki": ladki_data.get("vashya", "अज्ञात"),
            "max": 2,
            "score": vashya_score(ladka_data, ladki_data),
        },
        {
            "name": "तारा",
            "ladka": f"{nk_ladka} ({tara_ladka_naam})",
            "ladki": f"{nk_ladki} ({tara_ladki_naam})",
            "max": 3,
            "score": tara_ank,
        },
        {
            "name": "योनि",
            "ladka": ladka_data.get("yoni", "अज्ञात").split("(")[0].strip(),
            "ladki": ladki_data.get("yoni", "अज्ञात").split("(")[0].strip(),
            "max": 4,
            "score": yoni_score(ladka_data, ladki_data),
        },
        {
            "name": "ग्रह",
            "ladka": ladka_data.get("graha", "अज्ञात"),
            "ladki": ladki_data.get("graha", "अज्ञात"),
            "max": 5,
            "score": graha_maitri_score(ladka_data, ladki_data),
        },
        {
            "name": "गण",
            "ladka": ladka_data.get("gan", "अज्ञात"),
            "ladki": ladki_data.get("gan", "अज्ञात"),
            "max": 6,
            "score": gan_score(ladka_data, ladki_data),
        },
        {
            "name": "भकूट",
            "ladka": ladka_data.get("bhakoot", "अज्ञात"),
            "ladki": ladki_data.get("bhakoot", "अज्ञात"),
            "max": 7,
            "score": bhakoot_score(ladka_data, ladki_data),
        },
        {
            "name": "नाड़ी",
            "ladka": ladka_data.get("nadi", "अज्ञात"),
            "ladki": ladki_data.get("nadi", "अज्ञात"),
            "max": 8,
            "score": nadi_score(ladka_data, ladki_data),
        },
    ]

    total_score = round(sum(row["score"] for row in rows), 1)

    if total_score >= 28:
        decision = "अत्युत्तम मिलान — विवाह अत्यंत शुभ है।"
    elif total_score >= 21:
        decision = "उत्तम मिलान — विवाह शुभ है।"
    elif total_score >= 18:
        decision = "मध्यम मिलान — विचार करके निर्णय लें।"
    else:
        decision = "निम्न मिलान — किसी विद्वान पंडित से परामर्श करें।"

    return {
        "ladka_name": ladka_name.capitalize(),
        "ladki_name": ladki_name.capitalize(),
        "total_score": total_score,
        "decision": decision,
        "rows": rows,
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/milan", methods=["POST"])
def api_milan():
    payload = request.get_json(silent=True) or request.form or {}
    ladka_name = payload.get("ladka_name", "")
    ladki_name = payload.get("ladki_name", "")

    try:
        result = build_milan_result(ladka_name, ladki_name)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except LookupError as exc:
        return jsonify({"error": str(exc)}), 404

    return jsonify(result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
