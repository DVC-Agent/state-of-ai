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
replace('logo-names.js?v=20261119-visual', 'logo-names.js?v=20261130-d', 'logo-names cache version')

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

# ============ Tony's review, Nov 30: blocks that add nothing ============
# 2 · The Anthropic quarterly-revenue bars open chapter 2 without a point (the run-rate and the S-1 figures are in the stack).
drop('Anthropic: reported quarterly revenue', 'Nov 30 · Anthropic quarterly-revenue bars')
# 5 · The capex chart shows the four guidance midpoints; the switch to published ranges goes.
remove('<div class="capex-gap-toggle">', 'Nov 30 · capex ranges switch')
# 6 · The ring cards repeat the capex chart (each company's share of the same $730B); their note and mismatched FCF source go too.
remove('<div class="fcf-cards">', 'Nov 30 · capex ring cards')
remove('<p class="visual-method">Calendar 2026 guidance midpoints, not free cash flow.', 'Nov 30 · ring-card note', also_comment=False)
remove('<span class="stat-source">Source: Morgan Stanley, BofA, Pivotal Research, Barclays — 2025 actual vs 2026 projected FCF</span>', 'Nov 30 · ring-card source', also_comment=False)

# ============ Tony's review, Nov 30 · 7: the vibe-coding era is over; personal agents replace it ============
# Sources checked Nov 30: TechCrunch Oct 29 (Wabi Series A); Meta newsroom Sep 8 + Q3 call Oct 21 (Muse); Dealroom Sep 30
# (Instinct round; $1.8B raised by personal-agent startups in 2026 vs $620M in 2025); Cognition blog Jul 23 (Poke); GitHub API (OpenClaw stars).
drop('<cite class="ar-quote-cite">— The Vibe Coding Thesis</cite>', 'Nov 30 · vibe-coding quote')
replace('<!-- ═══ BLOCK 3: VIBE CODING ERA (EXPANDED) ═══ -->', '<!-- ═══ BLOCK 3: PERSONAL AGENTS ERA (Nov 30) ═══ -->', 'Nov 30 · block comment')


def agent_card(name, what, figure, src_text, src_url, dvc=False):
    badge = '<span class="badge badge-dvc">DVC</span>\n' if dvc else ''
    return (f'<div class="vibe-card">\n{badge}<strong>{name}</strong>\n<span class="pa-what">{what}</span>\n'
            f'<span class="tabnum">{figure}</span>\n'
            f'<span class="stat-source">Source: <a href="{src_url}" rel="noopener" target="_blank">{src_text}</a></span>\n</div>\n')


replace_element('<div class="subsection anim-fade">\n<h3 class="subsection-title">"VIBE CODING" ERA</h3>',
    '<div class="subsection anim-fade">\n<h3 class="subsection-title">PERSONAL AGENTS ERA</h3>\n'
    '<p class="pa-lead">Agents left the code editor for daily life: they book, buy and message for one person. xAI shipped a personal agent in August 2026, and Meta, Apple and OpenAI in September. Personal-agent startups raised <strong class="tabnum">$1.8B</strong> in 2026 to Sep 30 ($1.4B of it Instinct), against <strong class="tabnum">$620M</strong> in all of 2025.</p>\n'
    '<div class="vibe-grid pa-grid">\n'
    + agent_card('Wabi', 'A personal agent in your messenger that builds mini-apps for you and your group chats', '$1.25B valuation · $55M Series A, Oct 2026',
                 'TechCrunch, Oct 29 2026', 'https://techcrunch.com/2026/10/29/wabi-the-ai-agent-that-builds-mini-apps-now-valued-at-1.25b-after-latest-round/', dvc=True)
    + agent_card('Instinct', 'You text or call it; it uses its own phone and computer to book, buy and pay bills', '$10B valuation · $1B Series C, Sep 2026',
                 'Dealroom, Sep 30 2026', 'https://dealroom.co/charts/personal-ai-agent-startups')
    + agent_card('Poke', 'Lives in your texts and messages you first; bought by Cognition in July 2026', '100M+ messages in three months',
                 'Cognition, Jul 23 2026', 'https://cognition.com/blog/interaction')
    + agent_card('Muse (Meta)', 'Sends email, books travel, fills in forms and buys for you, also inside WhatsApp', '10M+ accounts in the US and Canada, Oct 2026',
                 'Meta Q3 2026 call, Oct 21', 'https://www.ksat.com/business/2026/10/21/meta-q3-revenue-tops-estimates-and-zuckerberg-says-muse-accounts-have-topped-10-million/')
    + agent_card('Dots (OpenAI)', 'An always-on agent with its own cloud computer; it keeps working on your goals when you are not in the chat', 'Launched Sep 29, 2026 · ChatGPT Pro and Business Premium',
                 'TechCrunch, Sep 29 2026', 'https://techcrunch.com/2026/09/29/openai-launches-dots-its-bubbly-agentic-avatar/')
    + agent_card('Grok Bot (xAI)', 'Always-on agents with their own cloud computer; they sign in to your tools and finish the job', 'Beta since Aug 11, 2026 · SuperGrok and Cursor plans',
                 'xAI, Aug 11 2026', 'https://x.ai/news/introducing-grok-bot')
    + '</div>\n<span class="stat-source">Funding totals: <a href="https://dealroom.co/charts/personal-ai-agent-startups" rel="noopener" target="_blank">Dealroom, 49 personal-agent startups, Sep 30 2026</a>.</span>\n</div>',
    'Nov 30 · personal agents era cards')
drop('<span>Real-World Evidence — Vibe Coding in Action</span>', 'Nov 30 · 2025 vibe-coding case studies')
# The coding material that stays now needs its own heading.
replace('<!-- Stat Bar -->\n<div class="ar-stat-bar anim-fade">',
        '<h3 class="subsection-title anim-fade pa-coding-title">CODING AGENTS</h3>\n<div class="ar-stat-bar anim-fade">',
        'Nov 30 · coding agents heading')
replace('<p>But the ceiling is rising faster than the floor.</p><details class="copy-detail"><summary>Context and qualifications</summary><p>While vibe coding democratizes building, advanced practitioners are diverging fast. Anthropic’s',
        '<p>Engineers now manage agents that write the code.</p><details class="copy-detail"><summary>Context and qualifications</summary><p>Anthropic’s',
        'Nov 30 · coding callout lead')

# ============ Tony's review, Nov 30 · 4: Layer 3 shows everyone's capex, so the chip layer below it adds up ============
# DVC count, calendar 2026 (research Nov 30): top four ~$730B (guidance midpoints after Q3 calls: Amazon 220, Alphabet 200,
# Microsoft 170, Meta 140; total capex); Oracle $70B (FY Jun 2026-May 2027, net of prepayments; DCD Sep 10); SpaceX/xAI ~$68B
# (DVC estimate: Q1-Q3 AI capex ~$40B + ~80% of Q4 guide $35-40B; Morningstar, TechCrunch Oct 20); CoreWeave $37-39B (8-K Nov 10);
# Nebius ~$27B (Nov 12); China ~$167B (Rhodium Sep 17: 13 listed firms RMB 932B ~$139B; ByteDance >RMB 200B ~$28B, SCMP).
# Sum ~$1.10T. Dell'Oro (Jun 10) also has 2026 data-centre capex above $1T. Chip share: Bernstein (Nov 2025) accelerators 39%,
# networking ~13%, CPUs ~3% of AI data-centre capex -> 55-60% hardware ~= $600-660B, which covers the ~$520B L2 run-rate.
L3_TITLE = ('DVC count of 2026 data-centre capex, all buyers. The top four, about $730B: Amazon ~$220B, Alphabet $195–205B, Microsoft ~$170B, Meta $135–145B '
            '(guidance midpoints after the Q3 calls; total capex, not only AI). Oracle ~$70B (fiscal year to May 2027, net of customer prepayments), '
            'xAI ~$68B (DVC estimate from SpaceX filings), CoreWeave $37–39B, Nebius ~$27B, China ~$167B (13 listed firms ~$139B per Rhodium; ByteDance ~$28B per press reports). '
            'Not counted: private neoclouds such as Crusoe and Lambda, Gulf and other sovereign projects, data-centre developers, enterprises’ own data centres. '
            'About 55–60% of AI data-centre capex buys accelerators, servers and networking (Bernstein); the rest is buildings, power and cooling. '
            'That $600–660B is what pays for the ~$520B AI-chip run-rate in Layer 2.')
replace('''<span class="mf-layer-rev tabnum" data-lenses='["$730B", "24–41%", "~80%"]' data-lens-titles='["Calendar 2026 issuer guidance after Q3 calls. Arithmetic sum: Amazon 220 + Alphabet 200 + Microsoft 170 + Meta 140, in billions. Mixed accounting scopes, not total AI spend.", ''',
        f'''<span class="mf-layer-rev tabnum" data-lenses='["$1.1T", "24–41%", "~80%"]' data-lens-titles='["{L3_TITLE}", ''',
        'Nov 30 · L3 Scale lens: $1.1T all buyers')
replace('title="Calendar 2026 issuer guidance after Q3 calls. Arithmetic sum: Amazon 220 + Alphabet 200 + Microsoft 170 + Meta 140, in billions. Mixed accounting scopes, not total AI spend.">$730B</span>',
        f'title="{L3_TITLE}">$1.1T</span>',
        'Nov 30 · L3 headline value')
replace('''data-lenses='["2026 capex guidance, top four", ''', '''data-lenses='["2026 data-centre capex, all buyers", ''', 'Nov 30 · L3 caption (lens data)')
replace('>2026 capex guidance, top four</span>', '>2026 data-centre capex, all buyers</span>', 'Nov 30 · L3 caption (initial text)')
replace('''data-lenses='["Different scopes, not a revenue multiple", ''', '''data-lenses='["55–60% buys chips, servers, networking", ''', 'Nov 30 · L3 qualifier (lens data)')
replace('>Different scopes, not a revenue multiple</span>', '>55–60% buys chips, servers, networking</span>', 'Nov 30 · L3 qualifier (initial text)')


def layer_lens_title(layer, k):
    """The k-th lens tooltip of a Follow the Money layer header, as it stands now."""
    i = once(f'<div class="mf-layer mf-layer--{layer} ')
    j = s.index('mf-expand-hint', i)
    m = re.search(r"data-lens-titles='(\[.*?\])'", s[i:j])
    assert m, f'no lens titles in layer {layer}'
    import json as _json
    return _json.loads(m.group(1))[k]


# ============ Tony's review, Nov 30 · 3: Layer 5 is what users pay for AI, counted once; Layer 4 is the labs' part of it ============
# Apps pay the labs for inference, so app revenue (old L5) and lab API revenue (old L4) overlapped. Now (annualized, autumn 2026):
# labs ~$151B on one basis, partner sales included (Anthropic $81B run-rate Oct 31; OpenAI ~$70B end-Sep grossed up the way Anthropic
# counts, FT Oct 8 -- its own net figure is ~$50B; audit item 1) + AI-native apps ~$13.1B + incumbents' AI ~$3.4B
# - ~$7B the apps pass to the labs as API fees (research Nov 30: 40-60% of AI-native app revenue, coding apps 80-100%, other apps
# 25-45% per ICONIQ State of AI Jul 2026 and Lovable's 65% margin target; incumbents 10-30%, a guess) = ~$160.5B -> "$160B+".
# L4 = $151B+, about 94% of the counted total, shown as part of L5 rather than added to it.
L5_TITLE = ('DVC count of what people and businesses pay for AI, annualized, autumn 2026, each dollar counted once. '
            'The labs, about $151B on one basis, partner sales included: Anthropic’s $81B run-rate at Oct 31 (amended S-1) and OpenAI’s ~$70B at the end of September '
            'as investors gross it up to Anthropic’s basis (Axios, Sep 29; OpenAI’s own net figure is ~$50B, FT, Oct 8), consumer and business together. '
            'AI-native apps, about $13B (Cursor ~$4.6B; Higgsfield, Cognition and Perplexity about $1B each; 15 more), and incumbents’ disclosed AI revenue, about $3.4B '
            '(Salesforce Agentforce, Workday, Adobe, Kling). Less about $7B the apps pass on to the labs as API fees (DVC estimate: 40–60% of AI-native app revenue, '
            'more for coding agents), which the labs’ revenue already includes. A floor: Gemini, Microsoft 365 Copilot, xAI, Midjourney and other undisclosed revenue are not counted.')
rep(layer_lens_title(5, 0), L5_TITLE, 'Nov 30 · L5 Scale tooltip (lens + title)', n=2)
rep('''data-lenses='["$55B+", "30–75%", "56.8%"]\'''', '''data-lenses='["$160B+", "30–60%", "56.8%"]\'''', 'Nov 30 · L5 lens values')
rep('>$55B+</span>', '>$160B+</span>', 'Nov 30 · L5 headline value')
rep(layer_lens_title(5, 1),
    'DVC estimate of the share of an AI app’s revenue that goes to inference, 2026. ICONIQ’s State of AI (July 2026) projects a 53% average gross margin for AI products; '
    'Lovable targets 65%; coding agents such as Cursor spend 90% or more. The $1 Journey follows the rest of the dollar.',
    'Nov 30 · L5 Economics tooltip')
rep('''data-lenses='["disclosed AI-app revenue, 2026", ''', '''data-lenses='["what users pay for AI, 2026", ''', 'Nov 30 · L5 caption (lens data)')
rep('>disclosed AI-app revenue, 2026</span>', '>what users pay for AI, 2026</span>', 'Nov 30 · L5 caption (initial text)')
rep('''data-lenses='["DVC count; a floor, API excluded", ''', '''data-lenses='["DVC count; a floor, nothing counted twice", ''', 'Nov 30 · L5 qualifier (lens data)')
rep('>DVC count; a floor, API excluded</div>', '>DVC count; a floor, nothing counted twice</div>', 'Nov 30 · L5 qualifier (initial text)')

