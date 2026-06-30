import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

spec = importlib.util.spec_from_file_location("milan_app", ROOT / "app.py")
app_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app_module)


def test_known_pair_returns_expected_score():
    result = app_module.build_milan_result("Krishna", "Priya")
    assert result["total_score"] == 30.5
    assert result["decision"] == "अत्युत्तम मिलान — विवाह अत्यंत शुभ है।"
    assert result["rows"][0]["name"] == "वर्ण"


def test_known_pair_with_other_names():
    result = app_module.build_milan_result("Shivom", "Kanika")
    assert result["total_score"] == 21
    assert result["decision"] == "उत्तम मिलान — विवाह शुभ है।"
