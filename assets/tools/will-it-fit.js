/* Ported from the Sep 2026 content kit. */
(function(){
  var state={ri:'',outlet:'',drain:'',shape:''};
  function group(id,key){
    var g=document.getElementById(id);
    g.addEventListener('click',function(e){
      var b=e.target.closest('.bst-opt'); if(!b) return;
      [].forEach.call(g.querySelectorAll('.bst-opt'),function(x){x.setAttribute('aria-pressed','false');});
      b.setAttribute('aria-pressed','true'); state[key]=b.dataset.v;
    });
  }
  group('wf-out','outlet'); group('wf-drain','drain'); group('wf-shape','shape');
  document.getElementById('wf-ri').addEventListener('change',function(){state.ri=this.value;});

  var P={
    echo:['ENVO Echo Tankless Smart Toilet','$995','/products/envo-echo-smart-bidet-toilet/'],
    dia:['ENVO Dia One-Piece Smart Toilet','$1,249','/products/envo-dia-smart-bidet-toilet/'],
    nesso:['Nesso Upflush Macerating Toilet','$1,299','/products/nesso-upflush-macerating-toilet/'],
    two:['Two-Piece ADA Comfort Height Toilet','$399','/products/anzzi-two-piece-ada-toilet/'],
    odin:['Odin One-Piece Dual Flush Toilet','$467.99','/products/odin-one-piece-dual-flush-toilet/'],
    dive:['Dive Electric Bidet Seat','$599.99','/products/dive-smart-electric-bidet-seat/'],
    minnow:['Minnow Manual Bidet Seat','$149.99','/products/minnow-manual-bidet-seat/'],
    s106:['Smart Bidet Seat (auto lid)','$299','/products/anzzi-smart-bidet-seat-auto-lid/'],
    s107:['Smart Bidet Seat 107','$349','/products/anzzi-smart-bidet-seat-107/'],
    xl:['XL COMFORT Toilet Seat','$99','/products/xl-comfort-round-toilet-seat/']
  };
  function row(k,why){var p=P[k];
    return '<li><a href="'+p[2]+'"><strong>'+p[0]+'</strong></a> — '+p[1]+'<br><span class="bst-dim">'+why+'</span></li>';}

  document.getElementById('wf-go').addEventListener('click',function(){
    var box=document.getElementById('wf-out-box'), h='', cls='bst-res-ok';

    if(!state.ri||!state.outlet||!state.drain){
      box.className='bst-out on bst-res-warn';
      box.innerHTML='<h4>Answer questions 1 through 3 first</h4><p>Question 4 is optional unless you\u2019re buying a bidet seat.</p>';
      return;
    }

    /* no drain -> upflush is the only honest answer */
    if(state.drain==='no'){
      box.className='bst-out on bst-res-ok';
      box.innerHTML='<h4>You need an upflush system, not a standard toilet</h4>'+
        '<p>With no drain below the floor, a conventional toilet means breaking concrete. One product here solves it:</p>'+
        '<ul>'+row('nesso','Pumps 26 ft up or 197 ft across to your existing stack. Plugs into a standard outlet \u2014 no new drain line.')+'</ul>'+
        '<p>Next step: <a href="/upflush-calculator/">check your pump distance</a> to confirm your run is inside those limits.</p>';
      return;
    }

    /* rough-in not standard */
    if(state.ri==='10'||state.ri==='14'){
      cls='bst-res-warn';
      h+='<h4>Your rough-in is non-standard</h4>'+
         '<p>Every toilet we carry is a <strong>12-inch</strong> rough-in, so a '+state.ri+'-inch bathroom needs a conversation before you order. '+
         'Bidet seats below are unaffected \u2014 they bolt to the toilet you already have.</p>';
    } else if(state.ri==='0'){
      cls='bst-res-warn';
      h+='<h4>Measure before you order a toilet</h4>'+
         '<p>Wall to the center of the floor bolts. Two minutes with a tape measure. Bidet seat results below are still valid \u2014 those don\u2019t depend on rough-in.</p>';
    } else {
      h+='<h4>Good news \u2014 standard 12-inch rough-in</h4><p>Every toilet on this site fits your bathroom.</p>';
    }

    /* electric path */
    var canElec = state.outlet!=='no';   /* 'unsure' still shows electric, with a caveat */
    h+='<h4>What fits your bathroom</h4><ul>';

    if(state.ri==='12'){
      if(canElec){
        h+=row('echo','Tankless, heated seat, UV nozzle, touchless lid. Ships freight, curbside.');
        h+=row('dia','One-piece with hidden foot-sensor flush and self-sterilizing nozzle.');
      }
      h+=row('two','No electricity needed. ADA comfort height. Elongated or round, same price.');
      h+=row('odin','No electricity needed. Dual flush, seamless one-piece, seat included.');
    }

    if(state.shape==='elongated'||state.shape==='round'||state.shape===''||state.shape==='na'){
      if(state.shape==='elongated'){
        if(canElec){ h+=row('dive','Elongated only. Oscillating wand, dryer, air purifier.');
                     h+=row('s107','Elongated version. Auto lid, heated seat, deodorizer.');
                     h+=row('s106','Elongated version. Auto lid, heated seat, dryer.'); }
        h+=row('minnow','Elongated. Non-electric \u2014 runs on water pressure, no outlet needed.');
      } else if(state.shape==='round'){
        if(canElec){ h+=row('s107','Round version available. Auto lid, heated seat, deodorizer.');
                     h+=row('s106','Round version available. Auto lid, heated seat, dryer.'); }
        h+=row('xl','Fits round or elongated. 800 lb capacity, 75% more seating area.');
      }
    }
    h+='</ul>';

    if(state.outlet==='no'){
      cls = (state.ri==='12') ? 'bst-res-warn' : cls;
      h+='<div class="bst-stop"><b>No outlet \u2014 electric models excluded</b>'+
         '<p>We left out every smart toilet and electric bidet seat, because none of them will work without power. '+
         'The items above genuinely run without it. If you\u2019d rather add an outlet, get an electrician\u2019s quote '+
         '<em>before</em> ordering \u2014 <a href="/smart-toilet-electrical-requirements/">here\u2019s what\u2019s involved</a>.</p></div>';
    }
    if(state.outlet==='unsure'){
      h+='<div class="bst-warn"><b>Check the outlet before you order</b>'+
         '<p>Look behind and beside the toilet for a receptacle with TEST and RESET buttons. '+
         'It takes ten seconds and it decides half this list. We\u2019ve shown non-electric options plus the electric ones \u2014 '+
         'confirm before you buy an electric model.</p></div>';
    }

    box.className='bst-out on '+cls;
    box.innerHTML=h;
    box.scrollIntoView({behavior:'smooth',block:'nearest'});
  });
})();