L4_TITLE = ('DVC count of the model labs’ revenue, annualized, autumn 2026, on one basis with partner sales included: Anthropic $81B (run-rate at Oct 31, amended S-1) '
            'and OpenAI ~$70B (end of September; ~$50B on OpenAI’s own net basis; FT, Oct 8), consumer subscriptions, business plans and API together. '
            'This is the labs’ part of the $160B+ users pay in Layer 5, not an amount on top: more than nine in ten counted dollars reach the two labs, '
            'directly or through apps’ API fees. A floor: Google, xAI, Mistral, Cohere and open-model hosts do not disclose comparable revenue.')
rep(layer_lens_title(4, 0), L4_TITLE, 'Nov 30 · L4 Scale tooltip (lens + title)', n=2)
rep('''data-lenses='["$89B+", "−$567M", "$8 / $40"]\'''', '''data-lenses='["$151B+", "−$567M", "$8 / $40"]\'''', 'Nov 30 · L4 lens values')
rep('>$89B+</span>', '>$151B+</span>', 'Nov 30 · L4 headline value')
rep('''data-lenses='["lab API and enterprise revenue, 2026", ''', '''data-lenses='["lab revenue, 2026; part of Layer 5", ''', 'Nov 30 · L4 caption (lens data)')
rep('>lab API and enterprise revenue, 2026</span>', '>lab revenue, 2026; part of Layer 5</span>', 'Nov 30 · L4 caption (initial text)')

# L2 Economics lens: the latest quarter's margin (NVIDIA IR, Nov 17: GAAP 74.8%, non-GAAP 74.9%), as the $1 Journey uses.
rep(layer_lens_title(2, 1), 'NVIDIA GAAP gross margin in the quarter to Oct 25, 2026 (Q3 FY2027, reported Nov 17); 71.1% for the full FY2026. Company release.',
    'Nov 30 · L2 Economics tooltip')
rep('''data-lenses='["$520B+", "71.1%", "$1T+"]\'''', '''data-lenses='["$520B+", "74.8%", "$1T+"]\'''', 'Nov 30 · L2 lens values')
rep('"NVIDIA gross margin, FY2026"', '"NVIDIA gross margin, Q3 FY2027"', 'Nov 30 · L2 Economics caption')

# ============ Tony's review, Nov 30 · 1: the $1 Journey shows measured margins again, not a calculator ============
# Research Nov 30 (S-1 and NVIDIA figures re-read at the source): each step is a share of the one above; energy is a share of the compute bill.
#  1 inference 30-60c: ICONIQ State of AI (Jul 2026) avg AI-product gross margin 53% projected for 2026; Lovable 65% target; Cursor below zero (Q to Jan 2026).
#  2 lab compute 17-35c: Anthropic S-1/A-3 (Nov 17) compute and infrastructure $18,808M of $33,242M (57%), 9M 2026; cost of revenue $4,812M (14.5%) -> 4-9c serves payers.
#  3 hardware 6-16c: depreciation 46% of revenue at CoreWeave (10-Q Q3 2026), 36% at Nebius (Q3 2026 6-K); x 17-35c.
#  4 NVIDIA 3-10c: GPUs ~70-80% of rack cost (HSBC via 24/7 Wall St, Sep 15) x 74.8% GAAP GM (Q3 FY2027, Nov 17) x 6-16c.
#  5 energy 1-5c: power 7% (Epoch AI, May 14) to ~14% (Foxconn, Jun 20) of yearly data-centre cost, x 17-35c.
def journey_step(color, amount, title, note):
    return (f'<div class="mf-journey-step" style="--step-color:{color}">\n<span class="mf-journey-amount tabnum">{amount}</span>\n'
            f'<span class="mf-journey-text"><strong>{title}</strong><small>{note}</small></span>\n</div>\n')


JOURNEY_ARROW = '<div class="mf-journey-arrow">↓</div>\n'
replace_element('<div class="mf-journey-overlay" id="mfJourneyOverlay">',
    '<div class="mf-journey-overlay" id="mfJourneyOverlay">\n<div class="mf-journey-inner mf-journey-inner--chain">\n'
    '<div class="mf-journey-title">Where does <span class="accent-gold">$1</span> of AI revenue go?</div>\n'
    '<p class="mf-journey-lead">Follow one dollar a user pays an AI app down the stack. Measured margins, 2026.</p>\n'
    '<div class="mf-journey-steps">\n'
    + journey_step('#FFD720', '$1.00', 'A user pays an AI app', 'Subscription or usage fee.')
    + JOURNEY_ARROW
    + journey_step('#4BB5AB', '30–60¢', 'The app pays a model lab for inference',
                   'AI products average a projected 53% gross margin in 2026 (ICONIQ). Coding agents pay 90¢ or more.')
    + JOURNEY_ARROW
    + journey_step('#8CC0EE', '17–35¢', 'The lab spends it on compute',
                   'Anthropic spends 57% of revenue on compute (S-1, nine months to Sep 30). Only 4–9¢ serves the paying user; the rest trains models and serves free users.')
    + JOURNEY_ARROW
    + journey_step('#2080D6', '6–16¢', 'The cloud buys GPUs, servers and networks',
                   'Hardware depreciation is 36–46% of a cloud’s revenue (Nebius, CoreWeave, Q3 2026). CoreWeave keeps about 6¢ of operating profit per dollar.')
    + JOURNEY_ARROW
    + journey_step('#E07A5F', '3–10¢', 'NVIDIA’s gross profit',
                   'GPUs are 70–80% of a rack’s cost; NVIDIA’s gross margin was 74.8% in the quarter to Oct 25, 2026.')
    + JOURNEY_ARROW
    + journey_step('#F4B6A9', '1–5¢', 'Energy', 'Power is 7–14% of a data centre’s yearly cost.')
    + '</div>\n'
    '<p class="mf-journey-note">Each step is a share of the one above; energy is a share of the compute bill. Ranges, not one company. '
    'Most chip spending is paid from capex ahead of revenue, so NVIDIA earns far more than this chain shows. Sources: '
    '<a href="https://www.iconiq.com/growth/reports/state-of-ai-2026" rel="noopener" target="_blank">ICONIQ</a> · '
    '<a href="https://www.sec.gov/Archives/edgar/data/2130357/000162828026074338/anthropicpbc-sx1ax3.htm" rel="noopener" target="_blank">Anthropic S-1/A</a> · '
    '<a href="https://www.sec.gov/Archives/edgar/data/1769628/000176962826000465/crwv-20260930.htm" rel="noopener" target="_blank">CoreWeave 10-Q</a> · '
    '<a href="https://www.sec.gov/Archives/edgar/data/0001513845/000110465926126008/tm2629571d1_ex99-1.htm" rel="noopener" target="_blank">Nebius Q3</a> · '
    '<a href="https://investor.nvidia.com/news/press-release-details/2026/NVIDIA-Announces-Financial-Results-for-Third-Quarter-Fiscal-2027/default.aspx" rel="noopener" target="_blank">NVIDIA Q3 FY2027</a> · '
    '<a href="https://epoch.ai/data-insights/ai-datacenter-cost-breakdown" rel="noopener" target="_blank">Epoch AI</a></p>\n'
    '<button class="mf-journey-close" id="mfJourneyClose">× Close</button>\n</div>\n</div>',
    'Nov 30 · $1 Journey: measured margin chain')
rep('visual-edit.js?v=20261119-visual-d4', 'visual-edit.js?v=20261130-d', 'Nov 30 · visual-edit.js cache version (sliders gone)')
rep('design-d.css?v=d14', 'design-d.css?v=d16', 'Nov 30 · design-d.css cache version (journey chain, agent cards)')

# ============ Logic audit, Nov 30 (Tony's picks: all but 3, 11, 12; the three "Where the money flows" rivers stay untouched) ============
# ---- Group A · figures that contradicted each other ----
# 2 · The application-layer thesis stays as Nick wrote it (Tony, Nov 30: with ChatGPT and Claude counted as applications it holds);
# one sentence ties it to the figures beside it, and the first tile shows the API pass-through.
rep('<p class="d-lede">Top AI application companies by annualized recurring revenue. The application layer is the fastest-growing segment of AI revenue; in every past computing wave it is where most value accrued.</p>',
    '<p class="d-lede">Top AI application companies by annualized revenue. The application layer is the fastest-growing segment of AI revenue; in every past computing wave it is where most value accrued. Counting ChatGPT and Claude, users pay AI applications about $57B a year; AI-native apps outside the labs are about $13B of that.</p>',
    'audit 2 · application-layer intro: thesis kept, tied to the figures')
rep('<div><strong class="tabnum">~$35B</strong><span>flows to inference and infrastructure: 30–75% of app revenue is consumed by compute</span></div>',
    '<div><strong class="tabnum">~$7B</strong><span>of app revenue goes back to the labs as API fees: 40–60% for AI-native apps, more for coding agents (DVC estimate)</span></div>',
    'audit 2 · pass-through tile')
# 5 · One IEA series for data-centre electricity (485 TWh in 2025 -> 950 TWh in 2030, shown in the stack); the older 460/1,000/1,300 row goes.
rep(' Data center electricity: 460 TWh (2024) → 1,000 TWh (2030) → 1,300 TWh (2035).', '', 'audit 5 · second TWh series')
# 7 · Baidu Apollo Go: 30 cities everywhere (Baidu Q3 2026 results).
rep('<span class="pai-av-stat-num">28</span>\n<span class="pai-av-stat-label">cities worldwide</span>',
    '<span class="pai-av-stat-num">30</span>\n<span class="pai-av-stat-label">cities worldwide</span>', 'audit 7 · Baidu cities')
# 8 · Waymo's ~500K rides a week is its last disclosure (March 27), not a measured plateau.
rep('The 1M rides/week year-end target needs a 2× from ~500K, which has been flat since March.',
    'The 1M rides/week year-end target needs a 2× from ~500K, the last figure Waymo disclosed (March 27).', 'audit 8 · Waymo card')
rep('Waymo already delivers ~500,000 paid rides per week with ~3,871 vehicles',
    'Waymo delivered ~500,000 paid rides per week at its last disclosure (March 2026), with ~3,871 vehicles', 'audit 8 · Waymo hypothesis')
# 14, 15 · Macro tiles: the Ramp figure once; the Gartner total (hardware and construction included) is not comparable with Layer 5.
drop('of businesses in Ramp’s October sample pay for AI', 'audit 14 · duplicate Ramp tile')
drop('projected worldwide AI spending in 2026', 'audit 15 · Gartner tile')
# 17 · The subscriptions thesis stays (Tony, Nov 30: a flat subscription is an on-ramp; the revenue does not cover the compute behind it).
# Figures: subscriptions ~$40B a year for the two labs; Anthropic compute $9,863M in Q3 (S-1/A), against $14-17B a year of Claude subscriptions.
rep('<p class="biz-paradigm-desc">Useful on-ramp / distribution bundle — not the value-capture engine.</p>',
    '<p class="biz-paradigm-desc">Useful on-ramp / distribution bundle — not the value-capture engine. ChatGPT and Claude subscriptions bring about $40B a year, while Anthropic’s compute bill alone was $9.9B in Q3, more than twice its subscription revenue.</p>',
    'audit 17 · subscriptions card: thesis kept, with the figures behind it')
# 18 · One spelling for Higgsfield's run-rate; ElevenLabs shows revenue like its neighbours.
rep('<span class="mf-pill-val tabnum" data-visual-metric="voiceEnterprise">55% enterprise</span>', '<span class="mf-pill-val tabnum">$600M</span>', 'audit 18 · ElevenLabs pill value')
rep('data-tooltip="55% · Revenue mix disclosed September 30, 2026. Enterprise share of company revenue, not share of the voice market.">\n<span class="mf-pill-name">ElevenLabs</span>',
    'data-tooltip="ElevenLabs: $600M ARR (CEO, Sep 24 2026); 55% of revenue from enterprise (Sep 30 2026).">\n<span class="mf-pill-name">ElevenLabs</span>', 'audit 18 · ElevenLabs pill tooltip')
