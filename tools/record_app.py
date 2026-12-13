import asyncio,base64,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        pg=await b.new_page(viewport={'width':844,'height':390});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file:///home/claude/kalimba-flow/index.html');await pg.wait_for_timeout(300)
        sid,lv,secs=sys.argv[1],sys.argv[2],int(sys.argv[3])
        await pg.click(f'.song[data-id={sid}]');await pg.click(f'#lv [data-lv="{lv}"]')
        await pg.evaluate("""()=>{const {ac,master}=window.__kf.audio();const d=ac.createMediaStreamDestination();master.connect(d);
          window.__ch=[];const r=new MediaRecorder(d.stream,{mimeType:'audio/webm'});r.ondataavailable=e=>window.__ch.push(e.data);r.start();window.__rec=r;}""")
        await pg.click('#demo');await pg.wait_for_timeout(secs*1000)
        b64=await pg.evaluate("""()=>new Promise(res=>{window.__rec.onstop=async()=>{const bl=new Blob(window.__ch,{type:'audio/webm'});const buf=new Uint8Array(await bl.arrayBuffer());let s='';for(let i=0;i<buf.length;i+=32768)s+=String.fromCharCode(...buf.subarray(i,i+32768));res(btoa(s));};window.__rec.stop();})""")
        open(f'/tmp/{sid}{lv}.webm','wb').write(base64.b64decode(b64));print(errs);await b.close()
asyncio.run(main())
