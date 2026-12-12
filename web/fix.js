let sfOK=false;
function engineReady(){return new Promise(res=>{let n=0;sfw.onmessage=e=>{if(String(e.data).startsWith('uciok'))sfOK=true};
const t=setInterval(()=>{if(sfOK||++n>40){clearInterval(t);res(sfOK)}else sfw.postMessage('uci')},500)})}
function sf(fen,ms){return sfq=sfq.then(()=>new Promise(res=>{if(!sfOK)return res({cp:0,best:null,fail:true});
let L=null,done=false;const turn=fen.split(' ')[1];
const fin=v=>{if(!done){done=true;clearTimeout(to);res(v)}};
const to=setTimeout(()=>{sfOK=false;$('fb').textContent='Engine stopped responding';fin({cp:0,best:null,fail:true})},ms+8000);
sfw.onmessage=e=>{const l=String(e.data),m=l.match(/score (cp|mate) (-?\d+)/);if(l.startsWith('info')&&m)L=m;
else if(l.startsWith('bestmove')){let cp=0;if(L){const v=+L[2];cp=L[1]==='cp'?v:(v>0?10000-v:-10000-v);if(turn==='b')cp=-cp}fin({cp,best:l.split(' ')[1]})}};
sfw.postMessage('position fen '+fen);sfw.postMessage('go movetime '+ms)}))}
const fmtEv=cp=>Math.abs(cp)>=9000?(cp>0?'+M':'-M')+(10000-Math.abs(cp)):(cp>=0?'+':'')+(cp/100).toFixed(1);
$('fb').insertAdjacentHTML('beforebegin','<div id="evn" style="font:700 13px monospace;color:#ccc;margin-top:4px"></div>');
async function analyze(){const n=g.history().length,fen=g.fen(),r=await evalPos(fen);if(r.fail)return;evals[n]=r.cp;if(fen!==g.fen())return;
if($('oe').checked){$('evw').style.height=wp(r.cp)*100+'%';$('evn').textContent='Eval '+fmtEv(r.cp)+' (White)'}
if(n>0&&evals[n-1]!==undefined){const mover=n%2?'w':'b',L=classify(evals[n-1],r.cp,mover);labels[n]=L;
if($('of').checked&&(mode==='explore'||mover===me))$('fb').innerHTML=`${g.history()[n-1]}: <span style="color:${L[2]}">${L[1]}</span>`}}
async function review(){$('rev').textContent='Analyzing...';await sfq;
if(!evals.some(e=>e!==undefined)){$('rev').textContent='No engine analysis. Check the files in web\\sf.';return}
const cnt={w:{},b:{}};labels.forEach((l,i)=>{if(l){const c=i%2?'w':'b';cnt[c][l[1]]=(cnt[c][l[1]]||0)+1}});
const f=c=>LAB.map(l=>l[1]+' '+(cnt[c][l[1]]||0)).join(' · '),n=Math.max(evals.length-1,1),
poly=Array.from(evals,e=>wp(e||0)).map((p,i)=>`${i/n*300},${60-p*60}`).join(' ');
const rows=g.history().map((s,i)=>{const L=labels[i+1],e=evals[i+1];return`<div style="text-align:left;font-size:13px">${i%2?'':(i/2+1)+'. '}${s} ${L?`<b style="color:${L[2]}">${L[1]}</b>`:''} <span style="color:#999">${e!==undefined?fmtEv(e):''}</span></div>`}).join('');
$('rev').innerHTML=`<p>White: ${f('w')}</p><p>Black: ${f('b')}</p><svg viewBox="0 0 300 60" style="width:100%;background:#222"><polyline points="${poly}" fill="none" stroke="#81b64c" stroke-width="1.5"/></svg><div style="max-height:180px;overflow:auto;margin-top:8px">${rows}</div>`}
$('brev').onclick=review;
const _start=start;
start=async function(){if(!sfOK){$('play').textContent='Starting engine...';await engineReady();$('play').textContent='Play'}
if(!sfOK&&BOTS[sel].id==='sf'){alert('Stockfish did not start. Check the files in web\\sf.');return}
_start()};
$('play').onclick=start;