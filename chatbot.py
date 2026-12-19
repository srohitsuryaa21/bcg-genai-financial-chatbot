"""GFC annual financial assistant. Run with Python 3.9 or later."""
import csv
import re
import sys
from datetime import date
from pathlib import Path

DATA = Path(__file__).with_name("GFC_Financials.csv")
COMPANIES = ("Apple", "Microsoft", "Tesla")
YEARS = (2023, 2024, 2025)
QUESTIONS = {
    "Total revenue": "What is the total revenue?",
    "Net income": "How has net income changed over the last year?",
    "Total assets": "What are the total assets?",
    "Total liabilities": "What are the total liabilities?",
    "Operating cash flow": "What is the cash flow from operating activities?",
}
HELP = "\n".join(f"  {i}. {q}" for i, q in enumerate(QUESTIONS.values(), 1))


def load_data(path=DATA):
    """Reject incomplete, ambiguous or incorrectly scaled source data."""
    records = {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            key = row["Company"], int(row["FY"])
            if key in records or row["Unit"] != "USD millions":
                raise ValueError(f"Duplicate key or unexpected units for {key}")
            if date.fromisoformat(row["Fiscal year end"]).year != key[1]:
                raise ValueError(f"Unexpected reporting date for {key}")
            if not row["SEC filing"].startswith("https://www.sec.gov/Archives/edgar/data/"):
                raise ValueError(f"Missing EDGAR source for {key}")
            for field in QUESTIONS:
                row[field] = int(row[field])
            records[key] = row
    if set(records) != {(c, y) for c in COMPANIES for y in YEARS}:
        raise ValueError("Expected one record per company and fiscal year.")
    return records


def match_question(text):
    """Match whole phrases so unrelated metrics do not trigger an answer."""
    text = re.sub(r" (growth|change)$", "", text)
    if text in ("1", "revenue", "total revenue", "net sales"):
        return "Total revenue"
    elif text in ("2", "net income", "how has net income changed over last year",
                  "how did net income change", "how has net income changed"):
        return "Net income"
    elif text in ("3", "assets", "total assets"):
        return "Total assets"
    elif text in ("4", "liabilities", "total liabilities"):
        return "Total liabilities"
    elif text in ("5", "operating cash flow", "cash flow from operating activities"):
        return "Operating cash flow"
    return None


def answer(records, company, year, metric):
    row = records[company, year]
    amount = row[metric]
    period = f"{company} | FY{year} ended {row['Fiscal year end']}"
    result = f"{metric}: USD {amount:,} million."
    sources = [row["SEC filing"]]
    previous = records.get((company, year - 1))
    if previous is None:
        result += f" FY{year - 1} is unavailable, so I cannot calculate growth."
    else:
        prior = previous[metric]
        change = amount - prior
        if change:
            direction = "increased" if change > 0 else "decreased"
            percent = f" ({abs(change / prior):.2%})" if prior > 0 else ""
            result += f" It {direction} by USD {abs(change):,} million{percent}"
            result += f" from USD {prior:,} million in FY{year - 1}."
        else:
            result += f" It was unchanged from FY{year - 1}."
        sources.append(previous["SEC filing"])
    return "\n".join([period, result] + ["SEC 10-K: " + url for url in sources])


class Chatbot:
    def __init__(self):
        self.records = load_data()
        self.reset()

    def reset(self):
        self.company = self.year = self.metric = None

    def reply(self, query):
        text = re.sub(r"['’]s\b", "", query.lower().strip())
        text = re.sub(r"[?.,!]", " ", text).strip()
        if text in ("help", "menu"):
            return HELP
        if text == "reset":
            self.reset()
            return "Context cleared. Try Apple 2025 revenue."
        if not text:
            return "Enter a question or type help."
        companies = [c for c in COMPANIES if re.search(rf"\b{c.lower()}\b", text)]
        dates = re.findall(r"\b(?:fy\s*)?(\d{4})\b", text)
        if len(companies) > 1 or len(dates) > 1:
            return "Choose one company and one fiscal year per question."
        if dates and int(dates[0]) not in YEARS:
            return "Available fiscal years are 2023, 2024 and 2025."
        # Parse explicit context first. Only save it after recognising the query.
        text = re.sub(r"\b(?:apple|microsoft|tesla|(?:fy\s*)?\d{4})\b", " ", text)
        text = re.sub(r"\b(?:for|of|in|during|the)\b", " ", text)
        text = " ".join(text.split())
        text = re.sub(r"^(?:what (?:is|are|was|were|about)|how about)\b", "", text).strip()
        metric = match_question(text)
        if (text and not metric) or (not text and not companies and not dates):
            return "I support five annual questions. Try Apple 2025 revenue or type help."
        if companies:
            self.company = companies[0]
        if dates:
            self.year = int(dates[0])
        if metric:
            self.metric = metric
        if not self.company:
            return "Which company? Choose Microsoft, Tesla or Apple."
        if not self.year:
            return "Which fiscal year? Choose 2023, 2024 or 2025."
        if not self.metric:
            return HELP
        return answer(self.records, self.company, self.year, self.metric)


def main():
    try:
        bot = Chatbot()
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"Check the supplied CSV next to chatbot.py. {error}")
    if len(sys.argv) > 1:
        print(bot.reply(" ".join(sys.argv[1:])))
        return
    print("GFC Financial Assistant | Microsoft, Tesla and Apple | FY2023-2025")
    print(HELP)
    print("Try 'Microsoft 2025 revenue', then 'What about Apple?'")
    print("Use a question number, help, reset or quit.")
    while True:
        try:
            query = input("\nYou > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if query.lower() in ("exit", "quit"):
            break
        print(bot.reply(query))


if __name__ == "__main__":
    main()
