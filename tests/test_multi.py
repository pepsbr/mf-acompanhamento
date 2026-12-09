import os,sys
from playwright.sync_api import sync_playwright
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),"fixtures")
fx=lambda n:os.path.join(F,n)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={"width":420,"height":900})
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8765/index.html");pg.evaluate("localStorage.clear()");pg.reload()
    # 1) vários arquivos: fatura Nubank, fatura XP (pulada) e fatura C6
    pg.click("#openimp");pg.set_input_files("#imfile",[fx("nubank_fatura.csv"),fx("xp_fatura.csv"),fx("c6_fatura.csv")])
    pg.wait_for_function("IMP.stage==='review'")
    print("arquivo 1:",pg.evaluate("[IMP.name,IMP.qIdx,IMP.qTotal,IMP.queue.length]"))
    assert pg.evaluate("IMP.qTotal")==3 and "continuar" in pg.inner_text("#impgo")
    pg.click("#impgo");pg.wait_for_function("IMP.name==='xp_fatura.csv'&&IMP.stage==='review'")
    n1=pg.evaluate("S.txs.length");print("após 1:",n1)
    pg.click("#imp [data-a=skipf]");pg.wait_for_function("IMP.name==='c6_fatura.csv'&&IMP.stage==='review'")
    assert pg.evaluate("S.txs.length")==n1
    pg.click("#impgo");pg.wait_for_function("document.getElementById('imp').hidden")
    n3=pg.evaluate("S.txs.length");print("final:",n3,"toast:",pg.inner_text(".toast") if pg.query_selector(".toast") else "")
    assert n3>n1 and pg.evaluate("IMP.qTotal")==1
    # 2) reimportar os mesmos dois arquivos: tudo duplicado, nada novo
    pg.click("#openimp");pg.set_input_files("#imfile",[fx("nubank_fatura.csv"),fx("c6_fatura.csv")])
    pg.wait_for_function("IMP.stage==='review'")
    print("duplicados:",pg.evaluate("IMP.rows.filter(r=>r.st==='dup').length+'/'+IMP.rows.length"),pg.evaluate("!!IMP.prior"))
    pg.click("#imp [data-a=skipf]");pg.wait_for_function("IMP.name==='c6_fatura.csv'&&IMP.stage==='review'")
    pg.click("#imp [data-a=skipf]");pg.wait_for_function("IMP.stage==='pick'")
    assert pg.evaluate("S.txs.length")==n3
    # 3) um arquivo só continua funcionando como antes
    pg.set_input_files("#imfile",fx("caixa.csv"));pg.wait_for_function("IMP.stage==='review'")
    assert pg.evaluate("IMP.qTotal")==1 and pg.inner_text("#impgo").endswith("Importar "+str(pg.evaluate("IMP.rows.filter(r=>r.on).length")))
    pg.click("#impgo");pg.wait_for_function("document.getElementById('imp').hidden")
    print("um arquivo ok:",pg.evaluate("S.txs.length")-n3)
    print("ERRS",errs);assert not errs;b.close()
