(function(){
  'use strict';
  function init(){
    window.VISUAL_CHARTS.initPhysicalChart();
    window.EVIDENCE_VISUALS.mountBench(document.getElementById('model-task-picture'),false);
    var root=document.querySelector('.section--money-flow');
    if(root){
      root.querySelectorAll('.mf-toggle-btn').forEach(function(b){
        b.addEventListener('click',function(){
          var i=+b.dataset.lens;
          root.querySelectorAll('.mf-toggle-btn').forEach(function(x){x.classList.toggle('active',x===b);x.setAttribute('aria-pressed',String(x===b));});
          document.getElementById('mfYearToggle').dataset.activeIdx=String(i);
          root.querySelectorAll('[data-lenses]').forEach(function(x){x.textContent=JSON.parse(x.dataset.lenses)[i];if(x.dataset.lensTitles)x.title=JSON.parse(x.dataset.lensTitles)[i];});
        });
      });
      var journey=document.getElementById('mfJourneyOverlay');
      document.getElementById('mfJourneyBtn').addEventListener('click',function(){journey.classList.add('active');journey.style.display='flex';});
      document.getElementById('mfJourneyClose').addEventListener('click',function(){journey.classList.remove('active');journey.style.display='none';});
      journey.addEventListener('click',function(e){if(e.target===journey){journey.classList.remove('active');journey.style.display='none';}});
      document.addEventListener('keydown',function(e){if(e.key==='Escape'){journey.classList.remove('active');journey.style.display='none';}});
    }
    document.getElementById('visualExpandCopy').addEventListener('click',function(){document.querySelectorAll('.copy-detail').forEach(function(d){d.open=true;});});
    document.getElementById('visualCloseCopy').addEventListener('click',function(){document.querySelectorAll('.copy-detail').forEach(function(d){d.open=false;});});
    document.querySelectorAll('.nav-dot[tabindex]').forEach(function(el){el.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();el.click();}});});
    document.querySelectorAll('[data-visual-metric]').forEach(function(el){var m=NARRATIVE_DATA.metrics[el.dataset.visualMetric];if(m)el.textContent=m.display;});
    var routes={
      saas:{flow:['Software','Provider','Customer'],examples:'Harvey · Avoca · FleetWorks'},
      vertical:{flow:['AI + team','Outcome','Customer'],examples:'Crosby · Amperos · Doctronic'},
      rollup:{flow:['Acquire','Automate','Cash flow','Acquire'],examples:'Dwelly · Fura · Crete'}
    };
    document.querySelectorAll('#attack-angles-block .aa-col').forEach(function(col){
      var key=col.dataset.angle,route=routes[key];if(!route)return;
      var diagram=document.createElement('div');diagram.className='route-flow';diagram.setAttribute('aria-label',route.flow.join(' to '));
      route.flow.forEach(function(word,i){if(i){var arrow=document.createElement('i');arrow.textContent='→';diagram.appendChild(arrow);}var mark=document.createElement('span');mark.textContent=word;diagram.appendChild(mark);});
      col.querySelector('.aa-col-head').appendChild(diagram);
      var examples=document.createElement('p');examples.className='route-examples';examples.textContent=route.examples;diagram.after(examples);
      var rows=col.querySelector('.aa-rows'),detail=document.createElement('details'),summary=document.createElement('summary'),deep=document.createElement('dl');detail.className='route-depth';summary.textContent='Economics, fit and all examples';detail.appendChild(summary);deep.className='aa-rows';detail.appendChild(deep);
      Array.from(rows.children).slice(2).forEach(function(row){deep.appendChild(row);});rows.after(detail);
    });
    var context=document.querySelector('#attack-angles-block .aa-context');
    if(context){
      var notes=document.createElement('details'),label=document.createElement('summary');
      notes.className='route-framework';label.textContent='Framework, caveats and sources';notes.appendChild(label);
      context.before(notes);notes.appendChild(context);
      var note=document.querySelector('#attack-angles-block .aa-context-note');if(note)notes.appendChild(note);
    }
    var detail=document.getElementById('brushDetail');
    document.querySelectorAll('[data-brush-fact]').forEach(function(b){
      b.addEventListener('click',function(){var m=NARRATIVE_DATA.metrics[b.dataset.brushFact];detail.innerHTML='<strong>'+m.label+': '+m.display+'</strong> · '+m.period+'<br>'+m.qualifier+' <a href="'+m.url+'" target="_blank" rel="noopener noreferrer">'+m.source+' ↗</a>';});
    });
    var stories={
      control:['DeepSeek V4.1 Flash: MIT weights. Kimi K3 and GLM: check the exact artifact and license.','deepseek'],
      task:['Reasoning, output length, retries, tool calls and human review determine cost per completed task.','pricingFramework'],
      distribution:['DVC synthesis: the model supplies intelligence; runtime makes it act; distribution brings the customer.','serviceFramework']
    };
    document.querySelectorAll('[data-brush-story]').forEach(function(b){b.addEventListener('click',function(){var v=stories[b.dataset.brushStory],m=NARRATIVE_DATA.metrics[v[1]];detail.innerHTML=v[0]+' <a href="'+m.url+'" target="_blank" rel="noopener noreferrer">'+m.source+' ↗</a>';});});
    // Source lines leave the cards and blocks: each chapter ends with one folded list of them.
    // The originals stay in the page (hidden by a class), so the report still shows its sources without this script.
    function sourceLabel(el,ch){
      var box=el.closest('.d-thesis, .vibe-card, .rabbit-hole, .pai-brain-card, .pai-tier-card, .pai-av-card, .pai-stat-card, .ar-agent-card, .neo-card, .outlook-card, .model-card, .mf-layer, .chart-container, .capex-explorer');
      var t=box&&box.querySelector('.d-thesis-claim, .rabbit-hole-title, .mf-layer-title, .pai-stat-label, .chart-title, h3, h4, h5, strong');
      if(!t||!t.textContent.trim()){
        var best=null;
        ch.querySelectorAll('h2, h3, h4, .subsection-title').forEach(function(h){if(h.closest('[class*="card"], [class*="cell"], [class*="tile"], .rabbit-hole, .d-thesis, .mf-layer, .d-sources-wrap'))return;if(h.compareDocumentPosition(el)&4)best=h;});
        t=best;
      }
      var s=t?t.textContent.replace(/\s+/g,' ').trim():'';
      return s.length>72?s.slice(0,70)+'…':s;
    }
    function relocateSources(){
      document.querySelectorAll('article.visual-chapter').forEach(function(ch){
        var old=ch.querySelector(':scope > .d-sources-wrap');if(old)old.remove();
        var items=[],seen={};
        ch.querySelectorAll('.stat-source, .ew-split-source, .aug-sources, .d-note').forEach(function(el){
          if(el.closest('.mr, .river-section, [class*="hc-"], .mf-journey-overlay, .d-sources-wrap'))return;
          var text=el.textContent.replace(/\s+/g,' ').trim(),named=/^Sources?\s*:/i.test(text);
          var sourceClass=el.classList.contains('stat-source')||el.classList.contains('ew-split-source')||el.classList.contains('aug-sources');
          if(!named&&!sourceClass)return;                                           // a note on how to read the figure: stays
          if(!named&&!el.querySelector('a')&&!/\b20\d\d\b/.test(text))return;      // a qualifier with no source in it: stays
          el.classList.add('d-src-moved');
          var label=sourceLabel(el,ch),key=label+'|'+text;
          if(seen[key])return;seen[key]=1;
          items.push('<li><strong></strong>'+el.innerHTML.replace(/^\s*Sources?\s*:\s*/i,'')+'</li>');
          items.labels=(items.labels||[]).concat(label);
        });
        if(!items.length)return;
        var wrap=document.createElement('div');wrap.className='container d-sources-wrap';
        wrap.innerHTML='<details class="d-fold d-sources"><summary>Sources for this chapter ('+items.length+')</summary><div class="d-fold-body"><ul class="d-src-list">'+items.join('')+'</ul></div></details>';
        wrap.querySelectorAll('.d-src-list > li > strong:first-child').forEach(function(st,i){st.textContent=items.labels[i];});
        ch.appendChild(wrap);
      });
      document.documentElement.classList.add('d-sources-out');
    }
    relocateSources();
    window.addEventListener('load',function(){relocateSources();setTimeout(relocateSources,1500);});
    window.VISUAL_QA={metrics:function(){return Array.from(document.querySelectorAll('[data-visual-metric]')).filter(function(el){return el.textContent!==NARRATIVE_DATA.metrics[el.dataset.visualMetric].display;}).map(function(el){return el.dataset.visualMetric;});}};
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
