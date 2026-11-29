# Operations for cuts.py (exec'd in its namespace: s, log, once, element_end, remove, replace, fold, norm ...).

def enc(text, tag='div', level=1):
    """Start index of the level-th enclosing <tag> element around a unique text."""
    idx = once(text)
    starts = [m.start() for m in re.finditer(r'<' + tag + r'(?=[\s>])', s[:idx])]
    found = 0
    for st in reversed(starts):
        if element_end(s, st) > idx:
            found += 1
            if found == level:
                return st
    raise AssertionError(f'no enclosing <{tag}> level {level} for {text[:60]!r}')


def cut_range(i, j, label):
    global s
    k = s.rfind('<!--', 0, i)
    if k >= 0 and s.find('-->', k) + 3 <= i and s[s.find('-->', k) + 3:i].strip() == '':
        i = k
    s = s[:i] + s[j:]
    log.append(f'removed: {label}')


def drop(text, label, tag='div', level=1):
    i = enc(text, tag, level)
    cut_range(i, element_end(s, i), label)


def wrap(i, j, summary, label):
    global s
    s = s[:i] + f'<details class="d-fold"><summary>{summary}</summary><div class="d-fold-body">' + s[i:j] + '</div></details>' + s[j:]
    log.append(f'folded: {label}')


# ============ G1 · move the unique facts out of the "Latest evidence" boxes, then remove all 13 boxes ============
# Ramp paid adoption (sec-2 box) -> the behaviour-layer callout in the same section.
replace('desktop conversations in March 2026, up <strong class="tabnum">55%</strong> year over year — but the scarce asset is the default workflow and the context that accumulates inside it, not the model behind the surface.',
        'desktop conversations in March 2026, up <strong class="tabnum">55%</strong> year over year. Paid adoption keeps widening: in Ramp’s October sample <strong class="tabnum">56.8%</strong> of businesses pay for AI, <strong class="tabnum">44.8%</strong> pay Anthropic and <strong class="tabnum">40.6%</strong> OpenAI, with overlap (<a href="https://ramp.com/data/ai-index-oct-2026" rel="noopener" target="_blank">Ramp AI Index</a>, Nov 11).',
        'G1+G4 · Ramp adoption into the behaviour-layer callout; thesis restatement dropped')
# MCP July 28 specification (sec-5 box) -> the MCP protocol card.
replace('<p class="aa-proto-desc">"The REST of AI" — how agents access external tools and data.',
        '<p class="aa-proto-desc">"The REST of AI" — how agents access external tools and data. The July 28 specification added a stateless core and authorization hardening.',
        'G1 · MCP spec into the MCP card')
# Rockwell survey (industrial box) -> the industrial explorer intro.
replace('<p>A historical 2025 industrial spending model.',
        '<p>Rockwell’s 2026 survey of 1,560 manufacturers in 17 countries finds <strong class="tabnum">59%</strong> actively using smart manufacturing and <strong class="tabnum">18%</strong> in pilots. A historical 2025 industrial spending model.',
        'G1 · Rockwell survey into the industrial intro')
# Q3 venture share (sec-12 box) -> the Pareto paragraph, which also labels the two periods.
replace('AI captured roughly <strong style="color:#E8E9ED">61%</strong> of all global VC in 2025.',
        'AI captured roughly <strong style="color:#E8E9ED">61%</strong> of all global VC in 2025, and 64% in Q3 2026 ($102B of $159B, Crunchbase).',
        'G1 · Q3 venture share into the multiples block; periods labelled')
n0 = s.count('<details class="evidence-update">')
while '<details class="evidence-update">' in s:
    i = s.index('<details class="evidence-update">')
    s = s[:i] + s[element_end(s, i):]
log.append(f'G1 · removed {n0} "Latest evidence" boxes')


# ============ G3 · a "Context and qualifications" block no longer repeats the sentence above it ============
def strip_prefix(body, lead):
    def nn(t):
        return re.sub(r'\s+([.,;:!?])', r'\1', re.sub(r'\s+', ' ', t)).strip()
    target = nn(norm(lead))
    if not nn(norm(body)).startswith(target):
        return None
    res, acc, done = [], '', False
    for m in re.finditer(r'<[^>]+>|[^<]+', body):
        tok = m.group(0)
        if done or tok.startswith('<'):
            res.append(tok)
            continue
        raw = html.unescape(tok)
        k = 0
        while k < len(raw) and len(nn(acc)) < len(target):
            acc += raw[k]
            k += 1
        if len(nn(acc)) >= len(target):
            done = True
            rest = raw[k:]
            res.append(html.escape(rest.lstrip(), quote=False) if rest.strip() else '')
    out = ''.join(res)
    for _ in range(3):
        out = re.sub(r'<(strong|em|span|b|i)\b[^>]*>\s*</\1>', '', out)
    return out


OPEN = '<details class="copy-detail"><summary>Context and qualifications</summary>'
pos, deduped, emptied = 0, 0, 0
while True:
    i = s.find(OPEN, pos)
    if i < 0:
        break
    j = element_end(s, i)
    head_end = i
    m = re.search(r'</(p|h3|h4|div)>\s*$', s[:head_end])
    if not m:
        pos = j
        continue
    tag = m.group(1)
    li = s.rfind('<' + tag, 0, m.start())
    lead_html = s[li:m.end()]
    body = s[i + len(OPEN):j - len('</details>')]
    new_body = strip_prefix(body, lead_html)
    if new_body is None:
        pos = j
        continue
    # the visible lead often carries a stray space before its full stop
    fixed_lead = re.sub(r'(\S) (\.)(?=\s*</)', r'\1\2', lead_html)
    if norm(new_body) == '':
        s = s[:li] + fixed_lead + s[j:]
        emptied += 1
        pos = li + len(fixed_lead)
    else:
        new_body = re.sub(r'^(\s*<p\b[^>]*>)\s*', r'\1', new_body)
        block = OPEN + new_body + '</details>'
        s = s[:li] + fixed_lead + block + s[j:]
        deduped += 1
        pos = li + len(fixed_lead) + len(block)
log.append(f'G3 · {deduped} blocks no longer repeat their lead; {emptied} empty blocks removed')


# ============ G2 · the fact-check trail leaves the text and becomes one method note at the end ============
g2 = [
    (r'\s*We no longer print[^.]*\.', ''),
    (r'; we no longer print[^.)]*', ''),
    (r'\s*Star count at peak is not printed:[^.]*\.', ''),
    (r'\s*The “100%” figures we previously printed are vendor claims we could not verify and are not literally checkable\.', ''),
    (r'\s*Exact fundraising, valuation and portfolio-client figures previously printed here were removed after the linked report became unavailable and could not be independently reproduced\.', ''),
]
total = 0
for pat, rep in g2:
    s, n = re.subn(pat, rep, s)
    total += n
s = re.sub(r'<p\b[^>]*>\s*</p>', '', s)
log.append(f'G2 · removed {total} fact-check sentences from the text')
METHOD = ('<section class="d-method"><div class="container"><details class="d-fold"><summary>Method and corrections</summary><div class="d-fold-body">'
          '<p>Figures we could not trace to a primary source or a named publication were removed rather than estimated: a single token cost-decline percentage, '
          'China’s capacity-addition and spare-capacity figures, the US power-shortfall estimate for 2028, the Pentagon vendor list and impact levels, peak GitHub-star '
          'counts, vendor claims of 100% AI-written code, two developer-employment percentages, the details of a source-code leak, the deployment-JV fundraising figures, '
          'an AUM concentration statistic and a month-gap between open and closed models. Earlier editions mixed primary marks, secondary prices, fiscal periods and '
          'annualized pace; this edition compares like with like and labels each metric.</p></div></details></div></section>')
fi = once('<footer class="site-footer')
s = s[:fi] + METHOD + s[fi:]
log.append('G2 · added the "Method and corrections" note before the footer')


# ============ Chapter 1 · AI stack ============
# 1.9 · Revenue: the three split figures, the "fastest-growing" note and their source move into the Application layer header.
drop('flows to inference &amp; infra</span>', '1.9 · revenue split row', 'div', 2)
drop('The application layer is the fastest-growing segment of AI revenue.</p>', '1.9 · fastest-growing note', 'div', 1)
drop('Source: company disclosures, press reports, DVC analysis.', '1.9 · revenue split source (re-added under the pills)', 'p', 1)
i = enc('>Top AI application companies by annualized recurring revenue</p>', 'p')
s = s[:i] + ('<p class="d-lede">Top AI application companies by annualized recurring revenue. The application layer is the fastest-growing segment of AI revenue; in every past computing wave it is where most value accrued.</p>'
             '<div class="d-statrow anim-fade">'
             '<div><strong class="tabnum">~$35B</strong><span>flows to inference and infrastructure: 30–75% of app revenue is consumed by compute</span></div>'
             '<div><strong class="tabnum">~$5–8B</strong><span>pure application layer, excluding OpenAI, Anthropic, Suno, Runway and ElevenLabs</span></div>'
             '<div><strong class="tabnum">~$1.1B</strong><span>generative media: Suno, Runway and ElevenLabs</span></div></div>') + s[element_end(s, i):]
log.append('1.9 · Application layer header now carries the split figures')
i = enc('<strong style="color:#E8E9ED">API-heavy</strong>', 'p') if s.count('<strong style="color:#E8E9ED">API-heavy</strong>') == 1 else enc('API-heavy</strong>', 'p')
j = element_end(s, i)
s = s[:j] + '<p class="d-note">Source: company disclosures, press reports, DVC analysis. “Pure application layer” = companies with own distribution, excluding model providers and generative media.</p>' + s[j:]
log.append('1.9 · split source placed under the pills')

# 1.1 · the three prices appear once (the circles); the Cost Collapse block goes.
drop('>THE COST COLLAPSE</h3>', '1.1 · The Cost Collapse block', 'div', 1)
# G4 · the Model Wars close with their own takeaway instead of restating the distribution thesis.
replace('Base generation is commoditizing.</strong> Value migrates to orchestration, inference optimization, and proprietary data.',
        'Route each step to the cheapest model that completes it.</strong> Pay for premium execution only where it raises the success rate.',
        'G4 · Model Wars closing takeaway')

# 1.4 · Benchmarks-are-dead callout (the different-jobs block already makes the point).
drop('Benchmarks are dead.</strong>', '1.4 · Benchmarks are dead callout', 'div', 1)

# 1.2 · Neolabs fold into one block.
i = enc('TALENT EXODUS</span></h3>', 'h3') if 'TALENT EXODUS</span></h3>' in s else None
k = s.rfind('<!--', 0, i)
if s[s.find('-->', k) + 3:i].strip() == '':
    i = k
j = element_end(s, enc('Source: TechCrunch, Bloomberg, WSJ, Wired, Reuters, Inc. Magazine', 'span'))
wrap(i, j, 'The neolabs: eight labs, $13B+ raised, mostly pre-revenue', '1.2 · Neolabs')

# T9 · Sora 2 leaves the model list (OpenAI announced its shutdown on March 24, 2026).
i = enc('<span class="mf-pill-name">Sora 2</span>', 'span', 1)
cut_range(i, element_end(s, i), 'T9 · Sora 2 pill')

# 1.3 · Beyond text: one line per modality, the full wall on click.
pi = enc('Every modality now has its own model race.', 'p')
wi = element_end(s, pi)
wi = s.index('<div', wi)
wall = s[wi:element_end(s, wi)]
rows, n_models, n_code = [], 0, 0
for lab, inner in re.findall(r'<span[^>]*>([A-Z0-9][A-Z0-9 /]+)</span>\s*<div[^>]*>(.*?)</div>\s*</div>', wall, re.S):
    names = re.findall(r'class="mf-pill-name">([^<]+)<', inner)
    if names:
        more = f' + {len(names) - 3} more' if len(names) > 3 else ''
        label = lab.strip().title().replace("Tts", "TTS")
        if label == 'Code':
            label, n_code = 'Coding products', len(names)
        else:
            n_models += len(names)
        rows.append(f'<li><strong>{label}</strong><span>{html.escape(", ".join(names[:3]))}{more}</span></li>')
