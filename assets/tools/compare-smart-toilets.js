/* Ported from the Sep 2026 content kit. */
(function(){
var D=[
{n:'ENVO Echo Tankless Smart Toilet',u:'/products/envo-echo-smart-bidet-toilet/',p:995,t:'toilet',
 heat:1,wash:1,dry:1,auto:1,uv:'UV nozzle',elec:1,ada:1,ship:'Freight',shape:'Elongated'},
{n:'ENVO Dia One-Piece Smart Toilet',u:'/products/envo-dia-smart-bidet-toilet/',p:1249,t:'toilet',
 heat:1,wash:1,dry:1,auto:1,uv:'UVC + pre-mist',elec:1,ada:1,ship:'Freight',shape:'Elongated'},
{n:'Nesso Upflush Macerating Toilet',u:'/products/nesso-upflush-macerating-toilet/',p:1299,t:'toilet',
 heat:0,wash:0,dry:0,auto:0,uv:'—',elec:1,ada:1,ship:'Freight',shape:'Elongated'},
{n:'Two-Piece ADA Comfort Height Toilet',u:'/products/anzzi-two-piece-ada-toilet/',p:399,t:'toilet',
 heat:0,wash:0,dry:0,auto:0,uv:'—',elec:0,ada:1,ship:'Check',shape:'Both'},
{n:'Odin One-Piece Dual Flush Toilet',u:'/products/odin-one-piece-dual-flush-toilet/',p:467.99,t:'toilet',
 heat:0,wash:0,dry:0,auto:0,uv:'—',elec:0,ada:0,ship:'Freight',shape:'Elongated'},
{n:'Dive Electric Bidet Seat',u:'/products/dive-smart-electric-bidet-seat/',p:599.99,t:'seat',
 heat:1,wash:1,dry:1,auto:0,uv:'Self-clean nozzle',elec:1,ada:0,ship:'Parcel',shape:'Elongated'},
{n:'Smart Bidet Seat 107',u:'/products/anzzi-smart-bidet-seat-107/',p:349,t:'seat',
 heat:1,wash:1,dry:1,auto:1,uv:'Self-rinse nozzle',elec:1,ada:0,ship:'Parcel',shape:'Both'},
{n:'Smart Bidet Seat (auto lid)',u:'/products/anzzi-smart-bidet-seat-auto-lid/',p:299,t:'seat',
 heat:1,wash:1,dry:1,auto:1,uv:'Self-rinse nozzle',elec:1,ada:0,ship:'Parcel',shape:'Both'},
{n:'Minnow Manual Bidet Seat',u:'/products/minnow-manual-bidet-seat/',p:149.99,t:'seat',
 heat:0,wash:0,dry:0,auto:0,uv:'Dual self-clean',elec:0,ada:0,ship:'Parcel',shape:'Elongated'},
{n:'XL COMFORT Toilet Seat',u:'/products/xl-comfort-round-toilet-seat/',p:99,t:'seat',
 heat:0,wash:0,dry:0,auto:0,uv:'—',elec:0,ada:0,ship:'Parcel',shape:'Both'}
];

var f={type:'all',feats:{},max:99999};
function yn(v){return v?'<td class="y">Yes</td>':'<td class="n">—</td>';}
function money(p){return '$'+p.toLocaleString(undefined,{minimumFractionDigits:(p%1?2:0),maximumFractionDigits:2});}

function render(){
  var rows=D.filter(function(d){
    if(f.type!=='all' && d.t!==f.type) return false;
    if(d.p>f.max) return false;
    if(f.feats.heat && !d.heat) return false;
    if(f.feats.noelec && d.elec) return false;
    if(f.feats.auto && !d.auto) return false;
    if(f.feats.dry && !d.dry) return false;
    if(f.feats.ada && !d.ada) return false;
    if(f.feats.parcel && d.ship!=='Parcel') return false;
    return true;
  }).sort(function(a,b){return a.p-b.p;});

  var b=document.getElementById('cmp-body');
  if(!rows.length){
    b.innerHTML='<tr><td colspan="12">'+
      'Nothing matches all of those at once. Loosen one filter \u2014 usually the budget or "no outlet needed."</td></tr>';
  } else {
    b.innerHTML=rows.map(function(d){
      return '<tr><td><a href="'+d.u+'"><strong>'+d.n+'</strong></a></td>'+
        '<td><strong>'+money(d.p)+'</strong></td>'+
        '<td>'+(d.t==='seat'?'Bidet seat':'Toilet')+'</td>'+
        yn(d.heat)+yn(d.wash)+yn(d.dry)+yn(d.auto)+
        '<td>'+d.uv+'</td>'+
        (d.elec?'<td class="n">Yes</td>':'<td class="y">No</td>')+
        yn(d.ada)+
        '<td>'+d.ship+'</td><td>'+d.shape+'</td></tr>';
    }).join('');
  }
  document.getElementById('cmp-count').textContent =
    rows.length+' of '+D.length+' product'+(rows.length===1?'':'s')+' match';
}

var t=document.getElementById('cmp-type');
t.addEventListener('click',function(e){
  var b=e.target.closest('.bst-opt'); if(!b) return;
  [].forEach.call(t.querySelectorAll('.bst-opt'),function(x){x.setAttribute('aria-pressed','false');});
  b.setAttribute('aria-pressed','true'); f.type=b.dataset.v; render();
});
var ft=document.getElementById('cmp-feat');
ft.addEventListener('click',function(e){
  var b=e.target.closest('.bst-opt'); if(!b) return;
  var on=b.getAttribute('aria-pressed')==='true';
  b.setAttribute('aria-pressed',on?'false':'true');
  f.feats[b.dataset.f]=!on; render();
});
document.getElementById('cmp-max').addEventListener('change',function(){
  f.max=parseFloat(this.value); render();
});
render();
})();
