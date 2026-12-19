"""Additional checks for year comparisons, sources and bad inputs."""
from pathlib import Path
import tempfile
import unittest

from chatbot import Chatbot, DATA, load_data


class ReportChecks(unittest.TestCase):
    def test_growth_for_all_fields(self):
        bot = Chatbot()
        for query, result in [
            ("Apple 2025 revenue growth", "6.43%"),
            ("Apple 2025 operating cash flow", "5.73%"),
            ("Microsoft 2024 liabilities", "18.44%"),
            ("Tesla 2025 assets", "12.89%"),
            ("Tesla 2025 net income", "46.11%"),
        ]:
            with self.subTest(query=query):
                text = bot.reply(query)
                self.assertIn(result, text)
                self.assertEqual(text.count("SEC 10-K:"), 2)

    def test_invalid_csv(self):
        source = DATA.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.csv"
            for invalid in (source.replace("USD millions", "USD"),
                            source + "\n" + source.splitlines()[1],
                            source.replace("2025-12-31", "2025-02-30"),
                            source.replace("https://www.sec.gov", "invalid"),
                            "\n".join(source.splitlines()[:-1])):
                path.write_text(invalid, encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_data(path)