assert len(rows) >= 6, rows
src_i = enc('Source: Artificial Analysis, TTS-Arena2, VBench', 'span')
j = element_end(s, src_i)
total_models = len(re.findall(r'class="mf-pill-name"', wall))
s = (s[:wi] + '<ul class="d-modal-list anim-fade">' + ''.join(rows) + '</ul>'
     + f'<details class="d-fold"><summary>All {n_models} models across {len(rows) - 1} modalities, plus {n_code} coding products</summary><div class="d-fold-body">' + s[wi:j] + '</div></details>' + s[j:])
log.append(f'1.3 · Beyond text: {len(rows)} lines, {n_models} models + {n_code} coding products folded')

# 1.5 · Scaling laws, AI factory and inference power shift become three theses under the Training chart.
drop('THE FOUR SCALING LAWS OF AI</strong>', '1.5 · four scaling laws callout', 'div', 1)
drop('>THE AI FACTORY</h3>', '1.5 · AI factory block', 'div', 1)
drop('THE INFERENCE POWER SHIFT</h4>', '1.5 · inference power shift block', 'div', 1)
ci = enc('<canvas id="reasoningChart"', 'div')
j = element_end(s, ci) - len('</div>')
s = s[:j] + ('<ul class="d-theses">'
             '<li><strong>Scaling has four levers.</strong> Pre-training, post-training, test-time reasoning and agents all consume compute (Jensen Huang, Lex Fridman Podcast #494, Mar 2026).</li>'
             '<li><strong>Data centers are becoming AI factories.</strong> “Electrons go in, tokens come out”: capacity is now built for inference at scale (NVIDIA GTC 2025–2026).</li>'
             '<li><strong>Inference runs around the clock.</strong> Training clusters run in bursts; inference runs 24/7, so the shift redistributes power demand rather than reducing it (NVIDIA GTC 2026).</li>'
             '</ul>') + s[j:]
log.append('1.5 · three theses under the Training chart')

# 1.6 · NVIDIA spotlight and Power source timeline live in the Follow the Money stack.
drop('<div class="nvidia-inner"', '1.6 · NVIDIA spotlight', 'div', 2) if False else None
i = once('<div class="nvidia-spotlight')
cut_range(i, element_end(s, i), '1.6 · NVIDIA spotlight')
i = once('<div class="power-timeline')
cut_range(i, element_end(s, i), '1.6 · Power source timeline')

# 1.7 · Colossus, Microsoft/OpenAI and Groq are each told once (Coalitions and the big-tech rabbit holes).
drop('Capacity is not abstract capex — it sets the product.', '1.7 · Colossus paragraph in the capex explorer', 'div', 1)
drop('COMPUTE SCARCITY NOW BEATS IDEOLOGY</strong>', '1.7 · Compute scarcity callout', 'div', 2)
drop('SINGLE-CLOUD LOCK-IN IS GONE</strong>', '1.7 · Single-cloud lock-in callout', 'div', 2)
i = enc('Groq LPU → $20B non-exclusive technology licence', 'p')
cut_range(i, element_end(s, i), '1.7 · Groq licence paragraph (kept in the NVIDIA rabbit hole)')
replace('<span class="chip">Cerebras</span>', '<span class="chip">Cerebras</span><span class="chip">Groq LPU</span>', '1.7 · Groq stays as a challenger chip') if s.count('<span class="chip">Cerebras</span>') == 1 else None

# 1.8 · Electron gap keeps the consumption fact; the bottleneck sentence stays only in the geopolitics finale.
eg = s.index('THE ELECTRON GAP PARADOX</h4>')
starts = [m.start() for m in re.finditer(r'<div(?=[\s>])', s[:eg])]
bi = next(st for st in reversed(starts) if element_end(s, st) > eg)
bj = element_end(s, bi)
src = re.search(r'<span class="stat-source"[^>]*>Source: Brookings.*?</span>', s[bi:bj], re.S).group(0)
s = s[:bi] + ('<div class="callout-box anim-fade"><h4>THE ELECTRON GAP PARADOX</h4>'
              '<p>China generates substantially more electricity than the US and has been adding capacity at a rate the US has not matched; energy experts who visit describe power availability there as a “solved problem”. '
              'Yet the US consumes <strong>nearly 2× more data-center electricity</strong>.</p>' + src + '</div>') + s[bj:]
log.append('1.8 · Electron gap reduced to the consumption fact')

# 1.10 · DeepSeek: benchmarks only in the full story; the January 2025 market moves go.
s, n = re.subn(r'Matched OpenAI o1 on AIME 2024 \(<span class="tabnum">79\.8% vs 79\.2%</span>\), MATH-500 \(<span class="tabnum">97\.3% vs 96\.4%</span>\)\. ',
               'Matched OpenAI o1 on the main reasoning benchmarks (full story below). ', s)
assert n == 1
log.append('1.10 · DeepSeek benchmarks no longer repeated')
drop('Collateral Damage</strong>', '1.10 · DeepSeek collateral damage', 'div', 1)

# 1.11 · Three-tier world (a rule rescinded in May 2025); the export-control timeline already records it.
i = once('<h3 class="subsection-title anim-fade" style="margin-top:3rem">THE THREE-TIER WORLD</h3>')
j = element_end(s, enc('Source: CSIS AI Diffusion', 'span'))
cut_range(i, j, '1.11 · Three-tier world')

# 1.12 · EU AI Act dates: the full timeline stays in its rabbit hole.
drop('Status (Aug 2026)</strong>', '1.12 · EU status paragraph', 'div', 1)


# ============ Chapter 2 · Agents ============
# 2.4 · Jensen's inference inflection and "cheaper AI != less spend" repeat chapter 1.
drop('THE INFERENCE INFLECTION POINT</h4>', '2.4 · Inference inflection callout', 'div', 2)
drop('CHEAPER AI ≠ LESS SPEND.</strong>', '2.4 · Cheaper AI callout', 'div', 1)

# 2.1 · Vibe coding: cards, the evidence toggle, the 42% bar and the orchestration callout stay; the rest folds.
ceiling = None
ci = enc('But the ceiling is rising faster than the floor.', 'div', 1)
ceiling = s[ci:element_end(s, ci)]
cut_range(ci, ci + len(ceiling), '2.1 · ceiling callout lifted (re-inserted after the 42% bar)')
bi = once('<div class="ar-stat-bar anim-fade"')
bj = element_end(s, bi)
s = s[:bj] + ceiling + s[bj:]
log.append('2.1 · ceiling callout now follows the 42% bar')
fi = s.rfind('<!-- Self-referential note -->', 0, once('Agents building agents:</strong>'))
fj = element_end(s, enc('How fast does open source move?', 'div', 1))
wrap(fi, fj, 'More on coding agents: code as a throwaway artifact, compute access in the Cursor deal, the governed agent stack, open-source speed', '2.1 · vibe coding detail')

# 2.2 · "Agents need bodies" folds into the household block.
hi = enc('ONE AGENT. ONE MAC MINI. ONE HOUSEHOLD.', 'h3')
hj = element_end(s, hi)
s = s[:hj] + ('<p class="d-lede anim-fade">The agent’s “body” is a dedicated, always-on machine with local files, apps and memory. Perplexity’s Personal Computer runs on a Mac mini with an audit trail and a kill switch; '
              'OpenClaw does the same as open source, through WhatsApp, Telegram, Slack or iMessage. Cloud still held 81.1% of agent market share in 2025. The day below is an illustrative community setup.</p>') + s[hj:]
log.append('2.2 · bodies intro added to the household block')
i = once('<div class="a2a-bodies anim-fade"')
cut_range(i, element_end(s, i), '2.2 · Agents need bodies block')

# 2.3 · The protocol stack joins "Three protocols"; payments stay with the wallets.
pi = once('<div class="aa-protocols anim-fade"')
pj = element_end(s, pi) - len('</div>')
s = s[:pj] + ('<p class="d-lede">Around the three protocols: identity and discovery (AGNTCY under the Linux Foundation, 75+ companies, cryptographic agent IDs), '
              'marketplaces (Google Cloud Agent Marketplace and Agent.ai, 1,300+ agents) and payment rails (Circle Nanopayments, Stripe x402; see agent wallets below). '
              'MCP now counts 10,000+ servers and was donated to the Agentic AI Foundation under the Linux Foundation.</p>') + s[pj:]
log.append('2.3 · identity, marketplaces and payments line added to Three protocols')
i = once('<div class="a2a-protocols anim-fade"')
cut_range(i, element_end(s, i), '2.3 · Emerging protocol stack block')

# 2.5 · Moltbook.
i = once('<div class="a2a-moltbook anim-fade"')
cut_range(i, element_end(s, i), '2.5 · Moltbook')

# 2.6 · Prompt injection is covered by the Vulnerability paradox.
drop('Prompt Injection</strong>', '2.6 · prompt-injection tile', 'div', 1)

# G4 · Anatomy's "So what?" keeps its own point (orchestration, context engineering) without the distribution refrain.
replace('The enduring advantage in agents will not come from having a model. It will come from orchestrating the full system around the model: memory, tools, workflows, reliability, and distribution.',
        'The enduring advantage in agents comes from the system around the model: memory, tools, workflows and reliability.',
        'G4 · So what? without the distribution refrain')


# ============ Chapter 3 · Business models ============
# 3.2 · One block: the three paradigms (with the AaaS step), then what each model earns per user.
ai = once('<div class="explosion-arpu anim-fade" id="arpu-block"')
aj = element_end(s, ai)
arpu = s[ai:aj]
h3 = '<h3 class="subsection-title" style="margin-bottom:0.5rem">PER-TOKEN BEATS PER-SEAT WHEN AI DOES THE WORK</h3>'
assert arpu.count(h3) == 1
k = arpu.index(h3) + len(h3)
m = re.match(r'\s*<p[^>]*>Subscription caps upside and mis-prices heavy users\.</p><details class="copy-detail">', arpu[k:])
assert m, arpu[k:k + 200]
dj = element_end(arpu, k + m.end() - len('<details class="copy-detail">'))
arpu = arpu[:arpu.index(h3)] + '<h4 class="d-subhead">What each model earns per user</h4>' + arpu[dj:]
s = s[:ai] + s[aj:]
k = s.rfind('<!--', 0, ai)
while k >= 0 and s[s.find('-->', k) + 3:ai].strip() == '':
    s = s[:k] + s[ai:]
    ai = k
    k = s.rfind('<!--', 0, ai)
log.append('3.2 · ARPU comparison lifted out of the per-seat block (its headline and lead dropped)')
pi = once('<div class="biz-pricing-landscape anim-fade">')
pj = element_end(s, pi) - len('</div>')
s = s[:pj] + ('<p class="d-lede"><strong>The next step, per Jensen Huang (GTC 2026):</strong> agentic AI as a service, priced per workflow completed. '
              'Seat → token → outcome → workflow.</p>') + s[pj:]
log.append('3.2 · paradigms block now carries the AaaS step; T17 · ARPU table dropped (eyeballs-vs-wallets keeps the direction)')
drop('>THE FOURTH MODEL: AaaS</h3>', '3.2 · AaaS block', 'div', 1)

# 3.3 · Margin squeeze joins the ad divide; Sora keeps its own short note.
replace('OpenAI</strong> — Launched ChatGPT ads Feb 2026.',
        'OpenAI</strong> — Projects ~$856B of compute and infrastructure spend through 2030 (FT, Sep 2026). Launched ChatGPT ads Feb 2026.',
        '3.3 · OpenAI spend projection moved into the ad divide')
i = once('<div class="biz-margin-section anim-fade">')
cut_range(i, element_end(s, i), '3.3 · Margin squeeze block')

# 3.1 · The founder takeaway copied from "Agents talking to agents" leaves Business Models.
bm = once('id="sec-9"')
ti = s.index('<div class="a2a-takeaway anim-fade"', bm)
assert ti < s.index('id="sec-services', bm)
cut_range(ti, element_end(s, ti), '3.1 · duplicated founder takeaway')


# ============ Chapter 5 · Healthcare ============
# 5.1 · The patient-event loop keeps its diagram; the list version of the loop and the 12 sourced cards fold.
i = once('<div aria-live="polite" class="hc-loop-fallback" id="hc-loop-fallback"></div>')
wrap(i, i + len('<div aria-live="polite" class="hc-loop-fallback" id="hc-loop-fallback"></div>'), 'The loop step by step', '5.1 · loop list version')
i = once('<div aria-label="Sourced callouts for this section" class="hc-loop-callouts" id="hc-loop-callouts"></div>')
wrap(i, i + len('<div aria-label="Sourced callouts for this section" class="hc-loop-callouts" id="hc-loop-callouts"></div>'),
     'Sourced callouts: workforce, rural funding, model infrastructure, revenue cycle, telehealth', '5.1 · loop callouts')


