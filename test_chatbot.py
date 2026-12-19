"""Offline acceptance checks for GFC's five question types."""
import unittest
from chatbot import Chatbot, QUESTIONS, DATA, load_data


class FinancialQueries(unittest.TestCase):
    def setUp(self):
        self.bot = Chatbot()

    def test_all_45_company_year_questions(self):
        for (company, year), row in self.bot.records.items():
            for metric, question in QUESTIONS.items():
                with self.subTest(company=company, year=year, metric=metric):
                    self.bot.reset()
                    reply = self.bot.reply(f"{company} FY{year} {question}")
                    self.assertIn(f"{company} | FY{year} ended {row['Fiscal year end']}", reply)
                    self.assertIn(f"{metric}: USD {row[metric]:,} million.", reply)
                    self.assertIn(row["SEC filing"], reply)

    def test_filing_examples(self):
        examples = [
            ("Microsoft 2025 revenue", "281,724"),
            ("Tesla 2024 assets", "122,070"),
            ("Apple 2023 liabilities", "290,437"),
            ("Tesla 2025 operating cash flow", "14,747"),
            ("Apple 2025 net income", "increased by USD 18,274 million (19.50%)"),
            ("Tesla 2025 net income", "decreased by USD 3,298 million (46.11%)"),
        ]
        for question, expected in examples:
            with self.subTest(question=question):
                self.assertIn(expected, self.bot.reply(question))

    def test_context_and_followups(self):
        self.assertIn("Which company", self.bot.reply("What is the total revenue?"))
        self.assertIn("Which fiscal year", self.bot.reply("Apple"))
        self.assertIn("416,161", self.bot.reply("FY2025"))
        self.assertIn("281,724", self.bot.reply("What about Microsoft?"))
        self.assertIn("245,122", self.bot.reply("2024"))
        self.assertIn("21.80%", self.bot.reply("2"))
        self.bot.reply("reset")
        self.assertIn("Which company", self.bot.reply("5"))

    def test_missing_prior_year(self):
        result = self.bot.reply("Tesla 2023 net income")
        self.assertIn("14,974", result)
        self.assertIn("FY2022 is unavailable", result)
        self.assertNotIn("%", result)

    def test_invalid_requests_do_not_overwrite_context(self):
        self.bot.reply("Microsoft 2024 assets")
        for query in ["Apple 2026 revenue", "stock price", "Google 2024 assets",
                      "Apple and Tesla 2025 revenue", "2024 vs 2025", "",
                      "Apple Q1 2024 revenue", "predict profit", "free cash flow"]:
            with self.subTest(query=query):
                self.assertNotIn("SEC 10-K", self.bot.reply(query))
        self.assertIn("512,163", self.bot.reply("3"))

    def test_data_integrity(self):
        self.assertEqual(len(load_data(DATA)), 9)
        self.assertTrue(all(row["SEC filing"].startswith("https://www.sec.gov/Archives/")
                            for row in self.bot.records.values()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
