import os
import json
from playwright.sync_api import sync_playwright
URL="https://script.google.com/macros/s/AKfake/exec"
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={"width":420,"height":900});pg=ctx.new_page();errs=[];log=[]
    pg.on("pageerror",lambda e:errs.append(str(e)))
    state={"mode":"ok"}
    def h(route):
        body=json.loads(route.request.post_data);log.append(body)
        if state["mode"]=="html":return route.fulfill(status=200,content_type="text/html",body="<html>login</html>")
        if body["token"]!=state.get("tok"):return route.fulfill(status=200,content_type="application/json",headers={"access-control-allow-origin":"*"},body=json.dumps({"ok":False,"error":"senha incorreta"}))
        route.fulfill(status=200,content_type="application/json",headers={"access-control-allow-origin":"*"},body=json.dumps({"ok":True}))
    ctx.route("https://script.google.com/**",h)
    pg.goto("http://localhost:8765/index.html");pg.evaluate("localStorage.clear()");pg.reload()
    pg.evaluate("S.txs.push(touch({id:'x1',date:'2026-12-01',desc:'a',cat:'Mercado',pag:'Pix',valor:10}),touch({id:'x2',date:'2026-12-02',desc:'b',cat:'Mercado',pag:'Pix',valor:20}));save()")
    print("antes de conectar, enviados:",len(log))
    pg.evaluate("goTab('ajustes')");pg.fill("#gsurl",URL)
    state["tok"]="errado";pg.click("#gson");pg.wait_for_timeout(600)
    print("senha errada ->",pg.inner_text("#gsinfo")[:70],"|",pg.inner_text("#gsst"))
    state["tok"]=pg.input_value("#gstok");pg.click("#gson");pg.wait_for_timeout(600)
    print("conectado ->",pg.inner_text("#gsst"),"| lotes:",len(log),"| itens do último:",len(log[-1]["txs"]),"| cats:",len(log[-1].get("cats") or []))
    n=len(log)
    # novo lançamento via app, deve enviar sozinho (debounce ~2,5 s)
    pg.evaluate("goTab('lancar')");pg.fill("#fval","33,5");pg.fill("#fdesc","teste auto");pg.click("#fsave");pg.wait_for_timeout(3500)
    print("lançou -> novos envios:",len(log)-n,[t["desc"] for t in log[-1]["txs"]],"valor",log[-1]["txs"][0]["valor"])
    n=len(log)
    # exclusão
    pg.evaluate("deleteTx(TX().find(t=>t.desc==='teste auto').id)");pg.wait_for_timeout(3500)
    print("excluiu -> envios:",len(log)-n,"d=",log[-1]["txs"][0]["d"])
    # offline: fica na fila e sai ao voltar
    n=len(log);ctx.set_offline(True)
    pg.evaluate("S.txs.push(touch({id:'x3',date:'2026-12-03',desc:'off',cat:'Mercado',pag:'Pix',valor:5}));save()");pg.wait_for_timeout(3200)
    pg.evaluate("goTab('ajustes')");print("offline ->",pg.inner_text("#gsst"),"| envios:",len(log)-n)
    ctx.set_offline(False);pg.wait_for_timeout(2500);print("voltou ->",pg.inner_text("#gsst"),"| envios:",len(log)-n)
    # resposta inesperada
    state["mode"]="html";pg.evaluate("S.txs.push(touch({id:'x4',date:'2026-12-03',desc:'h',cat:'Mercado',pag:'Pix',valor:5}));save()");pg.wait_for_timeout(3200)
    pg.evaluate("renderGS()");print("html ->",pg.inner_text("#gsinfo")[:90])
    state["mode"]="ok";pg.click("#gsnow");pg.wait_for_timeout(600);print("recuperou ->",pg.inner_text("#gsst"))
    pg.click("#gsoff");n=len(log);pg.evaluate("S.txs.push(touch({id:'x5',date:'2026-12-03',desc:'z',cat:'Mercado',pag:'Pix',valor:5}));save()");pg.wait_for_timeout(3200);print("desligado -> envios:",len(log)-n,pg.inner_text("#gsst"))
    pg.evaluate("goTab('ajustes')");pg.screenshot(path="/tmp/mf_gs.png",full_page=False)
    print("script copiado contém senha:",pg.evaluate("GS_SRC.replace('__TOKEN__',GS.token).includes(GS.token)"))
    print("ERRS",errs);b.close()
