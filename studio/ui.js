'use strict';
const $=id=>document.getElementById(id);
const token=document.querySelector('meta[name=studio]').content;
const fmt=n=>n.toLocaleString('de-DE');
function el(tag,txt='',cls=''){let e=document.createElement(tag);e.className=cls;e.textContent=txt;return e}
function clicked(id,fn){$(id).onclick=fn}
function opt(k,name){return new Option(name,k)}
let S,tab='chat',filter='alle',timer,waiting=false,wav=null,url=null,runId=0;
function note(msg,bad=false){clearTimeout(timer);$('toast').hidden=false;$('toast').textContent=msg;$('toast').className=bad?'error':'';timer=setTimeout(()=>$('toast').hidden=true,5000)}
async function api(op,args={},callback){
 if(waiting)return;
 waiting=true;document.body.classList.add('waiting');
 const pulse=setTimeout(()=>{$('busy').textContent=op==='learn'?'Der Schüler lernt …':args.reader==='full'?'Qwen 4B rechnet lokal …':'Verarbeite …';$('busy').hidden=false},250);
 try{
  const response=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json','X-Studio':token},body:JSON.stringify({op,current:S?.current,revision:S?.revision,...args})});
  const result=await response.json();
  if(!response.ok)throw Error(result.error||'Bitte die Seite neu laden.');
  if(S&&result.revision)S.revision=result.revision;
  if(callback)callback(result);
 }catch(e){note(e.message||'Keine Verbindung zum Studio',true)}
 finally{clearTimeout(pulse);$('busy').hidden=true;waiting=false;document.body.classList.remove('waiting')}
}
const views={
 chat:['Chat','M4 4h16v12H9l-5 4z M8 9h8 M8 12h5'],
 lab:['Physiklabor','M9 3h6 M10 3v7L4 20h16l-6-10V3 M7 15h10'],
 learn:['Lernen','M2 9l10-5 10 5-10 5z M6 12v5l6 3 6-3v-5 M22 9v7'],
 states:['Lernstände','M12 3l10 5-10 5L2 8z M2 12l10 5 10-5 M2 16l10 5 10-5'],
 engine:['System','M6 6h12v12H6z M9 9h6v6H9z M9 3v3 M15 3v3 M9 18v3 M15 18v3 M3 9h3 M3 15h3 M18 9h3 M18 15h3']};