# ============ Chapter 6 · Robotics / Physical ============
# 6.1 · One block, brains then bodies: the three brain companies leave the humanoid tiers, the tiers join the brain race.
for name in ('<div class="pai-tier-card" data-tooltip="Skild AI: $1.8B raised.', '<div class="pai-tier-card" data-tooltip="Physical Intelligence: π0.7', '<div class="pai-tier-card pai-tier-card--dvc" data-tooltip="Rhoda AI (DVC portfolio)'):
    i = once(name)
    cut_range(i, element_end(s, i), '6.1 · duplicate tier card (' + name.split('="')[2].split(':')[0].split(' (')[0] + ')')
ti = enc('>HUMANOID TIER LIST</h3>', 'div', 1)
tj = element_end(s, ti)
tier = s[ti:tj]
h3m = re.search(r'<h3[^>]*>HUMANOID TIER LIST</h3>', tier)
tiers_inner = tier[h3m.end():-len('</div>')]
cut_range(ti, tj, '6.1 · humanoid tier list block (merged below)')
bi = enc('>THE ROBOT BRAIN RACE</h3>', 'div', 1)
bj = element_end(s, bi) - len('</div>')
s = s[:bj] + '<h4 class="d-subhead">Bodies: humanoid makers</h4>' + tiers_inner + s[bj:]
s = s.replace('<h3 class="subsection-title">THE ROBOT BRAIN RACE</h3>\n<p class="pai-block-sub">Foundation models powering physical AI</p>',
              '<h3 class="subsection-title">BRAINS AND BODIES</h3>\n<p class="pai-block-sub">Brains: the foundation models powering physical AI</p>', 1)
assert 'BRAINS AND BODIES' in s
log.append('6.1 · one Brains and bodies block')

# 6.2 · The $38T breakdown folds; the stat row above keeps the headline numbers.
oi = enc('>THE $38T OPPORTUNITY</h3>', 'div', 1)
oj = element_end(s, oi)
inner = s[oi:oj]
hm = re.search(r'<h3[^>]*>THE \$38T OPPORTUNITY</h3>\s*<p class="pai-block-sub">[^<]*</p>', inner)
s = s[:oi] + inner[:hm.start()] + ('<details class="d-fold"><summary>The $38T labour market by sector, and what is automatable</summary><div class="d-fold-body">'
                                   + inner[hm.end():-len('</div>')] + '</div></details></div>') + s[oj:]
log.append('6.2 · $38T breakdown folded')

# 6.3 · Robotaxi race: a three-row table up front, every player, chart and economics on click.
ri = enc('>THE ROBOTAXI RACE</h3>', 'div', 1)
rj = element_end(s, ri)
blk = s[ri:rj]
sub = re.search(r'<p class="pai-block-sub">[^<]*</p>', blk)
TABLE = ('<div class="d-table-wrap"><table class="d-table"><thead><tr><th scope="col"></th><th scope="col">Scale</th><th scope="col">Safety claim</th><th scope="col">Footprint</th></tr></thead><tbody>'
         '<tr><th scope="row">Waymo</th><td>14M+ rides in 2025 · ~500K a week · $126B valuation</td><td>95% fewer serious crashes</td><td>15 commercial US markets</td></tr>'
         '<tr><th scope="row">Tesla</th><td>~12B FSD miles (Q2 2026) · 1M unsupervised miles (Sep 2026)</td><td>8× safer than human drivers (Tesla data)</td><td>Austin since June 2025; Cybercab production from Q2 2026</td></tr>'
         '<tr><th scope="row">China</th><td>Baidu Apollo Go in 28 cities · Pony.ai 1,975 robotaxis (Jun 2026) · WeRide ~400 in the Middle East</td><td>—</td><td>First driverless permits (Baidu, Aug 2022); Dubai</td></tr>'
         '</tbody></table></div>')
blk = (blk[:sub.end()] + TABLE + '<details class="d-fold"><summary>All robotaxi and trucking players, the Waymo chart and unit economics</summary><div class="d-fold-body">'
       + blk[sub.end():-len('</div>')] + '</div></details></div>')
s = s[:ri] + blk + s[rj:]
log.append('6.3 · robotaxi table up front, detail folded')


# ============ Figures that disagreed with the rest of the report ============
replace('<td class="accent-gold">$700B+ hyperscaler capex</td>', '<td class="accent-gold">$730B hyperscaler capex (2026 guidance)</td>', 'fix · dot-com table capex $730B')
replace('>FROM THE $700B SPRINT</span>', '>FROM THE $730B SPRINT</span>', 'fix · outlook eyebrow $730B')
replace('projecting <span class="tabnum">$130–145B</span> of 2026 CapEx including finance-lease principal (narrowed on Jul 29 from $125–145B',
        'projecting <span class="tabnum">$135–145B</span> of 2026 CapEx including finance-lease principal (narrowed on the Q3 call from $130–145B, itself narrowed on Jul 29 from $125–145B',
        'fix · Meta capex $135–145B')
replace('Ramp AI Index, Oct 2026 (Sep data)', 'Ramp AI Index, October 2026 data (Nov 11 release)', 'fix · Ramp label')


# Cache version for the D layer files after this round.
s = s.replace('design-d.css?v=d6', 'design-d.css?v=d14').replace('design-d.js?v=d6', 'design-d.js?v=d7')


# ============ Round 2 (Tony, Nov 25 13:43): 1.14, 1.15, 1.16, 1.18, 1.19, 2.9, 2.10, 6.5 ============
# 1.14 · The decorative world map goes; Sovereign players and the Bifurcation thesis cover the regions.
i = once('<div class="geo-map anim-fade"')
cut_range(i, element_end(s, i), '1.14 · world map')

# 1.15 · DeepSeek: one visible takeaway, the figures and the full story on click.
di = once('<div class="geo-deepseek anim-fade"')
ri = s.index('<div class="rabbit-hole', element_end(s, di))
assert 'DeepSeek: The Full Story' in s[ri:ri + 600]
rj = element_end(s, ri)
k = s.rfind('<!--', 0, di)
if s[s.find('-->', k) + 3:di].strip() == '':
    di = k
s = s[:di] + ('<p class="d-lede anim-fade">In January 2025 DeepSeek-R1 showed that efficiency gains, better architectures and RL-heavy post-training can narrow the frontier with much less capital than the market had assumed.</p>'
              '<details class="d-fold"><summary>DeepSeek, January 2025: the figures and the full story</summary><div class="d-fold-body">') + s[di:rj] + '</div></details>' + s[rj:]
log.append('1.15 · DeepSeek folded behind a one-line takeaway')

# 1.16 · Sovereign AI players: one line per region, the cards on click.
si = once('<div class="geo-sovereign-expanded anim-fade"')
sj = element_end(s, si)
REGIONS = ('<ul class="d-modal-list anim-fade">'
           '<li><strong>EU</strong><span>Regulation first: the AI Act has been in force since August 2024 and phases in through August 2028; Mistral is the sovereign champion.</span></li>'
           '<li><strong>Middle East</strong><span>From investor to operator: Saudi Humain (PIF) builds data centres and models; Abu Dhabi’s MGX backs OpenAI, xAI and Stargate. Sovereign funds put $66B into AI and digitalisation in 2025.</span></li>'
           '<li><strong>India</strong><span>From talent base to builder: about 19% of GitHub AI projects (2023 data); the IndiaAI Mission has 38,000+ GPUs on its national compute portal (March 2026).</span></li>'
           '<li><strong>China</strong><span>An ecosystem, not just chips: 1,112 generative-AI services filed (August 2026), 100M daily Doubao users and 59% of global robot installations in 2025.</span></li>'
           '</ul>')
s = s[:si] + REGIONS + '<details class="d-fold"><summary>Region by region: programmes, champions and sources</summary><div class="d-fold-body">' + s[si:sj] + '</div></details>' + s[sj:]
log.append('1.16 · Sovereign players as four region lines, cards folded')

# 1.18 · Stargate becomes one line in the Power section.
i = once('<div class="stargate-timeline anim-fade"')
cut_range(i, element_end(s, i), '1.18 · Stargate saga cards')
ei = enc('THE ELECTRON GAP PARADOX</h4>', 'div', 1)
ej = element_end(s, ei)
s = s[:ej] + ('<p class="d-lede anim-fade">Stargate shows the constraint in practice: a $500B joint venture of SoftBank, Oracle and OpenAI, slowed by delays and power procurement; '
              'the first 1.2 GW phase at Abilene is operational.</p>') + s[ej:]
log.append('1.18 · Stargate line added after the electron gap')

# 1.19 · Three pillars: the last "two exponentials" goes; the Vera Rubin + Groq figure matches the stack and NVIDIA's projection.
i = enc('Two exponentials colliding</strong>', 'li')
cut_range(i, element_end(s, i), '1.19 · two exponentials line')
replace('Vera Rubin + Groq LPU: 350× Hopper throughput</li>', 'Vera Rubin + Groq LPU: up to 35× throughput per MW (NVIDIA projection)</li>', '1.19 · 35× per MW, as in the stack')

# 2.9 · The roofing example stays only in the Spending divide, where it has a number.
drop('A roofing company is using AI agents', '2.9 · roofing callout in the household block', 'div', 1)

# 2.10 · The tweet quote under the agent stack.
i = once('<div class="asc-quote anim-fade"')
cut_range(i, element_end(s, i), '2.10 · digital-coworker quote')

# 6.5 · The portfolio founder's "once in the history of humanity" quote that opened the robotics section.
i = once('<div class="pai-quote-hero anim-fade"')
cut_range(i, element_end(s, i), '6.5 · Rhoda CPO quote')


# ============ Round 3 text fixes (Tony, Nov 25 16:21): T1 T5 T6 T8 T10 T13 T16 T18 T19 T20 T23 T26 T27 T29 T30 T31 T37 ============
# (T9, T12 and T17 live in the operations above.)
# T1 · Both labs on one labelled metric in the Applications layer; the quarterly $16.96B stays in Layer 4.
replace('<span class="mf-pill-val tabnum" data-visual-metric="openaiRevenue">~$50B</span>', '<span class="mf-pill-val tabnum">~$50B pace</span>', 'T1 · OpenAI pill labelled as annualized pace')
replace('<div class="mf-pill" data-tooltip="$16.96B · Q3 2026 GAAP revenue. From the amended S-1 (Nov 10); GAAP operating loss $567M. A reported quarter is not an exit run-rate; the separate $81B run-rate at Oct 31 is a different metric.">\n<span class="mf-pill-name">Anthropic</span>\n<span class="mf-pill-val tabnum" data-visual-metric="anthropicRevenue">$16.96B</span>',
        '<div class="mf-pill" data-tooltip="$81B run-rate at Oct 31, 2026 (amended S-1, Nov 10). A run-rate, not booked revenue; Q3 2026 GAAP revenue was $16.96B (Layer 4).">\n<span class="mf-pill-name">Anthropic</span>\n<span class="mf-pill-val tabnum">$81B run-rate</span>',
        'T1 · Anthropic pill on the same run-rate basis')

# T5 · DeepSeek reads as background; the Meta items are dated 2025; "IPO complete" goes.
s, n = re.subn(r'>THE DEEPSEEK DISRUPTION</h3>', '>DeepSeek, January 2025: background</h3>', s); assert n == 1
s, n = re.subn(r'(<strong[^>]*>Frontier Struggles &amp; the Brute-Force Pivot)(</strong>)', r'\1 (2025)\2', s); assert n == 1
s, n = re.subn(r'(<p[^>]*>)Llama 4 received poor reception', r'\1In 2025, Llama 4 received poor reception', s); assert n == 1
log.append('T5 · Meta items dated 2025')
cw = once('>CoreWeave</h3>')
m = re.compile(r'<span[^>]*>IPO complete</span>\s*').search(s, cw)
assert m and m.start() - cw < 400
s = s[:m.start()] + s[m.end():]
log.append('T5 · "IPO complete" removed from the CoreWeave card')

