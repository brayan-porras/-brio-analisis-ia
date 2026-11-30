import unittest
from pathlib import Path

import pandas as pd

from app import (
    calculate_regional_sales,
    calculate_sales_by,
    load_documents,
    prepare_sales,
)


PROJECT_DIR = Path(__file__).resolve().parents[1]


class SalesAnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = pd.read_csv(PROJECT_DIR / "data" / "02_Ventas_2026.csv")
        cls.sales, cls.quality = prepare_sales(raw)
        cls.regional = calculate_regional_sales(cls.sales)

    def test_quality_issues_are_detected_and_treated(self):
        self.assertEqual(self.quality["filas_duplicadas_eliminadas"], 1)
        self.assertEqual(self.quality["meses_invalidos_excluidos"], 1)
        self.assertEqual(self.quality["unidades_vacias_no_usadas_en_ventas"], 1)
        self.assertFalse(self.sales["mes"].str.endswith("-13").any())
        self.assertEqual(self.sales["registro_id"].nunique(), len(self.sales))

    def test_largest_regional_decline_is_calculated_from_sales(self):
        worst = self.regional.iloc[0]
        self.assertEqual(worst["region"], "Sur")
        self.assertEqual(worst["T1"], 363431600)
        self.assertEqual(worst["T2"], 253404600)
        self.assertAlmostEqual(worst["variacion_pct"], -30.274473, places=5)

    def test_channel_breakdown_reconciles_to_regional_total(self):
        by_region_and_channel = calculate_sales_by(self.sales, ["region", "canal"])
        sur = by_region_and_channel.loc[by_region_and_channel["region"] == "Sur"]
        self.assertEqual(sur["T1"].sum(), 363431600)
        self.assertEqual(sur["T2"].sum(), 253404600)

    def test_all_supplied_documents_are_read(self):
        documents = load_documents(PROJECT_DIR / "data")
        self.assertEqual(len(documents), 4)
        self.assertIn("INV-01", documents["03_Investigacion_Consumidor.pdf"])
        self.assertIn("OC-SUR-01", documents["04_Observaciones_Canales.docx"])
        self.assertIn("REP-01", documents["05_Reporte_Comercial.pdf"])


if __name__ == "__main__":
    unittest.main()
