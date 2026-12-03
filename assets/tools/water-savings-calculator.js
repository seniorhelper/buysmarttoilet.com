/* Ported from the Sep 2026 content kit. */
(function(){
  var newg=1.28;
  var g=document.getElementById('ws-new');
  g.addEventListener('click',function(e){
    var b=e.target.closest('.bst-opt'); if(!b) return;
    [].forEach.call(g.querySelectorAll('.bst-opt'),function(x){x.setAttribute('aria-pressed','false');});
    b.setAttribute('aria-pressed','true'); newg=parseFloat(b.dataset.v);
  });
  document.getElementById('ws-go').addEventListener('click',function(){
    var old=parseFloat(document.getElementById('ws-old').value);
    var ppl=parseInt(document.getElementById('ws-people').value,10)||1;
    var rate=parseFloat(document.getElementById('ws-rate').value);
    var box=document.getElementById('ws-res');
    if(isNaN(rate)||rate<0){rate=12;}

    var perFlush=old-newg;
    var gal=Math.round(perFlush*5*ppl*365);
    var dollars=gal/1000*rate;

    if(perFlush<=0){
      box.className='bst-out on bst-res-warn';
      box.innerHTML='<h4>You already have an efficient toilet</h4>'+
        '<p>At '+old+' GPF you are at or below what a replacement would use. <strong>Do not replace this toilet to save water</strong> \u2014 there is nothing to save.</p>'+
        '<p>If you want a heated seat and a bidet, a <a href="/products/anzzi-smart-bidet-seat-auto-lid/">bidet seat from $299</a> gets you that without touching the toilet. That is the honest recommendation here.</p>';
      box.scrollIntoView({behavior:'smooth',block:'nearest'});
      return;
    }

    var pct=Math.round(perFlush/old*100);
    var cls = dollars>=60 ? 'bst-res-ok' : 'bst-res-warn';
    var payback = dollars>0 ? (399/dollars) : 0;

    var h='<h4>You\u2019d save about '+gal.toLocaleString()+' gallons a year</h4>'+
      '<p>Cutting '+perFlush.toFixed(2)+' gallons per flush is a <strong>'+pct+'% reduction</strong>, across roughly '+
      (5*ppl).toLocaleString()+' flushes a day.</p>'+
      '<p class="bst-big">'+
      '\u2248 $'+dollars.toFixed(0)+' per year</p>';

    if(payback>0){
      h+='<p>Against our $399 comfort-height toilet, that is roughly a <strong>'+payback.toFixed(1)+'-year</strong> payback on water alone';
      h+= payback>8 ? ' \u2014 which is long. Buy it for the comfort height or the flush, not the savings.</p>'
                    : '.</p>';
    }
    if(rate>0 && rate<8){
      h+='<div class="bst-note"><b>Check your sewer charge</b>'+
         '<p>Many utilities bill sewer based on water use, which can double the effective rate. If yours does, add it to the rate above and run this again.</p></div>';
    }
    h+='<p class="bst-big">'+
       'Estimate based on the widely used figure of 5 flushes per person per day. Your actual use will differ. '+
       'Check for a leaking flapper before replacing anything \u2014 a silent leak wastes more than the GPF difference.</p>';

    box.className='bst-out on '+cls;
    box.innerHTML=h;
    box.scrollIntoView({behavior:'smooth',block:'nearest'});
  });
})();
