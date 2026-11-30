/* Public evidence checked November 30, 2026 (benchmarks) and October 16, 2026 (compute mix). Scores are not interchangeable metrics. */
(function(root){
  'use strict';
  var modelCard='https://artificialanalysis.ai/evaluations/artificial-analysis-intelligence-index';
  var methodology='https://vals.ai/benchmarks/vals_index';
  var computeSource='https://newsletter.semianalysis.com/p/long-live-the-short-king-why-4-hi';
  var models=['Claude Fable 5.2','GPT-6.2 Astra','Gemini 4 Carbon','Claude Opus 5.5'];
  /* Independent leaderboards, checked November 30, 2026. `points` rows are index points, not percentages. */
  var rows=[
    ['Composite','AA Intelligence Index v5.0',[65,62,60,59],'Artificial Analysis, index points, figures as reported Nov 17, 2026. Effort settings differ: Fable, Astra and Opus at maximum, Carbon at high.',true],
    ['Knowledge work','Vals Index v2.2',[70.06,66.36,68.83,68.70],'Vals AI composite, updated Nov 25, 2026. Not a share of economic work automated.',false],
    ['Agentic coding','Terminal-Bench 4.1',[65.8,62.1,64.5,65.8],'Official leaderboard. Fable 5.2 and Opus 5.5 tie; a non-lab agent (Copilot Fusion, 71.2%) tops the board.',false],
    ['Agentic coding','AA Coding Agent Index v2.1',[58,53,55,58],'Artificial Analysis, index points, Nov 13, 2026. The Gemini 4 Carbon figure comes from a secondary summary of the table.',true]
  ].map(function(r){return {category:r[0],name:r[1],scores:r[2],method:r[3],points:r[4]};});
  var quarters=['Q1 2024','Q2 2024','Q3 2024','Q4 2024','Q1 2025','Q2 2025','Q3 2025','Q4 2025','Q1 2026','Q2 2026','Q3 2026 E','Q4 2026 E'];
  var pre=[67,63,57,55,53,50,40,32,23,13,10,7];
  var post=[4,5,6,7,9,14,24,36,42,50,53,55];
  var inference=[29,32,38,39,38,36,36,32,34,37,37,38];
  root.EVIDENCE_ADDITIONS={
    benchmarks:{models:models,rows:rows,source:modelCard,methodology:methodology,asOf:'Independent leaderboards, November 2026',defaultRows:[0,1,2,3]},
    compute:{
      quarters:quarters,pre:pre,post:post,inference:inference,defaultRows:[0,9,10,11],
      source:computeSource,modelSource:'https://semianalysis.com/tokenomics-model/',
      sourceImage:'https://substackcdn.com/image/fetch/$s_!U8e4!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F0327e1f0-2057-4961-b0ba-d7eb63abac64_1935x1212.png',
      vintage:'September 13, 2026 analyst model',
      scope:'Anthropic + OpenAI combined. Shares of lab compute capacity, including inference.',
      qualifier:'Modeled, not company-disclosed operating data. Both Q3 and Q4 2026 are marked E in the original. Rounded labels can sum to 99% or 101%. A shrinking share does not imply falling absolute pretraining compute.'
    }
  };
  if(root.NARRATIVE_DATA){
    var M=root.NARRATIVE_DATA.metrics;
    M.geminiBenchmarks={label:'Flagship model comparison',display:'4 leaderboards',period:'November 2026',asOf:'2026-11-30',url:modelCard,source:'Artificial Analysis, Vals AI, Terminal-Bench',type:'independent leaderboards',qualifier:'Different harnesses, effort settings and score types. No overall average is computed.'};
    M.computeMix={label:'Post-training / RL compute share',display:'53%',period:'Q3 2026 E · September 13 model vintage',asOf:'2026-09-13',url:computeSource,source:'SemiAnalysis Tokenomics Model',type:'analyst modeled estimate',qualifier:root.EVIDENCE_ADDITIONS.compute.scope+' '+root.EVIDENCE_ADDITIONS.compute.qualifier};
    M.computeForecast={label:'Pretraining share of lab compute',display:'7%',period:'Q4 2026 E · forecast',asOf:'2026-09-13',url:computeSource,source:'SemiAnalysis Tokenomics Model',type:'forecast',qualifier:root.EVIDENCE_ADDITIONS.compute.scope+' Not a measured current allocation or single-model training budget.'};
  }
})(typeof window!=='undefined'?window:globalThis);