# T6 · xAI's enterprise reach now runs through Cursor.
replace('No enterprise AI playbook.', 'Grok has no enterprise playbook of its own; enterprise reach now comes through Cursor (about 60% of revenue from enterprise).', 'T6 · xAI enterprise line')

# T8 · Training chart caption names the metric and the model date (the JS caption is changed in visual-charts.js).
replace('Anthropic + OpenAI combined. September 13 analyst model; both Q3 and Q4 2026 are estimates.',
        'Modeled share of lab compute capacity, Anthropic + OpenAI combined. The SemiAnalysis model is dated September 13, before Q3 results; Q3 and Q4 2026 are model estimates.',
        'T8 · training chart caption')
s = s.replace('visual-charts.js?v=20261119-visual"', 'visual-charts.js?v=20261119-visual-d8"')

# T10 · The Cursor deal: SpaceX paid in stock; compute access was the draw.
replace('<p>Compute is the new acquisition currency.</p>', '<p>Compute access was part of the price.</p>', 'T10 · Cursor callout lead')
replace('The model layer is starting to buy the application layer, and the weapon is not cash, it is GPU access. The first time an infrastructure player has used compute itself as acquisition currency for an app-layer company. Expect more of these.',
        'SpaceX paid $60B in stock; the draw for Cursor was access to Colossus.', 'T10 · Cursor sentence')

# T13 · The auto-purchase card is honest about Amazon's position.
replace('<p>Agent orders from Amazon using its own account and crypto card. No human needed.</p>',
        '<p>Agent orders from Amazon using its own account and crypto card. In practice Amazon is updating its site code to deter outside AI agents.</p>', 'T13 · auto-purchase card')

# T16 · The daily-use figure matches its source.
replace('<strong class="tabnum">72%</strong> of developers who tried AI use it every day.',
        '<strong class="tabnum">73%</strong> of AI-assistant users use them daily (Stack Overflow 2026).', 'T16 · 73% daily use')

# T18 · One OpenAI weekly-user count across the report (the $51 Google ARPU left with the table).
replace('Across 1B+ weekly users that is', 'Across 1.2B+ weekly users (DevDay, Sep 29, 2026) that is', 'T18 · OpenAI weekly users')

# T19 · Business Models closes on its own conclusion instead of Sora.
drop('OpenAI killed Sora</strong>', 'T19 · Sora note', 'div', 1)
ci = enc('A new pattern: branding restraint.', 'div', 1)
cj = element_end(s, ci)
s = s[:cj] + ('<div class="callout-box anim-fade"><p><strong>Outcome pricing is the strategic direction and hybrid usage is the current commercial reality;</strong> '
              'subscriptions work as a revenue floor inside hybrid models.</p></div>') + s[cj:]
log.append('T19 · chapter takeaway added')

# T20 · Services states its three routes in plain words.
s, n = re.subn(r'(<p class="seq-matrix-intro"[^>]*>)Where AI autopilots are attacking services\. Tap any category for AI contenders, funding dates and sources\.</p>\s*<p[^>]*>This is where the agent control plane meets the P&amp;L\.</p><details class="copy-detail"><summary>Context and qualifications</summary><p[^>]*>Sell the tool, deliver the service, or acquire the provider\. Explore each market and company below\.</p></details>',
               r'\1AI enters services by three routes: sell the tool to the provider, deliver the service yourself, or acquire the provider. Tap any category for AI contenders, funding dates and sources.</p>', s)
assert n == 1
log.append('T20 · services intro rewritten')

# T23 · Dot-com table: one company's run-rate is named as such; adoption carries a source.
replace('<td class="accent-teal">$81B run-rate at frontier</td>', '<td class="accent-teal">Anthropic alone at an $81B run-rate (Oct 31, 2026)</td>', 'T23 · revenue row')
replace('<td class="accent-teal">53% of enterprises deploying</td>', '<td class="accent-teal">88% of organisations use AI in at least one function (McKinsey, Nov 2025)</td>', 'T23 · adoption row')

# T26 · The editor's note in hypothesis 13.
replace(' We removed the specific maternity-code and dollar estimates because the underlying payer publication could not be obtained.', '', 'T26 · editor note removed')

# T27 · Hypothesis 12: OpenClaw is an agent, not open weights; the unsupported half of the title goes.
s, n = re.subn(r'>Open Weights Lead on Scale and Ownability — Regulated Inference Stays Proprietary</h3>', '>Open Weights Lead on Scale and Ownability</h3>', s); assert n == 1
replace('DeepSeek, Llama, Qwen, OpenClaw — open-weight models look close to closed ones on public benchmarks;',
        'DeepSeek, Llama and Qwen open-weight models look close to closed ones on public benchmarks;', 'T27 · OpenClaw out of the open-weight list')
replace('NVIDIA called OpenClaw “as big as Linux.” ', '', 'T27 · Linux quote removed')
log.append('T27 · hypothesis 12 title shortened')

# T29 · The $430M is Ramp customers' spend, not the market.
replace('spent on foundation models Q4 2025 (+126% QoQ)<span class="ew-macro-src">Ramp</span>',
        'spent by Ramp customers on foundation models in Q4 2025 (+126% QoQ)<span class="ew-macro-src">Ramp</span>', 'T29 · Ramp scope')

# T30 · Each geographic share carries its own source.
s, n = re.subn(r'of AI deal value went to North America\. San Francisco Bay Area alone captured (<strong[^>]*>\$122B</strong>) — 75%\+ of all US AI funding\.',
               r'of AI deal value went to North America (OECD). The San Francisco Bay Area alone captured \1, more than 75% of US AI funding on Crunchbase’s count.', s)
assert n == 1
log.append('T30 · geographic shares sourced separately')

# T31 · The two sovereign-fund figures explain their scope.
s, n = re.subn(r'Sovereign Wealth Funds deployed (<strong[^>]*>\$46B</strong>) into AI ventures in 2025\.',
               r'Sovereign wealth funds put \1 into AI ventures in 2025 (EY); Global SWF counts $66B on a broader AI and digitalisation scope.', s)
assert n == 1
log.append('T31 · sovereign-fund scopes')

# T37 · Company names for company figures; one spelling per company and agency.
replace('>Claude</span>', '>Anthropic</span>', 'T37 · Anthropic, not Claude, in the revenue pills') if s.count('>Claude</span>') == 1 else None
s, n = re.subn(r'(<div class="ar-card-info">\s*<h3[^>]*>)Devin(</h3>\s*<p class="ar-card-stat tabnum">)\$48B valuation', r'\1Devin by Cognition\2Cognition $48B valuation', s); assert n == 1
log.append('T37 · Devin card names Cognition')
n = s.count('Nvidia'); s = s.replace('Nvidia', 'NVIDIA'); log.append(f'T37 · Nvidia → NVIDIA ({n})')
replace('SpaceX/xAI', 'SpaceX (xAI)', 'T37 · SpaceX (xAI)')
replace('Brookings puts DoD’s', 'Brookings puts the Pentagon’s', 'T37 · Pentagon')

# T17 (cont.) · With the ARPU table gone, the directional Counterpoint point is visible rather than folded.
s, n = re.subn(r'(<p[^>]*>)Eyeballs vs wallets\.</p>(<details class="copy-detail"><summary>Context and qualifications</summary><p[^>]*>)Counterpoint’s Q1 2026 model estimates materially higher revenue per user for Anthropic than OpenAI, Microsoft or Google\. ',
               r'\1<strong>Eyeballs vs wallets.</strong> Counterpoint’s Q1 2026 model estimates materially higher revenue per user for Anthropic than for OpenAI, Microsoft or Google.</p>\2', s)
assert n == 1
log.append('T17 · Counterpoint direction shown in the eyeballs-vs-wallets lead')


# ============ Notes toolbar (Tony, Nov 25 17:19): out of the cover, into the end-of-report note ============
ti = once('<div class="visual-tools">')
tools = s[ti:element_end(s, ti)]
s = s[:ti] + s[ti + len(tools):]
mi = once('<section class="d-method"><div class="container">')
mj = element_end(s, mi)
k = mj - len('</div></section>')
assert s[k:mj] == '</div></section>'
s = s[:k] + tools + s[k:]
log.append('notes toolbar moved from under the cover to the end-of-report method note')


# ============ Analytics (GA4, Tony chose B on Nov 25): load analytics.js after the D layer ============
replace('<script src="design-d.js?v=d7"></script>', '<script src="design-d.js?v=d7"></script><script src="analytics.js?v=a4"></script>', 'analytics.js loaded in <head>')


# Legacy anchor: the ARPU table left with T17; its id moves to the pricing-paradigms block so old #arpu-block links still land.
replace('<div class="biz-pricing-landscape anim-fade">', '<div class="biz-pricing-landscape anim-fade" id="arpu-block">', 'legacy anchor #arpu-block on the paradigms block')


# ============ Subscribe blocks and two inline Apply bars (Tony, Nov 25 18:34) ============
HP = '<div class="d-hp-wrap" aria-hidden="true"><input class="d-hp" type="text" name="b_8e1abc47a24dbf1b221ae3782_f1fd16d180" tabindex="-1" value="" autocomplete="off"></div>'
def subscribe_block(placement, variant, title, sub):
    return (f'<div class="d-subscribe d-subscribe--{variant}" data-placement="{placement}">'
            f'<div class="d-subscribe-copy"><p class="d-subscribe-title">{title}</p><p class="d-subscribe-sub">{sub}</p></div>'
            f'<form class="d-subscribe-form" novalidate><label class="d-sr" for="sub-email-{placement}">Email</label>'
            f'<input id="sub-email-{placement}" type="email" name="EMAIL" placeholder="you@company.com" autocomplete="email" required>{HP}'
            f'<button type="submit">Get updates</button></form>'
            f'<p class="d-subscribe-fine">One email per edition. Unsubscribe anytime. <a href="https://dvc.ai/privacy" target="_blank" rel="noopener">Privacy</a></p>'
            f'<p class="d-subscribe-status" role="status" aria-live="polite"></p></div>')
def apply_bar(placement, lead):
    return (f'<a class="d-apply-inline" data-placement="{placement}" href="https://app.theoss.ai/invest?utm_source=state-of-ai&amp;utm_medium=report-{placement}&amp;utm_campaign=soai-nov-2026" target="_blank" rel="noopener">'
            f'<span>{lead}</span><strong>Apply to invest with us →</strong></a>')
def wrap_section(inner):
    return f'<section class="section d-cta-section"><div class="container">{inner}</div></section>'

# After chapter 1 (AI stack): a slim subscribe line, inside the chapter so analytics files it under chapter 1.
i = once('<article class="visual-chapter" data-chapter="2"')
k = s.rfind('</article>', 0, i)
s = s[:k] + wrap_section(subscribe_block('after-ai-stack', 'inline', 'We update this report as the market moves.', 'Get each new edition by email.')) + s[k:]
log.append('subscribe line after chapter 1')

# After chapter 4 (Services): an Apply bar.
i = once('<article class="visual-chapter" data-chapter="5"')
k = s.rfind('</article>', 0, i)
s = s[:k] + wrap_section(apply_bar('after-services', 'DVC invests across the AI stack.')) + s[k:]
log.append('apply bar after chapter 4')

# Chapter 7: an Apply bar right after the DVC thesis.
ti = enc('>THE DVC THESIS</h3>', 'div', 1)
tj = element_end(s, ti)
s = s[:tj] + apply_bar('after-dvc-thesis', 'DVC invests across the AI stack.') + s[tj:]
log.append('apply bar after the DVC thesis')

# End of the report: the full subscribe module right after the closing Apply button.
ai = once('<a class="apply-closing')
aj = element_end(s, ai)
s = s[:aj] + subscribe_block('report-end', 'module', 'Get the next edition', 'We update this report as the market moves. Each new edition comes to your inbox.') + s[aj:]
log.append('subscribe module at the end')

replace('<script src="analytics.js?v=a4"></script>', '<script src="analytics.js?v=a5"></script><script src="subscribe.js?v=s3"></script>', 'subscribe.js loaded; analytics cache bump')


