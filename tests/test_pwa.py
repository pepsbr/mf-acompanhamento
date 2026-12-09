import os
import asyncio, json, random, subprocess, time, sys
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,"-m","http.server","8765","-d",os.path.dirname(os.path.dirname(os.path.abspath(__file__)))],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(1)
URL="http://localhost:8765/index.html"
def seed():
    random.seed(3)
    cats=[("Mercado",(80,350)),("Alimentação fora e delivery",(15,90)),("Transporte",(20,120)),("Lazer e passeios",(30,150)),("Assinaturas e apps",(20,55)),("Compras e vestuário",(40,250)),("Saúde",(20,200))]
    txs=[]
    for m in range(9,13):
        txs+= [{"id":f"s{m}","date":f"2026-{m:02d}-05","desc":"Salário","cat":"Salário","pag":"Pix","valor":5200},
               {"id":f"m{m}","date":f"2026-{m:02d}-08","desc":"Aluguel","cat":"Moradia","pag":"Boleto","valor":1400},
               {"id":f"d{m}","date":f"2026-{m:02d}-06","desc":"Dízimo","cat":"Dízimo e ofertas","pag":"Pix","valor":520}]
        for i in range(18 if m<12 else 14):
            c,(a,z)=random.choice(cats); day=random.randint(1,28 if m<12 else 8)
            txs.append({"id":f"x{m}{i}","date":f"2026-{m:02d}-{day:02d}","desc":c.split()[0],"cat":c,"pag":random.choice(["Pix","Crédito","Débito"]),"valor":round(random.uniform(a,z),2)})
        for i in range(6): txs.append({"id":f"c{m}{i}","date":f"2026-{m:02d}-0{i+1}","desc":"Cafezinho","cat":"Alimentação fora e delivery","pag":"Crédito","valor":7.5})
    return txs
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        errs=[]
        async def newpage(w,h,name):
            ctx=await b.new_context(viewport={"width":w,"height":h},service_workers="allow")
            pg=await ctx.new_page()
            pg.on("pageerror",lambda e:errs.append(name+": "+str(e)))
            pg.on("console",lambda m:m.type=="error" and errs.append(name+": "+m.text))
            await pg.goto(URL); return ctx,pg
        ctxA,A=await newpage(390,844,"A")
        await A.fill("#fval","45,90"); await A.fill("#fdesc","Café teste"); await A.click("#fsave")
        await A.evaluate("""t=>{const s=JSON.parse(localStorage.getItem('meufinanceiro.v1'));s.txs=s.txs.concat(t);for(const c of s.cats){if(c.name==='Mercado')c.orc=600;if(c.name==='Alimentação fora e delivery')c.orc=150}localStorage.setItem('meufinanceiro.v1',JSON.stringify(s))}""",seed())
        await A.reload()
        for t in ["lancar","painel","semanas","ano","ajustes"]:
            await A.click(f'#tabs button[data-t="{t}"]'); await A.wait_for_timeout(250)
            await A.screenshot(path=f"/tmp/mf_m_{t}.png",full_page=True)
        # tablet / desktop
        for (w,h,n) in [(820,1180,"tab"),(1280,900,"desk")]:
            ctx,pg=await newpage(w,h,n)
            await pg.evaluate("t=>{const s=JSON.parse(localStorage.getItem('meufinanceiro.v1')||'null');localStorage.setItem('meufinanceiro.v1',JSON.stringify({v:2,txs:t}))}",seed()); await pg.reload()
            for t in ["lancar","painel","ano","ajustes"]:
                await pg.click(f'#tabs button[data-t="{t}"]'); await pg.wait_for_timeout(250)
                await pg.screenshot(path=f"/tmp/mf_{n}_{t}.png",full_page=(t!="lancar"))
            await ctx.close()
        # ---- sync A -> B
        payload=await A.evaluate("JSON.stringify({app:'meu-financeiro',v:2,at:Date.now(),metas:S.metas,mu:S.mu,cats:S.cats,txs:S.txs})")
        ctxB,B=await newpage(820,1180,"B")
        await B.fill("#fval","10,00"); await B.fill("#fdesc","So no B"); await B.click("#fsave")
        await B.click('#tabs button[data-t="ajustes"]')
        await B.evaluate("document.querySelector('details.fb').open=true")
        await B.fill("#synctext",payload); await B.click("#stxtmerge"); await B.wait_for_timeout(300)
        nB=await B.evaluate("TX().length"); nA=await A.evaluate("TX().length")
        print("A:",nA,"B apos merge:",nB, "(esperado", nA+1,")")
        # merge de volta em A e idempotência
        payB=await B.evaluate("JSON.stringify({app:'meu-financeiro',v:2,at:Date.now(),metas:S.metas,mu:S.mu,cats:S.cats,txs:S.txs})")
        await A.click('#tabs button[data-t="ajustes"]'); await A.evaluate("document.querySelector('details.fb').open=true"); await A.fill("#synctext",payB); await A.click("#stxtmerge"); await A.wait_for_timeout(200)
        print("A apos merge B:",await A.evaluate("TX().length"))
        await A.fill("#synctext",payB); await A.click("#stxtmerge"); await A.wait_for_timeout(200)
        print("A apos merge repetido (idempotente):",await A.evaluate("TX().length"), await A.inner_text("#toast"))
        # exclusao propaga
        await A.evaluate("(()=>{const t=S.txs.find(x=>x.id==='x90');t.d=1;touch(t);save()})()")
        payA2=await A.evaluate("JSON.stringify({app:'meu-financeiro',v:2,txs:S.txs,cats:S.cats,metas:S.metas,mu:S.mu})")
        await B.fill("#synctext",payA2); await B.click("#stxtmerge"); await B.wait_for_timeout(200)
        print("B apos exclusao em A:",await B.evaluate("TX().length"), await B.inner_text("#toast"))
        # service worker
        sw=await A.evaluate("navigator.serviceWorker.getRegistrations().then(r=>r.length)")
        print("service workers:",sw)
        mf=await A.evaluate("fetch('manifest.webmanifest').then(r=>r.json()).then(j=>j.name)")
        print("manifest:",mf)
        print("erros:",errs)
        await b.close()
asyncio.run(main()); srv.terminate()
