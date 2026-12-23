// Shared shell for Goji teach lessons (format 2). build.py inlines it into each index.html.
// A lesson calls Goji.start({id, version, title, cues, beats}). A beat is {id, play(t)}.
(function(){
'use strict';
const SEAL='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 126" aria-hidden="true"><defs><filter id="sf" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves="2" result="n"></feTurbulence><feDisplacementMap in="SourceGraphic" in2="n" scale="4"></feDisplacementMap></filter></defs><path d="M 84 16 C 86 6 96 2 104 7 C 101 16 92 20 84 16" fill="#5A7C4C"></path><g filter="url(#sf)"><rect x="12" y="18" width="96" height="96" rx="14" fill="#C6392F"></rect><circle cx="44" cy="60" r="6.5" fill="#FBF6EE"></circle><circle cx="78" cy="60" r="6.5" fill="#FBF6EE"></circle><path d="M 61 60 V 76 C 61 86 53 89 46 84" fill="none" stroke="#FBF6EE" stroke-width="7" stroke-linecap="round"></path></g></svg>';

// h('button.card.on', {onclick, key}, ...children). `key` lets redraw() give the focus back.
function h(sel,props,...kids){
  const [tag,...cls]=sel.split('.'),el=document.createElement(tag);
  el.className=cls.join(' ');
  if(tag==='button')el.type='button';
  for(const [k,v] of Object.entries(props||{})){
    if(k==='key')el.dataset.key=v;
    else if(k==='style')el.style.cssText=v;
    else if(k==='html')el.innerHTML=v;
    else if(k in el)el[k]=v;
    else el.setAttribute(k,v);
  }
  el.append(...kids.flat(Infinity).filter(k=>k!=null&&k!==false));
  return el;
}

function start(L){
  const post=m=>window.parent.postMessage(m,'*');
  const used=new Set();
  let beat=-1,finished=false,expected=null,line='',voiceOn=true,voice=null;

  document.title=L.title;
  const stage=h('section',{'data-slot':'stage','aria-label':'Lesson'}),
    caption=h('div',{'data-slot':'line',role:'status','aria-live':'polite'}),
    choices=h('div',{id:'choices'}),
    seal=h('div',{id:'seal',html:SEAL}),step=h('span'),dots=h('div',{id:'dots'}),
    voiceBtn=h('button',{onclick(){voiceOn=!voiceOn;voiceBtn.textContent=voiceOn?'Voice on':'Voice off';voiceOn?speak():hush();}},'Voice on');
  L.beats.forEach(()=>dots.append(h('i')));
  document.body.append(h('main',{},
    h('header',{'data-slot':'brand'},seal,h('h1',{},L.title),h('div',{id:'progress'},step,dots)),
    stage,caption,
    h('section',{'data-slot':'controls','aria-label':'Choices'},choices,
      h('div',{id:'tools'},h('button',{onclick:()=>speak()},'Hear it again'),voiceBtn))));

  // ---- voice: the caption always carries the line, speech is extra
  const synth=window.speechSynthesis;
  function pickVoice(){
    const all=synth.getVoices().filter(v=>/^en/i.test(v.lang));
    voice=all.find(v=>/Samantha|Karen|Moira|Tessa|Fiona|Zira|Aria|Jenny|Google US English|female/i.test(v.name))||all.find(v=>/en.US/i.test(v.lang))||all[0]||null;
  }
  if(synth){pickVoice();synth.addEventListener&&synth.addEventListener('voiceschanged',pickVoice);}
  function hush(){if(synth)synth.cancel();}
  function speak(){
    if(!synth||!voiceOn||!line)return;
    hush();
    const u=new SpeechSynthesisUtterance(line);
    if(voice)u.voice=voice;
    u.rate=.92;u.pitch=1.05;synth.speak(u);
  }
  // say('b1.intro') or say('b1.miss',{word:'so'}) for a cue holding {word}
  function say(id,fill){
    if(!(id in L.cues))throw new Error('no cue '+id);
    used.add(id);
    line=L.cues[id].replace(/\{(\w+)\}/g,(_,k)=>fill[k]);
    caption.replaceChildren(h('span',{},line));
    speak();
  }

  // ---- what a beat can use
  function swap(box,nodes){
    const a=document.activeElement,key=box.contains(a)&&a.dataset.key;
    box.replaceChildren(...nodes);
    const back=key&&[...box.querySelectorAll('[data-key]')].find(e=>e.dataset.key===key);
    if(back)back.focus();
  }
  const t={
    say,
    draw:(...nodes)=>swap(stage,nodes),
    // buttons under the caption: [{label, tap, go, on, off}]. `wide` is for whole sentences.
    controls(list,wide){
      choices.className=wide?'wide':'';
      const made=list.map(b=>h('button'+(b.go?'.go':'')+(b.on?'.on':''),{onclick:b.tap,disabled:!!b.off,key:b.label},b.label));
      swap(choices,made);
      return made;
    },
    // tells the test run which tap moves the lesson on. Never shown to the child.
    expect(fn){expected=fn;},
    done(cue,fill){
      if(cue)say(cue,fill);
      const [b]=t.controls([{label:beat===L.beats.length-1?'Finish':'Keep going',go:true,tap:next}]);
      expected=()=>b;
      b.focus({preventScroll:true});
    },
  };

  function next(){
    hush();
    beat++;
    [...dots.children].forEach((d,i)=>d.className=i<beat?'done':i===beat?'now':'');
    if(beat===L.beats.length)return finish();
    step.textContent='Step '+(beat+1)+' of '+L.beats.length;
    expected=null;choices.replaceChildren();stage.replaceChildren();
    post({type:'goji-module-beat',id:L.id,beat});
    L.beats[beat].play(t);
  }
  function finish(){
    finished=true;expected=null;
    step.textContent='Finished';choices.replaceChildren();
    stage.replaceChildren(h('div',{style:'max-width:620px;margin:auto;text-align:center;font-size:22px'},
      h('p',{style:'font-weight:700;font-size:26px;margin:0 0 12px'},L.door.title),
      h('p',{style:'margin:0'},L.door.text)));
    say('close');
    seal.className='finished';
    document.documentElement.dataset.gojiFinished='true';
    post({type:'goji-module-finished',id:L.id,beats:L.beats.length});
  }

  // A double-click is one tap. Without this it undoes itself on anything that toggles.
  document.addEventListener('click',e=>{if(e.detail>1){e.stopPropagation();e.preventDefault();}},true);
  window.addEventListener('message',e=>{
    if(e.source===window.parent&&e.data&&e.data.type==='player.config')document.documentElement.classList.toggle('still',!!e.data.reduced_motion);
  });
  // Read-only view for the validator. It cannot move the lesson.
  window.__goji={
    id:L.id,
    beat:()=>beat<L.beats.length?L.beats[beat].id:'close',
    state:()=>({finished,beatIndex:beat,beats:L.beats.length}),
    cuesUsed:()=>[...used],cues:()=>Object.keys(L.cues),
    actions(){
      const want=expected&&expected();
      return [...document.querySelectorAll('[data-slot=stage] button,#choices button')].filter(b=>!b.disabled&&b.offsetParent&&getComputedStyle(b).visibility!=='hidden').map(b=>{
        const r=b.getBoundingClientRect();
        return {label:b.innerText.trim().slice(0,60),x:r.left+r.width/2,y:r.top+r.height/2,expected:b===want};
      });
    },
  };
  post({type:'lesson.ready',id:L.id,version:L.version});
  next();
}
window.Goji={start,h};
})();