# ---- Group B · blocks that said nothing ----
# 28 · The Counterpoint ARPU note explained why it showed no numbers.
drop('<strong>Eyeballs vs wallets.</strong>', 'audit 28 · Eyeballs vs wallets')
# 30 · Pills without a figure.
remove('<div class="mf-pill" data-tooltip="GitHub Copilot: Microsoft does not disclose GitHub Copilot revenue.">', 'audit 30 · L5 GitHub Copilot pill', also_comment=False)
remove('<div class="mf-pill" data-tooltip="Replit: No 2026 revenue figure disclosed; $9B valuation (Mar 2026).">', 'audit 30 · L5 Replit pill', also_comment=False)
drop('ARR not printed — no first-party disclosure', 'audit 30 · revenue-row GitHub Copilot pill')
# ---- Group C · charts and controls without a point ----
# 32 · Five round sizes are not a valuation cascade.
drop('Selected financing checks · different transaction types', 'audit 32 · financing-checks bar chart')
# 33 · A two-bar chart repeated the 485 -> 950 TWh line of the stack (visual-charts.js now skips a missing canvas).
drop('<h3 class="chart-title">Data-center electricity: observed baseline and outlook</h3>', 'audit 33 · two-bar electricity chart')
# 35 · Capex chart: the Oracle "FY scope" button did nothing; the yellow note repeated the chart note and cited April sources for Q3 figures.
remove('<button class="capex-tog active" data-company="oracle"', 'audit 35 · Oracle button', also_comment=False)
drop('Selected issuers use different lease and reporting scopes. The comparison is calendar-year guidance, not AI revenue.', 'audit 35 · repeated capex note')
# 37 · Third-party market projections.
drop('AV market 2024→2032 (78.5% CAGR)', 'audit 37 · AV market CAGR cell')
rep('Source: ARK Invest, Waymo, Tesla, Grand View Research, 2025–2026', 'Source: ARK Invest, Waymo, Tesla, 2025–2026', 'audit 37 · per-mile source')
remove('<div class="pai-market-arrow anim-fade">', 'audit 37 · humanoid $0.5B to $5T projection')
# ---- Group D · stale ----
# 44 · Groq is inside NVIDIA's own inference architecture now (licence and acqui-hire, Dec 2025).
rep('<span class="chip">Cerebras</span><span class="chip">Groq LPU</span>', '<span class="chip">Cerebras</span>', 'audit 44 · Groq out of challengers')
# 46 · The Business Models lead stays as Nick wrote it (Tony, Nov 30: a public valuation is not a business model; the thesis is about models still to come).
# 47 · "Branding restraint" (Mythos, GPT-5.5-Cyber) is two model generations old.
drop('A new pattern: branding restraint.', 'audit 47 · branding restraint')
# ---- Group E · text ----
# 50 · The ads card opened with a compute-spend projection; the industrial intro had a sentence fragment; the pill legend names all four types.
rep('<strong>OpenAI</strong> — Projects ~$856B of compute and infrastructure spend through 2030 (FT, Sep 2026). Launched ChatGPT ads Feb 2026.',
    '<strong>OpenAI</strong> — Launched ChatGPT ads Feb 2026.', 'audit 50 · ads card opener')
rep(' A historical 2025 industrial spending model. Click the flows to explore buyers, cost pools and the AI opportunity.',
    ' The river below is a historical 2025 spending model: click the flows to explore buyers, cost pools and the AI opportunity.', 'audit 50 · industrial intro fragment')
rep('</strong> = Most revenue from consumers/enterprise seats</p>',
    '</strong> = Most revenue from consumers/enterprise seats \xa0|\xa0 <strong>Mixed</strong> = both \xa0|\xa0 <strong>Enterprise</strong> = sold to companies</p>', 'audit 50 · pill legend')
rep('visual-charts.js?v=20261119-visual', 'visual-charts.js?v=20261130-d', 'audit · visual-charts cache version')

# ---- Logic audit, batch 2 ----
# 9 · OpenClaw appears once (agent landscape), with the Nov 30 star count from the GitHub API.
rep('~392K GitHub stars', '~395K GitHub stars', 'audit 9 · OpenClaw stars (card)')
rep('The repository has about <strong>392K stars</strong>', 'The repository has about <strong>395K stars</strong> (Nov 30)', 'audit 9 · OpenClaw stars (text)')
# 10 + 40 · Export-control timeline: DeepSeek belongs to January 2025; 2026 carries the Nov 16 rule (Nov 19 edition, wire reports).
rep('<span class="geo-year">2024</span>\n<p>DeepSeek proves constraints accelerate innovation</p>',
    '<span class="geo-year">2024</span>\n<p>December: controls extended to high-bandwidth memory and more chip-making tools</p>', 'audit 10 · timeline 2024')
rep('<p>Three-tier diffusion framework proposed in January, rescinded in May; replaced by case-by-case licensing</p>',
    '<p>January: DeepSeek-R1 shows the controls did not stop China’s labs. A three-tier diffusion framework is proposed in January and rescinded in May, replaced by case-by-case licensing</p>', 'audit 10 · timeline 2025')
rep('<p>Bifurcated AI ecosystem solidifying — two dominant stacks plus contested middle</p>',
    '<p>November 16: Commerce requires licences for advanced-chip exports to Indonesia, Malaysia, Singapore, Thailand and Brazil, and closes remote access by Chinese AI developers to data centres in third countries (reported by wire services)</p>', 'audit 10+40 · timeline 2026: Nov 16 chip rule')
# 21 · Capex mix with figures instead of three "Scenario" labels (Bernstein, Nov 2025, via Investing.com; Epoch AI, May 14 2026).
replace_element('<div class="mf-capex-breakdown">',
    '<div class="mf-capex-breakdown">\n<h4>Where AI data-centre capex goes</h4>\n<div class="mf-donut-row">\n'
    '<div class="mf-donut-item" style="--donut-color:#E07A5F"><div class="mf-donut-bar" style="width:39%"></div><span>Accelerators (GPUs, custom chips)</span><span class="tabnum">39%</span></div>\n'
    '<div class="mf-donut-item" style="--donut-color:#2080D6"><div class="mf-donut-bar" style="width:33%"></div><span>Power and mechanical</span><span class="tabnum">~33%</span></div>\n'
    '<div class="mf-donut-item" style="--donut-color:#4BB5AB"><div class="mf-donut-bar" style="width:13%"></div><span>Networking</span><span class="tabnum">~13%</span></div>\n'
    '<div class="mf-donut-item" style="--donut-color:#8CC0EE"><div class="mf-donut-bar" style="width:4%"></div><span>Cooling</span><span class="tabnum">~4%</span></div>\n'
    '<div class="mf-donut-item" style="--donut-color:#A0A8BC"><div class="mf-donut-bar" style="width:3%"></div><span>CPUs</span><span class="tabnum">~3%</span></div>\n'
    '</div>\n<p class="d-note">Bernstein, Nov 2025; the rest is land, shell and fit-out. Epoch AI (May 2026) puts all IT hardware at 69% of upfront cost.</p>\n</div>',
    'audit 21 · capex mix with figures')
rep('<div class="mf-capex-timeline">\n<span class="tabnum">2024: $224B</span>', '<div class="mf-capex-timeline">\n<span>Top four:</span>\n<span class="tabnum">2024: $224B</span>', 'audit 21 · capex trend labelled top four')
# 23 · App economics as margins (ICONIQ State of AI, Jul 2026; Sifted on Lovable's deck; The Information and Sacra on Cursor).
replace_element('<div class="mf-margin-detail">',
    '<div class="mf-margin-detail">\n'
    '<div class="mf-margin-row"><span>Traditional SaaS</span><span class="tabnum">70–80% gross margin</span><span>The comparison point</span></div>\n'
    '<div class="mf-margin-row"><span>AI products, average</span><span class="tabnum accent-teal">53%</span><span>Projected for 2026, up from 45% in 2025 (ICONIQ, ~300 builders)</span></div>\n'
    '<div class="mf-margin-row"><span>Lovable</span><span class="tabnum accent-gold">65% target</span><span>Target for H2 2026 in its investor deck (Sifted)</span></div>\n'
    '<div class="mf-margin-row"><span>Cursor</span><span class="tabnum accent-coral">about zero</span><span>−23% in the quarter to Jan 2026; slightly positive by April (The Information, Sacra)</span></div>\n'
    '</div>', 'audit 23 · app margins with figures')
# 31 · Agent-use bars: each bar is its own percentage; the two rows without a number go.
rep('style="--target-width:92%">\n<span class="ar-task-value tabnum">44% of AI app spend</span>', 'style="--target-width:44%">\n<span class="ar-task-value tabnum">44% of AI app spend</span>', 'audit 31 · coding bar width')
rep('style="--target-width:40%">\n<span class="ar-task-value tabnum">19% of adults</span>', 'style="--target-width:19%">\n<span class="ar-task-value tabnum">19% of adults</span>', 'audit 31 · personal-productivity bar width')
drop('<span class="ar-task-value tabnum">Core use case</span>', 'audit 31 · row without a number (research)', 'div', 3)
drop('<span class="ar-task-value tabnum">Emerging</span>', 'audit 31 · row without a number (home automation)', 'div', 3)
# 34 · The incumbents matrix says what its order and bars are.
rep('<div aria-hidden="true" class="inc-detail" id="incDetail">',
    '<p class="d-note inc-matrix-note">Columns are in the order of DVC’s view of each company’s AI position today. Bar length is our judgment of strength on that row, not a measured score.</p>\n<div aria-hidden="true" class="inc-detail" id="incDetail">',
    'audit 34 · matrix legend, under the matrix')
# 36 + 40 · "Who is funding the buildout?" answers its question with the November facts (Nov 19 edition: LSEG via Finimize, Meta Q3, IFR, Alphabet Q3).
rep('<p style="color:#A0A8BC;font-size:0.875rem;margin:0 0 1.25rem;max-width:680px">Capital commitments and cash generation must be underwritten separately.</p>',
    '<p style="color:#A0A8BC;font-size:0.875rem;margin:0 0 1.25rem;max-width:680px">Until this year the buildout ran on the companies’ own cash flow. In 2026 the gap is filled with record bond sales and new equity.</p>',
    'audit 36 · funding lead')
replace_element('<div class="debt-ticker anim-fade">',
    '<div class="debt-ticker anim-fade">\n<div class="debt-ticker-inner">\n'
    '<div class="debt-stat">\n<span class="debt-num tabnum">$370.7B</span>\n<span class="debt-label">US investment-grade bonds sold by hyperscalers in 2026 through Nov 4, about a fifth of all US supply; Microsoft sold $25B, its first US deal since 2017</span>\n</div>\n<div class="debt-divider"></div>\n'
    '<div class="debt-stat">\n<span class="debt-num tabnum">$37.5B</span>\n<span class="debt-label">Meta equity and equity-linked raise in Q3, the first phase of a plan of up to $97.5B; Alphabet raised $84.75B of equity in June</span>\n</div>\n<div class="debt-divider"></div>\n'
    '<div class="debt-stat">\n<span class="debt-num tabnum">−$9.1B</span>\n<span class="debt-label">Alphabet free cash flow in Q3, a second negative quarter, with $0 of buybacks (Q3 2025: $11.5B)</span>\n</div>\n'
    '</div>\n<span class="stat-source">Sources: LSEG via Finimize · Meta Q3 2026 · IFR (Meta equity) · Alphabet Q3 2026 · The Next Web (Microsoft bond), Oct–Nov 2026</span>\n</div>',
    'audit 36 · funding figures')
# 38 · The jobs block (2024–25 headlines, a March 2026 hiring snapshot) leaves the investing chapter.
remove('<div class="gr-wrap anim-fade">', 'audit 38 · The Great Reallocation')
# 40 · November news the report did not carry (figures from the fact-checked Nov 19 edition).
rep('<h3 class="subsection-title">SILICON CHALLENGERS</h3>',
    '<p class="d-lede">NVIDIA reported $115.8B of revenue for the quarter to Oct 25, above its own guide, and guided the next quarter to $130B. Six days earlier Jensen Huang resigned as CEO, president and director; CFO Colette Kress is interim CEO (8-K, Nov 11).</p>\n<h3 class="subsection-title">SILICON CHALLENGERS</h3>',
    'audit 40 · NVIDIA quarter and Huang exit')
rep('and 64% in Q3 2026 ($102B of $159B, Crunchbase).',
    'and 64% in Q3 2026 ($102B of $159B, Crunchbase). In October AI took 66% of $59B, led by DeepSeek’s $15.9B round at a $90B valuation (Crunchbase, Nov 3).',
    'audit 40 · October venture')
rep('<span class="pai-stat-num">$18.8B</span>\n<span class="pai-stat-label">Robotics VC in 2026 by mid-June <span class="pai-up">vs $15B in all of 2025</span></span>\n<span class="stat-source">Source: Crunchbase, Jun 22 2026</span>',
    '<span class="pai-stat-num">$11.9B</span>\n<span class="pai-stat-label">Humanoid funding in 2026 to Nov 23 <span class="pai-up">vs $4.8B in all of 2025</span></span>\n<span class="stat-source">Source: Dealroom, Nov 23 2026</span>',
    'audit 40+43 · humanoid funding stat')
# 41 · DeepSeek: one paragraph, then and now; the January 2025 detail (o1 benchmarks, Qwen 2.5, the NVIDIA sell-off) goes.
rep('<p class="d-lede anim-fade">In January 2025 DeepSeek-R1 showed that efficiency gains, better architectures and RL-heavy post-training can narrow the frontier with much less capital than the market had assumed.</p>',
    '<p class="d-lede anim-fade">DeepSeek is the reference case. In January 2025 its R1 model showed that efficiency gains and RL-heavy post-training can narrow the frontier with far less capital. In October 2026 it raised $15.9B at a $90B valuation, the largest private round by a Chinese technology company (Crunchbase, Nov 3); its current open model is V4.1-Flash, under an MIT licence.</p>',
    'audit 41 · DeepSeek then and now')
remove('<details class="d-fold"><summary>DeepSeek, January 2025: the figures and the full story</summary>', 'audit 41 · DeepSeek January 2025 detail', also_comment=False)
# 45 + 49 · The Mac mini household day folds; its repeated 81.1% line goes.
rep(' Cloud still held 81.1% of agent market share in 2025. The day below is an illustrative community setup.', ' The day below is an illustrative community setup.', 'audit 49 · repeated cloud-share line')
wrap(once('<!-- ═══ BLOCK 7: SMART HOME USE CASE TIMELINE ═══ -->'), enc('↓ Skip to Infrastructure', 'div', 1),
     'A day with a household agent: an illustrative Mac mini setup', 'audit 45 · Mac mini household day')
# 49 · Told once: the Cursor deal (kept in the Cursor card and Coalitions) and the 42% figure.
drop('<p>Compute access was part of the price.</p>', 'audit 49 · repeated Cursor deal callout')
rep('More on coding agents: code as a throwaway artifact, compute access in the Cursor deal, the governed agent stack, open-source speed',
    'More on coding agents: code as a throwaway artifact, the governed agent stack, open-source speed', 'audit 49 · fold summary')
