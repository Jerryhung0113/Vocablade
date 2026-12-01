import sys,asyncio,json
from playwright.async_api import async_playwright
JS=r"""
async ({runs,acc,mode,cls,diff})=>{
  const Q=[];window.setTimeout=(f)=>{Q.push(f);return 0};window.setInterval=()=>0;window.clearInterval=()=>{};window.confirm=()=>true;
  const drain=()=>{let g=0;while(Q.length&&g++<50){const f=Q.shift();try{f()}catch(e){errs.push(String(e.stack||e).slice(0,300))}}};
  const errs=[],res=[];const $=s=>document.querySelector(s);
  window.onerror=(m)=>{errs.push(String(m))};
  for(let r=0;r<runs;r++){
    title();drain();
    const c=CLASSES[cls>=0?cls:rnd(CLASSES.length)];
    startRun(c,diff,mode);drain();
    let steps=0,ended=false,lastE='';
    while(steps++<(window.CAP||6000)){
      drain();
      if($("#again")){ended=true;break}
      try{
      if($('#fight')){$('#fight').click();continue}
      if(B){
        if($("#cont")){$("#cont").click();continue}
        if(B.lock){drain();continue}
        lastE=B.e.name.replace('菁英','')+'@'+R.floor;const q=B.q;let k=q.ans;
        if(Math.random()>acc){
          if(B.reroll>0&&document.getElementById('rr')){document.getElementById('rr').click();continue}
          if(B.skip&&document.getElementById('skip')){document.getElementById('skip').click();continue}
          const out=document.querySelector('.op.out');
          if(out&&Math.random()<0.11){k=q.ans}else{const w=[0,1,2,3].filter(i=>i!==q.ans);k=w[rnd(3)]}}
        B.t0=Date.now()-(1500+Math.random()*4500);
        answer(k);continue;
      }
      if($("#dropok")){if($("#dropok").disabled){const x=[...document.querySelectorAll("[data-x]")].filter(b=>!b.disabled);x[0].click();continue}$("#dropok").click();continue}
      if($("#gonode")){$("#gonode").click();continue}
      const nd=document.querySelectorAll(".nd.can");
      if(nd.length){nd[rnd(nd.length)].dispatchEvent(new Event("click"));continue}
      const o=document.querySelectorAll("[data-o]");if(o.length){o[0].click();continue}
      if($("#lv")){const it=[...document.querySelectorAll("[data-s]")].filter(b=>!b.disabled);if(it.length&&Math.random()<0.7){it[it.length-1].click();continue}$("#lv").click();continue}
      if($("#r3")){$("#r3").click();continue}
      if($("#r1")){(R.hp<R.maxhp*0.6?$("#r1"):$("#r2")).click();continue}
      if($("#ok")){$("#ok").click();continue}
      const ev=[...document.querySelectorAll("[data-e]")].filter(b=>!b.disabled);if(ev.length){ev[0].click();continue}
      const ex=document.querySelectorAll("[data-a]");if(ex.length){ex[rnd(ex.length)].click();continue}
      }catch(e){errs.push(String(e.stack||e).slice(0,300));break}
      errs.push("stuck:"+document.querySelector("h2")?.textContent);break;
    }
    let h2x="";let h=document.querySelector("h2")?.textContent||"";
    if(!ended&&R)h2x="CAP floor "+R.floor;if(h2x)h="第 "+R.floor+" 層 CAP";res.push({ended,win:h.indexOf("通關")>=0,h,lastE,cls:c.name});
  }
  return {wins:res.filter(x=>x.win).length,ended:res.filter(x=>x.ended).length,runs,endF:M.endF,endS:M.endS,heads:res.slice(0,3).map(x=>x.h),floors:res.map(x=>{const m=x.h.match(/第 (\d+) 層/);return m?+m[1]:(x.win?4:0)}),errs:[...new Set(errs)].slice(0,8),kill:(()=>{const k={};res.filter(x=>!x.win).forEach(x=>{k[x.lastE]=(k[x.lastE]||0)+1});return Object.entries(k).sort((a,b)=>b[1]-a[1]).slice(0,14)})(),bycls:(()=>{const k={};res.forEach(x=>{k[x.cls]=k[x.cls]||[0,0];k[x.cls][0]+=x.win?1:0;k[x.cls][1]++});return k})()};
}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for cfg in json.loads(sys.argv[2]):
            pg=await b.new_page(viewport={'width':390,'height':760},reduced_motion='reduce'); perr=[]; pg.on('pageerror',lambda e:perr.append(str(e)[:200]))
            await pg.goto(sys.argv[1]); await pg.wait_for_selector('#go')
            r=await pg.evaluate(JS,cfg); fl=r.pop('floors'); avg=sum(fl)/max(1,len(fl))
            print(cfg, {k:v for k,v in r.items() if k!='heads'}, 'avgFloor %.2f max %d'%(avg,max(fl)), r['heads'][:2], perr[:3]); await pg.close()
        await b.close()
asyncio.run(main())