# ============ Layer 5 shows the market, not one company (Tony, Nov 28) ============
# DVC's own bottom-up count (research Nov 28, 2026), not a third-party market report. Counted, latest 2026 disclosures:
#   labs' own apps ~$39-42B: ChatGPT consumer ~$25B (CFO Friar, CNBC Nov 6: 50% consumer of ~$50B end-Sep, FT/CNBC Oct 8);
#     Claude subscriptions $14-17B (amended S-1 Nov 10/17: subscriptions $6.9B = 21% of 9M revenue; x $81B run-rate at Oct 31).
#   independent AI-native apps ~$13.1B: Cursor ~$4.6B (SpaceX 10-Q, $608M Aug 14-Sep 30 annualized), Higgsfield $1.35B (Oct),
#     Cognition ~$1B (Bloomberg Sep 25), Perplexity $1B (Nov 16), Superhuman $700M+, Lovable $600M, ElevenLabs $600M, Sierra,
#     Harvey, Manus $400M+ each, OpenEvidence, Glean, Suno ~$300M each, Genspark $250M, Legora, HeyGen, Runway ~$200M each,
#     Synthesia $150M, Decagon $100M+.
#   incumbents' disclosed AI ARR ~$3.4B: Salesforce Agentforce $1.5B+, Workday $750M+, Adobe AI-first $650M+, Kling ~$500M.
#   Sum $55.5-58.5B -> shown as "$55B+" (a floor; Copilot, Gemini, Midjourney and other undisclosed revenue not counted).
replace('''data-lenses='["&gt;$1B", "30–75%", "56.8%"]' data-lens-titles='["September 2026 four-week revenue pace. Latest four weeks multiplied by 13. Company-disclosed run-rate, not contracted ARR or trailing-year revenue.", ''',
        '''data-lenses='["$55B+", "30–75%", "56.8%"]' data-lens-titles='["DVC count of disclosed annualized revenue, latest 2026 figures (most from Sep–Nov). The labs’ own apps, about $39–42B: ChatGPT consumer about $25B (half of OpenAI’s ~$50B, per its CFO on Nov 6) and Claude subscriptions $14–17B (21% of revenue in Anthropic’s amended S-1). Independent AI-native apps, about $13B: Cursor ~$4.6B, Higgsfield, Cognition and Perplexity about $1B each, and 15 more. Incumbents’ disclosed AI revenue, about $3.4B: Salesforce Agentforce, Workday, Adobe, Kling. Labs’ API revenue is excluded. A floor: Microsoft 365 Copilot, Gemini subscriptions, Midjourney and other undisclosed revenue are not counted.", ''',
        'L5 Scale lens: $55B+ DVC count')
replace('''title="September 2026 four-week revenue pace. Latest four weeks multiplied by 13. Company-disclosed run-rate, not contracted ARR or trailing-year revenue.">&gt;$1B</span>''',
        '''title="DVC count of disclosed annualized revenue, latest 2026 figures (most from Sep–Nov). The labs’ own apps, about $39–42B: ChatGPT consumer about $25B (half of OpenAI’s ~$50B, per its CFO on Nov 6) and Claude subscriptions $14–17B (21% of revenue in Anthropic’s amended S-1). Independent AI-native apps, about $13B: Cursor ~$4.6B, Higgsfield, Cognition and Perplexity about $1B each, and 15 more. Incumbents’ disclosed AI revenue, about $3.4B: Salesforce Agentforce, Workday, Adobe, Kling. Labs’ API revenue is excluded. A floor: Microsoft 365 Copilot, Gemini subscriptions, Midjourney and other undisclosed revenue are not counted.">$55B+</span>''',
        'L5 headline value')
replace('''data-lenses='["Higgsfield revenue pace, Sep 2026", ''', '''data-lenses='["disclosed AI-app revenue, 2026", ''', 'L5 Scale caption (lens data)')
replace('''>Higgsfield revenue pace, Sep 2026</span>''', '''>disclosed AI-app revenue, 2026</span>''', 'L5 Scale caption (initial text)')
replace('''data-lenses='["Company-disclosed pace, not ARR", ''', '''data-lenses='["DVC count; a floor, API excluded", ''', 'L5 Scale qualifier (lens data)')
replace('''>Company-disclosed pace, not ARR</div>''', '''>DVC count; a floor, API excluded</div>''', 'L5 Scale qualifier (initial text)')

# ============ Application Layer block: 2026 figures from the same DVC count (Tony, Nov 28) ============
replace('<strong class="tabnum">~$5–8B</strong><span>pure application layer, excluding OpenAI, Anthropic, Suno, Runway and ElevenLabs</span>',
        '<strong class="tabnum">~$10B</strong><span>pure application layer: AI-native apps with disclosed revenue, excluding the labs and generative media</span>',
        'App block: pure application layer ~$12B')
replace('OpenAI targets $70B+ by year-end — ~80% consumer (ChatGPT), ~20% API. API growing fast.',
        'OpenAI targets $70B+ by year-end. About half is consumer (ChatGPT subscriptions and ads) and half enterprise, API included (CFO Sarah Friar, Nov 6 2026).',
        'App block: OpenAI consumer/enterprise split')
replace('data-tooltip="$4B ARR (June 2026) — 100% end-user (IDE seats).',
        'data-tooltip="~$4.6B annualized: $608M of revenue from Aug 14 to Sep 30, 2026 in SpaceX’s Q3 10-Q, annualized by DVC; $4B ARR in June 2026. 100% end-user (IDE seats).',
        'App block: Cursor tooltip')
replace('<span class="tabnum" style="color:#E07A5F;font-weight:700;font-size:0.875rem">$4B</span>',
        '<span class="tabnum" style="color:#E07A5F;font-weight:700;font-size:0.875rem">~$4.6B</span>',
        'App block: Cursor value')
replace('$700M+ annual revenue as of May 2025 — writing-assistant seats. Parent company renamed Superhuman in Oct 2025',
        'More than $700M annual revenue (Superhuman CEO, CNBC, Mar 11 2026), mostly writing-assistant seats. Parent company renamed Superhuman in Oct 2025',
        'App block: Grammarly tooltip')
replace('$600M ARR (July 2026, company-disclosed) — ~60% API',
        '$600M ARR (CEO, Sep 24 2026) — ~60% API',
        'App block: ElevenLabs date')
replace('~$150M annualized revenue estimate — mixed API and professional-user business. Estimate; not company-audited.',
        '$200M ARR (Bloomberg, Sep 8 2026) — mixed API and professional-user business.',
        'App block: Runway tooltip')
replace('<span class="tabnum" style="color:#A0A8BC;font-weight:700;font-size:0.875rem">~$150M</span>',
        '<span class="tabnum" style="color:#A0A8BC;font-weight:700;font-size:0.875rem">$200M</span>',
        'App block: Runway value')
replace('<div class="explosion-pill" data-tooltip="$253M ARR was Replit’s last company figure (2025); $9B valuation (Mar 2026), 50M+ users, targeting a $1B run-rate by end-2026. Vibe coding platform" style="position:relative;display:inline-flex;align-items:center;gap:0.6rem;padding:0.65rem 1.1rem;background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.1);border-radius:0;cursor:default;transition:all 0.25s ease">\n<span style="color:#E8E9ED;font-weight:600;font-size:0.875rem">Replit</span>\n<span class="tabnum" style="color:#A0A8BC;font-weight:700;font-size:0.875rem">$253M</span>\n<span style="font-size:0.75rem;color:#FFD720;opacity:0.8">● end-user</span>\n</div>',
        '',
        'App block: drop Replit (no 2026 revenue figure)')
replace('<div class="explosion-pill" data-tooltip="Agentforce ARR above $1.5B (Aug 26 2026, +240% Y/Y; wider definition than the earlier $800M) — enterprise seats plus usage" style="position:relative;display:inline-flex;align-items:center;gap:0.6rem;padding:0.65rem 1.1rem;background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.1);border-radius:0;cursor:default;transition:all 0.25s ease">\n<span style="color:#E8E9ED;font-weight:600;font-size:0.875rem">Salesforce AI</span>\n<span class="tabnum" style="color:#F4B6A9;font-weight:700;font-size:0.875rem">$1.5B+</span>\n<span style="font-size:0.75rem;color:#FFD720;opacity:0.8">● enterprise</span>\n</div>',
        '<div class="explosion-pill" data-tooltip="Agentforce ARR above $1.5B (Aug 26 2026, +240% Y/Y; wider definition than the earlier $800M) — enterprise seats plus usage" style="position:relative;display:inline-flex;align-items:center;gap:0.6rem;padding:0.65rem 1.1rem;background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.1);border-radius:0;cursor:default;transition:all 0.25s ease">\n<span style="color:#E8E9ED;font-weight:600;font-size:0.875rem">Salesforce AI</span>\n<span class="tabnum" style="color:#F4B6A9;font-weight:700;font-size:0.875rem">$1.5B+</span>\n<span style="font-size:0.75rem;color:#FFD720;opacity:0.8">● enterprise</span>\n</div>\n<div class="explosion-pill" data-tooltip="~$1B annualized revenue at the September 2026 pace (Bloomberg, Sep 25 2026) — Devin and Windsurf coding agents, sold as developer and enterprise seats" style="position:relative;display:inline-flex;align-items:center;gap:0.6rem;padding:0.65rem 1.1rem;background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.1);border-radius:0;cursor:default;transition:all 0.25s ease">\n<span style="color:#E8E9ED;font-weight:600;font-size:0.875rem">Cognition</span>\n<span class="tabnum" style="color:#F4B6A9;font-weight:700;font-size:0.875rem">~$1B</span>\n<span style="font-size:0.75rem;color:#FFD720;opacity:0.8">● end-user</span>\n</div>',
        'App block: add Cognition after Salesforce AI')
replace('<p class="d-note">Source: company disclosures, press reports, DVC analysis. “Pure application layer” = companies with own distribution, excluding model providers and generative media.</p>',
        '<p class="d-note">Source: company disclosures, filings and press reports, latest 2026 figures; DVC count. “Pure application layer” = AI-native companies with own distribution and disclosed revenue, excluding model providers and generative media.</p>',
        'App block: source note')
replace('<p class="ar-card-stat tabnum">$4B ARR (Jun 2026) · acquired by SpaceX for $60B, closed Aug 14 2026</p>\n<p class="ar-card-desc">$1B run-rate (late 2025) → $2B+ (Feb 2026)</p>',
        '<p class="ar-card-stat tabnum">~$4.6B annualized (Q3 2026) · acquired by SpaceX for $60B, closed Aug 14 2026</p>\n<p class="ar-card-desc">$1B run-rate (late 2025) → $4B (Jun 2026) → ~$4.6B (Q3 2026)</p>',
        'Agents chapter: Cursor card')

# logo-names.js gained Cognition (application-layer pill): bump its cache version.
replace('logo-names.js?v=20261119-visual', 'logo-names.js?v=20261128-d', 'logo-names cache version')

# ============ Layer 4 API shares: Menlo 2026 report instead of end-2025 (Tony, Nov 28) ============
replace('<h4>API Market Share (Menlo Ventures, end-2025)</h4>\n<div class="mf-share-bars">\n<div class="mf-share-bar" style="--bar-pct:40%; --bar-color:#D4A574"><span class="mf-share-label">Anthropic</span><span class="mf-share-val tabnum">40%</span></div>\n<div class="mf-share-bar" style="--bar-pct:27%; --bar-color:#10A37F"><span class="mf-share-label">OpenAI</span><span class="mf-share-val tabnum">27%</span></div>\n<div class="mf-share-bar" style="--bar-pct:21%; --bar-color:#4285F4"><span class="mf-share-label">Google</span><span class="mf-share-val tabnum">21%</span></div>\n<div class="mf-share-bar" style="--bar-pct:12%; --bar-color:#A0A8BC"><span class="mf-share-label">Others</span><span class="mf-share-val tabnum">12%</span></div>',
        '<h4 title="Share of enterprise LLM API spend, estimated from the proportion of production API usage in a survey of nearly 400 US enterprises (Sep 8–26, 2026). A year earlier: Anthropic 40%, OpenAI 27%, Google 21%. Others = xAI and open-source models (Kimi, DeepSeek, GLM), just under 5%. Menlo Ventures, 2026: The State of Enterprise AI (Nov 3, 2026).">Enterprise API spend share (Menlo Ventures, Sep 2026)</h4>\n<div class="mf-share-bars">\n<div class="mf-share-bar" style="--bar-pct:55%; --bar-color:#D4A574"><span class="mf-share-label">Anthropic</span><span class="mf-share-val tabnum">55%</span></div>\n<div class="mf-share-bar" style="--bar-pct:31%; --bar-color:#10A37F"><span class="mf-share-label">OpenAI</span><span class="mf-share-val tabnum">31%</span></div>\n<div class="mf-share-bar" style="--bar-pct:9%; --bar-color:#4285F4"><span class="mf-share-label">Google</span><span class="mf-share-val tabnum">9%</span></div>\n<div class="mf-share-bar" style="--bar-pct:5%; --bar-color:#A0A8BC"><span class="mf-share-label">Others</span><span class="mf-share-val tabnum">5%</span></div>',
        'L4 API shares: Menlo Sep 2026')

