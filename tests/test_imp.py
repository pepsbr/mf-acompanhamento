import os
import sys,json
from playwright.sync_api import sync_playwright
files=sys.argv[1:] or ["nubank_fatura.csv","nubank_conta.csv","inter_extrato.csv","inter_fatura.csv","itau_extrato.xlsx","santander.txt","bradesco.csv","bb.csv","c6_extrato.csv","c6_fatura.csv","conta.ofx","caixa.csv","mercadopago.csv","xp_fatura.csv","picpay.csv"]
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={"width":420,"height":900})
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)));pg.on("console",lambda m:errs.append(m.text) if m.type=="error" else None)
    for f in files:
        pg.goto("http://localhost:8765/index.html");pg.evaluate("localStorage.clear()");pg.reload()
        pg.click("#openimp");pg.set_input_files("#imfile",os.path.join(os.path.dirname(os.path.abspath(__file__)),"fixtures")+"/"+f)
        pg.wait_for_function("IMP.stage==='review'||IMP.stage==='err'")
        r=pg.evaluate("({stage:IMP.stage,err:IMP.err,bank:IMP.bank,known:IMP.known,kind:IMP.kind,rows:IMP.rows.map(r=>[r.date,r.desc.slice(0,34),r.mov[0],r.valor,r.cat,r.conf,r.on?1:0,r.st,r.why.slice(0,30)])})")
        print("==",f,r["stage"],r["bank"],r["kind"],r["err"])
        for x in r["rows"]:print("  ",x)
    print("ERRS",errs)
    b.close()
