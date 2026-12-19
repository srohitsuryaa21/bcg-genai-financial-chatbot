"""Regenerate the linked company reports from the same CSV as the CLI."""
from pathlib import Path
from chatbot import COMPANIES, YEARS, QUESTIONS, load_data

REPORTS = Path(__file__).with_name("reports")


def report(company, records):
    rows = [records[company, year] for year in YEARS]
    links = " · ".join(f"[{c}]({c}.md)" for c in COMPANIES if c != company)
    lines = [
        f"[Back to the chatbot](../README.md) · {links}", "",
        f"# {company} financial statements", "",
        "Amounts in USD millions. Each growth rate compares consecutive fiscal years.",
        "", "| Metric | FY2023 | FY2024 | Change | FY2025 | Change |",
        "|:--|--:|--:|--:|--:|--:|",
    ]
    for field in QUESTIONS:
        a, b, c = (r[field] for r in rows)
        lines.append(f"| {field} | {a:,} | {b:,} | {b/a-1:+.2%} | {c:,} | {c/b-1:+.2%} |")
    lines += ["", "Assets and liabilities are year-end balances. Revenue, net income "
              "and operating cash flow cover the full fiscal year.", "",
              "## Check the original statements", "",
              "Open Item 8 in the relevant SEC filing.", ""]
    for row in rows:
        lines.append(f"- [FY{row['FY']} Form 10-K]({row['SEC filing']}) "
                     f"for the year ended {row['Fiscal year end']}")
    lines += ["", "## Ask locally", "", "```sh",
              f'python chatbot.py "{company} 2025 operating cash flow"', "```", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    REPORTS.mkdir(exist_ok=True)
    records = load_data()
    for name in COMPANIES:
        (REPORTS / f"{name}.md").write_text(report(name, records), encoding="utf-8")