rep('fact rather than a maintained asset. <span class="tabnum" style="color:#FFD720">42%</span> of all committed code is now AI-generated <em>or significantly AI-assisted</em> (SonarSource, survey of ~1,150 developers, Jan 2026); developers themselves forecast',
    'fact rather than a maintained asset. In the SonarSource survey behind the 42% figure (~1,150 developers, Jan 2026), developers themselves forecast', 'audit 49 · repeated 42%')

# ---- Logic audit, batch 3 (research Nov 30: vendor pricing pages, model cards, Hugging Face, Artificial Analysis) ----
# 24 · Every model card carries a price or a licence instead of a placeholder; Google's flagship is Gemini 4 Carbon (GA Nov 10).
def model_card(name, stat, tip, new_name=None, nth=0):
    global s
    key = f'<p class="model-name">{name}</p>'
    hits = [m.start() for m in re.finditer(re.escape(key), s)]
    assert len(hits) > nth, f'model card {name!r}: {len(hits)} found'
    start = s.rfind('<div class="model-card"', 0, hits[nth]); end = element_end(s, start)
    card = s[start:end]
    assert "'" not in tip
    card, n1 = re.subn(r"""data-tip=(?:'[^']*'|"[^"]*")""", lambda m: f"data-tip='{tip}'", card, count=1)
    card, n2 = re.subn(r'(<p class="model-stat[^>]*>)(.*?)(</p>)', lambda m: m.group(1) + stat + m.group(3), card, count=1, flags=re.S)
    assert n1 == 1 and n2 == 1, f'model card {name!r}: tip {n1}, stat {n2}'
    if new_name:
        card = card.replace(key, f'<p class="model-name">{new_name}</p>')
    s = s[:start] + card + s[end:]
    log.append(f'model card: {name} -> {new_name or name}: {stat}')


model_card('Gemini 4 Argon', '$4 / $20 from Dec 1', 'Gemini 4 Carbon, generally available since Nov 10, 2026: $2 / $10 per 1M input / output tokens through Nov 30, then $4 / $20. Google AI Studio pricing, checked Nov 30.', new_name='Gemini 4 Carbon')
model_card('Grok 4.7', '$2 / $6', 'Grok 4.7: $2 / $6 per 1M input / output tokens for prompts under 200K, $4 / $12 above. xAI documentation, checked Nov 30, 2026.')
model_card('Nova 2 Pro', '$1.25 / $10 · preview', 'Amazon Nova 2 Pro: $1.25 / $10 per 1M input / output tokens, still labelled Preview. Price per Artificial Analysis, checked Nov 30, 2026.')
model_card('Muse Wonder', '$4 / $20 · closed weights', 'Meta Muse Wonder (Oct 12, 2026): $4 / $20 per 1M input / output tokens; weights are not released. The Batch, Oct 23, 2026.', nth=0)
model_card('Muse Wonder', '816B · Muse licence', 'Muse Spark Open: 816B parameters under the Muse Model licence, free for companies under $20M of revenue. The only Muse model with released weights. The Batch, Oct 23, 2026.', new_name='Muse Spark Open', nth=1)
model_card('Qwen3.8 2.4T', '2.4T · custom licence', 'Qwen3.8-2.4T-A95B: 2.4T parameters, 95B active, under a custom Qwen licence (Aug 2026). The 27B variant is Apache 2.0. Hugging Face, checked Nov 30, 2026.')
model_card('GLM-5.3', 'Custom GLM licence', 'GLM-5.3: weights released Aug 25, 2026 under a custom GLM-5.3 licence; API $1.40 / $4.40 per 1M tokens. Checked Nov 30, 2026.')
model_card('Kimi K3', '2.8T · Kimi licence', 'Kimi K3: 2.8T parameters, 104B active; weights released Jul 27, 2026 under a custom MIT-like licence (large model-as-a-service businesses need a separate agreement). VentureBeat.')
model_card('Medium 3.5', '128B · Modified MIT', 'Mistral Medium 3.5 (Apr 28, 2026): open weights, 128B parameters, Modified MIT licence; API $1.50 / $7.50 per 1M tokens. Mistral documentation.')
model_card('Nemotron 3 Ultra', '550B · OpenMDW-1.1', 'NVIDIA Nemotron 3 Ultra (Jun 4, 2026): 550B parameters, 55B active, OpenMDW-1.1 licence. Hugging Face.')
model_card('gpt-oss-120b', '117B · Apache 2.0', 'gpt-oss-120b (Aug 5, 2025): 117B parameters, Apache 2.0. Still the newest general-purpose open-weight model from OpenAI on Nov 30, 2026.')
model_card('Step-5-Preview', '600B · StepFun licence', 'Step-5-Preview (Sep 2026): 600B parameters, 27B active, open weights under StepFun Model License 1.0; API $1.00 / $2.70 per 1M tokens. Artificial Analysis.')
model_card('MiniMax-M3', '428B · community licence', 'MiniMax-M3 (Jun 1, 2026): about 428B parameters, 23B active, open weights under the MiniMax community licence. Hugging Face.')
model_card('Beam 1.0', '501B · Apache 2.0', 'Reflection Beam 1.0: 501B parameters, 23B active, Apache 2.0; weights on Hugging Face since Oct 16, 2026. TechCrunch.')
rep('— flagship set as of October 16, 2026; Anthropic and OpenAI prices updated November 19</span>', '— prices checked November 30, 2026</span>', 'audit 24 · proprietary grid date')
rep('Source: each lab’s model card, license and Hugging Face page, checked Oct 16, 2026', 'Source: each lab’s model card, licence and Hugging Face page, checked Nov 30, 2026', 'audit 24 · open grid source date')
assert 'Release-specific' not in s and 'Price not quoted' not in s and 'Distinct releases' not in s
# 9 · OpenClaw card: the creator joined OpenAI on Feb 14, before the April cut-off (Bloomberg, Feb 15; OpenClaw Foundation post, Jul 8).
rep('<p><strong>Rise (Mar 2026):</strong> Jensen Huang at GTC 2026 called it',
    '<p><strong>Rise (Jan–Mar 2026):</strong> renamed OpenClaw on Jan 30; its creator joined OpenAI on Feb 14; in March it passed React as the most-starred software project on GitHub, and Jensen Huang at GTC 2026 called it', 'audit 9 · OpenClaw rise')
rep('<strong>Fall (Apr 2026):</strong> Systematically absorbed by Anthropic over about four weeks — trademark warning, OAuth blocked, key features cloned, then Anthropic\'s "Channels" subsumed the last differentiator. The creator left to join OpenAI.',
    '<strong>Squeeze (Apr 2026):</strong> Anthropic stopped Claude subscriptions from covering OpenClaw on Apr 4, after a trademark warning and OAuth blocks, and moved the overlapping features into its own product.', 'audit 9 · OpenClaw squeeze')
rep('it is now run by the OpenClaw Foundation, which reportedly counts OpenAI as a sponsor.', 'since Jul 8 it is run by the OpenClaw Foundation, which reportedly counts OpenAI as a sponsor.', 'audit 9 · OpenClaw foundation date')
# 27 · The deployment-JV card names the deals (OpenAI and Anthropic releases, May 2026; amounts for Anthropic per press).
rep('<p style="color:#C8CCD4;font-size:0.875rem;margin:0.35rem 0 0;line-height:1.55">Frontier labs are moving beyond model APIs into implementation services and partner vehicles.</p>',
    '<p style="color:#C8CCD4;font-size:0.875rem;margin:0.35rem 0 0;line-height:1.55">OpenAI launched its Deployment Company on May 11, 2026 with more than $4B from TPG, Advent, Bain Capital and Brookfield. A week earlier Anthropic set up an enterprise AI services firm with Blackstone, Hellman &amp; Friedman and Goldman Sachs, at about $1.5B per press reports.</p>',
    'audit 27 · deployment JVs named')
# 29 · Robotics cards carry a dated fact each.
rep('<span class="pai-brain-model">Gemini Robotics 2 (VLA)</span>\n<div class="pai-brain-stats">\n<span class="tabnum">VLA architecture</span>\n</div>\n<span class="stat-source">Source: Google DeepMind, Jul 2026</span>',
    '<span class="pai-brain-model">Gemini Robotics 2 (VLA)</span>\n<div class="pai-brain-stats">\n<span class="tabnum">3 models; only ER 2 is public</span>\n</div>\n<span class="stat-source">Partners: Apptronik, Boston Dynamics, Agile Robots · Google DeepMind, Jul 30 2026</span>',
    'audit 29 · Gemini Robotics 2')
rep('<span class="stat-source">Source: NVIDIA GTC, 2025–2026</span>',
    '<span class="tabnum">GR00T N1.7 · 274K+ downloads</span>\n<span class="stat-source">GR00T 2 announced Nov 9, 2026 · NVIDIA developer page, Aug 2026</span>', 'audit 29 · NVIDIA GR00T')
rep('<span class="pai-tier-val accent-teal">FSD neural nets</span>\n<span class="stat-source">Source: Tesla Q2 2026 Update</span>',
    '<span class="pai-tier-val accent-teal">In production at Fremont; no deliveries</span>\n<span class="stat-source">Source: Tesla Q3 2026 Update, Oct 21</span>', 'audit 29 · Tesla Optimus')
# 42 + 19 · Meta, in order and up to November 2026.
# The title "Meta: Weakest AI Can Still Win" stays (Tony, Nov 30); only the body is brought up to November 2026.
rep('Meta can stuff AI into Facebook, Instagram, WhatsApp, Messenger, ad tools, smart glasses and creator tools across billions of users — even with a weaker model.',
    'Meta can put AI into Facebook, Instagram, WhatsApp, Messenger, ad tools, smart glasses and creator tools across billions of users, even with a weaker model. Muse, its personal agent, launched on Sep 8, 2026 and passed 10M accounts in the US and Canada by Oct 21, about a quarter of them daily users.',
    'audit 42 · Meta distribution + Muse')
rep('<strong style="color:#F4B6A9;font-size:0.875rem">Frontier Struggles &amp; the Brute-Force Pivot (2025)</strong>', '<strong style="color:#F4B6A9;font-size:0.875rem">From Llama 4 to Muse (2025–2026)</strong>', 'audit 42 · Meta models heading')
META_OLD_START = 'In 2025, Llama 4 received poor reception (benchmark-tuning controversy).'
META_OLD_END = 'in compensation over 6 years.'
_i = once(META_OLD_START); _j = s.index(META_OLD_END, _i) + len(META_OLD_END)
s = s[:_i] + ('<strong>2025:</strong> Llama 4 was poorly received and DeepSeek took the open-weight lead. In June Meta paid <span class="tabnum">$14.3B</span> for 49% of Scale AI and its founder Alexandr Wang came to lead Meta Superintelligence Labs; Meta also recruited Andrew Tulloch of Thinking Machines Lab, reportedly for up to <span class="tabnum">$1.5B</span> over 6 years. '
                '<strong>2026:</strong> the lab shipped Muse Spark on Apr 8 and made it Meta’s first paid API model on Jul 9. In May Meta cut ~<span class="tabnum">8,000</span> jobs ($1.18B severance) while guiding <span class="tabnum">$135–145B</span> of 2026 capex. Muse Wonder followed on Oct 12, with closed weights at $4/$20; it scores 44–50 on the Artificial Analysis index against 59–65 for the four leading models.') + s[_j:]
log.append('replaced: audit 42+19 · Meta in chronological order')
rep('<span class="stat-source">Source: Reuters (Jun-Aug 2025), META FY2025 filings and Q2 2026 results, SemiAnalysis</span>',
    '<span class="stat-source">Source: Reuters (Jun–Aug 2025), Meta FY2025 filings and Q3 2026 results (Oct 21), Axios (Jul 9, Sep 8, 2026), The Batch (Oct 23, 2026), Artificial Analysis (Nov 17, 2026)</span>',
    'audit 42 · Meta sources')
rep('evidence-additions-data.js?v=20261119-visual', 'evidence-additions-data.js?v=20261130-d', 'audit 39 · benchmark data cache version')
rep('evidence-visuals.js?v=20261128-d', 'evidence-visuals.js?v=20261130-d', 'audit 39 · benchmark renderer cache version')

# ---- Logic audit, batch 4 (research Nov 30: filings, IFR, Menlo, a16z, Crunchbase, EY, Microsoft, CoreWeave, SpaceX) ----
# 6 · Nebius–Meta: up to ~$27B ($12B dedicated + up to $15B contingent; Nebius 6-K, Mar 16 2026) in both places.
rep('$17.4B MSFT + ~$15B Meta contracts', '$17.4B MSFT + up to $27B Meta contracts', 'audit 6 · Nebius Meta contract')
# 13 + 43 · IFR World Robotics 2026: domestic suppliers 55% in 2025 (57% in 2024, the first year above half); density 152 per 10,000 (2025 data).
rep('Chinese manufacturers now hold <span class="tabnum">55%</span> domestic market share (2025).',
    'Chinese manufacturers hold <span class="tabnum">55%</span> of the domestic market (2025; 57% in 2024, the first year above half).', 'audit 13 · China domestic share')