function show(k){
 tab=k;
 Object.keys(views).forEach(id=>{$(id).hidden=k!==id;$('nav-'+id).classList.toggle('active',k===id)});
 $('title').textContent=views[k][0];
 if(S&&k==='states')list();window.scrollTo(0,0);
}
for(const [id,[name,path]] of Object.entries(views)){
 let b=el('button');b.id='nav-'+id;
 b.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+path+'"/></svg>';
 b.append(name);b.onclick=()=>show(id);$('nav').append(b)
}
function welcome(){
 const w=el('div','','welcome');let svg='<svg viewBox="0 0 100 78" aria-hidden="true">';
 svg+='<path d="M8 40 Q4 18 28 12 T70 11 Q98 15 92 44 T59 73 Q33 81 18 65 Z" fill="#e1f4ec"/>';
 const points=[[24,38],[38,20],[39,55],[60,37],[74,17],[75,56]];
 for(const [i,j] of [[0,1],[0,2],[0,3],[1,3],[2,3],[3,4],[3,5],[1,4],[2,5]]){
 const [x,y]=points[i],[u,v]=points[j];svg+='<path d="M'+x+' '+y+' L'+u+' '+v+'" stroke="#63ad99" stroke-width="1.8"/>'}
 for(const [x,y] of points)svg+='<circle cx="'+x+'" cy="'+y+'" r="5" fill="#087161" stroke="#e1f4ec" stroke-width="2"/>';
 w.innerHTML=svg+'</svg>';w.append(el('h2','Was soll ich ausrechnen?'),el('p','Gib mir eine Aufgabe mit bis zu vier Zahlen. Ich zeige dir, welchen gelernten Begriff ich dafür verwende.'));
 $('thread').replaceChildren(w);
}
function row(a,b,cls=''){let r=el('div','','row '+cls);r.append(el('span',a),el('span',b));return r}
function wordlist(){
 const filter=$('filter').value.toLocaleLowerCase('de');
 const words=S.words.filter(k=>k.toLocaleLowerCase('de').includes(filter));
 $('source').replaceChildren(...words.map(w=>opt(w,w)));$('source').selectedIndex=0;
}
function render(s,reset=false){
 S=s;const r=s.row;
 const listModes=$('reader').options;
 $('labcheck').hidden=!s.can_qualify;
 $('qualify').textContent=s.qualification?'Labor trennen':'Laborzugang prüfen';
 $('accessnote').textContent=s.qualification?s.qualification.replayed+' Lernschritte wiederholt · '+s.qualification.controls+' Kontrollen bestanden · bis zum Standwechsel':'Nur für identisch nachspielbare Kopien von 16521.';
 listModes[7].disabled=!s.questions||!s.lab;
 if(listModes[7].disabled&&$('reader').value==='adaptive')$('reader').value='local';
 listModes[6].disabled=!s.questions||!s.lab;
 if(listModes[6].disabled&&$('reader').value==='practice')$('reader').value='local';
 listModes[5].disabled=!s.questions||!s.lab;
 if(listModes[5].disabled&&$('reader').value==='questions')$('reader').value='local';
 listModes[4].disabled=!s.lab;
 if(!s.lab&&$('reader').value==='lab')$('reader').value='local';
 listModes[3].disabled=!s.assimilated;
 if(!s.assimilated&&$('reader').value==='child')$('reader').value='local';
 listModes[1].disabled=!s.language.compact;listModes[2].disabled=!s.language.full;
 listModes[2].text=s.language.full?'Qwen 4B · CPU':'Qwen 4B · erst einrichten';
 $('pupil').value=r.seed;$('who').textContent='Schüler '+r.seed;$('mode').textContent=r.label;
 $('steps').textContent=fmt(r.step);$('words').textContent=fmt(s.words.length);
 $('talklabel').textContent='Schüler '+r.seed;
 $('choice').textContent=r.mode==='free'?'Frei':'Zyklisch';
 $('bars').replaceChildren();
 for(const [label,n] of Object.entries(s.visits)){
  let bar=el('div','','bar'),line=el('div','','track'),fill=el('div');
  fill.style.width=(100*n/Math.max(1,...Object.values(s.visits)))+'%';line.append(fill);
  bar.append(row(label,fmt(n)),line);$('bars').append(bar)
 }
 $('counter').textContent=fmt(s.attempts)+' Übungen zu Verwechslungen';
 $('pairs').replaceChildren(...s.corrections.slice(0,3).map(([v,n])=>row(v.replace(/(\d) (\d)/,'$1 ↔ $2'),fmt(n)+' ×')));
 if(!s.corrections.length)$('pairs').textContent='Noch keine Gegenproben.';
 $('activity').replaceChildren(...s.latest.slice().reverse().map(([name,value],i)=>row(fmt(r.step-i)+' · '+name,fmt(Math.round(value*100))+' % Fehler','event')));
 $('aliases').replaceChildren(...Object.entries(s.aliases).map(([a,b])=>row(a,'→ '+b,'event')));
 $('machine').textContent=s.engine;$('endpoint').textContent='POST '+location.origin+'/api';
 wordlist();if(tab==='states')list();$('voicecount').textContent=fmt(s.voice_count)+' persönliche Hörbeispiele in diesem Stand';
 if(reset){
  runId++;welcome();$('report').textContent='';$('meters').textContent='';$('times').replaceChildren();$('heard').textContent='';$('digit').textContent='';$('correct').hidden=true;
  $('legacy').checked=false;$('reader').value='local';examples();$('reader').disabled=false;$('question').value='';
 }
}
for(const seed of [16521,16522,17521,17522])$('pupil').add(opt(seed,seed));
function load(key){api('load',{key},s=>{render(s,true);note('Geladen · '+s.row.label)})}
$('pupil').onchange=()=>load($('pupil').value+'-free-8192');
function list(){
 const filters={alle:'Alle',free:'Frei',cycle:'Zyklisch',own:'Eigene'};
 $('filters').replaceChildren();
 for(let [k,name] of Object.entries(filters)){
   let b=el('button',name,k===filter?'active':'');b.onclick=()=>{filter=k;list()};$('filters').append(b)
 }
 const entries=Object.entries(S.rows).filter(([k,r])=>filter==='own'?k.startsWith('s-'):r.seed===S.row.seed&&(filter==='alle'||r.mode===filter));
 entries.sort((a,b)=>Number(b[0].startsWith('s-'))-Number(a[0].startsWith('s-'))||b[1].step-a[1].step);
 $('catalog').replaceChildren();
 if(!entries.length)$('catalog').append(el('p','Hier erscheint deine erste eigene Kopie.'));
 for(const [k,r] of entries){
  let block=el('div','','entry row'),content=el('div'),b=el('button',k===S.current?'Aktiv':'Laden','outline');
  b.disabled=k===S.current;b.onclick=()=>load(k);
  content.append(el('b',r.label),el('small',r.seed+' · '+fmt(r.step)+' Schritte · '+r.date),el('small',(k.startsWith('s-')?'Eigene Kopie':'Original')+' · '+r.token.slice(0,12)));
  block.append(content,b);$('catalog').append(block)
 }
}
clicked('qualify',()=>api(S.qualification?'detach':'qualify',{},s=>{render(s,true);note(s.qualification?'Labor und Rückfragen verfügbar':'Labor getrennt')}));
clicked('save',()=>{$('name').value='Schüler '+S.row.seed+' · '+S.row.step;$('savebox').showModal();$('name').select()});
clicked('cancel',()=>$('savebox').close());
$('copy').onsubmit=e=>{e.preventDefault();$('savebox').close();api('save',{label:$('name').value},s=>{render(s);note('Kopie angelegt')})};
function examples(){
 $('starters').replaceChildren();
 const texts=['adaptive','practice'].includes($('reader').value)?['Fahrt zeit 3 s','Versand Warenwert 25 €','Fahrt zeit 8 s']: $('reader').value==='questions'?['Wie weit fährt der Wagen in 3 Sekunden ohne Halt?', 'Versand Warenwert 25 €, Porto 4 €', 'Messnotiz X Plus | 1 0 0']:$('reader').value==='lab'?['Reinheit nach Dephasierung 0,5 0','CHSH 45 Grad 1','Messnotiz X Plus 10 % | 1 0 0','Filmszene 1 2']:['Umfang Rechteck 6 9','Wie groß ist die Fläche eines Dreiecks 8 5?','Was hast du gelernt?'];
 for(const txt of texts){
 const b=el('button',txt);b.type='button';b.onclick=()=>{$('question').value=txt;$('send').requestSubmit()};$('starters').append(b)
}
}
examples();
$('legacy').onchange=()=>{$('reader').disabled=$('legacy').checked;if($('legacy').checked)$('reader').value='local';examples()};
$('reader').onchange=()=>{examples();if($('reader').value==='adaptive')note('Frageerfolge, Zahlengrenzen und die letzte Zahl je Kontext bleiben lokal erhalten. „Widerruf Fahrt“ löscht nur Fahrten. Korrektur oder Widerruf ohne Bereich leert das Training.');else if($('reader').value==='practice')note('Fragewahl lernt aus Abschlüssen. Korrektur oder Widerruf leert die Übung.');else if($('reader').value==='questions')note('Rückfragen · Angabe tempo 2 m/s, Korrektur tempo 3 m/s. Merken überschreibt die lokale Notiz.');else if($('reader').value==='lab')note('Physikfragen, Messnotizen und gespeicherte Filmszenen');else if($('reader').value==='child')note('Physikbeispiel „CHSH 0,25 1“. Angaben a und b von −1 bis 1.');else if($('reader').value!=='local')note('Experimenteller Vorschlag aus 38 Rechenwegen. Ergebnis prüfen.')};
$('send').onsubmit=e=>{e.preventDefault();sendChat($('question').value.trim())};
function sendChat(text,confirm=null){
 if(!text||waiting)return;
 const argsReader=$('reader').value,conversation=$('reader').selectedOptions[0].textContent;
 $('thread').querySelector('.welcome')?.remove();$('thread').append(el('div',text,'msg mine'));$('question').value='';
 api('chat',{text,confirm,reader:$('reader').value,legacy:$('legacy').checked},res=>{
  let msg=el('div','','msg');
  if(['adaptive','questions','practice'].includes(argsReader))msg.append(el('div',conversation,'source dialog-mode'));
  msg.append(el(res.kind==='result'?'strong':'div',res.reply));
  if(res.cleared_scope)msg.append(el('div',res.updates+(res.updates===1?' Rückmeldung':' Rückmeldungen')+' in den übrigen Bereichen.','source'));
  else if(res.cleared===true)msg.append(el('div','Lokale Lernwerte gelöscht.','source'));
  else if(Number.isInteger(res.updates))msg.append(el('div',res.updates+(res.updates===1?' Rückmeldung':' Rückmeldungen')+(Number.isInteger(res.regions)?' · lokal gespeichert · '+res.regions+' Bereichsteilungen':' in dieser Sitzung'),'source'));
  if(res.selection==='deduced')msg.append(el('div','Nur diese Angabe kann die Aufgabe sofort klären.','source'));
  if(Number.isInteger(res.confirm)){
   const accept=el('button','Ja, diesen Rechenweg verwenden','outline');accept.type='button';
   accept.onclick=()=>{if(waiting||$('reader').value!=='lab')return;accept.disabled=true;sendChat(text,res.confirm)};
   msg.append(el('br'),accept)
  }
  if(res.source)msg.append(el('div',(res.proposed?(res.reader==='lab'?'Messlabor':res.reader==='child'?'Assimiliert':res.reader==='full'?'Qwen 4B':'Gewichtsauszug')+' · Vorschlag prüfen':res.direct?'Direkte Zuordnung':'Vermutung · Ähnlichkeit '+Math.round(res.similarity*100)+' %')+'\n'+res.source+'\n'+res.method,'source'));
  $('thread').append(msg);$('thread').scrollTop=$('thread').scrollHeight;$('question').focus()
 })
};
$('filter').oninput=wordlist;
$('teach').onsubmit=e=>{e.preventDefault();api('alias',{text:$('phrase').value,source:$('source').value},s=>{render(s);$('phrase').value='';note('Erklärung im neuen Stand gespeichert')})};
clicked('train',()=>{let before=S.visits;api('learn',{steps:+$('budget').value},s=>{
 render(s);$('report').textContent='Neuer Stand gespeichert\n'+Object.entries(s.visits).map(([k,v])=>k+' +'+(v-before[k])).join('  ·  ')
})});
clicked('bench',()=>api('benchmark',{},t=>{$('times').textContent=t.cpu+'\nChatantwort   '+fmt(t.chat)+' ms\nTonaufnahme auswerten   '+fmt(t.audio)+' ms\nLernschritt   '+fmt(t.step)+' ms'}));
clicked('movie',()=>$('cinema').showModal());clicked('close',()=>$('cinema').close());$('cinema').onclose=()=>$('cinema').querySelector('video').pause();
for(let i=0;i<10;i++){
 $('truth').add(opt(i,i));
 if(i){$('speed').add(opt(i,i+' m/s'));$('sample').add(opt(i,i+' s · Englisch'))}
}
$('speed').value=3;$('sample').value=4;$('sample').add(opt('own','Meine Aufnahme'));$('sample').lastChild.disabled=true;
const road=$('road').getContext('2d');road.imageSmoothingEnabled=false;
const frame=document.createElement('canvas');frame.width=128;frame.height=36;
const canvas=frame.getContext('2d');
function paint(arr,j){
 let img=canvas.createImageData(128,36);
 for(let i=0;i<4608;i++){
  const c=arr[j*4608+i];img.data.set(c===225?[117,245,194,255]:c===185?[189,240,246,255]:[.62*c,.97*c,1.23*c,255],4*i)
 }
 canvas.putImageData(img,0,0);road.drawImage(frame,0,0,1024,288)
}
function experiment(auto=false){
 const own=$('sample').value==='own';
 const audio=new Audio(own?url:'/clip/'+$('sample').value);let v=+$('speed').value,idx=++runId;
 $('meters').textContent='';
 api('experiment',{speed:v,...(own?{wav}:{sample:+$('sample').value})},r=>{
   const pixels=Uint8Array.from(atob(r.frames),c=>c.charCodeAt(0));
   if(!auto)audio.play().catch(()=>note('Bitte die Audiowiedergabe im Browser erlauben.',true));
   const start=performance.now();
   function step(){
    if(idx!==runId)return;
    const j=auto?0:Math.min(10,Math.floor((performance.now()-start)/100));paint(pixels,j);
    if(auto)return;
    if(j<10)requestAnimationFrame(step);
    else $('meters').textContent='Erkannt   '+r.speed+' m/s   ×   '+r.digit+' s\n'+(r.meters===null?'Die Fahrstrecke ist noch nicht gelernt.':'Antwort   '+fmt(r.meters)+' m')+(own?'':'\nKontrollwert   '+fmt(v*Number($('sample').value))+' m')
   }step()
 })
}
clicked('ride',()=>experiment());$('speed').onchange=()=>experiment(true);$('sample').onchange=()=>experiment(true);
function b64(a){let s='';for(let i=0;i<a.length;i+=16000)s+=String.fromCharCode(...a.subarray(i,i+16000));return btoa(s)}
function useClip(b){
 let candidate=b64(new Uint8Array(b));
 api('listen',{wav:candidate},r=>{
  wav=candidate;if(url)URL.revokeObjectURL(url);
  url=URL.createObjectURL(new Blob([b],{type:'audio/wav'}));
  $('sample').lastChild.disabled=false;$('sample').value='own';$('replay').disabled=false;
  $('correct').hidden=false;$('truth').value=r.digit;
  $('heard').textContent='Ich höre die Ziffer '+r.digit+'.'+(r.personal?' (Persönliches Beispiel)':'')+'\nDu kannst die Aufnahme oben für eine Fahrt verwenden.'
 })
}
$('upload').onchange=async e=>{
 const file=e.target.files[0];if(!file)return;e.target.value='';
 if(file.size>3500000)return note('Bitte eine kürzere WAV-Datei wählen.',true);
 useClip(await file.arrayBuffer())
};
clicked('replay',()=>new Audio(url).play());
clicked('adapt',()=>api('adapt',{wav,digit:+$('truth').value},s=>{render(s);$('heard').textContent='Korrektur als persönliches Beispiel gespeichert. Teste eine weitere Aufnahme.';note('Hörübung als eigener Stand gespeichert')}));
function encode(samples,sr){
 const buf=new ArrayBuffer(44+samples.length*2),v=new DataView(buf);
 function put(i,s){for(let j=0;j<s.length;j++)v.setUint8(i+j,s.charCodeAt(j))}
 put(0,'RIFF');v.setUint32(4,buf.byteLength-8,true);put(8,'WAVEfmt ');v.setUint32(16,16,true);
 v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,sr,true);v.setUint32(28,2*sr,true);v.setUint16(32,2,true);v.setUint16(34,16,true);put(36,'data');v.setUint32(40,buf.byteLength-44,true);
 samples.forEach((s,i)=>v.setInt16(44+2*i,Math.max(-32768,Math.min(32767,Math.round(s*32767))),true));return buf
}
clicked('record',async()=>{
 let stream,ctx,proc;
 $('record').disabled=true;
 try{
  stream=await navigator.mediaDevices.getUserMedia({audio:true});ctx=new AudioContext();await ctx.resume();
  const src=ctx.createMediaStreamSource(stream),samples=[];
  proc=ctx.createScriptProcessor(2048,1,1);
  proc.onaudioprocess=e=>samples.push(...e.inputBuffer.getChannelData(0));
  src.connect(proc);proc.connect(ctx.destination);
  $('record').textContent='Jetzt sprechen …';await new Promise(r=>setTimeout(r,2400));
  useClip(encode(samples,ctx.sampleRate))
 }catch(err){note('Mikrofon nicht verfügbar. Freigabe prüfen oder WAV öffnen.',true)}
 finally{stream?.getTracks().forEach(t=>t.stop());proc?.disconnect();if(ctx)await ctx.close();$('record').disabled=false;$('record').textContent='Aufnehmen'}
});
const ink=$('ink'),pen=ink.getContext('2d');let drawing=false;
function pos(e){const r=ink.getBoundingClientRect();return [(e.clientX-r.left)*280/r.width,(e.clientY-r.top)*280/r.height]}
ink.onpointerdown=e=>{drawing=true;ink.setPointerCapture(e.pointerId);pen.beginPath();pen.moveTo(...pos(e));pen.strokeStyle='white';pen.lineWidth=20;pen.lineCap='round';pen.lineJoin='round'};
ink.onpointermove=e=>{if(drawing){pen.lineTo(...pos(e));pen.stroke()}};
ink.onpointerup=ink.onpointercancel=()=>drawing=false;
clicked('clear',()=>{pen.clearRect(0,0,280,280);$('digit').textContent=''});
clicked('read',()=>{
 const pixels=Array(196).fill(0),d=pen.getImageData(0,0,280,280).data;
 for(let y=0;y<280;y++)for(let x=0;x<280;x++)pixels[Math.floor(y/20)*14+Math.floor(x/20)]+=d[(y*280+x)*4+3]/(255*400);
 api('draw',{pixels:pixels.map(v=>Math.min(1,v))},r=>$('digit').textContent='Gelesen   '+r.digit)
});
show('chat');api('state',{},s=>{render(s,true);queueMicrotask(()=>experiment(true))});
