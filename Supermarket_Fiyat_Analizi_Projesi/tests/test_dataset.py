"""Süpermarket Fiyat Trendleri veri seti ve üreteci doğrulama testleri."""

from pathlib import Path
import runpy

import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_DIR / "supermarket_data.csv"
GENERATOR_PATH = PROJECT_DIR / "create_supermarket_dataset.py"

EXPECTED_COLUMNS = [
    "Tarih",
    "Urun",
    "Kategori",
    "Market_A",
    "Market_B",
    "Market_C",
    "Market_D",
]
EXPECTED_CATEGORIES = {
    "Süt & Kahvaltılık",
    "Temel Gıda",
    "İçecek",
    "Manav",
}


def test_committed_dataset_schema_and_anomalies():
    """Kayıtlı supermarket_data.csv beklenen şema, eksik değer ve aykırı değerleri içermelidir."""
    assert CSV_PATH.exists(), "supermarket_data.csv bulunamadı"
    df = pd.read_csv(CSV_PATH)

    assert list(df.columns) == EXPECTED_COLUMNS
    assert len(df) == 240  # 12 ay x 20 ürün
    assert df["Tarih"].nunique() == 12
    assert df["Urun"].nunique() == 20
    assert set(df["Kategori"].unique()) == EXPECTED_CATEGORIES

    # Eğitim amaçlı enjekte edilen eksik değerler ve Tukey IQR aykırı değerleri
    market_cols = ["Market_A", "Market_B", "Market_C", "Market_D"]
    assert int(df[market_cols].isna().sum().sum()) >= 1
    assert float(df.loc[15, "Market_A"]) == 950.0
    assert float(df.loc[45, "Market_C"]) == 12.0


def test_generator_script_is_reproducible(tmp_path, monkeypatch):
    """create_supermarket_dataset.py deterministik tohumla (seed=42) aynı tabloyu üretmelidir."""
    monkeypatch.chdir(tmp_path)
    runpy.run_path(str(GENERATOR_PATH), run_name="__main__")

    generated_csv = tmp_path / "supermarket_data.csv"
    assert generated_csv.exists()

    expected_df = pd.read_csv(CSV_PATH)
    actual_df = pd.read_csv(generated_csv)
    pd.testing.assert_frame_equal(actual_df, expected_df)
