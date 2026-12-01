"""Topic pages for search engines and AI assistants (Dec 1, 2026), rendered by geo.py.

Each page answers one question with figures the report already carries. Nothing here is new data:
- every row lists `pins`, exact fragments of the built report, and geo.py fails if one is missing;
- the cells named in `check` must each appear inside one of the row's pins, so a figure cannot drift
  away from the label it belongs to (cells left out of `check` are labels or wording around pinned facts);
- `must` lists the fragments behind the lead paragraph and the notes.
The report itself never links to these pages (geo.py asserts it); they are reached from the key figures
page, the sitemap and llms.txt.
"""


def R(cells, pins, check=None, dvc=False, link=None):
    return dict(cells=cells, pins=[pins] if isinstance(pins, str) else pins,
                check=list(range(1, len(cells))) if check is None else check, dvc=dvc, link=link)


def topics(updated_text):
    return [
        dict(
            slug='ai-stack-economics', ch='sec-stack',
            title='Who makes money in AI? The AI stack in 2026, layer by layer | DVC',
            h1='Who makes money in AI? The AI stack in 2026',
            desc=f'What users pay for AI and where the money goes next: applications, model labs, cloud and data centres, chips and energy. '
                 f'Figures from State of AI by Davidovs Venture Collective (DVC), updated {updated_text}.',
            fig='$160B+ a year', fig_label='what users pay for AI, 2026',
            lead='Users pay $160B+ a year for AI: about $57B for applications, ChatGPT and Claude included, and about $110B to the model labs '
                 'for API and enterprise use, less about $7B that the apps pass on to the labs as API fees. Below the labs, 2026 data-centre '
                 'capex is about $1.1T across all buyers, and AI-chip revenue runs at $520B+ a year.',
            must=['Users pay $160B+ a year for AI', 'about $57B for applications', 'about $110B to the model labs',
                  'less about $7B that the apps pass on to the labs as API fees', '$1.1T 2026 data-centre capex, all buyers', '$520B+ AI-chip revenue run-rate, 2026'],
            sections=[
                dict(h='The five layers', cols=['Layer', 'Figure', 'What it counts'], rows=[
                    R(['5 · Applications', '~$57B', 'AI applications, 2026, ChatGPT and Claude included'], '~$57B AI applications, 2026, ChatGPT and Claude included', link='ai-application-revenue'),
                    R(['4 · Foundation models', '~$110B', 'lab API and enterprise revenue, 2026'], '~$110B lab API and enterprise revenue, 2026', link='ai-model-lab-revenue'),
                    R(['3 · Cloud and infrastructure', '$1.1T', '2026 data-centre capex, all buyers'], '$1.1T 2026 data-centre capex, all buyers', link='ai-data-center-capex'),
                    R(['2 · Silicon', '$520B+', 'AI-chip revenue run-rate, 2026'], '$520B+ AI-chip revenue run-rate, 2026', link='ai-chip-market'),
                    R(['1 · Energy', '485 TWh', 'data-centre electricity, 2025'], '485 TWh data-centre electricity, 2025', link='ai-data-center-energy'),
                ], note='Each layer is measured differently: what users pay, lab revenue, capex, chip revenue and electricity. The figures do not add up to one total.'),
                dict(h='How the money moves down the stack', cols=['Flow', 'Figure'], rows=[
                    R(['App revenue passed on to the labs as API fees', 'about $7B'], 'About $7B of app revenue goes on to the labs as API fees', check=[]),
                    R(['Share of an AI app’s revenue spent on inference', '30–60%'], ['"30–60%"', 'DVC estimate of the share of an AI app’s revenue that goes to inference, 2026']),
                    R(['Cloud operating margins, latest fiscal year', '24–41%'], ['"24–41%"', 'Segment operating margins, latest fiscal year']),
                    R(['Share of AI data-centre capex that buys accelerators, servers and networking', '55–60%'],
                      'About 55–60% of AI data-centre capex buys accelerators, servers and networking (Bernstein)'),
                    R(['That chip, server and network spend, which pays for the AI-chip run-rate', '$600–660B'], 'That $600–660B is what pays for the ~$520B AI-chip run-rate in Layer 2'),
                    R(['NVIDIA’s share of AI data-centre chip revenue', 'about 83%'], 'NVIDIA is about 83%'),
                ]),
            ]),
        dict(
            slug='ai-data-center-capex', ch='sec-stack',
            title='AI data center capex 2026: about $1.1T across all buyers | DVC',
            h1='How much is spent on AI data centers in 2026?',
            desc=f'2026 data-centre capex of about $1.1T, buyer by buyer: Amazon, Alphabet, Microsoft, Meta, Oracle, xAI, CoreWeave, Nebius and China; '
                 f'where the money goes and what the clouds earn. State of AI by DVC, updated {updated_text}.',
            fig='$1.1T', fig_label='2026 data-centre capex, all buyers',
            lead='Data-centre capex in 2026 is about $1.1T across all buyers, by DVC’s count. The top four, Amazon, Alphabet, Microsoft and Meta, '
                 'spend about $730B, up from $224B in 2024. About 55–60% of AI data-centre capex buys accelerators, servers and networking (Bernstein); '
                 'the rest is buildings, power and cooling.',
            must=['"$1.1T"', 'The top four, about $730B', 'Top four: 2024: $224B',
                  'About 55–60% of AI data-centre capex buys accelerators, servers and networking (Bernstein); the rest is buildings, power and cooling'],
            sections=[
                dict(h='Who spends it', cols=['Buyer', '2026 capex', 'Note'], rows=[
                    R(['Amazon', '~$220B', ''], 'Amazon ~$220B'),
                    R(['Alphabet', '$195–205B', ''], 'Alphabet $195–205B'),
                    R(['Microsoft', '~$170B', ''], 'Microsoft ~$170B'),
                    R(['Meta', '$135–145B', ''], 'Meta $135–145B'),
                    R(['Oracle', '~$70B', 'fiscal year to May 2027, net of customer prepayments'], 'Oracle ~$70B (fiscal year to May 2027, net of customer prepayments)'),
                    R(['xAI', '~$68B', 'DVC estimate from SpaceX filings'], 'xAI ~$68B (DVC estimate from SpaceX filings)'),
                    R(['CoreWeave', '$37–39B', ''], 'CoreWeave $37–39B'),
                    R(['Nebius', '~$27B', ''], 'Nebius ~$27B'),
                    R(['China', '~$167B', '13 listed firms ~$139B per Rhodium; ByteDance ~$28B per press reports'],
                      'China ~$167B (13 listed firms ~$139B per Rhodium; ByteDance ~$28B per press reports)'),
                ], note='DVC count of 2026 data-centre capex, all buyers. Top four: guidance midpoints after the Q3 calls; total capex, not only AI. '
                        'Not counted: private neoclouds such as Crusoe and Lambda, Gulf and other sovereign projects, data-centre developers, enterprises’ own data centres.',
                     must=['guidance midpoints after the Q3 calls; total capex, not only AI',
                           'Not counted: private neoclouds such as Crusoe and Lambda, Gulf and other sovereign projects, data-centre developers, enterprises’ own data centres']),
                dict(h='The top four, year by year', cols=['Year', 'Capex'], rows=[
                    R(['2024', '$224B'], 'Top four: 2024: $224B → 2025: ~$402–410B → 2026E: $730B mid / up to ~$740B'),
                    R(['2025', '~$402–410B'], 'Top four: 2024: $224B → 2025: ~$402–410B → 2026E: $730B mid / up to ~$740B'),
                    R(['2026, estimate', '$730B mid / up to ~$740B'], 'Top four: 2024: $224B → 2025: ~$402–410B → 2026E: $730B mid / up to ~$740B'),
                ]),
                dict(h='Where AI data-centre capex goes', cols=['Cost pool', 'Share'], rows=[
                    R(['Accelerators (GPUs, custom chips)', '39%'], 'Accelerators (GPUs, custom chips) 39%'),
                    R(['Power and mechanical', '~33%'], 'Power and mechanical ~33%'),
                    R(['Networking', '~13%'], 'Networking ~13%'),
                    R(['Cooling', '~4%'], 'Cooling ~4%'),
                    R(['CPUs', '~3%'], 'CPUs ~3%'),
                ], note='Bernstein, Nov 2025; the rest is land, shell and fit-out. Epoch AI (May 2026) puts all IT hardware at 69% of upfront cost.',
                     must=['Bernstein, Nov 2025; the rest is land, shell and fit-out. Epoch AI (May 2026) puts all IT hardware at 69% of upfront cost']),
                dict(h='What the clouds earn', cols=['Cloud', 'Operating margin', 'Operating income / revenue', 'Period'], rows=[
                    R(['AWS', '35.4%', '$45.6B / $128.7B', 'FY2025'], 'AWS 35.4% OM $45.6B / $128.7B (FY2025)'),
                    R(['Microsoft Intelligent Cloud', '41.4%', '$57.0B / $137.8B', 'FY26'], 'Microsoft IC 41.4% OM $57.0B / $137.8B (FY26)'),
                    R(['Google Cloud', '23.7%', '$13.9B / $58.7B', 'FY2025; ~36% in Q3’26'], 'Google Cloud 23.7% OM $13.9B / $58.7B (FY2025) → ~36% (Q3’26)', check=[1, 2]),
                    R(['CoreWeave', '6%', '68% gross margin on $3.7B of revenue', 'Q3 2026'], 'CoreWeave 68% GM 6% OM $3.7B rev (Q3 2026)', check=[1]),
                ], note='Segment operating margins from company filings.', must=['Company filings']),
                dict(h='Where a GPU-cloud dollar goes: CoreWeave, Q3 2026, on $3.66B of revenue', cols=['Cost', 'Share of revenue'], rows=[
                    R(['Depreciation', '52%'], 'Depreciation 52%'),
                    R(['Rent, power, facilities', '32%'], 'Rent, power, facilities 32%'),
                    R(['Operating profit', '6%'], 'Operating profit 6%'),
                    R(['Net interest', '23%'], 'Net interest 23%'),
                ], note='Interest is larger than operating profit, so the quarter closed with a $709M net loss. CoreWeave Q3 2026 results, Nov 10.',
                     must=['Where a GPU-cloud dollar goes (CoreWeave, Q3 2026, on $3.66B of revenue)',
                           'Interest is larger than operating profit, so the quarter closed with a $709M net loss. CoreWeave Q3 2026 results, Nov 10']),
                dict(h='Hyperscaler depreciation changes', cols=['Company', 'Depreciation period'], rows=[
                    R(['Microsoft', '4yr → 6yr'], 'Microsoft 4yr → 6yr'),
                    R(['Alphabet', '4yr → 6yr'], 'Alphabet 4yr → 6yr'),
                    R(['Amazon', '4→5→6yr, reversed subset to 5yr'], 'Amazon 4→5→6yr, reversed subset to 5yr'),
                    R(['Meta', '→ 5.5yr'], 'Meta → 5.5yr'),
                    R(['CoreWeave', '5yr → 6yr'], 'CoreWeave 5yr → 6yr'),
                ], note='Expense timing, not cash savings.', must=['Expense timing, not cash savings']),
            ]),
        dict(
            slug='ai-chip-market', ch='sec-stack',
            title='AI chip market 2026: $520B+ a year, NVIDIA about 83% | DVC',
            h1='How big is the AI chip market in 2026?',
            desc=f'AI data-centre chip revenue of $520B+ a year: NVIDIA, Broadcom, AMD and Marvell, chip makers’ margins, custom silicon and the NVIDIA roadmap. '
                 f'State of AI by DVC, updated {updated_text}.',
            fig='$520B+ a year', fig_label='AI-chip revenue run-rate, 2026',
            lead='AI data-centre chip revenue runs at $520B+ a year, counting each vendor’s latest reported quarter × 4. NVIDIA Data Center is about '
                 '$430B of it, about 83%. NVIDIA’s GAAP gross margin was 74.8% in the quarter to Oct 25, 2026, and NVIDIA states $1T+ of Blackwell '
                 'and Rubin orders through 2027.',
            must=['"$520B+", "74.8%", "$1T+"', 'DVC count of AI data-centre chip revenue, latest reported quarter × 4', 'NVIDIA Data Center ~$430B',
                  'NVIDIA is about 83%', 'NVIDIA GAAP gross margin in the quarter to Oct 25, 2026', "NVIDIA's stated Blackwell and Rubin order visibility through 2027"],
            sections=[
                dict(h='Who sells AI data-centre chips', cols=['Vendor', 'Run-rate', 'Latest quarter'], rows=[
                    R(['NVIDIA Data Center', '~$430B', '$107.6B in the quarter to Oct 25, reported Nov 17'], 'NVIDIA Data Center ~$430B ($107.6B in the quarter to Oct 25, reported Nov 17)'),
                    R(['Broadcom AI semiconductors', '~$67B', '$16.7B, quarter to Aug 2; custom XPUs incl. Google TPUs plus AI networking'],
                      'Broadcom AI semiconductors ~$67B ($16.7B, quarter to Aug 2; custom XPUs incl. Google TPUs plus AI networking)'),
                    R(['AMD Instinct GPUs', '~$15B', 'outside estimate; AMD reports only its $8.5B Data Center segment, mostly EPYC CPUs'],
                      'AMD Instinct GPUs ~$15B (outside estimate; AMD reports only its $8.5B Data Center segment, mostly EPYC CPUs)'),
                    R(['Marvell data centre', '~$9B', '$2.17B, quarter to Aug 1'], 'Marvell data centre ~$9B ($2.17B, quarter to Aug 1)'),
                ], note='DVC count, latest reported quarter × 4. A floor: Broadcom guides $21.7B of AI revenue for the quarter to Nov 1; in-house chips and '
                        'Chinese accelerators are mostly not counted. HBM memory is inside these figures, not added.',
                     must=['A floor: Broadcom guides $21.7B of AI revenue for the quarter to Nov 1; in-house chips and Chinese accelerators are mostly not counted. HBM memory is inside these figures, not added']),
                dict(h='Chip makers, latest fiscal year', cols=['Company', 'Revenue', 'Gross margin', 'Operating margin', 'Also'], rows=[
                    R(['NVIDIA', '$215.9B FY26', '71.1%', '60.4%', 'net margin 55.6%; data-centre revenue $193.7B'], 'NVIDIA $215.9B FY26 GM 71.1% OP 60.4% Net 55.6% DC rev $193.7B', check=[1, 2, 3]),
                    R(['Broadcom', '$63.9B FY25', '67.8%', '39.9%', 'EBITDA 68%'], 'Broadcom $63.9B FY25 GM 67.8% OP 39.9% EBITDA 68%'),
                    R(['AMD', '$34.6B FY25', '49.5%', '10.7%', 'data-centre revenue $16.6B'], 'AMD $34.6B FY25 GM 49.5% OP 10.7% DC $16.6B', check=[1, 2, 3]),
                    R(['Arista', '$9.0B FY25', '63.7%', '42.5%', 'net margin 39.0%'], 'Arista $9.0B FY25 GM 63.7% OP 42.5% Net 39.0%', check=[1, 2, 3]),
                    R(['Marvell', '$8.2B FY26', '51.0%', '16.1%', 'net margin 32.6%'], 'Marvell $8.2B FY26 GM 51.0% OP 16.1% Net 32.6%', check=[1, 2, 3]),
                ], note='Each company’s latest fiscal year as reported. NVIDIA’s gross margin was 71.1% for the full FY2026 and 74.8% in the quarter to Oct 25, 2026.',
                     must=['71.1% for the full FY2026']),
                dict(h='Custom silicon', items=['Google TPU', 'AWS Trainium', 'Meta MTIA', 'Microsoft Maia', ('Etched', True)],
                     pins=['Custom Silicon Google TPU AWS Trainium Meta MTIA Microsoft Maia Etched DVC']),
                dict(h='NVIDIA roadmap', items=['Blackwell (volume now)', 'Vera Rubin (production shipments from H2 2026, HBM4)', 'Rubin Ultra (2027)',
                                                'Feynman (2028, TSMC 1.6nm, silicon photonics)'],
                     pins=['Blackwell (volume now) → Vera Rubin (production shipments from H2 2026, HBM4) → Rubin Ultra (2027) → Feynman (2028, TSMC 1.6nm, silicon photonics)'],
                     note='NVIDIA GTC 2026 / WSJ / CNBC / Axios, Mar 2026. The $1T+ of orders through 2027 is NVIDIA’s stated visibility: orders, not recognised revenue.',
                     must=['NVIDIA GTC 2026 / WSJ / CNBC / Axios, Mar 2026', 'Orders, not recognised revenue']),
            ]),
        dict(
            slug='ai-data-center-energy', ch='sec-stack',
            title='Data center electricity and nuclear deals for AI, 2026 | DVC',
            h1='How much electricity do data centers use, and who is powering AI?',
            desc=f'Data centres used 485 TWh in 2025, 950 TWh projected in 2030; the nuclear deals of Microsoft, Google, Amazon, Meta and Oracle. '
                 f'State of AI by DVC, updated {updated_text}.',
            fig='485 TWh', fig_label='data-centre electricity, 2025',
            lead='Data centres used 485 TWh of electricity in 2025, with 950 TWh projected in 2030; the figure covers all data centres, not only AI. '
                 'The conditional offtake pipeline for small modular reactors stands at 45 GW, versus 25 GW at end-2024 (IEA 2026). In 2026 Meta, '
                 'Amazon and Google signed about 8 GW of nuclear deals, most of it existing plants and uprates.',
            must=['485 TWh in 2025 → 950 TWh projected in 2030', '2025 observed baseline. All data centers, not only AI',
                  'IEA 2026: 45 GW conditional SMR offtake pipeline, versus 25 GW at end-2024', 'signed about 8 GW of nuclear deals, most of it existing plants and uprates'],
            sections=[
                dict(h='The figures', cols=['Measure', 'Figure'], rows=[
                    R(['Data-centre electricity, 2025', '485 TWh'], '485 TWh in 2025 → 950 TWh projected in 2030'),
                    R(['Projected for 2030', '950 TWh'], '485 TWh in 2025 → 950 TWh projected in 2030'),
                    R(['Small modular reactor offtake pipeline, conditional (IEA 2026)', '45 GW'], 'IEA 2026: 45 GW conditional SMR offtake pipeline'),
                    R(['The same pipeline at end-2024', '25 GW'], 'versus 25 GW at end-2024'),
                    R(['Nuclear deals signed in 2026 by Meta, Amazon and Google', 'about 8 GW'], 'signed about 8 GW of nuclear deals'),
                ], note='2025 observed baseline; all data centers, not only AI. The reactor pipeline is not operating generation or final investment decisions.',
                     must=['Not operating generation or final investment decisions']),
                dict(h='Who is powering AI', cols=['Company', 'Deal', 'Details'], rows=[
                    R(['Microsoft', 'Three Mile Island PPA', '835 MW, 20-yr PPA with Constellation for a targeted Unit 1 restart, ~$1.6B, online targeted H2 2027'],
                      'Microsoft Three Mile Island PPA 835 MW, 20-yr PPA with Constellation for a targeted Unit 1 restart, ~$1.6B, online targeted H2 2027'),
                    R(['Google', 'SMR fleet + plant restart', '500 MW Kairos Power SMR fleet (first reactor 2030); $1.6B Duane Arnold restart with NextEra; 1.8 GW pipeline via Elementl Power'],
                      'Google SMR fleet + plant restart 500 MW Kairos Power SMR fleet (first reactor 2030); $1.6B Duane Arnold restart with NextEra; 1.8 GW pipeline via Elementl Power'),
                    R(['Amazon', '$20B+ nuclear investment', '960 MW Susquehanna campus; X-energy SMR development; 1,920 MW Talen PPA through 2042; Energy Northwest 960 MW SMR project'],
                      'Amazon $20B+ nuclear investment 960 MW Susquehanna campus; X-energy SMR development; 1,920 MW Talen PPA through 2042; Energy Northwest 960 MW SMR project'),
                    R(['Meta', '1–4 GW nuclear RFP', 'Request for proposals targeting new nuclear generation, early 2030s; 6.6 GW total nuclear projects announced Jan 2026'],
                      'Meta 1–4 GW nuclear RFP Request for proposals targeting new nuclear generation, early 2030s; 6.6 GW total nuclear projects announced Jan 2026'),
                    R(['Oracle', '3× SMR-powered data center', 'GW-scale campus powered by three SMRs; building permits secured'],
                      'Oracle 3× SMR-powered data center GW-scale campus powered by three SMRs; building permits secured'),
                ], note='In 2026 Meta (up to 6.6 GW), Amazon (690 MW) and Google (890 MW) signed about 8 GW of nuclear deals, most of it existing plants and uprates.',
                     must=['In 2026 Meta (up to 6.6 GW), Amazon (690 MW) and Google (890 MW) signed about 8 GW of nuclear deals, most of it existing plants and uprates']),
            ]),
        dict(
            slug='ai-model-lab-revenue', ch='sec-stack',
            title='OpenAI and Anthropic revenue 2026, and what frontier models cost | DVC',
            h1='How much revenue do OpenAI, Anthropic and the other AI labs make?',
            desc=f'About $110B a year of model-lab API and enterprise revenue: Anthropic and OpenAI, enterprise API share, margins and losses, and frontier '
                 f'model prices. State of AI by DVC, updated {updated_text}.',
            fig='~$110B a year', fig_label='lab API and enterprise revenue, 2026',
            lead='The model labs earn about $110B a year outside their own apps, from API and enterprise sales. Anthropic: $64–67B, its $81B run-rate '
                 'at Oct 31 less $14–17B of Claude subscriptions. OpenAI: about $45B, ~$70B at the end of September with partner sales included, less '
                 'about $25B of ChatGPT consumer revenue. Anthropic reported a GAAP operating loss of $567M in Q3 2026 on $16.96B of GAAP revenue.',
            must=['"~$110B"', 'DVC count of the model labs’ revenue outside their own apps, annualized, autumn 2026', 'Anthropic $64–67B',
                  '$81B run-rate at Oct 31 less $14–17B of Claude subscriptions', 'OpenAI about $45B', '~$70B at the end of September with partner sales included',
                  'less about $25B of ChatGPT consumer revenue', '"−$567M"', 'Anthropic Q3 2026 GAAP operating loss, from the amended S-1 (Nov 10), on $16.96B of GAAP revenue'],
            sections=[
                dict(h='Lab revenue, autumn 2026', cols=['Lab', 'API and enterprise', 'Total run-rate', 'Their own consumer apps'], rows=[
                    R(['Anthropic', '$64–67B', '$81B run-rate at Oct 31', '$14–17B of Claude subscriptions'],
                      ['$81B run-rate at Oct 31 less $14–17B of Claude subscriptions', 'Anthropic $64–67B']),
                    R(['OpenAI', 'about $45B', '~$70B at the end of September with partner sales included', 'about $25B of ChatGPT consumer revenue'],
                      ['~$70B at the end of September with partner sales included', 'less about $25B of ChatGPT consumer revenue', 'OpenAI about $45B']),
                ], note='DVC count, annualized, autumn 2026. OpenAI’s ~$70B counts partner sales the way Anthropic does; it is ~$50B on OpenAI’s own net basis. '
                        'A floor: Google, xAI, Mistral, Cohere and open-model hosts do not disclose comparable revenue.',
                     must=['~$50B on OpenAI’s own net basis', 'A floor: Google, xAI, Mistral, Cohere and open-model hosts do not disclose comparable revenue'],
                     src='Anthropic’s amended S-1; Axios, Sep 29; FT, Oct 8.', src_must=['amended S-1', 'Axios, Sep 29', 'FT, Oct 8']),
                dict(h='Enterprise API spend share', cols=['Lab', 'Share'], rows=[
                    R(['Anthropic', '55%'], 'Enterprise API spend share (Menlo Ventures, Sep 2026) Anthropic 55% OpenAI 31% Google 9% Others 5%'),
                    R(['OpenAI', '31%'], 'Enterprise API spend share (Menlo Ventures, Sep 2026) Anthropic 55% OpenAI 31% Google 9% Others 5%'),
                    R(['Google', '9%'], 'Enterprise API spend share (Menlo Ventures, Sep 2026) Anthropic 55% OpenAI 31% Google 9% Others 5%'),
                    R(['Others', '5%'], 'Enterprise API spend share (Menlo Ventures, Sep 2026) Anthropic 55% OpenAI 31% Google 9% Others 5%'),
                ], src='Menlo Ventures, Sep 2026.'),
                dict(h='Margins and profits', cols=['Lab', 'Figure', 'Note'], rows=[
                    R(['OpenAI', '~$3.7B Q1’26 cash burn', 'GM est. varies'], 'OpenAI GM est. varies ~$3.7B Q1’26 cash burn'),
                    R(['Anthropic', '85% adj. GM (Q3’26)', '>11% adj. op. margin, unaudited'], 'Anthropic 85% adj. GM (Q3’26) >11% adj. op. margin, unaudited'),
                    R(['Anthropic, GAAP', '−$567M', 'operating loss in Q3 2026, on $16.96B of GAAP revenue'], ['"−$567M"', 'on $16.96B of GAAP revenue'], check=[1]),
                    R(['Google Gemini', 'Not disclosed', 'Serving costs -78%'], 'Google Gemini Not disclosed Serving costs -78%'),
                    R(['Cohere', 'GM ~70%', 'Enterprise focus'], 'Cohere GM ~70% Enterprise focus'),
                    R(['xAI (SpaceX)', '+$431M op. profit (Q3’26)', '−$3.3B over nine months'], 'xAI (SpaceX) +$431M op. profit (Q3’26) −$3.3B over nine months'),
                ], note='GM: gross margin. Adjusted figures are the company’s own and unaudited where marked.'),
                dict(h='What frontier models cost', cols=['Lab', 'Model', 'List price per 1M input / output tokens'], rows=[
                    R(['OpenAI', 'GPT-6.2 Astra', '$8 / $40'], 'OpenAI GPT-6.2 Astra $8 / $40'),
                    R(['OpenAI', 'GPT-6.2 Sol / GPT-6 Luna', '$2/$10 · $0.10/$0.50'], 'OpenAI GPT-6.2 Sol / GPT-6 Luna $2/$10 · $0.10/$0.50'),
                    R(['Anthropic', 'Claude Fable 5.2', '$8 / $40'], 'Anthropic Claude Fable 5.2 $8 / $40'),
                    R(['Anthropic', 'Opus / Sonnet / Haiku 5.5', '$4/$20 · $2/$10 · $0.10/$0.50'], 'Anthropic Opus / Sonnet / Haiku 5.5 $4/$20 · $2/$10 · $0.10/$0.50'),
                    R(['Google', 'Gemini 4 Carbon', '$4 / $20 from Dec 1'], 'Google Gemini 4 Carbon $4 / $20 from Dec 1'),
                    R(['xAI (SpaceX)', 'Grok 4.7', '$2 / $6'], 'xAI (SpaceX) Grok 4.7 $2 / $6'),
                    R(['Amazon', 'Nova 2 Pro', '$1.25 / $10 · preview'], 'Amazon Nova 2 Pro $1.25 / $10 · preview'),
                    R(['Meta', 'Muse Wonder', '$4 / $20 · closed weights'], 'Meta Muse Wonder $4 / $20 · closed weights'),
                ], note='Prices checked November 30, 2026. A list price, not a cost per finished task.',
                     must=['prices checked November 30, 2026', 'A list price, not a cost per finished task']),
            ]),
        dict(
            slug='ai-application-revenue', ch='sec-stack',
            title='AI application revenue 2026: who earns what, and at what margin | DVC',
            h1='How much revenue do AI applications make in 2026?',
            desc=f'What users pay AI applications, about $57B a year; the top AI application companies by revenue, their margins, and usage and adoption. '
                 f'State of AI by DVC, updated {updated_text}.',
            fig='~$57B a year', fig_label='what users pay AI applications, 2026',
            lead='Users pay AI applications about $57B a year. The labs’ own apps are about $40B: ChatGPT consumer about $25B and Claude subscriptions '
                 '$14–17B. AI-native apps are about $13B (Cursor ~$4.6B; Higgsfield, Cognition and Perplexity about $1B each; 15 more), and '
                 'incumbents’ disclosed AI revenue is about $3.4B.',
            must=['"~$57B"', 'The labs’ own apps, about $40B', 'ChatGPT consumer about $25B', 'Claude subscriptions $14–17B', 'AI-native apps, about $13B',
                  'Cursor ~$4.6B; Higgsfield, Cognition and Perplexity about $1B each; 15 more', 'incumbents’ disclosed AI revenue, about $3.4B'],
            sections=[
                dict(h='Top AI application companies by annualized revenue', rank=True,
                     note='Company disclosures, filings and press reports, latest 2026 figures; DVC count. OpenAI’s figure includes partner sales, the way '
                          'Anthropic counts. DVC marks DVC portfolio companies.',
                     must=['company disclosures, filings and press reports, latest 2026 figures; DVC count', 'with partner sales included, the way Anthropic counts']),
                dict(h='What users pay, by group', cols=['Group', 'Annualized', 'Includes'], rows=[
                    R(['The labs’ own apps', 'about $40B', 'ChatGPT consumer about $25B; Claude subscriptions $14–17B'],
                      ['The labs’ own apps, about $40B', 'ChatGPT consumer about $25B', 'Claude subscriptions $14–17B'], check=[1]),
                    R(['AI-native apps', 'about $13B', 'Cursor ~$4.6B; Higgsfield, Cognition and Perplexity about $1B each; 15 more'],
                      'AI-native apps, about $13B (Cursor ~$4.6B; Higgsfield, Cognition and Perplexity about $1B each; 15 more)'),
                    R(['Incumbents’ disclosed AI revenue', 'about $3.4B', 'Salesforce Agentforce, Workday, Adobe, Kling'],
                      'incumbents’ disclosed AI revenue, about $3.4B (Salesforce Agentforce, Workday, Adobe, Kling)'),
                    R(['Passed on to the labs as API fees', 'about $7B', 'also counted in model-lab revenue'],
                      'About $7B of app revenue goes on to the labs as API fees and is also in Layer 4', check=[]),
                ], note='DVC count, annualized, autumn 2026. The split of lab revenue between apps and API is an estimate. A floor: Microsoft 365 Copilot, '
                        'Gemini apps, Midjourney and other undisclosed revenue are not counted.',
                     must=['The split of lab revenue between apps and API is an estimate',
                           'A floor: Microsoft 365 Copilot, Gemini apps, Midjourney and other undisclosed revenue are not counted']),
                dict(h='Gross margins', cols=['Who', 'Gross margin', 'Note'], rows=[
                    R(['Traditional SaaS', '70–80%', 'the comparison point'], 'Traditional SaaS 70–80% gross margin The comparison point', check=[1]),
                    R(['AI products, average', '53%', 'projected for 2026, up from 45% in 2025 (ICONIQ, ~300 builders)'],
                      'AI products, average 53% Projected for 2026, up from 45% in 2025 (ICONIQ, ~300 builders)', check=[1]),
                    R(['Lovable', '65% target', 'for H2 2026, in its investor deck (Sifted)'], 'Lovable 65% target Target for H2 2026 in its investor deck (Sifted)', check=[1]),
                    R(['Cursor', 'about zero', '−23% in the quarter to Jan 2026; slightly positive by April'],
                      'Cursor about zero −23% in the quarter to Jan 2026; slightly positive by April (The Information, Sacra)'),
                    R(['Share of an AI app’s revenue spent on inference', '30–60%', 'DVC estimate; coding agents such as Cursor spend 90% or more'],
                      ['"30–60%"', 'coding agents such as Cursor spend 90% or more'], check=[1]),
                ], src='ICONIQ, State of AI (July 2026); Sifted; The Information; Sacra.', src_must=['ICONIQ’s State of AI (July 2026)', 'The Information, Sacra']),
                dict(h='Usage and adoption', cols=['Figure', 'What it measures'], fig_col=0, rows=[
                    R(['70% → 50%', 'ChatGPT’s share of AI prompts, January to June 2026'], '70% → 50% ChatGPT’s share of AI prompts, January to June 2026', check=[0, 1]),
                    R(['30%', 'Gemini’s share of prompts by June'], '30% Gemini’s share of prompts by June', check=[0, 1]),
                    R(['2% → 11%', 'Claude’s prompt share in the first half'], '2% → 11% Claude’s prompt share in the first half', check=[0, 1]),
                    R(['35% / 29%', 'of desktop and mobile users used AI assistant tools in June 2026'],
                      '35% / 29% of desktop and mobile users used AI assistant tools in June 2026', check=[0, 1]),
                    R(['56.8%', 'of businesses in Ramp’s October sample pay for AI: 44.8% pay Anthropic and 40.6% OpenAI, with overlap'],
                      '56.8% of businesses in Ramp’s October sample pay for AI: 44.8% pay Anthropic and 40.6% OpenAI, with overlap', check=[0, 1]),
                    R(['21% → 46%', 'of paid search ads in consumer credit cards ran alongside Google’s AI Overviews, Q2 to Q4 2025'],
                      '21% → 46% of paid search ads in consumer credit cards ran alongside Google’s AI Overviews, Q2 to Q4 2025', check=[0, 1]),
                ], src='Comscore Q2 2026 AI Intelligence Report (Sep 22, 2026); Ramp AI Index, Nov 11.',
                     src_must=['Comscore Q2 2026 AI Intelligence Report (Sep 22, 2026)', 'Ramp AI Index']),
            ]),
        dict(
            slug='ai-valuation-multiples', ch='sec-investing',
            title='AI startup valuation multiples 2026: what the market pays per dollar of revenue | DVC',
            h1='What revenue multiples do AI companies trade at in 2026?',
            desc=f'Valuation divided by annualized revenue for Cognition, Sierra, Harvey, ElevenLabs, Lovable, Anthropic, OpenAI, Cursor and Higgsfield, '
                 f'and where venture money in AI goes. State of AI by DVC, updated {updated_text}.',
            fig='8–48×', fig_label='the AI application layer, valuation ÷ annualized revenue',
            lead='At their latest dated transactions, AI application companies were valued at about 8× to 48× annualized revenue, from Higgsfield at '
                 '~8× to Cognition at 48×. Anthropic and OpenAI were both at about 18×. AI took 64% of all global venture funding in Q3 2026, and '
                 'OpenAI and Anthropic alone raised 43% of all startup funding in H1 2026.',
            must=['App Layer at 8–48×', 'and 64% in Q3 2026 ($102B of $159B, Crunchbase)', 'OpenAI and Anthropic = 43% of all startup funding in H1 2026'],
            sections=[
                dict(h='What the market pays per dollar of revenue', cols=['Company', 'Multiple', 'Valuation', 'Annualized revenue'], rows=[
                    R(['Cognition', '48×', '$48B round, Sep 8, 2026', '$1B run-rate Sep 25, 2026'], 'Cognition $48B round, Sep 8, 2026 $1B run-rate Sep 25, 2026 48×'),
                    R(['Sierra', '~40×', '$15.8B round, May 2026', '$400M+ ARR Oct 30, 2026'], 'Sierra $15.8B round, May 2026 $400M+ ARR Oct 30, 2026 ~40×'),
                    R(['Harvey', '~39×', '$15.5B round, Sep 9, 2026', '~$400M ARR Sacra estimate, Aug 2026'], 'Harvey $15.5B round, Sep 9, 2026 ~$400M ARR Sacra estimate, Aug 2026 ~39×'),
                    R(['ElevenLabs', '~37×', '$22B tender, Sep 30, 2026', '$600M ARR Sep 24, 2026'], 'ElevenLabs $22B tender, Sep 30, 2026 $600M ARR Sep 24, 2026 ~37×'),
                    R(['Lovable', '~22×', '$13.3B round, Aug 12, 2026', '$600M+ run-rate Sep 24, 2026'], 'Lovable $13.3B round, Aug 12, 2026 $600M+ run-rate Sep 24, 2026 ~22×'),
                    R(['Anthropic', '~18×', '~$1.5T IPO, fully diluted, Nov 18, 2026', '$81B run-rate Oct 31, 2026'],
                      'Anthropic ~$1.5T IPO, fully diluted, Nov 18, 2026 $81B run-rate Oct 31, 2026 ~18×'),
                    R(['OpenAI', '~18×', '$1.25T round, Nov 6, 2026', '~$70B on Anthropic’s basis end of Sep 2026; ~$50B net'],
                      'OpenAI $1.25T round, Nov 6, 2026 ~$70B on Anthropic’s basis end of Sep 2026; ~$50B net ~18×'),
                    R(['Cursor', '15×', '$60B SpaceX all-stock deal, signed Jun 16, 2026', '$4B ARR Jun 2026'],
                      'Cursor $60B SpaceX all-stock deal, signed Jun 16, 2026 $4B ARR Jun 2026 15×'),
                    R(['Higgsfield', '~8×', '$5.4B Series B, Aug 17, 2026', '~$700M run-rate Aug 2026; $1B by September'],
                      'Higgsfield DVC $5.4B Series B, Aug 17, 2026 ~$700M run-rate Aug 2026; $1B by September ~8×', dvc=True),
                ], note='Valuation at the dated transaction divided by annualized revenue at the nearest disclosure; DVC arithmetic on company-disclosed '
                        'run-rates, which are not audited revenue. Etched ($21B, Aug 2026) and Rhoda ($1.7B per Bloomberg, Mar 2026) have not disclosed revenue. '
                        'DVC marks DVC portfolio companies.',
                     must=['Valuation at the dated transaction divided by annualized revenue at the nearest disclosure; DVC arithmetic on company-disclosed run-rates, which are not audited revenue',
                           'Etched ($21B, Aug 2026) and Rhoda ($1.7B per Bloomberg, Mar 2026) have not disclosed revenue']),
                dict(h='Where the venture money goes', cols=['Figure', 'What it measures'], fig_col=0, rows=[
                    R(['61%', 'AI’s share of all global venture funding in 2025'], 'AI captured roughly 61% of all global VC in 2025', check=[0]),
                    R(['64%', 'AI’s share in Q3 2026: $102B of $159B'], 'and 64% in Q3 2026 ($102B of $159B, Crunchbase)', check=[0]),
                    R(['66%', 'AI’s share of $59B in October 2026, led by DeepSeek’s $15.9B round at a $90B valuation'],
                      'In October AI took 66% of $59B, led by DeepSeek’s $15.9B round at a $90B valuation', check=[0]),
                    R(['$217B', 'raised by OpenAI and Anthropic: 43% of all startup funding in H1 2026'],
                      '2 companies raised $217B OpenAI and Anthropic = 43% of all startup funding in H1 2026', check=[0]),
                    R(['60%', 'of global funding came in rounds of $1B or more, about $320B, 2026 to July'],
                      '60% of global funding came in $1B+ rounds about $320B, 2026 to July', check=[0]),
                    R(['27', 'rounds of $1B or more in Q3 2026, a record for one quarter'], '27 rounds of $1B or more in Q3 2026 a record for one quarter', check=[0]),
                    R(['more than $100B', 'forecast sovereign-fund investment in AI and digitalisation in 2026, up from $66B in 2025'],
                      'Sovereign funds are forecast to put more than $100B into AI and digitalisation in 2026, up from $66B in 2025 (EY, Aug 2026)', check=[0]),
                    R(['nearly 88%', 'US share of AI startup funding in 2026 to mid-June: $319B'],
                      'The US took nearly 88% of AI startup funding in 2026 to mid-June, $319B', check=[0]),
                    R(['24%', 'San Francisco Bay Area share of all global venture funding in Q3 2026'],
                      'In Q3 the San Francisco Bay Area alone took 24% of all global venture funding (Crunchbase)', check=[0]),
                ], note='The total is reported at both $427B and $440B depending on the tracker cut, so shares are given rather than one total.',
                     must=['The denominator is reported at both $427B and $440B depending on the tracker cut'],
                     src='Crunchbase; EY, Aug 2026; CNBC, OECD and company announcements.', src_must=['Source: EY, Aug 2026', 'Source: CNBC, Crunchbase, OECD, company announcements 2025–2026']),
                dict(h='Dot-com vs AI', cols=['', 'Dot-com (2000)', 'AI (2026)'], fig_col=None, rows=[
                    R(['Revenue', 'Minimal / speculative', 'Anthropic alone at an $81B run-rate (Oct 31, 2026)'],
                      'Revenue Minimal / speculative Anthropic alone at an $81B run-rate (Oct 31, 2026)'),
                    R(['Enterprise adoption', 'Early experiments', '89% of organisations use AI in at least one function (McKinsey, Aug 2026)'],
                      'Enterprise Adoption Early experiments 89% of organisations use AI in at least one function (McKinsey, Aug 2026)'),
                    R(['Infrastructure spend', 'Telco capex bubble', '$730B hyperscaler capex (2026 guidance)'], 'Infra Spend Telco capex bubble $730B hyperscaler capex (2026 guidance)'),
                    R(['Moats', 'Weak — eyeballs only', 'Data, compute, distribution'], 'Moats Weak — eyeballs only Data, compute, distribution'),
                ]),
            ]),
        dict(
            slug='robotaxis-and-humanoid-robots', ch='sec-physical',
            title='Robotaxis and humanoid robots in 2026: rides, miles, shipments and funding | DVC',
            h1='How far along are robotaxis and humanoid robots in 2026?',
            desc=f'Humanoid funding of $11.9B in 2026, about 13,000 humanoids shipped in 2025, Waymo, Tesla, Baidu and other robotaxis, autonomous trucking '
                 f'and robot spending. State of AI by DVC, updated {updated_text}.',
            fig='$11.9B', fig_label='humanoid funding in 2026 to Nov 23, vs $4.8B in all of 2025',
            lead='Humanoid funding reached $11.9B in 2026 by Nov 23, versus $4.8B in all of 2025 (Dealroom). About 13,000 humanoids shipped in 2025, '
                 'about 87% of them in China (Omdia). Waymo gave 15M rides in 2025 and runs about 500K a week in 15 commercial US markets; Tesla counts '
                 'about 2M unsupervised robotaxi miles in Q3 2026.',
            must=['$11.9B Humanoid funding in 2026 to Nov 23 vs $4.8B in all of 2025', 'Dealroom, Nov 23 2026', '2025 HUMANOID SHIPMENTS ~13,000 units China ~87%',
                  'Waymo 15M rides in 2025 · ~500K a week', '15 commercial US markets', '~2M unsupervised robotaxi miles (Q3 2026)'],
            sections=[
                dict(h='Robotaxis', cols=['Company', 'Scale', 'Footprint'], rows=[
                    R(['Waymo (Alphabet)', '15M rides in 2025 · ~500K a week · $126B valuation', '15 commercial US markets'],
                      ['Waymo 15M rides in 2025 · ~500K a week · $126B valuation', '15 commercial US markets']),
                    R(['Tesla', '~18B FSD miles (Nov 2026) · ~2M unsupervised robotaxi miles (Q3 2026)', 'Austin since June 2025; Cybercab production from Q2 2026'],
                      'Tesla ~18B FSD miles (Nov 2026) · ~2M unsupervised robotaxi miles (Q3 2026) 8× safer than human drivers (Tesla data) Austin since June 2025; Cybercab production from Q2 2026'),
                    R(['Baidu Apollo Go', '390M+ autonomous km (Oct 31, 2026)', '30 cities; fully driverless commercial service in Dubai'],
                      ['390M+ autonomous km (Oct 31, 2026)', 'Global footprint of 30 cities; fully driverless commercial service in Dubai'], check=[1]),
                    R(['Pony.ai', '2,768 robotaxis (Sep 2026)', 'Shenzhen, Shanghai, Beijing, Guangzhou'], ['2,768 robotaxis (Sep 2026)', 'Operates in Shenzhen, Shanghai, Beijing, Guangzhou']),
                    R(['WeRide', '1,800+ robotaxis worldwide', '~400 in the Middle East, fully driverless in Abu Dhabi and Dubai'],
                      ['1,800+ robotaxis worldwide', '~400 robotaxis in the Middle East (Jul 31, 2026), fully driverless in Abu Dhabi and Dubai'], check=[1]),
                    R(['Zoox (Amazon)', 'up to 2,500 a year for two years', 'first NHTSA commercial exemption for a vehicle with no steering wheel; paid rides start in Las Vegas'],
                      ['up to 2,500 a year for two years', 'NHTSA granted the first commercial exemption for such a vehicle', 'Paid rides start in Las Vegas'], check=[1]),
                    R(['Wayve', '$8.6B valuation', 'supervised Uber robotaxi rides in London since Sep 3, 2026'],
                      ['$1.2B Series D at an $8.6B valuation (Feb 2026)', 'Supervised Uber robotaxi rides in London since Sep 3, 2026'], check=[1]),
                ], src='Waymo; Tesla Q3 2026 Update (Oct 21, 2026); Baidu Q3 2026 results (Nov 16, 2026); Pony.ai Q3 2026 results (Nov 18, 2026); '
                       'WeRide Q2 2026 results; NHTSA and Zoox; Wayve and Reuters.',
                     src_must=['Tesla Q3 2026 Update (Oct 21, 2026)', 'Baidu Q3 2026 results (Nov 16, 2026)', 'Pony.ai Q3 2026 results (Nov 18, 2026)', 'WeRide Q2 2026 results']),
                dict(h='Cost per mile', cols=['Service', 'Per mile'], rows=[
                    R(['Uber / Lyft', '~$1.90'], '~$1.90 Uber/Lyft per mile $1.66–2.50 Waymo per mile $1.40 Tesla Robotaxi per mile $0.25 ARK at-scale projection'),
                    R(['Waymo', '$1.66–2.50'], '~$1.90 Uber/Lyft per mile $1.66–2.50 Waymo per mile $1.40 Tesla Robotaxi per mile $0.25 ARK at-scale projection'),
                    R(['Tesla Robotaxi', '$1.40'], '~$1.90 Uber/Lyft per mile $1.66–2.50 Waymo per mile $1.40 Tesla Robotaxi per mile $0.25 ARK at-scale projection'),
                    R(['ARK at-scale projection', '$0.25'], '~$1.90 Uber/Lyft per mile $1.66–2.50 Waymo per mile $1.40 Tesla Robotaxi per mile $0.25 ARK at-scale projection'),
                ], src='ARK Invest, Waymo, Tesla, 2025–2026.', src_must=['ARK Invest, Waymo, Tesla, 2025–2026']),
                dict(h='Humanoid robot makers', cols=['Company', 'Figure', 'Note'], rows=[
                    R(['Figure AI', '$39B', 'valuation; no priced round since Sep 2025'], ['Figure AI $39B val', 'Source: Figure, Sep 2025; no priced round since'], check=[1]),
                    R(['Tesla Optimus', 'In production at Fremont', 'no deliveries'], 'Tesla Optimus In production at Fremont; no deliveries'),
                    R(['1X', '~$6B', 'SoftBank talks'], '1X ~$6B (SoftBank talks)'),
                    R(['Apptronik', '$935M+ raised', ''], 'Apptronik $935M+ raised'),
                    R(['Neura Robotics', 'Up to $1.4B Series C', ''], 'Neura Robotics Up to $1.4B Series C'),
                    R(['Unitree', '5,511 shipped 2025', 'IPO Aug 2026'], 'Unitree 5,511 shipped 2025 · IPO Aug 2026'),
                    R(['Agibot', '5,100+ shipped 2025', ''], 'Agibot 5,100+ shipped 2025'),
                    R(['Agility Robotics', 'Nasdaq: AGLT since Nov 2026', 'customers include GXO and Schaeffler'], 'Agility Robotics Nasdaq: AGLT since Nov 2026 · GXO, Schaeffler', check=[1]),
                ], note='2025 humanoid shipments: about 13,000 units, China about 87% (Omdia, 13,318 units). Counterpoint and IDC put 2025 at 16,000–18,000.',
                     must=['Omdia (13,318 units), 2026; Counterpoint and IDC put 2025 at 16,000–18,000']),
                dict(h='Robot brains: the models behind physical AI', cols=['Company', 'Valuation', 'Raised'], rows=[
                    R(['Physical Intelligence', '$5.6B, in talks at more than $11B', '~$1.07B'], '$5.6B val · talks at >$11B ~$1.07B raised', check=[2]),
                    R(['Skild AI', '$14B', '$1.8B'], 'Skild AI Universal Robot Brain $14B val $1.8B raised'),
                    R(['Rhoda AI', '$1.7B', '$450M'], 'Rhoda AI Video Models → Robot Imagination $1.7B val $450M raised', dvc=True),
                ], note='DVC marks DVC portfolio companies.'),
                dict(h='Autonomous trucking', cols=['Company', 'Scale', 'Note'], rows=[
                    R(['Aurora', '500K+ commercial driverless miles', '200 trucks by end Feb 2027; about $9M of 2026 revenue expected'],
                      ['500K+ commercial driverless miles', '200 trucks by end Feb 2027', 'Expects about $9M of 2026 revenue'], check=[1]),
                    R(['Gatik', '$600M contracted revenue', 'fully driverless trucks at commercial scale; 85,000 driverless orders'],
                      ['$600M contracted revenue', 'First US company with fully driverless trucks at commercial scale', '85,000 driverless orders'], check=[1]),
                    R(['Kodiak', '37 driverless trucks (Q3 2026)', 'first long-haul driverless lane: Dallas–Houston I-45'],
                      ['37 driverless trucks (Q3 2026)', 'first long-haul driverless lane: Dallas–Houston I-45']),
                ], src='Aurora Q3 2026 shareholder letter (Oct 28, 2026); Gatik, FreightWaves, Aug 2026; Kodiak Q3 2026 results (Nov 5, 2026).',
                     src_must=['Aurora Q3 2026 shareholder letter (Oct 28, 2026)', 'Kodiak Q3 2026 results (Nov 5, 2026)']),
                dict(h='Robot spending and factories', cols=['Figure', 'What it measures'], fig_col=0, rows=[
                    R(['About $155B', 'of robots and robotic systems bought in 2025; the largest single buyer was defense and public safety'],
                      ['About $155B of robots and robotic systems were bought in 2025', 'the largest single buyer was not a factory: it was defense and public safety'], check=[0]),
                    R(['$15B', 'of venture capital buying the next robotics stack before it has revenue'], '$15B of venture capital is buying the next stack before it has revenue', check=[0]),
                    R(['59%', 'of manufacturers actively use smart manufacturing and 18% are in pilots (Rockwell’s 2026 survey of 1,560 manufacturers in 17 countries)'],
                      'Rockwell’s 2026 survey of 1,560 manufacturers in 17 countries finds 59% actively using smart manufacturing and 18% in pilots', check=[0]),
                ]),
            ]),
    ]