rep('China\'s robot density: <span class="tabnum">470</span> per 10K workers (#3 globally, 2023).', 'China\'s robot density: <span class="tabnum">193</span> per 10,000 employees (2025; world average 152).', 'audit 43 · China robot density')
rep('<span class="pai-stat-num">132<small>/10K</small></span>\n<span class="pai-stat-label">Robot density — 98.7% still human</span>\n<span class="stat-source">Source: IFR World Robotics 2025 (2024 data)</span>',
    '<span class="pai-stat-num">152<small>/10K</small></span>\n<span class="pai-stat-label">Robot density — 98.5% still human</span>\n<span class="stat-source">Source: IFR, Nov 12 2026 (2025 data)</span>', 'audit 43 · robot density, IFR 2026')
# 4 + 26 + 16 · Multiples computed from the report's own figures; "100x+" and "50–100x" do not survive the arithmetic.
def mult_row(name, val, rev, mult, dvc=False):
    badge = ' <span class="badge badge-dvc badge-sm">DVC</span>' if dvc else ''
    return f'<tr><td>{name}{badge}</td><td>{val}</td><td>{rev}</td><td class="tabnum"><strong>{mult}</strong></td></tr>'


replace_element('<div class="valuation-table anim-fade">',
    '<div class="valuation-table anim-fade">\n<h3 class="subsection-title">WHAT THE MARKET PAYS PER DOLLAR OF REVENUE</h3>\n<table>\n<thead>\n<tr>\n<th>Company</th>\n<th>Valuation</th>\n<th>Annualized revenue</th>\n<th>Multiple</th>\n</tr>\n</thead>\n<tbody>'
    + mult_row('Cognition', '$48B<br/><small>round, Sep 8, 2026</small>', '$1B run-rate<br/><small>Sep 25, 2026</small>', '48×')
    + mult_row('Sierra', '$15.8B<br/><small>round, May 2026</small>', '$400M+ ARR<br/><small>Oct 30, 2026</small>', '~40×')
    + mult_row('Harvey', '$15.5B<br/><small>round, Sep 9, 2026</small>', '~$400M ARR<br/><small>Sacra estimate, Aug 2026</small>', '~39×')
    + mult_row('ElevenLabs', '$22B<br/><small>tender, Sep 30, 2026</small>', '$600M ARR<br/><small>Sep 24, 2026</small>', '~37×')
    + mult_row('Lovable', '$13.3B<br/><small>round, Aug 12, 2026</small>', '$600M+ run-rate<br/><small>Sep 24, 2026</small>', '~22×')
    + mult_row('Anthropic', '~$1.5T<br/><small>IPO, fully diluted, Nov 18, 2026</small>', '$81B run-rate<br/><small>Oct 31, 2026</small>', '~18×')
    + mult_row('OpenAI', '$1.25T<br/><small>round, Nov 6, 2026</small>', '~$70B on Anthropic’s basis<br/><small>end of Sep 2026; ~$50B net</small>', '~18×')
    + mult_row('Cursor', '$60B<br/><small>SpaceX all-stock deal, signed Jun 16, 2026</small>', '$4B ARR<br/><small>Jun 2026</small>', '15×')
    + mult_row('Higgsfield', '$5.4B<br/><small>Series B, Aug 17, 2026</small>', '~$700M run-rate<br/><small>Aug 2026; $1B by September</small>', '~8×', dvc=True)
    + '</tbody>\n</table>\n<span class="stat-source">Valuation at the dated transaction divided by annualized revenue at the nearest disclosure; DVC arithmetic on company-disclosed run-rates, which are not audited revenue. '
      'Etched ($21B, Aug 2026) and Rhoda ($1.7B per Bloomberg, Mar 2026) have not disclosed revenue.</span>\n</div>',
    'audit 4+26+16 · multiples table')
rep('<h4>App Layer at 100x+</h4>\n<p>Distribution advantages can evaporate when models improve</p>',
    '<h4>App Layer at 8–48×</h4>\n<p>Priced on run-rates that have to keep growing; distribution advantages can evaporate when models improve</p>', 'audit 4 · app-layer risk card')
rep('>Late-stage 50–100x</span>', '>Late-stage 15–50×</span>', 'audit 4 · cascade chip')
# 22 · A real GPU cloud's quarter instead of the $300K-server calculator (CoreWeave Q3 2026 results, Nov 10).
_i = once('<p class="visual-method">Scenario: $300K asset, $150K annual revenue, $45K other annual costs, zero residual value.')
_j = once('<div class="mf-dep-table">')
s = s[:_i] + ('<h4>Where a GPU-cloud dollar goes <small>(CoreWeave, Q3 2026, on $3.66B of revenue)</small></h4>\n<div class="mf-dep-result" id="mfDepResult">\n'
              '<div class="mf-dep-item"><span>Depreciation</span><span class="tabnum mf-dep-val">52%</span></div>\n'
              '<div class="mf-dep-item"><span>Rent, power, facilities</span><span class="tabnum mf-dep-val">32%</span></div>\n'
              '<div class="mf-dep-item"><span>Operating profit</span><span class="tabnum mf-dep-val">6%</span></div>\n'
              '<div class="mf-dep-item"><span>Net interest</span><span class="tabnum mf-dep-val">23%</span></div>\n</div>\n'
              '<p class="d-note">Interest is larger than operating profit, so the quarter closed with a $709M net loss. CoreWeave Q3 2026 results, Nov 10.</p>\n') + s[_j:]
log.append('replaced: audit 22 · CoreWeave quarter instead of the server calculator')
rep('"Scenario in the GPU server model below: a $300K server on a 4-year life with $150K annual revenue and $45K cash opex breaks even near 80% utilisation."',
    '"CoreWeave Q3 2026: net interest expense of $846M on $3,661M of revenue, against operating income of $207M (6%). Company results, Nov 10, 2026."', 'audit 22 · L3 Constraints tooltip')
rep('''data-lenses='["$1.1T", "24–41%", "~80%"]\'''', '''data-lenses='["$1.1T", "24–41%", "23%"]\'''', 'audit 22 · L3 Constraints value')
rep('"utilisation to break even, 4-year GPU server"', '"of CoreWeave revenue goes to interest, Q3 2026"', 'audit 22 · L3 Constraints caption')
rep('"Scenario, not a measured rate"', '"One company, one quarter"', 'audit 22 · L3 Constraints qualifier')
rep('<span class="tabnum accent-teal">72% GM</span><span class="tabnum accent-coral">-0.9% OM</span><span class="tabnum">$5.1B rev (FY2025)</span>',
    '<span class="tabnum accent-teal">68% GM</span><span class="tabnum accent-coral">6% OM</span><span class="tabnum">$3.7B rev (Q3 2026)</span>', 'audit 43 · CoreWeave card, Q3 2026')
rep('<span class="tabnum" style="color:#A0A8BC">Cloud GM 71% (FY24)</span>', '<span class="tabnum" style="color:#A0A8BC">Microsoft Cloud GM 66% (FY27 Q1)</span>', 'audit 43 · Microsoft cloud margin')
# 43 · Stale 2025 statistics replaced where a 2026 figure exists, removed where none does.
rep('<p class="tabnum" style="color:#E8E9ED;font-size:0.875rem;margin:0 0 0.75rem">74% of startups report inference-dominant costs</p>',
    '<p class="tabnum" style="color:#E8E9ED;font-size:0.875rem;margin:0 0 0.75rem">$177B a year spent running AI vs $103B building it</p>', 'audit 43 · Menlo 2026 in Three Pillars')
rep('Source: Menlo Ventures 2025 / NVIDIA GTC 2026', 'Source: Menlo Ventures, Nov 2026 / NVIDIA GTC 2026', 'audit 43 · Three Pillars source')
rep('<span class="aa-stat-number tabnum">37%</span>\n<span class="aa-stat-label">of enterprises use 5+ models in production.',
    '<span class="aa-stat-number tabnum">81%</span>\n<span class="aa-stat-label">of enterprises use three or more model families, up from 68% (a16z, Jan 2026).', 'audit 43 · a16z model families')
rep('<span class="big tabnum" style="color:#2080D6">88%</span><span class="label">of Fortune 100 signed up for E2B sandboxes</span>',
    '<span class="big tabnum" style="color:#2080D6">94</span><span class="label">of the Fortune 100 have E2B sandbox accounts (company, Oct 2026)</span>', 'audit 43 · E2B')
rep('From talent base to builder: about 19% of GitHub AI projects (2023 data);',
    'From talent base to builder: 5.2% of GitHub AI projects with 10+ stars in 2025, against 31.7% for the US and 11.0% for China (AI Index 2026);', 'audit 43 · India summary')
rep('<span class="tabnum">~19%</span> of all GitHub AI projects globally (2023 data). 2nd-largest contributor after the US. Talent base expected to <span class="tabnum">2×</span> by 2027.',
    '<span class="tabnum">5.2%</span> of GitHub AI projects with 10+ stars in 2025 (US 31.7%, China 11.0%; Stanford AI Index 2026).', 'audit 43 · India detail')
rep('<span class="stat-source">Source: Figure, Sep 2025</span>', '<span class="stat-source">Source: Figure, Sep 2025; no priced round since</span>', 'audit 43 · Figure valuation label')
rep('<span class="a2a-invest-num tabnum">$700M</span>\n<span>in agent seed rounds in 2025 alone</span>',
    '<span class="a2a-invest-num tabnum">$1.8B</span>\n<span>raised by personal-agent startups in 2026 to Sep 30 (Dealroom)</span>', 'audit 43 · agent funding stat')
# Cloud share of agents (Mordor, 2025): no 2026 figure, so the number, its bar and the "fastest growing" badge go.
drop('<span class="ar-deploy-bar-label tabnum">81%</span>', 'audit 43 · 81% cloud-share bar')
remove('<div class="ar-deploy-callout anim-fade">', 'audit 43 · Mordor cloud-share callout')
rep('<span class="ar-deploy-badge">FASTEST GROWING</span>\n', '', 'audit 43 · unsupported badge')
rep('<p class="ar-deploy-examples">ChatGPT Agent, Devin, Manus</p>', '<p class="ar-deploy-examples">OpenAI Dots, Devin, Manus</p>', 'audit 43 · ChatGPT Agent is now Dots')
# Venture concentration and geography, 2026 (Crunchbase: Jul 2, Jul 23, Jun 15, Oct 5).
rep('<span class="tabnum" style="display:block;font-size:2.2rem;font-weight:800;color:#F4B6A9">5</span>\n<span style="display:block;font-size:0.75rem;color:#A0A8BC;margin-top:0.25rem">companies raised</span>\n<span class="tabnum" style="display:block;font-size:1.5rem;font-weight:700;color:#E8E9ED;margin-top:0.15rem">$84B</span>\n<span style="display:block;font-size:0.75rem;color:#A0A8BC;margin-top:0.15rem">= 20% of ALL venture capital in 2025</span>',
    '<span class="tabnum" style="display:block;font-size:2.2rem;font-weight:800;color:#F4B6A9">2</span>\n<span style="display:block;font-size:0.75rem;color:#A0A8BC;margin-top:0.25rem">companies raised</span>\n<span class="tabnum" style="display:block;font-size:1.5rem;font-weight:700;color:#E8E9ED;margin-top:0.15rem">$217B</span>\n<span style="display:block;font-size:0.75rem;color:#A0A8BC;margin-top:0.15rem">OpenAI and Anthropic = 43% of all startup funding in H1 2026</span>',
    'audit 43 · concentration tile 1')
rep('<span class="tabnum" style="display:block;font-size:2.2rem;font-weight:800;color:#FFD720">10</span>\n<span style="display:block;font-size:0.75rem;color:#A0A8BC;margin-top:0.25rem">companies captured</span>\n<span class="tabnum" style="display:block;font-size:1.5rem;font-weight:700;color:#E8E9ED;margin-top:0.15rem">41%</span>\n<span style="display:block;font-size:0.75rem;color:#A0A8BC;margin-top:0.15rem">of all venture dollars in H1 2025</span>',
    '<span class="tabnum" style="display:block;font-size:2.2rem;font-weight:800;color:#FFD720">60%</span>\n<span style="display:block;font-size:0.75rem;color:#A0A8BC;margin-top:0.25rem">of global funding came in</span>\n<span class="tabnum" style="display:block;font-size:1.5rem;font-weight:700;color:#E8E9ED;margin-top:0.15rem">$1B+ rounds</span>\n<span style="display:block;font-size:0.75rem;color:#A0A8BC;margin-top:0.15rem">about $320B, 2026 to July</span>',
    'audit 43 · concentration tile 2')
rep('<span class="tabnum" style="display:block;font-size:2.2rem;font-weight:800;color:#4BB5AB">58%</span>\n<span style="display:block;font-size:0.75rem;color:#A0A8BC;margin-top:0.25rem">of AI funding was in</span>\n<span style="display:block;font-size:1.5rem;font-weight:700;color:#E8E9ED;margin-top:0.15rem">Mega-rounds</span>\n<span style="display:block;font-size:0.75rem;color:#A0A8BC;margin-top:0.15rem">deals of $500M or more</span>',
    '<span class="tabnum" style="display:block;font-size:2.2rem;font-weight:800;color:#4BB5AB">27</span>\n<span style="display:block;font-size:0.75rem;color:#A0A8BC;margin-top:0.25rem">rounds of $1B or more</span>\n<span style="display:block;font-size:1.5rem;font-weight:700;color:#E8E9ED;margin-top:0.15rem">in Q3 2026</span>\n<span style="display:block;font-size:0.75rem;color:#A0A8BC;margin-top:0.15rem">a record for one quarter</span>',
    'audit 43 · concentration tile 3')