# ============ Anthropic Q1–Q3 2026 total: amended S-1 gives $4,731M + $11,555M + $16,956M = $33,242M (Tony check, Nov 28) ============
replace('<span class="tabnum" style="color:#151B2E;font-size:0.75rem;font-weight:700">$33.1B</span>',
        '<span class="tabnum" style="color:#151B2E;font-size:0.75rem;font-weight:700">$33.2B</span>',
        'Anthropic Q1-Q3 total $33.2B')

# ============ Layer 4 shows the model-layer market, not one company (Tony, Nov 28) ============
# Labs' revenue outside consumer apps: Anthropic $81B run-rate (Oct 31) less $14-17B subscriptions = $64-67B consumption;
# OpenAI enterprise half ~$25B (CFO Friar, Nov 6). Sum $89-92B -> "$89B+". Consumer apps are in Layer 5, so no overlap.
replace('<span class="mf-layer-rev tabnum" data-lenses=\'["$16.96B", "−$567M", "$8 / $40"]\' data-lens-titles=\'["Q3 2026 GAAP revenue. From the amended S-1 (Nov 10); GAAP operating loss $567M. A reported quarter is not an exit run-rate; the separate $81B run-rate at Oct 31 is a different metric.", ',
        '<span class="mf-layer-rev tabnum" data-lenses=\'["$89B+", "−$567M", "$8 / $40"]\' data-lens-titles=\'["DVC count, annualized, autumn 2026: the labs’ revenue outside consumer apps. Anthropic consumption revenue $64–67B: its $81B run-rate at Oct 31 less $14–17B of Claude subscriptions (consumption was 79% of nine-month revenue in the amended S-1; gross of cloud-partner sales). OpenAI’s enterprise half, about $25B: API, ChatGPT business plans and Codex (CFO Sarah Friar, Nov 6: half of ~$50B). Consumer subscriptions are counted in Layer 5. A floor: Google, xAI, Mistral, Cohere and open-model hosts do not disclose API revenue.", ',
        'L4 Scale lens: $89B+')
replace('title="Q3 2026 GAAP revenue. From the amended S-1 (Nov 10); GAAP operating loss $567M. A reported quarter is not an exit run-rate; the separate $81B run-rate at Oct 31 is a different metric.">$16.96B</span>',
        'title="DVC count, annualized, autumn 2026: the labs’ revenue outside consumer apps. Anthropic consumption revenue $64–67B: its $81B run-rate at Oct 31 less $14–17B of Claude subscriptions (consumption was 79% of nine-month revenue in the amended S-1; gross of cloud-partner sales). OpenAI’s enterprise half, about $25B: API, ChatGPT business plans and Codex (CFO Sarah Friar, Nov 6: half of ~$50B). Consumer subscriptions are counted in Layer 5. A floor: Google, xAI, Mistral, Cohere and open-model hosts do not disclose API revenue.">$89B+</span>',
        'L4 headline value')
replace('<span class="mf-layer-gm" data-lenses=\'["Anthropic revenue, Q3 2026 GAAP", "Anthropic operating loss, Q3 2026 GAAP", "frontier price per 1M tokens, in / out"]\'>Anthropic revenue, Q3 2026 GAAP</span>',
        '<span class="mf-layer-gm" data-lenses=\'["lab API and enterprise revenue, 2026", "Anthropic operating loss, Q3 2026 GAAP", "frontier price per 1M tokens, in / out"]\'>lab API and enterprise revenue, 2026</span>',
        'L4 caption + qualifier')

# ============ Layer 2 shows the AI-silicon market, not one company (Tony, Nov 28) ============
# Latest quarter x4: NVIDIA DC $107.6B (Q3 FY27, to Oct 25, IR Nov 17) = $430.4B; Broadcom AI semis $16.7B (Q3 FY26, to Aug 2, 8-K Sep 2) = $66.8B;
# AMD Instinct ~$3.68B (S&P estimate; DC segment $8.546B) = ~$14.7B; Marvell DC $2.17B (Q2 FY27, to Aug 1) = $8.7B. Sum $520.6B -> "$520B+".
replace('<span class="mf-layer-rev tabnum" data-lenses=\'["$115.8B", "71.1%", "$1T+"]\' data-lens-titles=\'["Q3 FY2027; reported November 2026. Reported quarterly revenue; data center $107.6B. Q4 guided to $130B ±3%. Not annual revenue or a hardware TAM.", ',
        '<span class="mf-layer-rev tabnum" data-lenses=\'["$520B+", "71.1%", "$1T+"]\' data-lens-titles=\'["DVC count of AI data-centre chip revenue, latest reported quarter × 4: NVIDIA Data Center ~$430B ($107.6B in the quarter to Oct 25, reported Nov 17), Broadcom AI semiconductors ~$67B ($16.7B, quarter to Aug 2; custom XPUs incl. Google TPUs plus AI networking), AMD Instinct GPUs ~$15B (outside estimate; AMD reports only its $8.5B Data Center segment, mostly EPYC CPUs), Marvell data centre ~$9B ($2.17B, quarter to Aug 1). NVIDIA is about 83%. A floor: Broadcom guides $21.7B of AI revenue for the quarter to Nov 1; in-house chips and Chinese accelerators are mostly not counted. HBM memory is inside these figures, not added.", ',
        'L2 Scale lens: $520B+')
replace('title="Q3 FY2027; reported November 2026. Reported quarterly revenue; data center $107.6B. Q4 guided to $130B ±3%. Not annual revenue or a hardware TAM.">$115.8B</span>',
        'title="DVC count of AI data-centre chip revenue, latest reported quarter × 4: NVIDIA Data Center ~$430B ($107.6B in the quarter to Oct 25, reported Nov 17), Broadcom AI semiconductors ~$67B ($16.7B, quarter to Aug 2; custom XPUs incl. Google TPUs plus AI networking), AMD Instinct GPUs ~$15B (outside estimate; AMD reports only its $8.5B Data Center segment, mostly EPYC CPUs), Marvell data centre ~$9B ($2.17B, quarter to Aug 1). NVIDIA is about 83%. A floor: Broadcom guides $21.7B of AI revenue for the quarter to Nov 1; in-house chips and Chinese accelerators are mostly not counted. HBM memory is inside these figures, not added.">$520B+</span>',
        'L2 headline value')
replace('<span class="mf-layer-gm" data-lenses=\'["NVIDIA revenue, Q3 FY2027", "NVIDIA gross margin, FY2026", "NVIDIA orders through 2027"]\'>NVIDIA revenue, Q3 FY2027</span>',
        '<span class="mf-layer-gm" data-lenses=\'["AI-chip revenue run-rate, 2026", "NVIDIA gross margin, FY2026", "NVIDIA orders through 2027"]\'>AI-chip revenue run-rate, 2026</span>',
        'L2 caption + qualifier')

# sec13.js re-applies company logos after a portfolio filter re-renders the cards.
replace('sec13.js?v=20261119-visual', 'sec13.js?v=20261128-d', 'sec13 cache version')

# ============ Healthcare: the opening context is shown, not folded (Tony, Nov 28) ============
replace('<p>Healthcare AI is not one market.</p><details class="copy-detail"><summary>Context and qualifications</summary><p>It enters a <strong class="tabnum">$5.3T</strong>',
        '<p>Healthcare AI is not one market.</p><p>It enters a <strong class="tabnum">$5.3T</strong>',
        'Healthcare hero: context unfolded (start)')
replace('where value can actually be captured.</p></details>\n<p>Follow the money to see where value can be captured.',
        'where value can actually be captured.</p>\n<p>Follow the money to see where value can be captured.',
        'Healthcare hero: context unfolded (end)')
# healthcare.js / healthcare-data.js: patient-event map relaid (card wrap, titles, bridge routes, orbit gutter).
replace('healthcare.js?v=20261119-visual', 'healthcare.js?v=20261128-d', 'healthcare.js cache version')
replace('healthcare-data.js?v=20261119-visual', 'healthcare-data.js?v=20261128-d', 'healthcare-data cache version')

# ============ Audit fixes, batch 1 (Tony's picks, Nov 28): A1-A13, B1-B18, B22-B23 ============
def rep(old, new, label, n=1):
    global s
    c = s.count(old)
    assert c == n, f'{label}: expected {n}, found {c}'
    s = s.replace(old, new)
    log.append('replaced: ' + label)

rep('<strong class="tabnum">~$1.1B</strong><span>generative media: Suno, Runway and ElevenLabs</span>',
    '<strong class="tabnum">~$2.5B</strong><span>generative media: Higgsfield, ElevenLabs, Suno, Runway, HeyGen and Synthesia</span>',
    'A4 generative media bucket')
rep('<span class="tabnum">22.5K</span> ★',
    '<span class="tabnum">26.2K</span> ★',
    'A5 A2A stars, Oct 16 snapshot')
rep('12.4K',
    '16.6K',
    'A5 AG-UI stars, Oct 16 snapshot', 2)
rep('Healthcare (~$371B on the CMS insurance and administration line, ~$800–900B of total provider-plus-payer admin drag)',
    'Healthcare (~$970B of modeled admin cost: $600B on the provider side and $371B in payer operations)',
    'A12 healthcare admin pool')
rep('; exact private-company revenue removed pending primary-source confirmation',
    '',
    'A13 Suno tooltip leftover')
rep('1.5 GW active / ~3.7 GW contracted power',
    '&gt;1.7 GW active / &gt;4.6 GW contracted power',
    'B1 CoreWeave power')
rep('~$104B revenue backlog',
    '~$132.5B revenue backlog',
    'B1 CoreWeave backlog')
rep('Source: CoreWeave Q2 2026 results, Aug 11 2026',
    'Source: CoreWeave Q3 2026 results, Nov 10 2026',
    'B1 CoreWeave source')
rep('$582M Q2’26 rev',
    '$981M Q3’26 rev (~$325M one-off)',
    'B2 Nebius revenue')
rep('Source: Nebius Q2 2026 shareholder letter (Aug 12, 2026)',
    'Source: Nebius Q3 2026 results (Nov 12, 2026)',
    'B2 Nebius source')
rep('Google Cloud: <span class="tabnum">$24.8B</span> in Q2 2026, up <span class="tabnum">82%</span> year on year (a ~$99B run rate).',
    'Google Cloud: <span class="tabnum">$30.7B</span> in Q3 2026, up <span class="tabnum">103%</span> year on year (a ~$123B run rate).',
    'B3 Google Cloud revenue')
rep('Alphabet Q2 2026 earnings',
    'Alphabet Q3 2026 earnings',
    'B3 Alphabet source')
rep('<span style="color:#4BB5AB">→ 30.1% (Q4’25)</span>',
    '<span style="color:#4BB5AB">→ ~36% (Q3’26)</span>',
    'B4 Google Cloud margin')
rep('3.60B Family Daily Active People (June 2026)',
    '3.64B Family Daily Active People (September 2026)',
    'B5 Meta DAP')
rep("Amazon's $19.8B/quarter ad business (Q2 2026, +26%)",
    "Amazon's $19.6B/quarter ad business (Q3 2026, +11%)",
    'B6 Amazon ads')
rep('Rufus AI shopping assistant: 250M+ users, 60%+ higher conversion (2025 figures).',
    'Rufus AI shopping assistant: 300M+ customers used it in 2025, adding about $12B of annualized sales (Amazon, Feb 2026); 60%+ higher conversion.',
    'B7 Rufus')
