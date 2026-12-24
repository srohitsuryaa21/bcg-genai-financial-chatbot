import {$, get, num, line, esc} from './kit.js';
import {Chatbot, COMPANIES, YEARS} from './model.js';

const rows = await get('data.json'), bot = new Chatbot(rows);
const COL = {Apple:'var(--s1)', Microsoft:'var(--s2)', Tesla:'var(--s3)'};
const TRY = ['Apple 2025 revenue','What about Microsoft?','How has net income changed?','Tesla 2024 net income','What about 2025?','What will Apple earn in 2030?'];
$('#try').innerHTML = TRY.map(t => `<button class="btn" style="text-align:left">${t}</button>`).join('');
$('#k').innerHTML = COMPANIES.map(c => `<span><i class="sw" style="background:${COL[c]}"></i>${c}</span>`).join('');

function say(text, me) {
  const d = document.createElement('div');
  d.className = me ? 'me' : 'bot';
  d.innerHTML = text.split('\n').map(l => l.startsWith('SEC 10-K: ') ? `<a href="${esc(l.slice(10))}" target="_blank" rel="noopener">SEC filing, ${esc(l.match(/(\d{4})\d{4}\.htm/)?.[1] ?? '')} ↗</a>` : `<span>${esc(l)}</span>`).join('<br>');
  $('#log').append(d); $('#log').scrollTop = 1e6;
}
function ask(q) { say(q, true); say(bot.reply(q)); chart(); }
function chart() {
  const m = bot.metric ?? 'Total revenue'; $('#ct').textContent = m;
  const v = rows.map(r => r[m] / 1000);
  line($('#c'), {x:[2022.85, 2025.15], y:[0, Math.max(...v) * 1.1], xTicks:YEARS.map(y => [y, 'FY' + y]), tipX:y => 'FY' + y, yFmt:n => num(n), tipY:n => '$' + num(n, 1) + ' bn', xName:'Year', label:m + ' by company', rules:bot.year ? [{x:bot.year, label:''}] : [],
    series:COMPANIES.map(c => ({name:c, color:COL[c], dots:true, width:c === bot.company ? 4 : 2, pts:rows.filter(r => r.Company === c).map(r => [+r.FY, r[m] / 1000])}))});
}
$('#try').onclick = e => { if (e.target.closest('button')) ask(e.target.textContent); };
$('#f').onsubmit = e => { e.preventDefault(); const q = $('#q').value.trim(); if (q) ask(q); $('#q').value = ''; };
say('Hello. Ask me for revenue, net income, assets, liabilities or operating cash flow.');
ask('Apple 2025 revenue');