rep('NEW ENTRANT: SOVEREIGN WEALTH</h4>', 'SOVEREIGN WEALTH</h4>', 'audit 43 · sovereign heading')
rep('Sovereign wealth funds put <strong class="tabnum" style="color:#2080D6">$46B</strong> into AI ventures in 2025 (EY); Global SWF counts $66B on a broader AI and digitalisation scope. Saudi PIF, Abu Dhabi\'s Mubadala, Singapore\'s GIC and Temasek are now among the largest AI investors.',
    'Sovereign funds are forecast to put more than <strong class="tabnum" style="color:#2080D6">$100B</strong> into AI and digitalisation in 2026, up from $66B in 2025 (EY, Aug 2026). Saudi PIF, Abu Dhabi\'s Mubadala, Singapore\'s GIC and Temasek are among the largest AI investors.',
    'audit 43 · sovereign funds 2026')
rep('Source: EY Global GenAI VC Report, Dec 2025', 'Source: EY, Aug 2026', 'audit 43 · sovereign source')
rep('<strong class="tabnum" style="color:#4BB5AB">97%</strong> of AI deal value went to North America (OECD). The San Francisco Bay Area alone raised <strong class="tabnum" style="color:#4BB5AB">$122B</strong> in 2025, more than three quarters of US AI funding (Crunchbase, Dec 2025).',
    'The US took nearly <strong class="tabnum" style="color:#4BB5AB">88%</strong> of AI startup funding in 2026 to mid-June, $319B. In Q3 the San Francisco Bay Area alone took <strong class="tabnum" style="color:#4BB5AB">24%</strong> of all global venture funding (Crunchbase).',
    'audit 43 · geography 2026')
rep('Source: OECD, Crunchbase 2025 data', 'Source: Crunchbase, Jun 15 and Oct 5, 2026', 'audit 43 · geography source')
rep('In McKinsey’s early-2025 survey, 13% of employees already used gen AI for 30%+ of tasks and 34% expected to within a year.',
    'In McKinsey’s 2026 survey (May–June, 1,719 respondents), 40% of those at companies with $1B+ of revenue say they are scaling AI agents, up from 27% a year earlier; smaller firms are flat at 22%.', 'audit 43 · McKinsey 2026')
rep('Source: McKinsey 2025, WEF 2030 Scenarios', 'Source: McKinsey State of AI, Aug 2026 (via Diginomica); WEF 2030 Scenarios', 'audit 43 · McKinsey source')
rep('30M+ paid Microsoft 365 Copilot seats at FY26 Q4 (up from ~20M a quarter earlier); Azure passed $100B for the fiscal year.',
    'Over 30M paid Microsoft 365 Copilot seats (Jul 29, 2026, the last update). In the quarter to September Azure grew 48% and Microsoft Cloud reached $63.9B, up 30%.', 'audit 43 · Microsoft FY27 Q1')
rep('Source: Microsoft FY26 Q4 earnings, OpenAI (Apr 2026 partnership amendment)', 'Source: Microsoft FY26 Q4 and FY27 Q1 earnings (Oct 28, 2026), OpenAI (Apr 2026 partnership amendment)', 'audit 43 · Microsoft source')
rep('while the AI segment (X + xAI) lost ~$6.4B on $3.2B of revenue.',
    'while the AI segment (X + xAI) lost ~$6.4B on $3.2B of revenue. In the first nine months of 2026 the segment, renamed Super Intelligence and including Cursor from Aug 14, had $10.9B of revenue and a $3.3B operating loss, and made $431M in Q3 (10-Q, Oct 22).', 'audit 43 · SpaceX AI segment 2026')
rep('<div class="mf-mc"><strong>xAI</strong><span class="accent-coral">Op. loss ~2× rev (2025)</span><span></span></div>',
    '<div class="mf-mc"><strong>xAI (SpaceX)</strong><span class="accent-coral">+$431M op. profit (Q3’26)</span><span>−$3.3B over nine months</span></div>', 'audit 43 · xAI card 2026')
rep('<strong>Big tech contracted 10 GW+ of new US nuclear capacity in 2025.</strong>',
    '<strong>In 2026 Meta (up to 6.6 GW), Amazon (690 MW) and Google (890 MW) signed about 8 GW of nuclear deals, most of it existing plants and uprates.</strong>', 'audit 43 · nuclear deals 2026')
rep('<span class="biz-player">Anthropic <span class="tabnum biz-price">3× in 4mo</span></span>', '<span class="biz-player">Anthropic <span class="tabnum biz-price">$30B → $81B in 6 mo</span></span>', 'audit 43 · Anthropic run-rate growth')
rep('Tier 2 states bargain for room to maneuver. Export controls force countries to choose alignment.',
    'Countries in between bargain for room to manoeuvre. The November 16 rule added licence requirements for five more of them.', 'audit 43 · contested middle')
rep('DeepSeek, Llama and Qwen open-weight models look close', 'DeepSeek, Qwen and Kimi open-weight models look close', 'audit 43 · open-weight names')
s = s.replace('>Meta / Llama</span>', '>Meta</span>').replace('data-tip="Meta / Llama: original', 'data-tip="Meta: original')
log.append('replaced: audit 43 · Meta in the agent stack (the row names labs, not products)')
rep('attack-angles.js?v=20261119-visual', 'attack-angles.js?v=20261130-d', 'audit 25 · attack-angles cache version')

# ---- Tony's review, Nov 30: DVC portfolio companies shown without the DVC label ----
# Found by scanning every standalone company label against the report's own portfolio list
# (portfolio-domains.js). The industrial money river is left as it is.
DVC_BADGE = '<span class="badge badge-dvc badge-sm">DVC</span>'
rep('<span class="chip">Etched</span>', '<span class="chip">Etched ' + DVC_BADGE + '</span>',
    'DVC label · Etched chips (custom silicon, silicon challengers)', n=2)
rep('<strong style="color:#E8E9ED;font-size:0.875rem">Thinking Machines Lab</strong></div>',
    '<strong style="color:#E8E9ED;font-size:0.875rem">Thinking Machines Lab</strong>' + DVC_BADGE + '</div>',
    'DVC label · Thinking Machines Lab card')
rep('<span class="biz-player">Perplexity <span class="biz-tag">sub-first</span></span>',
    '<span class="biz-player">Perplexity ' + DVC_BADGE + ' <span class="biz-tag">sub-first</span></span>',
    'DVC label · Perplexity in business models')

# ---- Tony's review, Nov 30: captions belong under their block in small type; one DVC label ----
# The open-weight caveat sat above the model cards at body size; it joins the source line under them.
remove('<p class="anim-fade" style="max-width:780px;color:#C8CCD4;font-size:1rem;line-height:1.6;margin:0 0 1.5rem">Public benchmark proximity is not proof of parity on held-out tasks.</p>',
       'caption · open-weight caveat above the cards')
rep('Source: each lab’s model card, licence and Hugging Face page, checked Nov 30, 2026',
    'Public benchmark proximity is not proof of parity on held-out tasks. Source: each lab’s model card, licence and Hugging Face page, checked Nov 30, 2026',
    'caption · open-weight caveat joins the source line')
# The label reads "DVC" everywhere (it read "DVC PORTFOLIO" on one card and "DVC Portfolio" on another).
rep('<span class="badge badge-dvc">DVC PORTFOLIO</span>', '<span class="badge badge-dvc">DVC</span>', 'DVC label wording · Perplexity Computer card')
rep('<span class="aa-dvc-badge">DVC Portfolio</span>', '<span class="aa-dvc-badge">DVC</span>', 'DVC label wording · AG-UI card')
rep('design-d.css?v=d16', 'design-d.css?v=d18', 'design-d.css cache version (DVC label, notes under their blocks)')
# 31 · The agent-use method note sits under the bars, inside the chart, in small type.
rep('<span class="ar-task-evidence">Email, to-dos — Menlo Consumer</span>\n</div>\n\n</div>',
    '<span class="ar-task-evidence">Email, to-dos — Menlo Consumer</span>\n</div>\n<p class="d-note">Each bar is the percentage its own source reports. The measures differ (share of enterprise AI-app spend, enterprise adoption, consumer use), so read each row on its own.</p>\n</div>',
    'audit 31 · agent-use note, under the bars')
# The two jump buttons under the agents chapter go: "Skip to Infrastructure" threw the reader back up the page.
drop('↓ Skip to Infrastructure', 'jump buttons under the agents chapter', 'div', 1)

# ---- Tony's review, Nov 30: thesis blocks. The claim is visible, its evidence sits in cells, nothing hides
# under "Context and qualifications". Claims are kept word for word; the evidence is cut to a line or two per item.
def source_of(anchor):
    """The source line of the callout that starts at anchor, links included."""
    i = tag_start(anchor)
    j = element_end(s, i)
    m = re.search(r'<span class="stat-source[^>]*>.*?</span>', s[i:j], re.S)
    assert m, 'no source line in: ' + anchor[:60]
    return m.group(0)


def t_cell(*parts):
    return '<div class="d-thesis-cell">' + ''.join(parts) + '</div>\n'


def t_fig(v):
    return f'<span class="d-thesis-fig tabnum">{v}</span>'


def t_num(v):
    return f'<span class="d-thesis-num tabnum">{v}</span>'


def t_role(v):
    return f'<span class="d-thesis-role">{v}</span>'


def t_who(v):
    return f'<strong class="d-thesis-who">{v}</strong>'


def t_txt(v):
    return f'<span class="d-thesis-txt">{v}</span>'


def t_cells(cols, *cells):
    return f'<div class="d-thesis-cells d-thesis-cells--{cols}">\n' + ''.join(cells) + '</div>\n'


def thesis(accent, anchor, body, label):
    src = source_of(anchor)
    replace_element(anchor, f'<div class="d-thesis d-thesis--{accent}">\n{body}{src}\n</div>', label)


# 1 · Engineers manage agents.
thesis('yellow', '<div class="callout-box anim-fade" style="border-left:3px solid #FFD720;margin:2rem 0">\n<p>Engineers now manage agents that write the code.</p>',
    '<h4 class="d-thesis-claim">Engineers now manage agents that write the code.</h4>\n'
    '<p class="d-thesis-lead">“Software development is shifting from writing code to orchestrating agents that write code.” <span class="d-thesis-cite">Anthropic, 2026 Agentic Coding Trends Report</span></p>\n'
    '<p class="d-thesis-label">The new job: a tech lead managing a team of AI juniors</p>\n'
    + t_cells(4,
        t_cell(t_num('01'), '<strong class="d-thesis-step">Decompose tasks</strong>'),
        t_cell(t_num('02'), '<strong class="d-thesis-step">Spin up agents</strong>'),
        t_cell(t_num('03'), '<strong class="d-thesis-step">Review their PRs</strong>'),
        t_cell(t_num('04'), '<strong class="d-thesis-step">Resolve merge conflicts</strong>'))
    + t_cells(3,
        t_cell(t_fig('In parallel'), t_txt('Several agents work on one codebase, each on its own git worktree, tracked on a kanban board (Vibe Kanban, AutoForge)')),
        t_cell(t_fig('Hundreds'), t_txt('of parallel subagents fan out from one prompt in Claude Code’s dynamic workflows')),
        t_cell(t_fig('800+'), t_txt('AI agents deployed internally at one company')))
    + '<h4 class="d-thesis-claim d-thesis-claim--sub">The throughput signal is real before the headcount signal is.</h4>\n'
    '<p class="d-thesis-lead">Code-contribution volume has risen far faster than US software-developer employment. AI is changing throughput and the unit of work faster than it is clearly compressing headcount — the work is shifting shape before the labor market does.</p>\n',
    'thesis block · engineers manage agents')

# 2 · The nature of code.
thesis('blue', '<div class="callout-box anim-fade" style="border-left:3px solid #8CC0EE;margin:2rem 0">\n<p>The nature of code itself is changing.</p>',
    '<h4 class="d-thesis-claim">The nature of code itself is changing.</h4>\n'
    '<p class="d-thesis-lead">Humans write abstractions — functions, classes, design patterns — primarily so other humans can read and maintain the code. AI does not need that. It can generate and re-generate from scratch faster than it can navigate a complex abstraction hierarchy. Code is becoming a throwaway artifact rather than a maintained asset.</p>\n'
    '<p class="d-thesis-label">The verification gap: a survey of about 1,150 developers, January 2026</p>\n'
    + t_cells(3,
        t_cell(t_fig('42% → 65%'), t_txt('of committed code is AI-generated or significantly AI-assisted: today, and developers’ own forecast for 2027')),
        t_cell(t_fig('96%'), t_txt('do not fully trust that AI-generated code is functionally correct')),
        t_cell(t_fig('48%'), t_txt('always check it before committing'))),
    'thesis block · the nature of code')