rep('<span class="tabnum" style="color:#FFD720">$5B</span> <span style="color:#6B7280">val (talks)</span>',
    '<span class="tabnum" style="color:#FFD720">~$8.2B</span> <span style="color:#6B7280">AMD deal (pending)</span>',
    'B8 World Labs')
rep('1,000+ enterprise customers at $1M+/yr.',
    '1,900+ customers spending over $1M a year and ~250 over $10M (S-1, Sep 30).',
    'B12 Anthropic large customers')
rep('<span class="ar-task-value tabnum">55% of AI spend</span>',
    '<span class="ar-task-value tabnum">44% of AI app spend</span>',
    'B13 coding share')
rep('<span class="ar-task-evidence">$4B of $7.3B dept. spend — Menlo Ventures</span>',
    '<span class="ar-task-evidence">$34.0B of $77.3B, Sep 2026 — Menlo Ventures</span>',
    'B13 coding share source')
rep('14M+ rides in 2025 · ~500K a week',
    '15M rides in 2025 · ~500K a week',
    'B14 Waymo rides (table)')
rep('Baidu Apollo Go in 28 cities · Pony.ai 1,975 robotaxis (Jun 2026)',
    'Baidu Apollo Go in 30 cities · Pony.ai 2,768 robotaxis (Sep 2026)',
    'B15/B16 China row')
rep('Global footprint of 28 cities;',
    'Global footprint of 30 cities;',
    'B15 Baidu cities')
rep('240M+ fully driverless km.',
    '390M+ autonomous km (Oct 31, 2026).',
    'B15 Baidu km')
rep('Source: Baidu Q2 2026 results',
    'Source: Baidu Q3 2026 results (Nov 16, 2026)',
    'B15 Baidu source')
rep('<span class="pai-av-stat-num">1,975</span>\n<span class="pai-av-stat-label">robotaxis (Jun 2026)</span>',
    '<span class="pai-av-stat-num">2,768</span>\n<span class="pai-av-stat-label">robotaxis (Sep 2026)</span>',
    'B16 Pony card')
rep('Source: Pony.ai Q2 2026 results',
    'Source: Pony.ai Q3 2026 results (Nov 18, 2026)',
    'B16 Pony source')
rep('<span class="pai-av-stat-num">200+</span>\n<span class="pai-av-stat-label">trucks by end 2026</span>',
    '<span class="pai-av-stat-num">200</span>\n<span class="pai-av-stat-label">trucks by end Feb 2027</span>',
    'B17 Aurora trucks')
rep('<span class="pai-av-stat-num">~440K</span>\n<span class="pai-av-stat-label">driverless miles</span>',
    '<span class="pai-av-stat-num">500K+</span>\n<span class="pai-av-stat-label">commercial driverless miles</span>',
    'B17 Aurora miles')
rep('Guides 2026 revenue of $14–16M.',
    'Expects about $9M of 2026 revenue and more than 1,000 trucks exiting 2027.',
    'B17 Aurora guide')
rep('Source: Aurora Q2 2026 shareholder letter',
    'Source: Aurora Q3 2026 shareholder letter (Oct 28, 2026)',
    'B17 Aurora source')
rep('<span class="pai-tier-val">First commercial · GXO, Schaeffler</span>\n<span class="stat-source">Source: Agility S-4/A, 2026</span>',
    '<span class="pai-tier-val">Nasdaq: AGLT since Nov 2026 · GXO, Schaeffler</span>\n<span class="stat-source">Source: Agility / Churchill Capital XI, Nov 2026</span>',
    'B18 Agility listing')
rep('<span class="tabnum">$5.6B val</span>\n<span class="tabnum">~$1.07B raised</span>\n</div>\n<span class="stat-source">Source: TechCrunch, 2025</span>',
    '<span class="tabnum">$5.6B val · talks at &gt;$11B</span>\n<span class="tabnum">~$1.07B raised</span>\n</div>\n<span class="stat-source">Source: TechCrunch, 2025; Bloomberg (talks), 2026</span>',
    'B22 Physical Intelligence')
rep('<span class="pai-stat-num">$15B</span>\n<span class="pai-stat-label">Robotics VC in 2025 <span class="pai-up">↑83% YoY</span></span>\n<span class="stat-source">Source: Crunchbase, Jun 2026</span>',
    '<span class="pai-stat-num">$18.8B</span>\n<span class="pai-stat-label">Robotics VC in 2026 by mid-June <span class="pai-up">vs $15B in all of 2025</span></span>\n<span class="stat-source">Source: Crunchbase, Jun 22 2026</span>',
    'B23 Robotics VC headline')

# ============ Audit fixes, batch 2 (Tony's picks, Nov 28): C3-C19 ============
rep('<strong>Cohere</strong><span class="tabnum accent-teal">GM ~70%</span><span>Best in class</span>',
    '<strong>Cohere</strong><span class="tabnum accent-teal">GM ~70%</span><span>Enterprise focus</span>',
    'C3 Cohere label')
rep('$10B upfront at a $350B valuation',
    '$10B upfront at the Series G price ($350B pre-money)',
    'C4 Google into Anthropic')
rep('Segment operating margins, FY2025: Google Cloud 23.7%, AWS 35.4%, Microsoft Intelligent Cloud 41.4%. Company filings.',
    'Segment operating margins, latest fiscal year: Google Cloud 23.7% and AWS 35.4% (FY2025), Microsoft Intelligent Cloud 41.4% (FY26, to June 2026). Company filings.',
    'C10 margin periods')
rep('cloud operating margin, FY2025',
    'cloud operating margin, latest fiscal year',
    'C10 lens caption')
rep('<span class="ew-macro-val tabnum">$430M</span>\n<span class="ew-macro-desc">spent by Ramp customers on foundation models in Q4 2025 (+126% QoQ)<span class="ew-macro-src">Ramp</span></span>',
    '<span class="ew-macro-val tabnum">56.8%</span>\n<span class="ew-macro-desc">of businesses in Ramp’s October sample pay for AI<span class="ew-macro-src">Ramp AI Index, Nov 2026</span></span>',
    'C14 Ramp macro cell')
rep('<p class="model-name">Gemma 4</p>\n<p class="model-stat tabnum" style="color:#4BB5AB">$2 / $10</p>',
    '<p class="model-name">Gemma 4</p>\n<p class="model-stat tabnum" style="color:#4BB5AB">Open weights</p>',
    'C17 Gemma 4 price')
rep('<p class="model-name">Muse Wonder</p>\n<p class="model-stat tabnum">Muse Wonder</p>',
    '<p class="model-name">Muse Wonder</p>\n<p class="model-stat tabnum">Price not quoted</p>',
    'C17 Muse Wonder slot')
rep('<div class="ar-deploy-bar">\n<div class="ar-deploy-bar-fill" style="--bar-pct:52%;--bar-color:#2080D6"></div>\n<span class="ar-deploy-bar-label tabnum">52%</span>\n</div>\n',
    '',
    'C18 drop unsourced 52% bar')
rep('<div class="ar-deploy-bar">\n<div class="ar-deploy-bar-fill" style="--bar-pct:40%;--bar-color:#FFD720"></div>\n<span class="ar-deploy-bar-label tabnum">40%</span>\n</div>\n',
    '',
    'C18 drop unsourced 40% bar')
rep('<div class="ar-deploy-bar">\n<div class="ar-deploy-bar-fill" style="--bar-pct:15%;--bar-color:#F4B6A9"></div>\n<span class="ar-deploy-bar-label tabnum">15%</span>\n</div>\n',
    '',
    'C18 drop unsourced 15% bar')
rep('$600M ARR (July 2026, company-disclosed)',
    '$600M ARR (CEO, Sep 24 2026)',
    'C19 ElevenLabs date')
rep('<span class="pai-av-stat-num">14M+</span>\n<span class="pai-av-stat-label">rides in 2025</span>',
    '<span class="pai-av-stat-num">15M</span>\n<span class="pai-av-stat-label">rides in 2025</span>',
    'B14 Waymo rides (card)')

# ============ Audit fixes, batch 3 (Tony's picks, Nov 28): D1 editorial notes ============
rep('<p class="model-name">Release-specific weights</p>\n<p class="model-stat tabnum" style="color:#4BB5AB">Verify artifact and license</p>',
    '<p class="model-name">Muse Wonder</p>\n<p class="model-stat tabnum" style="color:#4BB5AB">Open-weight status not stated</p>',
    'D1 Meta open-weight card')
rep('Announcement does not disclose current ARR; no synthetic multiple.',
    'Announcement does not disclose current ARR.',
    'D1 Harvey note')
rep('Company announcement does not state a valuation. Do not label the demonstrated system a humanoid.',
    'Company announcement does not state a valuation; Bloomberg reported $1.7B.',
    'D1 Rhoda note (also C23)')

# ============ Audit fixes, batch 4 (Tony's picks, Nov 28): D2, D4-D6, D9 ============
rep('<span style="display:block;font-size:0.75rem;font-weight:800;letter-spacing:0.13em;color:#F4B6A9;margin-bottom:0.35rem">NEW AUGUST 3, 2026</span>\n',
    '',
    'D2 stale NEW badge')
rep('<span class="tabnum" style="color:#E07A5F;font-weight:700;font-size:0.875rem">n/d</span>',
    '<span class="tabnum" style="color:#E07A5F;font-weight:700;font-size:0.875rem">not disclosed</span>',
    'D4 Copilot value')
rep('<span class="mf-pill-name">ElevenLabs</span>\n<span class="mf-pill-val tabnum" data-visual-metric="voiceEnterprise">55%</span>',
    '<span class="mf-pill-name">ElevenLabs</span>\n<span class="mf-pill-val tabnum" data-visual-metric="voiceEnterprise">55% enterprise</span>',
    'D4 ElevenLabs label')
rep('<div class="mf-pill" data-tooltip="Cursor: illustrative participant in the stack. No current financial metric is asserted here.">\n<span class="mf-pill-name">Cursor</span>\n<span class="mf-pill-val tabnum">Company example</span>',
    '<div class="mf-pill" data-tooltip="Cursor: ~$4.6B annualized revenue in Q3 2026 (SpaceX 10-Q, annualized by DVC). Mostly end-user seats.">\n<span class="mf-pill-name">Cursor</span>\n<span class="mf-pill-val tabnum">~$4.6B</span>',
    'D5 L5 pill Cursor')
rep('<div class="mf-pill" data-tooltip="Salesforce AI: illustrative participant in the stack. No current financial metric is asserted here.">\n<span class="mf-pill-name">Salesforce AI</span>\n<span class="mf-pill-val tabnum">Company example</span>',
    '<div class="mf-pill" data-tooltip="Salesforce AI: Agentforce ARR above $1.5B (Aug 26, 2026). Enterprise seats plus usage.">\n<span class="mf-pill-name">Salesforce AI</span>\n<span class="mf-pill-val tabnum">$1.5B+</span>',
    'D5 L5 pill Salesforce AI')
rep('<div class="mf-pill" data-tooltip="Grammarly: illustrative participant in the stack. No current financial metric is asserted here.">\n<span class="mf-pill-name">Grammarly</span>\n<span class="mf-pill-val tabnum">Company example</span>',
    '<div class="mf-pill" data-tooltip="Grammarly: More than $700M of annual revenue (Superhuman CEO, Mar 2026), mostly writing-assistant seats.">\n<span class="mf-pill-name">Grammarly</span>\n<span class="mf-pill-val tabnum">$700M+</span>',
    'D5 L5 pill Grammarly')
rep('<div class="mf-pill" data-tooltip="GitHub Copilot: illustrative participant in the stack. No current financial metric is asserted here.">\n<span class="mf-pill-name">GitHub Copilot</span>\n<span class="mf-pill-val tabnum">Company example</span>',
    '<div class="mf-pill" data-tooltip="GitHub Copilot: Microsoft does not disclose GitHub Copilot revenue.">\n<span class="mf-pill-name">GitHub Copilot</span>\n<span class="mf-pill-val tabnum">not disclosed</span>',
    'D5 L5 pill GitHub Copilot')
