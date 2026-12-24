// chatbot.py, line for line.
export const COMPANIES = ['Apple','Microsoft','Tesla'], YEARS = [2023,2024,2025];
const QUESTIONS = ['What is the total revenue?','How has net income changed over the last year?','What are the total assets?','What are the total liabilities?','What is the cash flow from operating activities?'];
const HELP = QUESTIONS.map((q, i) => `  ${i + 1}. ${q}`).join('\n');
const WORDS = {'Total revenue':['1','revenue','total revenue','net sales'],
  'Net income':['2','net income','how has net income changed over last year','how did net income change','how has net income changed'],
  'Total assets':['3','assets','total assets'], 'Total liabilities':['4','liabilities','total liabilities'],
  'Operating cash flow':['5','operating cash flow','cash flow from operating activities']};
const match = t => { t = t.replace(/ (growth|change)$/, ''); return Object.keys(WORDS).find(k => WORDS[k].includes(t)) ?? null; };
const n = v => v.toLocaleString('en-US');

export class Chatbot {
  constructor(rows) { this.rows = rows; this.reset(); }
  reset() { this.company = this.year = this.metric = null; }
  row(c, y) { return this.rows.find(r => r.Company === c && +r.FY === y); }
  answer(company, year, metric) {
    const row = this.row(company, year), amount = row[metric], prev = this.row(company, year - 1), sources = [row['SEC filing']];
    let s = `${metric}: USD ${n(amount)} million.`;
    if (!prev) s += ` FY${year - 1} is unavailable, so I cannot calculate growth.`;
    else {
      const prior = prev[metric], change = amount - prior;
      if (change) s += ` It ${change > 0 ? 'increased' : 'decreased'} by USD ${n(Math.abs(change))} million${prior > 0 ? ` (${(Math.abs(change / prior) * 100).toFixed(2)}%)` : ''} from USD ${n(prior)} million in FY${year - 1}.`;
      else s += ` It was unchanged from FY${year - 1}.`;
      sources.push(prev['SEC filing']);
    }
    return [`${company} | FY${year} ended ${row['Fiscal year end']}`, s, ...sources.map(u => 'SEC 10-K: ' + u)].join('\n');
  }
  reply(query) {
    let t = query.toLowerCase().trim().replace(/['’]s\b/g, '').replace(/[?.,!]/g, ' ').trim();
    if (t === 'help' || t === 'menu') return HELP;
    if (t === 'reset') { this.reset(); return 'Context cleared. Try Apple 2025 revenue.'; }
    if (!t) return 'Enter a question or type help.';
    const cs = COMPANIES.filter(c => new RegExp(`\\b${c.toLowerCase()}\\b`).test(t)), ys = [...t.matchAll(/\b(?:fy\s*)?(\d{4})\b/g)].map(m => +m[1]);
    if (cs.length > 1 || ys.length > 1) return 'Choose one company and one fiscal year per question.';
    if (ys.length && !YEARS.includes(ys[0])) return 'Available fiscal years are 2023, 2024 and 2025.';
    t = t.replace(/\b(?:apple|microsoft|tesla|(?:fy\s*)?\d{4})\b/g, ' ').replace(/\b(?:for|of|in|during|the)\b/g, ' ').split(/\s+/).filter(Boolean).join(' ');
    t = t.replace(/^(?:what (?:is|are|was|were|about)|how about)\b/, '').trim();
    const metric = match(t);
    if ((t && !metric) || (!t && !cs.length && !ys.length)) return 'I support five annual questions. Try Apple 2025 revenue or type help.';
    if (cs.length) this.company = cs[0];
    if (ys.length) this.year = ys[0];
    if (metric) this.metric = metric;
    if (!this.company) return 'Which company? Choose Microsoft, Tesla or Apple.';
    if (!this.year) return 'Which fiscal year? Choose 2023, 2024 or 2025.';
    if (!this.metric) return HELP;
    return this.answer(this.company, this.year, this.metric);
  }
}