# 3 · The agent stack becomes governed infrastructure.
thesis('blue', '<div class="callout-box anim-fade" style="border-left:3px solid #8CC0EE;margin:2rem 0">\n<p>The agent stack is no longer startup middleware — it is becoming governed execution infrastructure.</p>',
    '<h4 class="d-thesis-claim d-thesis-claim--wide">The agent stack is no longer startup middleware — it is becoming governed execution infrastructure.</h4>\n'
    '<p class="d-thesis-lead">The frontier has shifted from “can an agent answer?” to “can an agent safely do work inside the enterprise?” Above the 7-layer agent stack, a governance and control-plane layer is forming, and the hyperscalers and enterprise incumbents are racing to own it.</p>\n'
    '<p class="d-thesis-label">The product surfaces above the seven-layer base</p>\n'
    + t_cells(4,
        t_cell(t_role('Governance / control plane'), t_who('Microsoft'), t_txt('<b>Agent 365</b>: $15 per user a month on top of M365 Copilot. Shadow-agent discovery, identity, observability, policy and an Agent Registry.')),
        t_cell(t_role('Critical-infra control plane'), t_who('Cisco'), t_txt('<b>Cloud Control</b>: humans and agents operate and defend critical IT infrastructure from one data layer, with 50+ third-party connectors and MCP.')),
        t_cell(t_role('Toolkit / runtime'), t_who('AWS'), t_txt('<b>Agent Toolkit and MCP Server</b>: 40+ agent skills, IAM-scoped guardrails, CloudWatch and CloudTrail logging, sandboxed execution.')),
        t_cell(t_role('System of action'), t_who('ServiceNow'), t_txt('<b>Action Fabric</b>: any agent runs governed ServiceNow workflows through MCP, with identity checks, permission scoping, audit trails and metering.')),
        t_cell(t_role('Secure managed runtime'), t_who('Google'), t_txt('<b>Managed Agents API / Spark</b>: agents run in isolated, ephemeral Google-hosted VMs; high-risk actions need explicit approval.')),
        t_cell(t_role('Managed-agent reliability'), t_who('Anthropic'), t_txt('<b>Dreaming</b> (cross-session memory), <b>Outcomes</b> (rubric-graded eval loops) and multi-agent orchestration. Memory lives at the agent layer; the weights do not change.')),
        t_cell(t_role('Orchestrated and scheduled runs'), t_who('Claude Code'), t_txt('<b>Dynamic workflows</b> run hundreds of parallel subagents in one session and verify the output; <b>Routines</b> adds scheduled, API- and webhook-triggered jobs.')),
        t_cell(t_role('Agent-to-agent protocol'), t_fig('150+'), t_txt('organizations support <b>A2A</b>, natively in Google, Microsoft and AWS. It complements MCP as the cross-organization layer.'))),
    'thesis block · governed execution infrastructure')

# 4 · Open source. The claim was the last hidden sentence; it leads now. The creator of OpenClaw joined OpenAI in
# February, before the April squeeze (same chronology as the OpenClaw card), so "later joined" is corrected.
thesis('coral', '<div class="callout-box anim-fade" style="border-left:3px solid #F4B6A9;margin:2rem 0 3rem">\n<p>How fast does open source move?</p>',
    '<p class="d-thesis-kicker">How fast does open source move?</p>\n'
    '<h4 class="d-thesis-claim">Proprietary code is a temporary state.</h4>\n'
    '<p class="d-thesis-lead">Once a useful interface reaches the open internet, the community can absorb and reimplement it rapidly. Open source does not merely compete with proprietary software; it shortens the half-life of differentiation.</p>\n'
    + t_cells(2,
        t_cell(t_role('Late March 2026'), t_who('Claude Code'), t_txt('Anthropic accidentally shipped Claude Code’s source in an npm package. The community archived it and reimplemented the core in other languages within days.')),
        t_cell(t_role('January to April 2026'), t_who('OpenClaw'), t_txt('An open-source wrapper forced a platform response: trademark and authentication friction arrived, and overlapping features moved into Anthropic’s own product. Its creator had joined OpenAI in February.'))),
    'thesis block · open source speed')

# 5 · Computer use.
thesis('teal', '<div class="callout-box anim-fade" style="border-left:3px solid #4BB5AB;margin-bottom:2rem">\n<p>Agents now see your screen.</p>',
    '<h4 class="d-thesis-claim">Agents now see your screen.</h4>\n'
    '<p class="d-thesis-lead">Agents no longer need a custom API for every tool — they operate software through the same interface you do. That is a massive unlock for automating legacy systems that will never get an API.</p>\n'
    + t_cells(3,
        t_cell(t_who('Claude'), t_txt('Computer Use lets Claude see your desktop, launch apps, browse the web and fill spreadsheets.')),
        t_cell(t_who('OpenAI'), t_txt('Native computer use arrived in the GPT-5 generation.')),
        t_cell(t_who('OpenClaw'), t_txt('Brought the pattern to open source.'))),
    'thesis block · computer use')

# The fifteen short "Context and qualifications" folds in the other chapters open into plain text: each hid one to
# five sentences, several of them the point of the paragraph.
_folds = re.findall(r'<details class="copy-detail"><summary>Context and qualifications</summary>(.*?)</details>', s, re.S)
assert len(_folds) == 15, f'copy-detail folds left: {len(_folds)}'
assert not any('<details' in f for f in _folds), 'nested fold'
s = re.sub(r'<details class="copy-detail"><summary>Context and qualifications</summary>(.*?)</details>', r'\1', s, flags=re.S)
log.append('unfolded: 15 "Context and qualifications" folds')
rep('logo-names.js?v=20261130-d', 'logo-names.js?v=20261130b-d', 'logo-names cache version (thesis blocks)')
rep('design-d.css?v=d18', 'design-d.css?v=d19', 'design-d.css cache version (thesis blocks)')

# ---- Tony's review, Nov 30: Physical AI ----
# Two blocks he called good were folded shut; they open by default (the reader can still close them).
rep('<details class="d-fold"><summary>All robotaxi and trucking players, the Waymo chart and unit economics</summary>',
    '<details class="d-fold" open><summary>All robotaxi and trucking players, the Waymo chart and unit economics</summary>', 'physical AI · robotaxi fold open by default')
rep('<details class="d-fold"><summary>The $38T labour market by sector, and what is automatable</summary>',
    '<details class="d-fold" open><summary>The $38T labour market by sector, and what is automatable</summary>', 'physical AI · labour-market fold open by default')
# The robotics money river opens with a headline, like the healthcare and industrial rivers (it was a small subsection label).
rep('<h3 class="subsection-title anim-fade">FOLLOW THE MONEY, NOT THE DEMO</h3>', '<h2 class="section-headline anim-fade">FOLLOW THE MONEY, NOT THE DEMO</h2>',
    'physical AI · money-river heading as a headline')
# OpenAI has no robot brain to show (a plan and no prototype), so its card leaves the Brains grid.
remove('<div class="pai-brain-card" data-tooltip="Figure left its OpenAI collaboration agreement', 'physical AI · OpenAI card out of Brains')

# ---- Tony, Nov 30: products in Layer 5, model revenue in Layer 4, each dollar once.
# Layer 5 = AI applications, the labs' own apps included: ChatGPT consumer ~$25B (half of OpenAI's ~$50B on its own net basis, CFO Nov 6)
# + Claude subscriptions $14-17B (21% of nine-month revenue, amended S-1, on the $81B run-rate) + AI-native apps ~$13.1B
# + incumbents' AI products ~$3.4B = $55.5-58.5B -> "~$57B".
# Layer 4 = the labs' revenue outside their own apps: Anthropic $64-67B ($81B run-rate less subscriptions) + OpenAI ~$45B
# (~$70B with partner sales included, less ~$25B of ChatGPT consumer) = $109-112B -> "~$110B".
# Total users pay: 57 + 110 - ~7 (apps' API fees to the labs, counted in both layers) = $160B+, one line above the stack.
L5_APPS_TITLE = ('DVC count of what users pay for AI applications, annualized, autumn 2026. The labs’ own apps, about $40B: ChatGPT consumer about $25B '
                 '(half of OpenAI’s revenue on its own net basis, per its CFO on Nov 6) and Claude subscriptions $14–17B (21% of revenue in Anthropic’s amended S-1). '
                 'AI-native apps, about $13B (Cursor ~$4.6B; Higgsfield, Cognition and Perplexity about $1B each; 15 more), and incumbents’ disclosed AI revenue, '
                 'about $3.4B (Salesforce Agentforce, Workday, Adobe, Kling). The split of lab revenue between apps and API is an estimate. '
                 'About $7B of app revenue goes on to the labs as API fees and is also in Layer 4. '
                 'A floor: Microsoft 365 Copilot, Gemini apps, Midjourney and other undisclosed revenue are not counted.')
rep(L5_TITLE, L5_APPS_TITLE, 'layers · L5 Scale tooltip: applications, the labs’ own apps included', n=2)
rep('''data-lenses='["$160B+", "30–60%", "56.8%"]\'''', '''data-lenses='["~$57B", "30–60%", "56.8%"]\'''', 'layers · L5 lens values')
rep('>$160B+</span>', '>~$57B</span>', 'layers · L5 headline value')
rep('''data-lenses='["what users pay for AI, 2026", ''', '''data-lenses='["AI applications, 2026, ChatGPT and Claude included", ''', 'layers · L5 caption (lens data)')
rep('>what users pay for AI, 2026</span>', '>AI applications, 2026, ChatGPT and Claude included</span>', 'layers · L5 caption (initial text)')
rep('''data-lenses='["DVC count; a floor, nothing counted twice", ''', '''data-lenses='["DVC count; the app and API split of lab revenue is an estimate", ''', 'layers · L5 qualifier (lens data)')
rep('>DVC count; a floor, nothing counted twice</div>', '>DVC count; the app and API split of lab revenue is an estimate</div>', 'layers · L5 qualifier (initial text)')

L4_LABS_TITLE = ('DVC count of the model labs’ revenue outside their own apps, annualized, autumn 2026: API and enterprise sales. '
                 'Anthropic $64–67B: its $81B run-rate at Oct 31 less $14–17B of Claude subscriptions (amended S-1). '
                 'OpenAI about $45B: ~$70B at the end of September with partner sales included, the way Anthropic counts (Axios, Sep 29; ~$50B on OpenAI’s own net basis, '
                 'FT, Oct 8), less about $25B of ChatGPT consumer revenue. About $7B of it comes from Layer 5 apps as API fees. '
                 'A floor: Google, xAI, Mistral, Cohere and open-model hosts do not disclose comparable revenue.')
rep(L4_TITLE, L4_LABS_TITLE, 'layers · L4 Scale tooltip: lab revenue outside their own apps', n=2)
rep('''data-lenses='["$151B+", "−$567M", "$8 / $40"]\'''', '''data-lenses='["~$110B", "−$567M", "$8 / $40"]\'''', 'layers · L4 lens values')
rep('>$151B+</span>', '>~$110B</span>', 'layers · L4 headline value')
rep('''data-lenses='["lab revenue, 2026; part of Layer 5", ''', '''data-lenses='["lab API and enterprise revenue, 2026", ''', 'layers · L4 caption (lens data)')
rep('>lab revenue, 2026; part of Layer 5</span>', '>lab API and enterprise revenue, 2026</span>', 'layers · L4 caption (initial text)')

# Pills name products in Layer 5 and labs in Layer 4, so nothing carries an "L5+L4" tag any more.
extract('<div class="mf-pill" data-tooltip="~$50B · September 2026 annualized pace.')
extract('<div class="mf-pill" data-tooltip="$81B run-rate at Oct 31, 2026 (amended S-1, Nov 10).')
log.append('moved: company pills for OpenAI and Anthropic out of Layer 5')
rep('<div class="mf-pills">\n',
    '<div class="mf-pills">\n'
    '<div class="mf-pill" data-tooltip="ChatGPT: about $25B a year of consumer revenue, subscriptions and ads. Half of OpenAI’s revenue on its own net basis (CFO Sarah Friar, Nov 6, 2026). An estimate, not a reported line.">\n'
    '<span class="mf-pill-name">ChatGPT</span>\n<span class="mf-pill-val tabnum">~$25B</span>\n</div>\n'
    '<div class="mf-pill" data-tooltip="Claude: $14–17B a year of subscriptions. 21% of revenue in Anthropic’s amended S-1, applied to its $81B run-rate at Oct 31, 2026.">\n'
    '<span class="mf-pill-name">Claude</span>\n<span class="mf-pill-val tabnum">$14–17B</span>\n</div>\n',
    'layers · ChatGPT and Claude lead the Layer 5 pills')
rep('<div class="mf-layer-body">\n<div class="mf-market-share">',
    '<div class="mf-layer-body">\n<div class="mf-pills">\n'
    '<div class="mf-pill" data-tooltip="OpenAI: about $45B a year outside ChatGPT consumer. ~$70B at the end of September 2026 with partner sales included, the way Anthropic counts (Axios, Sep 29), less about $25B of ChatGPT consumer revenue. On OpenAI’s own net basis the total is ~$50B (FT, Oct 8).">\n'
    '<span class="mf-pill-name">OpenAI</span>\n<span class="mf-pill-val tabnum">~$45B API and enterprise</span>\n</div>\n'
    '<div class="mf-pill" data-tooltip="Anthropic: $64–67B a year outside Claude subscriptions. $81B run-rate at Oct 31, 2026 (amended S-1, Nov 10) less $14–17B of subscriptions. A run-rate, not booked revenue; Q3 2026 GAAP revenue was $16.96B.">\n'
    '<span class="mf-pill-name">Anthropic</span>\n<span class="mf-pill-val tabnum">$64–67B API and enterprise</span>\n</div>\n'
    '</div>\n<div class="mf-market-share">',
    'layers · lab pills at the top of Layer 4')
rep('<span class="mf-pill-dual">L5+L4</span>\n', '', 'layers · L5+L4 tags removed', n=2)
# The total, stated once.
rep('<div class="mf-stack">\n',
    '<div class="mf-stack">\n<p class="mf-total">Users pay <strong class="tabnum">$160B+</strong> a year for AI: about <strong class="tabnum">$57B</strong> for applications, '
    'ChatGPT and Claude included, and about <strong class="tabnum">$110B</strong> to the model labs for API and enterprise use, '
    'less about $7B that the apps pass on to the labs as API fees.</p>\n',
    'layers · total line above the stack')
rep('design-d.css?v=d19', 'design-d.css?v=d20', 'design-d.css cache version (stack total line)')
rep('logo-names.js?v=20261130b-d', 'logo-names.js?v=20261130c-d', 'logo-names cache version (ChatGPT)')