rep('<div class="mf-pill" data-tooltip="Suno: illustrative participant in the stack. No current financial metric is asserted here.">\n<span class="mf-pill-name">Suno</span>\n<span class="mf-pill-val tabnum">Company example</span>',
    '<div class="mf-pill" data-tooltip="Suno: $300M ARR (CEO, Feb 2026).">\n<span class="mf-pill-name">Suno</span>\n<span class="mf-pill-val tabnum">$300M</span>',
    'D5 L5 pill Suno')
rep('<div class="mf-pill" data-tooltip="Runway: illustrative participant in the stack. No current financial metric is asserted here.">\n<span class="mf-pill-name">Runway</span>\n<span class="mf-pill-val tabnum">Company example</span>',
    '<div class="mf-pill" data-tooltip="Runway: $200M ARR (Bloomberg, Sep 8 2026).">\n<span class="mf-pill-name">Runway</span>\n<span class="mf-pill-val tabnum">$200M</span>',
    'D5 L5 pill Runway')
rep('<div class="mf-pill" data-tooltip="Replit: illustrative participant in the stack. No current financial metric is asserted here.">\n<span class="mf-pill-name">Replit</span>\n<span class="mf-pill-val tabnum">Company example</span>',
    '<div class="mf-pill" data-tooltip="Replit: No 2026 revenue figure disclosed; $9B valuation (Mar 2026).">\n<span class="mf-pill-name">Replit</span>\n<span class="mf-pill-val tabnum">not disclosed</span>',
    'D5 L5 pill Replit')
rep('The Information via Reuters (revenue, Aug 23, 2026)',
    'Semafor (revenue, CEO, Nov 16, 2026)',
    'D6 Perplexity source')
rep('stat-source">Source: Anthropic Series G announcement, 2026</span>\n</div>\n</div>\n<!-- Card 3: Manus -->',
    'stat-source">Source: Anthropic Series G announcement (Feb 2026); amended S-1 (Nov 2026)</span>\n</div>\n</div>\n<!-- Card 3: Manus -->',
    'D6 Claude Code source')
rep('Matched OpenAI o1 on the main reasoning benchmarks',
    'Came close to OpenAI o1 on the main reasoning benchmarks',
    'D9 R1 wording')
rep('Baidu is open-sourcing Ernie.',
    'Baidu open-sourced Ernie in 2025.',
    'D9 Ernie tense')
rep('is the first autonomous market generating real contracted revenue.',
    'is one of the first autonomous markets with real contracted revenue, alongside paid robotaxi rides.',
    'D9 trucking claim')

rep('<span class="pai-av-stat-num">$1B</span>\n<span class="pai-av-stat-label">raised</span>',
    '<span class="pai-av-stat-num">$750M</span>\n<span class="pai-av-stat-label">Series C, plus up to ~$250M from Uber</span>',
    'D9 Waabi raised')
rep('portfolio-domains.js?v=20261119-visual',
    'portfolio-domains.js?v=20261128-d',
    'portfolio-domains cache version (Kerna Laboratories)')

# Comscore behaviour-layer callout: Q2 2026 report (B9-B11)
rep('<!-- The application layer is becoming a behavior layer (Comscore Q1 2026) -->',
    '<!-- The application layer is becoming a behavior layer (Comscore Q2 2026) -->',
    'B9 comment')
rep('ChatGPT still anchors the category — <strong class="tabnum">244M</strong> desktop conversations in March 2026, up <strong class="tabnum">55%</strong> year over year.',
    'ChatGPT still anchors the category, but its lead is narrowing: <strong class="tabnum">168M</strong> desktop conversations in June 2026, and its share of AI prompts fell from <strong class="tabnum">70%</strong> to <strong class="tabnum">50%</strong> between January and June as Gemini rose to <strong class="tabnum">30%</strong>.',
    'B9 ChatGPT desktop')
rep('Claude is the breakout: 22M desktop conversations in March 2026, up 1,858% versus October 2025.',
    'Claude is the breakout: its prompt share rose from 2% to 11% in the first half, with 22.3M desktop conversations in June 2026 after a peak near 40M in April.',
    'B10 Claude desktop')
rep('AI assistant tools reached <strong class="tabnum">36%</strong> of desktop users and <strong class="tabnum">23%</strong> of mobile users in Q1 2026.',
    'AI assistant tools reached <strong class="tabnum">35%</strong> of desktop users and <strong class="tabnum">29%</strong> of mobile users in June 2026.',
    'B11 assistant reach')
rep('<span class="stat-source">Source: <a href="https://www.comscore.com/Insights/Press-Releases/2026/6/Comscore-s-Q1-2026-AI-Intelligence-Report" rel="noopener" target="_blank">Comscore Q1 2026 AI Intelligence Report</a></span>',
    '<span class="stat-source">Source: <a href="https://finviz.com/news/394155/comscores-latest-ai-intelligence-report-shows-competition-intensifying-as-claude-and-gemini-gain-ground-on-chatgpt" rel="noopener" target="_blank">Comscore Q2 2026 AI Intelligence Report</a> (Sep 22, 2026); AI Overviews figure from the <a href="https://www.comscore.com/Insights/Press-Releases/2026/6/Comscore-s-Q1-2026-AI-Intelligence-Report" rel="noopener" target="_blank">Q1 2026 report</a></span>',
    'B9 Comscore source')

# narrative-data.js changed (ElevenLabs label, Harvey and Rhoda notes)
rep('narrative-data.js?v=20261119-visual', 'narrative-data.js?v=20261128-d', 'narrative-data cache version')

# ============ Audit fixes, batch 5 (Tony's picks, Nov 28; source-checked): A11, B19-B21, C5, C6, C9, D7 ============
rep('Total disclosed ecosystem financing: $33.8B in rounds NVIDIA participated in.',
    'NVIDIA’s own filings: it bought $58.1B of equity securities in the nine months to Oct 25, 2026 (vs $4.95B a year earlier) and held $65.5B of private stakes.',
    'A11 NVIDIA total')
rep('Foundation models: $20.9B in round sizes. Apps: $5.3B. Cloud/infra: $3.5B. Robotics: $3.3B. Even fusion energy (Commonwealth Fusion: $863M).',
    'In 2025 the rounds it joined raised about $33.8B in total (round sizes, not NVIDIA’s cheques; DVC tally): foundation models $20.9B, apps $5.3B, cloud/infra $3.5B, robotics $3.3B, even fusion (Commonwealth Fusion, $863M).',
    'A11 NVIDIA 2025 tally caption')
rep('<span class="ew-macro-val tabnum">88%</span>\n<span class="ew-macro-desc">of orgs use AI in at least one function (up from 78%)<span class="ew-macro-src">McKinsey State of AI, Nov 2025</span></span>',
    '<span class="ew-macro-val tabnum">89%</span>\n<span class="ew-macro-desc">of orgs use AI in at least one function (up from 88%)<span class="ew-macro-src">McKinsey State of AI, Aug 2026</span></span>',
    'B19 McKinsey macro cell')
rep('88% of organisations use AI in at least one function (McKinsey, Nov 2025)',
    '89% of organisations use AI in at least one function (McKinsey, Aug 2026)',
    'B19 McKinsey table')
rep('~12B FSD miles (Q2 2026) · 1M unsupervised miles (Sep 2026)',
    '~18B FSD miles (Nov 2026) · ~2M unsupervised robotaxi miles (Q3 2026)',
    'B20 Tesla table')
rep('<span class="pai-av-stat-num">~12B</span>\n<span class="pai-av-stat-label">FSD miles (Q2 2026)</span>',
    '<span class="pai-av-stat-num">~18B</span>\n<span class="pai-av-stat-label">FSD miles (Nov 2026)</span>',
    'B20 Tesla FSD card')
rep('<span class="pai-av-stat-num">1M</span>\n<span class="pai-av-stat-label">unsupervised mi (Sep 2026)</span>',
    '<span class="pai-av-stat-num">~2M</span>\n<span class="pai-av-stat-label">unsupervised mi (Q3 2026)</span>',
    'B20 Tesla unsupervised card')
rep('Tesla says its robotaxis passed 1M unsupervised miles on Sep 3, 2026.</p>',
    'Tesla says its robotaxis passed 1M unsupervised miles on Sep 3 and nearly 2M by Sep 30, 2026.</p>',
    'B20 Tesla card text')
rep('<span class="stat-source">Source: Tesla Q2 2026 Update, Electrek, Sep 2026</span>',
    '<span class="stat-source">Source: Tesla Q3 2026 Update (Oct 21, 2026); Tesla FSD safety tracker, Nov 2026</span>',
    'B20 Tesla source')
rep('<span class="pai-av-stat-num">35</span>\n<span class="pai-av-stat-label">driverless trucks</span>',
    '<span class="pai-av-stat-num">37</span>\n<span class="pai-av-stat-label">driverless trucks (Q3 2026)</span>',
    'B21 Kodiak count')
rep('Driverless trucks run for Atlas Energy in the Permian Basin (100-truck order targeted by mid-2027);',
    'Driverless trucks run for Atlas Energy in the Permian Basin (100-truck order targeted by mid-2027), and DTL Transport signed for 75 more;',
    'B21 Kodiak orders')
rep('<span class="stat-source">Source: Kodiak, Runtime Wire, Oct 2026</span>',
    '<span class="stat-source">Source: Kodiak Q3 2026 results (Nov 5, 2026)</span>',
    'B21 Kodiak source')
rep('The San Francisco Bay Area alone captured <strong class="tabnum" style="color:#4BB5AB">$122B</strong>, more than 75% of US AI funding on Crunchbase’s count.',
    'The San Francisco Bay Area alone raised <strong class="tabnum" style="color:#4BB5AB">$122B</strong> in 2025, more than three quarters of US AI funding (Crunchbase, Dec 2025).',
    'C5 Bay Area period')
rep('<div class="pai-shipment-fill pai-shipment-fill--china" data-width="80">\n<span>China 80%</span>\n</div>\n<div class="pai-shipment-fill pai-shipment-fill--row" data-width="20">\n<span>RoW 20%</span>',
    '<div class="pai-shipment-fill pai-shipment-fill--china" data-width="87">\n<span>China ~87%</span>\n</div>\n<div class="pai-shipment-fill pai-shipment-fill--row" data-width="13">\n<span>RoW ~13%</span>',
    'C6 China share (Omdia)')
rep('<span class="debt-num tabnum">&gt;$85B</span>\n<span class="debt-label">Alphabet borrowings alone since May 2025, including a 100-year bond, plus $20.3B of notes in Q2 2026</span>',
    '<span class="debt-num tabnum">~$100B</span>\n<span class="debt-label">Alphabet debt after ~$20B more issued post-Q1, including a 100-year sterling bond (CFO, Jun 3, 2026); separate from its $84.75B equity raise in June</span>',
    'C9 Alphabet debt vs equity')
rep('<p class="model-name">GPT-6.2 Sol / Luna</p>',
    '<p class="model-name">GPT-6.2 Sol / GPT-6 Luna</p>',
    'D7 OpenAI model names')

# evidence-visuals.js: benchmark table dated (C2)
rep('evidence-visuals.js?v=20261119-visual', 'evidence-visuals.js?v=20261128-d', 'evidence-visuals cache version')

# ============ Slide check fixes that also apply to the report (Nov 29): Crane restart cost and date, Reflection weights ============
rep('data-lenses=\'["485 TWh", "~$16B", "45 GW"]\'',
    'data-lenses=\'["485 TWh", "~$1.6B", "45 GW"]\'',
    'L1 Crane cost (lens value)')
rep('835 MW Three Mile Island Unit 1 restart under a 20-year PPA, about $16B, targeted online 2028.',
    '835 MW Three Mile Island Unit 1 restart under a 20-year PPA, about $1.6B, on track for the second half of 2027 (Constellation, Q3 2026 call).',
    'L1 Crane lens title')
rep('restart, ~$16B, online 2028</span>',
    'restart, ~$1.6B, online targeted H2 2027</span>',
    'L1 Crane energy card')
rep('Announced <strong>Beam</strong> on Oct 5 (501B parameters, 23B active, weights promised later in October, waitlist only);',
    'Announced <strong>Beam</strong> on Oct 5 (501B parameters, 23B active) and released the weights on Oct 16;',
    'Reflection weights released')

# Last: cache version for design-d.js after the cover-module copy change (kept at the end so earlier anchors still match).
s = s.replace('<script src="design-d.js?v=d7"></script>', '<script src="design-d.js?v=d9"></script>')
