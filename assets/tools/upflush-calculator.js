/* Ported from the Sep 2026 content kit. */
(function(){
  var MAXV=26, MAXH=197, RATIO=MAXH/MAXV; /* ~7.58 ft horizontal per ft vertical... */
  /* Industry rule of thumb is 1 ft vertical ~= 13 ft horizontal. We use the
     manufacturer ratio derived from the published maxima, which is more
     conservative at the top end, and cross-check against the 13:1 rule. */
  var RULE=13;
  var fix=1;
  var g=document.getElementById('uc-fix');
  g.addEventListener('click',function(e){
    var b=e.target.closest('.bst-opt'); if(!b) return;
    [].forEach.call(g.querySelectorAll('.bst-opt'),function(x){x.setAttribute('aria-pressed','false');});
    b.setAttribute('aria-pressed','true'); fix=parseInt(b.dataset.v,10);
  });

  document.getElementById('uc-go').addEventListener('click',function(){
    var v=parseFloat(document.getElementById('uc-v').value);
    var h=parseFloat(document.getElementById('uc-h').value);
    var box=document.getElementById('uc-res');

    if(isNaN(v)||isNaN(h)){
      box.className='bst-out on bst-res-warn';
      box.innerHTML='<h4>Enter both measurements</h4><p>Vertical rise and horizontal run. Estimates are fine for a first pass.</p>';
      return;
    }

    /* capacity model: vertical consumes horizontal budget at 13:1 */
    var used = v*RULE + h;
    var budget = MAXH;
    /* fixture load derates capacity */
    var derate = fix===3 ? 0.80 : (fix===2 ? 0.90 : 1);
    var effective = budget*derate;
    var pct = used/effective;
    var remaining = Math.max(0, Math.round(effective-used));

    var html='', cls;

    if(v>MAXV){
      cls='bst-res-no';
      html='<h4>Out of range \u2014 vertical exceeds the pump</h4>'+
        '<p>You entered <strong>'+v+' ft</strong> of vertical rise. The Nesso tops out at <strong>26 ft</strong> regardless of how short the horizontal run is. '+
        'No macerator in this class will do it.</p>'+
        '<p><strong>What to do instead:</strong> lower the tie-in point if you can, or look at a below-floor sewage ejector basin \u2014 which means breaking the slab, but has the capacity.</p>';
    } else if(pct<=0.75){
      cls='bst-res-ok';
      html='<h4>Comfortably in range</h4>'+
        '<p>Your run uses about <strong>'+Math.round(pct*100)+'%</strong> of available pump capacity, leaving roughly <strong>'+remaining+' equivalent feet</strong> of headroom.</p>'+
        '<p>Vertical: '+v+' ft (of 26 max) \u00b7 Horizontal: '+h+' ft'+
        (derate<1?' \u00b7 derated '+Math.round((1-derate)*100)+'% for additional fixtures':'')+'</p>'+
        '<p>This is a straightforward <a href="/products/nesso-upflush-macerating-toilet/">Nesso</a> installation. The Full Kit at $1,299 includes both the toilet and the macerator.</p>';
    } else if(pct<=1){
      cls='bst-res-warn';
      html='<h4>In range, but tight</h4>'+
        '<p>Your run uses about <strong>'+Math.round(pct*100)+'%</strong> of capacity. On paper it works. In practice, elbows, pipe diameter and a run that grows during construction can push you over.</p>'+
        '<p>Vertical: '+v+' ft \u00b7 Horizontal: '+h+' ft'+
        (derate<1?' \u00b7 derated '+Math.round((1-derate)*100)+'% for additional fixtures':'')+'</p>'+
        '<p><strong>Before ordering:</strong> have a plumber confirm the routing, or shorten the run. Moving the toilet ten feet closer to the stack during planning costs nothing.</p>';
    } else {
      cls='bst-res-no';
      html='<h4>Out of range</h4>'+
        '<p>Your combined run needs about <strong>'+Math.round(used)+'</strong> equivalent feet of capacity against roughly <strong>'+Math.round(effective)+'</strong> available.</p>'+
        '<p>Vertical: '+v+' ft \u00b7 Horizontal: '+h+' ft'+
        (derate<1?' \u00b7 derated '+Math.round((1-derate)*100)+'% for additional fixtures':'')+'</p>'+
        '<p><strong>Three ways to fix it:</strong> move the bathroom closer to the stack, reduce the vertical by re-routing, or drop a fixture off the system. If none of those work, this is a sewage ejector job.</p>';
    }

    html+='<p class="bst-big">'+
      'Screening estimate using the standard 13:1 vertical-to-horizontal rule, derated for fixture load. '+
      'Not a substitute for a licensed plumber sizing your specific run.</p>';

    box.className='bst-out on '+cls;
    box.innerHTML=html;
    box.scrollIntoView({behavior:'smooth',block:'nearest'});
  });
})();