# ---- Tony, Nov 30: the stack keeps Nick's three views (Scale, Economics, Constraints) from the Oct 17 rebuild.
# A scroll-driven year switch (2024 -> 2025 -> 2026, as in the March-September versions) was rebuilt and then dropped the same day.
rep('visual-edit.js?v=20261130-d', 'visual-edit.js?v=20261130c-d', 'visual-edit.js cache version')
rep('design-d.css?v=d20', 'design-d.css?v=d22', 'design-d.css cache version')

# ---- Tony, Nov 30: the revenue ranking is an aligned grid, not a centred cloud of pills; the behaviour callout is a thesis
# block; the compute chart takes the full width. Source lines leave cards and blocks for a list at the end of each chapter
# (visual-edit.js builds it), so notes that explain how to read a figure are split from the source they came with.
def _rank_value(v):
    m = re.search(r'([\d.]+)\s*([BM])', v)
    return float(m.group(1)) * (1000 if m.group(2) == 'B' else 1)


_ri = s.index('<div class="explosion-pills anim-fade"')
_rj = s.index('<!-- The application layer is becoming a behavior layer', _ri)
_pills = re.findall(r'<div class="explosion-pill" data-tooltip="([^"]*)"[^>]*>(.*?)</div>', s[_ri:_rj], re.S)
assert len(_pills) == 12, f'revenue pills: {len(_pills)}'
_rows = []
for _tip, _inner in _pills:
    _sp = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<span[^>]*>(.*?)</span>', _inner, re.S)]
    _name, _val, _kind = _sp[0], _sp[1], _sp[-1].replace('●', '').strip()
    if _name == 'OpenAI':
        # Same basis as Anthropic's $81B and as the stack: partner sales included.
        assert _tip.startswith('About $50B annualized revenue at the end of September on OpenAI’s own net basis (FT, Oct 8 2026); the ~$70B reported in late September grossed up partner sales the way Anthropic counts them.')
        _val = '~$70B'
        _tip = _tip.replace('About $50B annualized revenue at the end of September on OpenAI’s own net basis (FT, Oct 8 2026); the ~$70B reported in late September grossed up partner sales the way Anthropic counts them.',
                            'About $70B annualized at the end of September with partner sales included, the way Anthropic counts them (Axios, Sep 29 2026); about $50B on OpenAI’s own net basis (FT, Oct 8 2026).')
    _rows.append((_rank_value(_val), _name, _val, _kind[0].upper() + _kind[1:], 'DVC' in _sp, _tip))
_rows.sort(key=lambda r: -r[0])
_cells = ''
for _n, (_v, _name, _val, _kind, _dvc, _tip) in enumerate(_rows, 1):
    _badge = '<span class="badge badge-dvc badge-sm">DVC</span>' if _dvc else ''
    _cells += (f'<div class="d-thesis-cell d-rank-cell" data-tooltip="{_tip}">'
               f'<span class="d-thesis-num tabnum">{_n:02d}</span>'
               f'<span class="d-rank-who"><strong class="d-thesis-who">{_name}</strong>{_badge}</span>'
               f'<span class="d-thesis-fig tabnum">{_val}</span>'
               f'<span class="d-thesis-role">{_kind}</span></div>\n')
s = (s[:_ri] + '<div class="d-thesis-cells d-thesis-cells--4 d-rank">\n' + _cells + '</div>\n'
     '<p class="d-note">Mixed: API and end-user revenue. End-user: mostly consumer or seat revenue. API-heavy: mostly API or platform. Enterprise: sold to companies. '
     '“Pure application layer”: AI-native companies with their own distribution and disclosed revenue, excluding model providers and generative media.</p>\n'
     '<span class="stat-source">Source: company disclosures, filings and press reports, latest 2026 figures; DVC count.</span>\n' + s[_rj:])
log.append('rebuilt: revenue ranking as a twelve-cell grid, sorted by revenue')

# The behaviour-layer callout: the claim as a headline, its six figures in cells.
_ramp = re.search(r'<a href="([^"]+)"[^>]*>Ramp AI Index</a>', s)
assert _ramp
thesis('yellow', '<div class="callout-box anim-fade" style="border-left:3px solid #FFD720;margin:2.25rem auto 0;max-width:820px">',
    '<h4 class="d-thesis-claim">The application layer is becoming a behavior layer.</h4>\n'
    '<p class="d-thesis-lead">Revenue ranks one thing; usage habits rank another. ChatGPT still anchors the category, but its lead is narrowing, '
    'and the habit is spreading across surfaces, not consolidating into one default.</p>\n'
    + t_cells(3,
        t_cell(t_fig('70% → 50%'), t_txt('ChatGPT’s share of AI prompts, January to June 2026; 168M desktop conversations in June')),
        t_cell(t_fig('30%'), t_txt('Gemini’s share of prompts by June')),
        t_cell(t_fig('2% → 11%'), t_txt('Claude’s prompt share in the first half: 22.3M desktop conversations in June, after a peak near 40M in April')),
        t_cell(t_fig('35% / 29%'), t_txt('of desktop and mobile users used AI assistant tools in June 2026')),
        t_cell(t_fig('56.8%'), t_txt(f'of businesses in Ramp’s October sample pay for AI: 44.8% pay Anthropic and 40.6% OpenAI, with overlap (<a href="{_ramp.group(1)}" rel="noopener" target="_blank">Ramp AI Index</a>, Nov 11)')),
        t_cell(t_fig('21% → 46%'), t_txt('of paid search ads in consumer credit cards ran alongside Google’s AI Overviews, Q2 to Q4 2025'))),
    'thesis block · the behaviour layer')

# The compute chart uses the page width.
rep('<div class="chart-container anim-fade" style="max-width:600px;margin:0 auto">', '<div class="chart-container anim-fade compute-wide">', 'compute chart · full width')
rep('<canvas id="reasoningChart" style="max-height:250px"></canvas>', '<canvas id="reasoningChart"></canvas>', 'compute chart · no fixed canvas height')

# Notes that explain a figure stay under it; only the source moves to the chapter list.
rep('Public benchmark proximity is not proof of parity on held-out tasks. Source: each lab’s model card, licence and Hugging Face page, checked Nov 30, 2026</span>',
    'Source: each lab’s model card, licence and Hugging Face page, checked Nov 30, 2026</span>\n<p class="d-note">Public benchmark proximity is not proof of parity on held-out tasks.</p>',
    'sources · open-weight caveat split from its source')
rep('<span class="stat-source">Valuation at the dated transaction divided by annualized revenue at the nearest disclosure;',
    '<span class="d-note">Valuation at the dated transaction divided by annualized revenue at the nearest disclosure;', 'sources · multiples method note stays under the table')
# The open-weight heading carried the October date although its cards were re-checked today.
rep('— flagship set as of October 16, 2026</span></h3>', '— licences checked November 30, 2026</span></h3>', 'open-weight heading date')
rep('visual-edit.js?v=20261130c-d', 'visual-edit.js?v=20261130e-d', 'visual-edit.js cache version (chapter source lists)')
rep('design-d.css?v=d22', 'design-d.css?v=d24', 'design-d.css cache version (revenue grid, wide chart, source lists)')

# ============ Search and AI-assistant readiness (Tony, Dec 1 2026) ============
# One address for the report, a title and description that say what is in it, a share card and structured data.
# Crawlers do not run scripts and the cover's update date is written by design-d.js, so the date is stated here
# for them; the assertion keeps it equal to the cover line. geo.py (run after this) writes key-figures.html, llms.txt
# and sitemap.xml from the built report and the same date.
import json as _json
GEO_SITE = 'https://state-of-ai.dvc.ai/'
GEO_ORG = 'https://dvc.ai/#organization'
GEO_UPDATED = '2026-11-30'
GEO_UPDATED_TEXT = 'November 30, 2026'
# The link preview image. A new edition gets a new file name, because LinkedIn and Slack cache the image by its address.
GEO_SHARE_IMAGE = 'share-card-2026-11.png'
_root = OUT.parent
assert (_root / GEO_SHARE_IMAGE).exists(), f'{GEO_SHARE_IMAGE} is missing: run _d-build/share_card.cjs'
assert f'figures updated {GEO_UPDATED_TEXT}' in (_root / 'design-d.js').read_text(encoding='utf-8'), 'the cover date differs from GEO_UPDATED_TEXT'
GEO_TITLE = 'State of AI — November 2026: the AI stack and where the money flows | DVC'
GEO_SHARE_TITLE = 'State of AI — November 2026 | DVC'
GEO_DESC = (f'State of AI by Davidovs Venture Collective (DVC), figures updated {GEO_UPDATED_TEXT}: who earns what across the AI stack, '
            'from applications and model labs to cloud, chips and energy, plus agents, services, healthcare and robotics.')
_ch = re.findall(r'<article class="visual-chapter" data-chapter="(\d+)" id="([^"]+)">', s)
_ch_names = [norm(x) for x in re.findall(r'<div class="chapter-divider[^"]*"[^>]*>.*?<h2[^>]*>(.*?)</h2>', s, re.S)]
assert len(_ch) == len(_ch_names) == 7, (len(_ch), len(_ch_names))
_ld = {'@context': 'https://schema.org', '@graph': [
    # Same @id as the organization on dvc.ai; the profiles are the ones dvc.ai lists for itself.
    {'@type': 'Organization', '@id': GEO_ORG, 'name': 'Davidovs Venture Collective', 'alternateName': 'DVC', 'url': 'https://dvc.ai/',
     'logo': {'@type': 'ImageObject', 'url': 'https://dvc.ai/images/logo.svg'},
     'contactPoint': {'@type': 'ContactPoint', 'contactType': 'general enquiries', 'url': 'https://dvc.ai/contact/'},
     'sameAs': ['https://www.linkedin.com/company/davidovs-vc/', 'https://x.com/dvc_collective', 'https://instagram.com/dvc_collective',
                'https://www.youtube.com/@deconstructedvc3863', 'https://www.crunchbase.com/organization/davidovs-venture-collective',
                'https://github.com/DVC-Agent']},
    {'@type': 'WebSite', '@id': GEO_SITE + '#website', 'url': GEO_SITE, 'name': 'DVC State of AI', 'publisher': {'@id': GEO_ORG}},
    {'@type': 'Report', '@id': GEO_SITE + '#report', 'url': GEO_SITE, 'mainEntityOfPage': GEO_SITE, 'isPartOf': {'@id': GEO_SITE + '#website'},
     'headline': 'State of AI — November 2026', 'description': GEO_DESC, 'inLanguage': 'en', 'dateModified': GEO_UPDATED,
     'isAccessibleForFree': True, 'image': GEO_SITE + GEO_SHARE_IMAGE, 'author': {'@id': GEO_ORG}, 'publisher': {'@id': GEO_ORG},
     'about': ['Artificial intelligence industry', 'AI stack economics', 'AI agents', 'Venture capital'],
     'hasPart': [{'@type': 'Chapter', 'position': int(n), 'name': name, 'url': GEO_SITE + '#' + cid} for (n, cid), name in zip(_ch, _ch_names)]},
]}
rep('<meta content="Perplexity Computer" name="author"/>\n', '<meta content="Davidovs Venture Collective (DVC)" name="author"/>\n', 'geo · the author is DVC')
rep('<meta content="https://www.perplexity.ai/computer" property="og:see_also"/>\n', '', 'geo · no see-also to another site')
rep('<link href="https://www.perplexity.ai/computer" rel="author"/>\n', '', 'geo · no author link to another site')
rep('<title>State of AI — November 2026 | DVC</title>', f'<title>{GEO_TITLE}</title>', 'geo · the title names the subject')
rep('<meta content="A 360° Intelligence Briefing on the State of AI — November 2026 by Davidovs Venture Collective" name="description"/>\n',
    f'<meta content="{GEO_DESC}" name="description"/>\n'
    f'<link href="{GEO_SITE}" rel="canonical"/>\n'
    '<meta content="article" property="og:type"/>\n<meta content="DVC State of AI" property="og:site_name"/>\n'
    f'<meta content="{GEO_SHARE_TITLE}" property="og:title"/>\n<meta content="{GEO_DESC}" property="og:description"/>\n'
    f'<meta content="{GEO_SITE}" property="og:url"/>\n<meta content="{GEO_SITE}{GEO_SHARE_IMAGE}" property="og:image"/>\n'
    '<meta content="1200" property="og:image:width"/>\n<meta content="630" property="og:image:height"/>\n'
    '<meta content="State of AI, November 2026, by DVC" property="og:image:alt"/>\n'
    f'<meta content="{GEO_UPDATED}" property="article:modified_time"/>\n<meta content="summary_large_image" name="twitter:card"/>\n'
    '<script type="application/ld+json">' + _json.dumps(_ld, ensure_ascii=False).replace('</', '<\\/') + '</script>\n',
    'geo · description, one address, share tags, structured data')
rep('<script src="analytics.js?v=a5"></script>', '<script src="analytics.js?v=a7"></script>', 'analytics.js cache version (one address for / and /index.html; key figures link counted)')
rep('<a href="versions/pre-seven-chapters/index.html">Previous version</a>',
    '<a href="key-figures.html">Key figures</a><a href="versions/pre-seven-chapters/index.html">Previous version</a>', 'geo · link to the key figures page')
rep('<p>© 2026 Davidovs Venture Collective. All rights reserved.</p>\n',
    '<p>© 2026 Davidovs Venture Collective. All rights reserved.</p>\n<a href="https://dvc.ai/contact/" rel="noopener" target="_blank">Contact DVC</a>\n',
    'geo · a contact page for readers and agents')

# Last: cache version for design-d.js after the cover-module copy change (kept at the end so earlier anchors still match).
s = s.replace('<script src="design-d.js?v=d7"></script>', '<script src="design-d.js?v=d10"></script>')
