// Overlap and clipping audit: opens every major screen at three phone sizes and
// reports sibling elements that overlap, text that is clipped, elements that stick out
// past the screen edge, and screens whose bottom buttons can't be reached by scrolling.
// usage: node tools/checks/overlap_audit.js <game.html> [light|dark] [paper|card]   (server on :8765)
// Exit code 1 if anything is found. Added v0.52d.
const { chromium } = require('playwright');
const file=process.argv[2]||'index.html', mode=process.argv[3]||'light', hud=process.argv[4]||'paper';
const SCREENS={
  title:()=>{ renderDailyCard(); renderLeaderboard(); },
  desk:()=>{ startDailyFlow(); },
  draft:()=>{ newRun('AUDIT','writer',0,'free'); },
  intro:()=>{ newRun('AUDIT','writer',0,'free'); G.draft.pick=0; takeDraft(); },
  play:()=>{ newRun('AUDIT','writer',0,'free'); G.draft.pick=0; takeDraft(); hideAll(); G.level=3; startLevel();
    G.hand=['B','A','Z','I','N','G','H','J','R'].map(L=>makeLetterCard(L)).concat([makeFusedCard(makeLetterCard('E'),makeLetterCard('R'))]); G.canvas=['Q','U','A','R','T','Z'].map(L=>makeLetterCard(L)); renderHand(); renderCanvas(); fitScreen(true); },
  challenge:()=>{ newRun('AUDIT','writer',0,'free'); G.draft.pick=0; takeDraft(); hideAll(); G.level=3; openChallenge(3); },
  summary:()=>{ newRun('AUDIT','writer',0,'free'); G.draft.pick=0; takeDraft(); hideAll(); G.level=2; startLevel(); G.score=G.target+40; levelCleared(); },
  shop:()=>{ newRun('AUDIT','writer',0,'free'); G.draft.pick=0; takeDraft(); hideAll(); G.level=3; startLevel(); G.coins=88; openShop(); },
  shopSuper:()=>{ newRun('AUDIT2','detective',0,'free'); G.draft.pick=0; takeDraft(); hideAll(); G.level=4; startLevel(); G.coins=140; G.perks={...G.perks, superStore:1}; openShop(); },
  deck:()=>{ newRun('AUDIT','scholar',0,'free'); G.draft.pick=0; takeDraft(); hideAll(); openDeck(); },
  boss:()=>{ newRun('AUDIT','writer',0,'free'); G.draft.pick=0; takeDraft(); hideAll(); G.level=WIN_LEVEL; G.boss=null; startLevel(); },
  pause:()=>{ newRun('AUDIT','writer',0,'free'); G.draft.pick=0; takeDraft(); hideAll(); startLevel(); openPause(); },
  options:()=>{ openOptions(); },
  howto:()=>{ $('howtoScreen').classList.remove('hidden'); },
  over:()=>{ newRun('AUDIT','writer',0,'free'); G.draft.pick=0; takeDraft(); hideAll(); G.level=3; startLevel(); G.runScore=1500; gameOver(false); },
  lock:()=>{ saveDaily({date:localDateKey(),seed:'X',status:'done',character:'scholar',ascension:2,result:'gameover',runScore:4820,finalRound:5,wonRun:true,bestWord:'QUARTZES',bestScore:1240}); renderDailyCard(); },
  debug:()=>{ openDebugMenu(); }
};
(async()=>{
  const b=await chromium.launch(); const report=[]; const errs=[];
  for(const vp of [{n:'se',width:375,height:667},{n:'i15',width:393,height:852},{n:'max',width:430,height:932}]){
    for(const [name,fn] of Object.entries(SCREENS)){
      const p=await (await b.newContext({viewport:{width:vp.width,height:vp.height},hasTouch:true,isMobile:true})).newPage();
      p.on('pageerror',e=>errs.push(vp.n+' '+name+': '+e.message));
      await p.route(/dictionaryapi|wiktionary|wikipedia/, r=>r.abort());
      await p.addInitScript(([m,h])=>{ try{ localStorage.setItem('letterati_theme', m); localStorage.setItem('letterati_hud', h); localStorage.setItem('letterati_tutorial_done','1'); }catch(e){} }, [mode,hud]);
      await p.goto('http://localhost:8765/'+file+'?dev=1'); await p.waitForTimeout(900);
      await p.evaluate(`window.hideAll=()=>document.querySelectorAll('.overlay').forEach(o=>o.classList.add('hidden'));`);
      try{ await p.evaluate(`(${fn.toString()})()`); }catch(e){ report.push({vp:vp.n,screen:name,kind:'setup',detail:e.message.slice(0,140)}); await p.close(); continue; }
      await p.waitForTimeout(1300);
      const found=await p.evaluate(()=>{
        const out=[]; const W=innerWidth, H=innerHeight;
        const vis=e=>{ const cs=getComputedStyle(e); if(cs.display==='none'||cs.visibility==='hidden'||+cs.opacity===0) return false; const r=e.getBoundingClientRect(); return r.width>1&&r.height>1; };
        const name=e=>(e.id?'#'+e.id:'')+(typeof e.className==='string'&&e.className?'.'+e.className.trim().split(/\s+/).slice(0,2).join('.'):'')||e.tagName.toLowerCase();
        const txt=e=>(e.textContent||'').trim().replace(/\s+/g,' ').slice(0,40);
        const inScrollX=e=>{ for(let a=e.parentElement;a;a=a.parentElement){ const o=getComputedStyle(a).overflowX; if(o==='auto'||o==='scroll') return true; } return false; };
        const roots=[...document.querySelectorAll('.overlay:not(.hidden)')]; const live=roots.length?roots:[document.getElementById('app')];
        live.forEach(root=>{
          const all=[root,...root.querySelectorAll('*')].filter(vis);
          for(const e of all){
            if(['svg','path','g','circle','rect','line','polyline','use'].includes(e.tagName.toLowerCase())) continue;
            const r=e.getBoundingClientRect();
            // 1. sticks out past the screen
            if((r.right>W+1.5||r.left<-1.5) && !inScrollX(e) && getComputedStyle(e).position!=='fixed') out.push({kind:'offscreen-x',el:name(e),text:txt(e),detail:`${Math.round(r.left)}..${Math.round(r.right)} of ${W}`});
            // 2. clipped text
            const cs=getComputedStyle(e);
            if(e.children.length===0 && txt(e) && (cs.overflow==='hidden'||cs.overflowX==='hidden'||cs.textOverflow==='ellipsis') && e.scrollWidth>e.clientWidth+1) out.push({kind:'clipped',el:name(e),text:txt(e),detail:`${e.scrollWidth}>${e.clientWidth}`});
            // 3. siblings that overlap (both visible, at least one has text, real overlap area)
            const kids=[...e.children].filter(vis).filter(k=>!['svg'].includes(k.tagName.toLowerCase()));
            for(let i=0;i<kids.length;i++) for(let j=i+1;j<kids.length;j++){
              const a=kids[i].getBoundingClientRect(), c=kids[j].getBoundingClientRect();
              const ox=Math.min(a.right,c.right)-Math.max(a.left,c.left), oy=Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top);
              if(ox>2&&oy>2&&(txt(kids[i])||txt(kids[j]))){
                const pa=getComputedStyle(kids[i]).position, pc=getComputedStyle(kids[j]).position;
                out.push({kind:'overlap',el:name(kids[i])+' x '+name(kids[j]),text:txt(kids[i])+' | '+txt(kids[j]),detail:`${Math.round(ox)}x${Math.round(oy)}px pos ${pa}/${pc}`});
              }
            }
          }
          // 4. bottom content reachable?
          const last=[...root.querySelectorAll('button,.menu-btn,.btn')].filter(vis).sort((x,y)=>y.getBoundingClientRect().bottom-x.getBoundingClientRect().bottom)[0];
          if(last){ const lb=last.getBoundingClientRect().bottom;
            if(lb>H+1){ let can=false; for(let a=last.parentElement;a;a=a.parentElement){ const o=getComputedStyle(a).overflowY; if((o==='auto'||o==='scroll')&&a.scrollHeight>a.clientHeight+1){ can=true; break; } } if(document.scrollingElement.scrollHeight>H+1) can=true;
              out.push({kind:can?'below-fold':'unreachable',el:name(last),text:txt(last),detail:`bottom ${Math.round(lb)} of ${H}`}); } }
        });
        return out;
      });
      found.forEach(f=>report.push({vp:vp.n,screen:name,...f}));
      await p.close();
    }
  }
  await b.close();
  const bad=report.filter(r=>r.kind!=='below-fold');
  console.log(JSON.stringify({mode, hud, issues:bad.length, belowFold:report.length-bad.length, errors:errs, report},null,1));
  process.exit(bad.length||errs.length?1:0);
})();
