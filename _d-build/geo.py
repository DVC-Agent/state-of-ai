"""Search and AI-assistant layer for the report (Dec 1, 2026). Run after cuts.py:

    python3 _d-build/cuts.py && python3 _d-build/geo.py

Writes three files next to index.html:
  key-figures.html  a text-first page: one question, one figure, what it counts and its date
  llms.txt          the same facts as plain text for AI assistants
  sitemap.xml       the pages search engines should index, with the edition date

Nothing here states a figure of its own. Every entry lists fragments that must be present in the built
report (`must`); if the report changes and a fragment is gone, this script fails instead of publishing
a figure the report no longer carries. The edition date comes from cuts_ops.py and must equal the cover line.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://state-of-ai.dvc.ai/'
ORG = 'https://dvc.ai/#organization'

ops = (Path(__file__).parent / 'cuts_ops.py').read_text(encoding='utf-8')
UPDATED = re.search(r"^GEO_UPDATED = '([^']+)'", ops, re.M).group(1)
UPDATED_TEXT = re.search(r"^GEO_UPDATED_TEXT = '([^']+)'", ops, re.M).group(1)
SHARE_IMAGE = SITE + re.search(r"^GEO_SHARE_IMAGE = '([^']+)'", ops, re.M).group(1)
report = (ROOT / 'index.html').read_text(encoding='utf-8')
assert f'figures updated {UPDATED_TEXT}' in (ROOT / 'design-d.js').read_text(encoding='utf-8'), 'the cover date differs from GEO_UPDATED_TEXT'
assert f'"dateModified": "{UPDATED}"' in report, 'index.html was not rebuilt after the date changed: run cuts.py first'


def norm(t):
    return re.sub(r'\s+', ' ', html.unescape(t)).strip()


# The report as a reader's text plus its notes kept in attributes (the layer notes live in data-lens-titles).
# The <head> is left out, so a figure written into the description or the structured data cannot vouch for itself.
_body = report[report.index('</head>'):]
HAY = norm(_body) + ' ' + norm(re.sub(r'<[^>]+>', ' ', _body))

chapters = re.findall(r'<article class="visual-chapter" data-chapter="(\d+)" id="([^"]+)">', report)
chapter_names = [norm(re.sub(r'<[^>]+>', '', x)) for x in re.findall(r'<div class="chapter-divider[^"]*"[^>]*>.*?<h2[^>]*>(.*?)</h2>', report, re.S)]
assert len(chapters) == len(chapter_names) == 7
CHAPTER = {cid: (int(n), name) for (n, cid), name in zip(chapters, chapter_names)}

# The revenue ranking is read from the report's own grid, so it cannot drift from it.
rank = []
for cell in re.findall(r'<div class="d-thesis-cell d-rank-cell"[^>]*>(.*?)</div>', report, re.S):
    who = norm(re.sub(r'<[^>]+>', '', re.search(r'<strong class="d-thesis-who">(.*?)</strong>', cell, re.S).group(1)))
    fig = norm(re.sub(r'<[^>]+>', '', re.search(r'<span class="d-thesis-fig[^"]*">(.*?)</span>', cell, re.S).group(1)))
    rank.append((who, fig, 'badge-dvc' in cell))
assert len(rank) == 12, len(rank)
DVC_BADGE = ' <span class="badge badge-dvc badge-sm">DVC</span>'
rank_html = '<ol class="kf-rank">' + ''.join(
    '<li><span>' + html.escape(w) + (DVC_BADGE if d else '') + '</span><strong>' + html.escape(f) + '</strong></li>' for w, f, d in rank) + '</ol>'
rank_text = '; '.join(f'{w} {f}' + (' (DVC portfolio company)' if d else '') for w, f, d in rank)

# id, question, figure, answer (plain text; `extra` is optional HTML shown after it), basis note, chapter, must-have fragments
ENTRIES = [
    dict(id='ai-spending', q='How much do users pay for AI in 2026?', fig='$160B+ a year',
         a='Users pay $160B+ a year for AI: about $57B for applications, ChatGPT and Claude included, and about $110B to the model labs '
           'for API and enterprise use, less about $7B that the apps pass on to the labs as API fees.',
         basis='DVC count, annualized, autumn 2026.', ch='sec-stack',
         must=['Users pay $160B+ a year for AI', 'about $57B for applications', 'about $110B to the model labs', 'less about $7B that the apps pass on to the labs as API fees']),
    dict(id='ai-applications', q='How big is the AI application market?', fig='~$57B a year',
         a='Users pay AI applications about $57B a year. The labs’ own apps are about $40B: ChatGPT consumer about $25B and Claude '
           'subscriptions $14–17B. AI-native apps are about $13B (Cursor ~$4.6B; Higgsfield, Cognition and Perplexity about $1B each; 15 more), '
           'and incumbents’ disclosed AI revenue is about $3.4B.',
         basis='DVC count of what users pay for AI applications, annualized, autumn 2026. The split of lab revenue between apps and API is '
               'an estimate. A floor: Microsoft 365 Copilot, Gemini apps, Midjourney and other undisclosed revenue are not counted.', ch='sec-stack',
         must=['"~$57B"', 'DVC count of what users pay for AI applications, annualized, autumn 2026', 'The labs’ own apps, about $40B',
               'ChatGPT consumer about $25B', 'Claude subscriptions $14–17B', 'AI-native apps, about $13B',
               'Cursor ~$4.6B; Higgsfield, Cognition and Perplexity about $1B each; 15 more', 'incumbents’ disclosed AI revenue, about $3.4B',
               'The split of lab revenue between apps and API is an estimate', 'A floor: Microsoft 365 Copilot, Gemini apps, Midjourney and other undisclosed revenue are not counted']),
    dict(id='model-labs', q='How much revenue do the AI model labs make?', fig='~$110B a year',
         a='The model labs earn about $110B a year outside their own apps, from API and enterprise sales. Anthropic: $64–67B, its $81B '
           'run-rate at Oct 31 less $14–17B of Claude subscriptions. OpenAI: about $45B, ~$70B at the end of September with partner sales '
           'included, less about $25B of ChatGPT consumer revenue.',
         basis='DVC count, annualized, autumn 2026. A floor: Google, xAI, Mistral, Cohere and open-model hosts do not disclose comparable revenue.',
         ch='sec-stack',
         must=['"~$110B"', 'DVC count of the model labs’ revenue outside their own apps, annualized, autumn 2026', 'Anthropic $64–67B',
               '$81B run-rate at Oct 31 less $14–17B of Claude subscriptions', 'OpenAI about $45B', '~$70B at the end of September with partner sales included',
               'less about $25B of ChatGPT consumer revenue', 'A floor: Google, xAI, Mistral, Cohere and open-model hosts do not disclose comparable revenue']),
    dict(id='revenue-ranking', q='Which AI application companies have the highest revenue?', fig=f'{rank[0][0]} {rank[0][1]}, {rank[1][0]} {rank[1][1]}',
         a='Top AI application companies by annualized revenue: ' + rank_text + '.', extra=rank_html, show_answer=False,
         basis='Company disclosures, filings and press reports, latest 2026 figures; DVC count. OpenAI’s figure includes partner sales, '
               'the way Anthropic counts.', basis_html=' DVC marks DVC portfolio companies.', ch='sec-stack',
         must=['Top AI application companies by annualized revenue', 'company disclosures, filings and press reports, latest 2026 figures; DVC count',
               'with partner sales included, the way Anthropic counts']),
    dict(id='data-centre-capex', q='How much is spent on AI data centers in 2026?', fig='$1.1T',
         a='Data-centre capex in 2026 is about $1.1T across all buyers. The top four spend about $730B: Amazon ~$220B, Alphabet $195–205B, '
           'Microsoft ~$170B, Meta $135–145B. Then Oracle ~$70B, xAI ~$68B, CoreWeave $37–39B, Nebius ~$27B and China ~$167B.',
         basis='DVC count of 2026 data-centre capex, all buyers. Top four: guidance midpoints after the Q3 calls, total capex, not only AI; '
               'Oracle is its fiscal year to May 2027; xAI is a DVC estimate. Not counted: private neoclouds such as Crusoe and Lambda, '
               'Gulf and other sovereign projects, data-centre developers, enterprises’ own data centres.', ch='sec-stack',
         must=['"$1.1T"', 'DVC count of 2026 data-centre capex, all buyers', 'The top four, about $730B: Amazon ~$220B, Alphabet $195–205B, Microsoft ~$170B, Meta $135–145B',
               'guidance midpoints after the Q3 calls; total capex, not only AI', 'Oracle ~$70B (fiscal year to May 2027', 'xAI ~$68B (DVC estimate from SpaceX filings)',
               'CoreWeave $37–39B', 'Nebius ~$27B', 'China ~$167B',
               'Not counted: private neoclouds such as Crusoe and Lambda, Gulf and other sovereign projects, data-centre developers, enterprises’ own data centres']),
    dict(id='ai-chips', q='How big is the AI chip market?', fig='$520B+ a year',
         a='AI data-centre chip revenue runs at $520B+ a year: NVIDIA Data Center ~$430B, Broadcom AI semiconductors ~$67B, AMD Instinct '
           'GPUs ~$15B, Marvell data centre ~$9B. NVIDIA is about 83%. NVIDIA’s GAAP gross margin was 74.8% in the quarter to Oct 25, 2026.',
         basis='DVC count of AI data-centre chip revenue, latest reported quarter × 4. AMD Instinct is an outside estimate: AMD reports only its '
               'Data Center segment. A floor: in-house chips and Chinese accelerators are mostly not counted.',
         ch='sec-stack',
         must=['"$520B+", "74.8%"', 'DVC count of AI data-centre chip revenue, latest reported quarter × 4', 'NVIDIA Data Center ~$430B',
               'Broadcom AI semiconductors ~$67B', 'AMD Instinct GPUs ~$15B (outside estimate; AMD reports only its $8.5B Data Center segment', 'Marvell data centre ~$9B', 'NVIDIA is about 83%',
               'NVIDIA GAAP gross margin in the quarter to Oct 25, 2026', 'in-house chips and Chinese accelerators are mostly not counted']),
    dict(id='data-centre-power', q='How much electricity do data centers use?', fig='485 TWh',
         a='Data centres used 485 TWh of electricity in 2025, with 950 TWh projected in 2030. The conditional offtake pipeline for small '
           'modular reactors stands at 45 GW, versus 25 GW at end-2024 (IEA 2026).',
         basis='2025 observed baseline; all data centers, not only AI. The SMR pipeline is not operating generation or final investment decisions.',
         ch='sec-stack',
         must=['485 TWh in 2025 → 950 TWh projected in 2030', '2025 observed baseline. All data centers, not only AI',
               'IEA 2026: 45 GW conditional SMR offtake pipeline, versus 25 GW at end-2024. Not operating generation or final investment decisions']),
    dict(id='ai-gross-margins', q='What does it cost an AI application to serve its users?', fig='30–60% of revenue',
         a='An AI app spends 30–60% of its revenue on inference. ICONIQ’s State of AI (July 2026) projects a 53% average gross margin for '
           'AI products; Lovable targets 65%; coding agents such as Cursor spend 90% or more.',
         basis='DVC estimate of the share of an AI app’s revenue that goes to inference, 2026.', ch='sec-stack',
         must=['"30–60%"', 'DVC estimate of the share of an AI app’s revenue that goes to inference, 2026',
               'ICONIQ’s State of AI (July 2026) projects a 53% average gross margin for AI products; Lovable targets 65%; coding agents such as Cursor spend 90% or more']),
    dict(id='ai-lab-losses', q='Are the AI labs profitable?', fig='−$567M',
         a='Anthropic reported a GAAP operating loss of $567M in Q3 2026 on $16.96B of GAAP revenue. ChatGPT and Claude subscriptions '
           'bring about $40B a year, while Anthropic’s compute bill alone was $9.9B in Q3, more than twice its subscription revenue.',
         basis='Anthropic Q3 2026 GAAP operating loss, from the amended S-1 (Nov 10).', ch='sec-stack',
         must=['"−$567M"', 'Anthropic Q3 2026 GAAP operating loss, from the amended S-1 (Nov 10), on $16.96B of GAAP revenue',
               'ChatGPT and Claude subscriptions bring about $40B a year, while Anthropic’s compute bill alone was $9.9B in Q3, more than twice its subscription revenue']),
    dict(id='model-prices', q='How much do frontier AI models cost?', fig='$8 / $40',
         a='GPT-6.2 Astra and Claude Fable 5.2 list at $8 / $40 per 1M input / output tokens in November 2026.',
         basis='A list price, not a cost per finished task.', ch='sec-stack',
         must=['"$8 / $40"', 'GPT-6.2 Astra and Claude Fable 5.2 list price per 1M input / output tokens, November 2026. A list price, not a cost per finished task']),
    dict(id='business-adoption', q='How many businesses pay for AI?', fig='56.8%',
         a='56.8% of businesses in Ramp’s October sample pay for AI: 44.8% pay Anthropic and 40.6% OpenAI, with overlap.',
         basis='Ramp AI Index, October 2026 sample (November 11 release): share of businesses paying for any AI tool. Not a census of US companies.',
         ch='sec-stack',
         must=['56.8% of businesses in Ramp’s October sample pay for AI: 44.8% pay Anthropic and 40.6% OpenAI, with overlap',
               'Ramp AI Index, October 2026 sample (November 11 release): share of businesses paying for any AI tool. Not a census of US companies']),
    dict(id='chatgpt-share', q='Is ChatGPT losing share to Gemini and Claude?', fig='70% → 50%',
         a='ChatGPT’s share of AI prompts went from 70% to 50% between January and June 2026. Gemini’s share of prompts reached 30% by June, '
           'and Claude’s went from 2% to 11% in the first half.',
         basis='Comscore Q2 2026 AI Intelligence Report (Sep 22, 2026).', ch='sec-stack',
         must=['70% → 50% ChatGPT’s share of AI prompts, January to June 2026', '30% Gemini’s share of prompts by June',
               '2% → 11% Claude’s prompt share in the first half', 'Comscore Q2 2026 AI Intelligence Report (Sep 22, 2026)']),
    dict(id='humanoid-funding', q='How much funding goes into humanoid robots?', fig='$11.9B',
         a='Humanoid funding in 2026 reached $11.9B by Nov 23, versus $4.8B in all of 2025.',
         basis='Dealroom, Nov 23 2026.', ch='sec-physical',
         must=['$11.9B Humanoid funding in 2026 to Nov 23 vs $4.8B in all of 2025', 'Dealroom, Nov 23 2026']),
    dict(id='manufacturing-adoption', q='How many manufacturers use smart manufacturing?', fig='59%',
         a='Rockwell’s 2026 survey of 1,560 manufacturers in 17 countries finds 59% actively using smart manufacturing and 18% in pilots.',
         basis='Rockwell, 2026 survey.', ch='sec-physical',
         must=['Rockwell’s 2026 survey of 1,560 manufacturers in 17 countries finds 59% actively using smart manufacturing and 18% in pilots']),
]
# Topic pages (geo_topics.py): one question each, every row pinned to the report.
import sys
sys.path.insert(0, str(Path(__file__).parent))
from geo_topics import topics as _topics  # noqa: E402
TOPICS = _topics(UPDATED_TEXT)
TOPIC = {t['slug']: t for t in TOPICS}
assert len(TOPIC) == len(TOPICS)
_tmiss = []
for t in TOPICS:
    _tmiss += [(t['slug'], 'must', m) for m in t['must'] if m not in HAY]
    for sec in t['sections']:
        _tmiss += [(t['slug'], sec['h'], m) for m in sec.get('must', []) + sec.get('src_must', []) + sec.get('pins', []) if m not in HAY]
        for it in sec.get('items', []):
            name = it if isinstance(it, str) else it[0]
            if not any(name in pn for pn in sec['pins']):
                _tmiss.append((t['slug'], sec['h'], 'item not in its pin: ' + name))
        for r in sec.get('rows', []):
            _tmiss += [(t['slug'], sec['h'], pn) for pn in r['pins'] if pn not in HAY]
            for k in r['check']:
                c = r['cells'][k]
                if c and not any(c in pn for pn in r['pins']):
                    _tmiss.append((t['slug'], sec['h'], 'cell not in its pin: ' + c))
            if r['link']:
                assert r['link'] in TOPIC, r['link']
assert not _tmiss, 'topic pages: the report no longer carries: ' + json.dumps(_tmiss, ensure_ascii=False, indent=1)
# The report stays whole: it never links to the topic pages (they are reached from key figures, the sitemap and llms.txt).
for t in TOPICS:
    assert f'{t["slug"]}.html' not in report, f'index.html links to {t["slug"]}.html; topic pages must not be linked from the report'
KF_TOPIC = {'ai-spending': 'ai-stack-economics', 'ai-applications': 'ai-application-revenue', 'model-labs': 'ai-model-lab-revenue',
            'revenue-ranking': 'ai-application-revenue', 'data-centre-capex': 'ai-data-center-capex', 'ai-chips': 'ai-chip-market',
            'data-centre-power': 'ai-data-center-energy', 'ai-gross-margins': 'ai-application-revenue', 'ai-lab-losses': 'ai-model-lab-revenue',
            'model-prices': 'ai-model-lab-revenue', 'business-adoption': 'ai-application-revenue', 'chatgpt-share': 'ai-application-revenue',
            'humanoid-funding': 'robotaxis-and-humanoid-robots', 'manufacturing-adoption': 'robotaxis-and-humanoid-robots'}

missing = [(e['id'], m) for e in ENTRIES for m in e['must'] if m not in HAY]
assert not missing, 'the report no longer carries: ' + json.dumps(missing, ensure_ascii=False, indent=1)
assert len({e['id'] for e in ENTRIES}) == len(ENTRIES)
assert set(KF_TOPIC) == {e['id'] for e in ENTRIES} and set(KF_TOPIC.values()) <= set(TOPIC)

# The Apply bar and the subscribe line are the report's own components, copied as built.
_apply_src = re.search(r'<a class="d-apply-inline" data-placement="after-services".*?</a>', report, re.S).group(0)


def apply_for(placement):
    return _apply_src.replace('data-placement="after-services"', f'data-placement="{placement}"').replace('utm_medium=report-after-services', f'utm_medium=report-{placement}')


apply_bar = apply_for('key-figures')
i = report.index('<div class="d-subscribe d-subscribe--inline" data-placement="after-ai-stack">')
depth, j = 0, i
for t in re.finditer(r'<(/?)div(?=[\s>])[^>]*>', report[i:]):
    depth += -1 if t.group(1) else 1
    if depth == 0:
        j = i + t.end()
        break
_subscribe_src = report[i:j]


def subscribe_for(placement):
    return _subscribe_src.replace('after-ai-stack', placement)


subscribe = subscribe_for('key-figures')
css_v = re.search(r'design-d\.css\?v=([a-z0-9]+)', report).group(1)
analytics_v = re.search(r'analytics\.js\?v=([a-z0-9]+)', report).group(1)
subscribe_v = re.search(r'subscribe\.js\?v=([a-z0-9]+)', report).group(1)

CSS_BASE = '''html.design-d body { margin: 0; }
.kf { max-width: 1440px; margin: 0 auto; padding: 56px 40px 96px; box-sizing: border-box; }
.kf a { color: var(--d-blue); text-underline-offset: 3px; }
.kf-back { font: 500 16px/24px var(--d-font); }
.kf-date { font: 500 14px/20px var(--d-font); color: var(--d-text2); margin: 72px 0 0; }
.kf h1 { font: 400 80px/84px var(--d-font); letter-spacing: -.02em; margin: 24px 0; }
.kf-lead { font: 400 24px/32px var(--d-font); max-width: 900px; margin: 0 0 56px; }
.kf-list { border-top: 1px solid var(--d-navy); }
.kf-item { display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); gap: 16px 40px; padding: 32px 0; border-bottom: 1px solid var(--d-line); scroll-margin-top: 24px; }
.kf-item h2 { font: 500 24px/30px var(--d-font); margin: 0; }
.kf-fig { font: 400 56px/60px var(--d-font); letter-spacing: -.02em; margin: 0 0 12px; }
.kf-a { font: 400 18px/28px var(--d-font); margin: 0; max-width: 760px; }
.kf-note { font: 400 14px/20px var(--d-font); color: var(--d-text2); margin: 12px 0 0; max-width: 760px; }
.kf-rank { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 40px; max-width: 760px; counter-reset: r; }
.kf-rank li { display: flex; justify-content: space-between; gap: 16px; align-items: baseline; padding: 8px 0; border-bottom: 1px solid var(--d-line); font: 400 18px/28px var(--d-font); counter-increment: r; }
.kf-rank li > span::before { content: counter(r, decimal-leading-zero); color: var(--d-text2); font-size: 14px; margin-right: 12px; }
.kf-rank strong { font-weight: 500; white-space: nowrap; }
.kf-rank .badge-dvc { margin-left: 8px; vertical-align: 2px; }
.kf-more { margin: 72px 0 0; }
.kf-more h2 { font: 500 24px/30px var(--d-font); margin: 0 0 16px; }
.kf-chapters { margin: 0; padding: 0; list-style: none; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 0 40px; border-top: 1px solid var(--d-navy); }
.kf-chapters li { padding: 12px 0; border-bottom: 1px solid var(--d-line); font: 400 18px/28px var(--d-font); }
.kf-chapters span { color: var(--d-text2); font-size: 14px; margin-right: 12px; }
.kf-cite { font: 400 14px/20px var(--d-font); color: var(--d-text2); margin: 40px 0 0; max-width: 900px; }
.kf .d-subscribe { margin-top: 56px; }
.kf .d-apply-inline { margin-top: 56px; }
.kf-topics { margin: 0; padding: 0; list-style: none; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 40px; border-top: 1px solid var(--d-navy); }
.kf-topics li { padding: 12px 0; border-bottom: 1px solid var(--d-line); font: 400 18px/28px var(--d-font); }
.kt-hero { display: flex; flex-wrap: wrap; align-items: baseline; gap: 8px 24px; margin: 0 0 24px; }
.kt-hero .kf-fig { margin: 0; font-size: 80px; line-height: 84px; }
.kt-fig-label { font: 400 18px/28px var(--d-font); color: var(--d-text2); margin: 0; }
.kt-block { margin: 64px 0 0; }
.kt-block > h2 { font: 500 32px/40px var(--d-font); margin: 0 0 20px; }
.kt-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; border-top: 1px solid var(--d-navy); }
.kt-table { width: 100%; border-collapse: collapse; font: 400 17px/26px var(--d-font); }
.kt-table th { text-align: left; font: 500 14px/20px var(--d-font); color: var(--d-text2); padding: 12px 24px 12px 0; border-bottom: 1px solid var(--d-line); white-space: nowrap; }
.kt-table td { padding: 12px 24px 12px 0; border-bottom: 1px solid var(--d-line); vertical-align: top; }
.kt-table td:first-child { font-weight: 500; }
.kt-table td.kt-num { font-weight: 500; white-space: nowrap; font-variant-numeric: tabular-nums; }
.kt-table td.kt-wrap-num { font-weight: 500; font-variant-numeric: tabular-nums; }
.kt-table .badge-dvc { margin-left: 8px; vertical-align: 2px; }
.kt-wrap.kt-2 { max-width: 900px; }
.kt-wrap.kt-wide .kt-table { min-width: 760px; }
.kt-items { margin: 0; padding: 0; list-style: none; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 40px; border-top: 1px solid var(--d-navy); }
.kt-items li { padding: 12px 0; border-bottom: 1px solid var(--d-line); font: 400 18px/28px var(--d-font); }
.kt-items .badge-dvc { margin-left: 8px; vertical-align: 2px; }
.kt-sources { margin: 56px 0 0; font: 400 14px/20px var(--d-font); color: var(--d-text2); }
.kt-sources summary { cursor: pointer; font: 500 16px/24px var(--d-font); color: var(--d-navy); }
.kt-sources ul { margin: 12px 0 0; padding-left: 20px; max-width: 900px; }
.kt-sources li { margin: 4px 0; }
@media (max-width: 800px) {
  .kt-hero .kf-fig { font-size: 52px; line-height: 56px; }
  .kt-block { margin-top: 48px; }
  .kt-block > h2 { font-size: 24px; line-height: 30px; }
  .kt-table { font-size: 16px; line-height: 24px; }
  .kf-topics, .kt-items { grid-template-columns: minmax(0, 1fr); }
  .kf { padding: 32px 16px 64px; }
  .kf-date { margin-top: 40px; }
  .kf h1 { font-size: 44px; line-height: 48px; }
  .kf-lead { font-size: 20px; line-height: 28px; margin-bottom: 40px; }
  .kf-item { grid-template-columns: minmax(0, 1fr); padding: 24px 0; }
  .kf-fig { font-size: 40px; line-height: 44px; }
  .kf-rank, .kf-chapters { grid-template-columns: minmax(0, 1fr); }
}
'''

TITLE = 'AI market in numbers, November 2026: key figures from State of AI | DVC'
DESC = (f'The AI economy in {len(ENTRIES)} figures from State of AI by Davidovs Venture Collective (DVC), updated {UPDATED_TEXT}: '
        'what users pay for AI, application and model-lab revenue, data-centre capex, chips, power, margins and adoption.')
PAGE = SITE + 'key-figures.html'
ld = {'@context': 'https://schema.org', '@graph': [
    {'@type': 'Organization', '@id': ORG, 'name': 'Davidovs Venture Collective', 'alternateName': 'DVC', 'url': 'https://dvc.ai/'},
    {'@type': 'FAQPage', '@id': PAGE, 'url': PAGE, 'name': TITLE, 'description': DESC, 'inLanguage': 'en', 'dateModified': UPDATED,
     'isPartOf': {'@id': SITE + '#website'}, 'about': {'@id': SITE + '#report'}, 'publisher': {'@id': ORG},
     'mainEntity': [{'@type': 'Question', 'name': e['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': f"{e['a']} {e['basis']}"}} for e in ENTRIES]},
]}


def item(e):
    n, name = CHAPTER[e['ch']]
    body = (f'<p class="kf-a">{html.escape(e["a"])}</p>' if e.get('show_answer', True) else '') + e.get('extra', '')
    return (f'<section class="kf-item" id="{e["id"]}">\n<h2>{html.escape(e["q"])}</h2>\n<div>\n<p class="kf-fig tabnum">{html.escape(e["fig"])}</p>\n'
            f'{body}\n<p class="kf-note">{html.escape(e["basis"] + e.get("basis_html", ""))} In the report: <a href="./#{e["ch"]}">chapter {n}, {html.escape(name)}</a>. '
            f'In depth: <a href="{KF_TOPIC[e["id"]]}.html">{html.escape(TOPIC[KF_TOPIC[e["id"]]]["h1"])}</a></p>\n</div>\n</section>\n')


ld_json = json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')
items_html = ''.join(item(e) for e in ENTRIES)
topics_html = ''.join(f'<li><a href="{t["slug"]}.html">{html.escape(t["h1"])}</a></li>' for t in TOPICS)
chapters_html = ''.join(f'<li><span>{n:02d}</span><a href="./#{cid}">{html.escape(name)}</a></li>' for cid, (n, name) in CHAPTER.items())
page = f'''<!DOCTYPE html>
<html class="design-d" lang="en">
<head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1.0" name="viewport"/>
<title>{TITLE}</title>
<meta content="{DESC}" name="description"/>
<link href="{PAGE}" rel="canonical"/>
<meta content="Davidovs Venture Collective (DVC)" name="author"/>
<meta content="article" property="og:type"/>
<meta content="DVC State of AI" property="og:site_name"/>
<meta content="{TITLE}" property="og:title"/>
<meta content="{DESC}" property="og:description"/>
<meta content="{PAGE}" property="og:url"/>
<meta content="{SHARE_IMAGE}" property="og:image"/>
<meta content="1200" property="og:image:width"/>
<meta content="630" property="og:image:height"/>
<meta content="{UPDATED}" property="article:modified_time"/>
<meta content="summary_large_image" name="twitter:card"/>
<link href="favicon.svg" rel="icon" type="image/svg+xml"/>
<link href="favicon.ico" rel="icon" type="image/x-icon"/>
<link href="apple-touch-icon.png" rel="apple-touch-icon"/>
<link href="brand.css?v=20261119-visual" rel="stylesheet"/>
<link href="design-d.css?v={css_v}" rel="stylesheet"/>
<style>
{CSS_BASE}</style>
<script type="application/ld+json">{ld_json}</script>
<script src="analytics.js?v={analytics_v}"></script>
<script defer src="subscribe.js?v={subscribe_v}"></script>
</head>
<body>
<main class="kf">
<a class="kf-back" href="./">← Full report</a>
<p class="kf-date">Latest edition · figures updated {UPDATED_TEXT}</p>
<h1>State of AI in numbers</h1>
<p class="kf-lead">{len(ENTRIES)} questions about the AI economy, each answered with a figure from DVC’s State of AI report: what the figure counts, where it comes from and its date.</p>
<div class="kf-list">
{items_html}</div>
{apply_bar}
<section class="kf-more">
<h2>Topics in depth</h2>
<ul class="kf-topics">
{topics_html}
</ul>
</section>
<section class="kf-more">
<h2>The full report, chapter by chapter</h2>
<ol class="kf-chapters">
{chapters_html}
</ol>
</section>
{subscribe}
<p class="kf-cite">Published by Davidovs Venture Collective (DVC). Each chapter of the report lists its sources. Cite as: DVC, State of AI, November 2026, <span style="white-space:nowrap">state-of-ai.dvc.ai</span>. <a href="whats-new.html">What changed in this edition</a> · <a href="slides.html">20-minute slideshow</a></p>
</main>
</body>
</html>
'''
(ROOT / 'key-figures.html').write_text(page, encoding='utf-8')

def cell_html(c, k, row, fig_col):
    if k == 0 and fig_col != 0:
        label = html.escape(c)
        if row['link']:
            label = f'<a href="{row["link"]}.html">{label}</a>'
        return f'<td>{label}{DVC_BADGE if row["dvc"] else ""}</td>'
    # The figure column is set in the figure weight; nowrap only when short, so long figures still wrap on a phone.
    cls = (' class="kt-num"' if len(c) <= 14 else ' class="kt-wrap-num"') if k == fig_col else ''
    return f'<td{cls}>{html.escape(c)}</td>'


def section_html(sec):
    out = f'<section class="kt-block">\n<h2>{html.escape(sec["h"])}</h2>\n'
    if sec.get('rank'):
        out += ('<div class="kt-wrap"><table class="kt-table"><thead><tr><th>#</th><th>Company</th><th>Annualized revenue</th></tr></thead><tbody>'
                + ''.join(f'<tr><td>{k:02d}</td><td>{html.escape(w)}{DVC_BADGE if d else ""}</td><td class="kt-num">{html.escape(f)}</td></tr>'
                          for k, (w, f, d) in enumerate(rank, 1)) + '</tbody></table></div>\n')
    elif 'items' in sec:
        out += '<ul class="kt-items">' + ''.join(
            f'<li>{html.escape(it)}</li>' if isinstance(it, str) else f'<li>{html.escape(it[0])}{DVC_BADGE if it[1] else ""}</li>' for it in sec['items']) + '</ul>\n'
    else:
        size = ' kt-2' if len(sec['cols']) == 2 else (' kt-wide' if len(sec['cols']) >= 4 else '')
        out += (f'<div class="kt-wrap{size}"><table class="kt-table"><thead><tr>' + ''.join(f'<th>{html.escape(c)}</th>' for c in sec['cols']) + '</tr></thead><tbody>'
                + ''.join('<tr>' + ''.join(cell_html(c, k, r, sec.get('fig_col', 1)) for k, c in enumerate(r['cells'])) + '</tr>' for r in sec['rows']) + '</tbody></table></div>\n')
    if sec.get('note'):
        out += f'<p class="kf-note">{html.escape(sec["note"])}</p>\n'
    return out + '</section>\n'


def topic_page(t):
    url = f'{SITE}{t["slug"]}.html'
    n, name = CHAPTER[t['ch']]
    tld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Organization', '@id': ORG, 'name': 'Davidovs Venture Collective', 'alternateName': 'DVC', 'url': 'https://dvc.ai/'},
        {'@type': 'Article', '@id': url, 'url': url, 'mainEntityOfPage': url, 'headline': t['h1'], 'name': t['title'], 'description': t['desc'],
         'inLanguage': 'en', 'dateModified': UPDATED, 'image': SHARE_IMAGE, 'author': {'@id': ORG}, 'publisher': {'@id': ORG},
         'isPartOf': {'@id': SITE + '#website'}, 'isBasedOn': {'@id': SITE + '#report'}, 'isAccessibleForFree': True},
    ]}
    sources = [sec['src'] for sec in t['sections'] if sec.get('src')]
    sources_html = ''.join(f'<li>{html.escape(x)}</li>' for x in sources) + (
        f'<li>Every figure on this page is from <a href="./#{t["ch"]}">chapter {n}, {html.escape(name)}</a> of the report, which lists its sources.</li>')
    related = ''.join(f'<li><a href="{o["slug"]}.html">{html.escape(o["h1"])}</a></li>' for o in TOPICS if o is not t)
    related += '<li><a href="key-figures.html">State of AI in numbers: 14 key figures</a></li>'
    head_tags = (f'<title>{t["title"]}</title>\n<meta content="{html.escape(t["desc"])}" name="description"/>\n<link href="{url}" rel="canonical"/>\n'
                 '<meta content="Davidovs Venture Collective (DVC)" name="author"/>\n<meta content="article" property="og:type"/>\n'
                 '<meta content="DVC State of AI" property="og:site_name"/>\n'
                 f'<meta content="{html.escape(t["title"])}" property="og:title"/>\n<meta content="{html.escape(t["desc"])}" property="og:description"/>\n'
                 f'<meta content="{url}" property="og:url"/>\n<meta content="{SHARE_IMAGE}" property="og:image"/>\n'
                 '<meta content="1200" property="og:image:width"/>\n<meta content="630" property="og:image:height"/>\n'
                 f'<meta content="{UPDATED}" property="article:modified_time"/>\n<meta content="summary_large_image" name="twitter:card"/>\n')
    return f'''<!DOCTYPE html>
<html class="design-d" lang="en">
<head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1.0" name="viewport"/>
{head_tags}<link href="favicon.svg" rel="icon" type="image/svg+xml"/>
<link href="favicon.ico" rel="icon" type="image/x-icon"/>
<link href="apple-touch-icon.png" rel="apple-touch-icon"/>
<link href="brand.css?v=20261119-visual" rel="stylesheet"/>
<link href="design-d.css?v={css_v}" rel="stylesheet"/>
<style>
{CSS_BASE}</style>
<script type="application/ld+json">{json.dumps(tld, ensure_ascii=False).replace('</', '<\\/')}</script>
<script src="analytics.js?v={analytics_v}"></script>
<script defer src="subscribe.js?v={subscribe_v}"></script>
</head>
<body>
<main class="kf">
<a class="kf-back" href="./">← Full report</a>
<p class="kf-date">Latest edition · figures updated {UPDATED_TEXT}</p>
<h1>{html.escape(t["h1"])}</h1>
<div class="kt-hero"><p class="kf-fig tabnum">{html.escape(t["fig"])}</p><p class="kt-fig-label">{html.escape(t["fig_label"])}</p></div>
<p class="kf-lead">{html.escape(t["lead"])}</p>
{''.join(section_html(sec) for sec in t["sections"])}{apply_for("topic-" + t["slug"])}
<section class="kf-more">
<h2>More from State of AI</h2>
<ul class="kf-topics">
{related}
</ul>
</section>
{subscribe_for("topic-" + t["slug"])}
<details class="kt-sources"><summary>Sources</summary><ul>{sources_html}</ul></details>
<p class="kf-cite">Published by Davidovs Venture Collective (DVC). Cite as: DVC, State of AI, November 2026, <span style="white-space:nowrap">state-of-ai.dvc.ai</span>. <a href="./">Read the full report</a></p>
</main>
</body>
</html>
'''


for t in TOPICS:
    (ROOT / f'{t["slug"]}.html').write_text(topic_page(t), encoding='utf-8')

# slides.html and whats-new.html carry hand-written head tags (see README). A rebuild by the deck builders drops them
# silently, so the build stops here until they are put back.
for f in ('slides.html', 'whats-new.html'):
    t = (ROOT / f).read_text(encoding='utf-8')
    for need in (f'<link href="{SITE}{f}" rel="canonical"/>', f'analytics.js?v={analytics_v}', f'<meta content="{SHARE_IMAGE}" property="og:image"/>', UPDATED_TEXT):
        assert need in t, f'{f} lost its hand-written head tags ({need}); restore them as described in README'

llms = f'''# State of AI by Davidovs Venture Collective (DVC)

> An interactive report on the economics of the AI industry: who earns what across the five layers of the AI stack (applications, foundation models, cloud and infrastructure, silicon, energy), plus AI agents, business models, services, healthcare, robotics and investing. Figures updated {UPDATED_TEXT}.

Publisher: Davidovs Venture Collective (DVC), a venture capital firm that invests across the AI stack, https://dvc.ai/
Cite as: DVC, State of AI, November 2026, {SITE}

## Pages

- [Full report]({SITE}): seven chapters, updated {UPDATED_TEXT}
- [Key figures]({PAGE}): {len(ENTRIES)} questions, each with a figure, what it counts and its date
- [What changed in this edition]({SITE}whats-new.html)
- [Slideshow]({SITE}slides.html): the report in 19 slides, about 20 minutes

## Topic pages

''' + ''.join(f'- [{t["h1"]}]({SITE}{t["slug"]}.html): {t["fig"]}, {t["fig_label"]}\n' for t in TOPICS) + f'''
## Chapters

''' + ''.join(f'- [{name}]({SITE}#{cid})\n' for cid, (n, name) in CHAPTER.items()) + f'''
## Key figures as of {UPDATED_TEXT}

''' + ''.join(f'- {e["q"]} {e["a"]} {e["basis"]}\n' for e in ENTRIES)
(ROOT / 'llms.txt').write_text(llms, encoding='utf-8')

urls = ['', 'key-figures.html'] + [f'{t["slug"]}.html' for t in TOPICS] + ['whats-new.html', 'slides.html']
(ROOT / 'sitemap.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{UPDATED}</lastmod></url>\n' for u in urls) + '</urlset>\n', encoding='utf-8')
_tpins = sum(len(t['must']) + sum(len(sec.get('must', [])) + len(sec.get('src_must', [])) + len(sec.get('pins', [])) + sum(len(r['pins']) for r in sec.get('rows', [])) for sec in t['sections']) for t in TOPICS)
print(f'key-figures.html: {len(ENTRIES)} entries, {sum(len(e["must"]) for e in ENTRIES)} fragments checked against the report; '
      f'{len(TOPICS)} topic pages, {_tpins} fragments checked; llms.txt and sitemap.xml written ({UPDATED})')
