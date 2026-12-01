import sys,asyncio
from playwright.async_api import async_playwright
JS=r"""()=>{
 const errs=[],log=[];window.confirm=()=>true;
 for(let id=0;id<EVN;id++){
  for(let o=0;o<5;o++){
   for(const lucky of [0.01,0.99]){
    try{
     title();startRun(CLASSES[0],0,'endless');
     R.floor=7;R.curses=['time','shop'];R.gold=200;R.relics=[];['calc','amulet','glove','hammer','bento'].forEach(addRelic);R.hp=20;
     const mr=Math.random;Math.random=()=>lucky;
     R.ev={id:id};eventScene();
     const bs=document.querySelectorAll('[data-e]');
     if(o>=bs.length){Math.random=mr;break}
     const label=bs[o].innerText;const dis=bs[o].disabled;
     if(!dis){bs[o].click();let g=0;while(document.querySelector('[data-a]')&&g++<5){const q=document.querySelectorAll('[data-a]');q[lucky<0.5?0:q.length-1].click()}}
     Math.random=mr;
     const ok=!!document.getElementById('ok')||dis;
     const over=document.documentElement.scrollHeight>innerHeight;
     if(!ok)errs.push('no result: ev'+id+' opt'+o);
     if(over)errs.push('overflow ev'+id);
     if(lucky<0.5)log.push(id+'.'+o+' '+label.replace(/\n/g,' ').slice(0,22)+(dis?' [disabled]':'')+' → '+(document.querySelector('.card.long')?.innerText||'').replace(/\n+/g,' / ').slice(0,60)+' | atk'+R.atk+' hp'+R.hp+'/'+R.maxhp+' g'+R.gold+' rel'+R.relics.length+' cur'+R.curses.length);
     stopT();
    }catch(e){errs.push('ev'+id+' opt'+o+': '+String(e.stack||e).slice(0,200))}
   }
  }
 }
 // eligibility in a normal run without relics
 title();startRun(CLASSES[0],0,'normal');const seen={};for(let i=0;i<200;i++){R.ev=null;const mr=Math.random;eventScene();seen[R.ev.id]=1}
 return {errs:[...new Set(errs)],normalIds:Object.keys(seen).join(','),log};
}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':390,'height':660},reduced_motion='reduce'); perr=[]; pg.on('pageerror',lambda e:perr.append(str(e)[:200]))
        await pg.goto(sys.argv[1]); await pg.wait_for_selector('#go')
        r=await pg.evaluate(JS); print('errs',r['errs'],perr); print('normal ids',r['normalIds']); print("\n".join(r['log']))
        await pg.evaluate("()=>{title();startRun(CLASSES[0],0,'endless');R.floor=7;R.curses=['time'];R.gold=200;['calc','glove','hammer','bento','seal'].forEach(addRelic);R.ev={id:8};eventScene()}"); await pg.screenshot(path=sys.argv[2]+'/ev1.png')
        await pg.evaluate("()=>{R.ev={id:12};eventScene()}"); await pg.screenshot(path=sys.argv[2]+'/ev2.png')
        await pg.evaluate("()=>{R.ev={id:16};eventScene();document.querySelector('[data-e]').click()}"); await pg.screenshot(path=sys.argv[2]+'/ev3.png')
        await pg.evaluate("()=>{stopT();R.ev={id:18};eventScene();document.querySelector('[data-e]').click()}"); await pg.screenshot(path=sys.argv[2]+'/ev4.png')
        await b.close()
asyncio.run(main())
