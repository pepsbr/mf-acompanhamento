import os
from playwright.sync_api import sync_playwright
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),"fixtures")+"/"
def stats(pg):return pg.evaluate("({n:TX().length,imp:TX().filter(t=>t.k).length,rows:IMP.rows.map(r=>[r.desc.slice(0,22),r.st,r.on?1:0,r.why.slice(0,40)])})")
def load(pg,f):
    pg.click("#openimp");pg.set_input_files("#imfile",B+f);pg.wait_for_function("IMP.stage==='review'||IMP.stage==='err'")
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={"width":420,"height":900});errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8765/index.html");pg.evaluate("localStorage.clear()");pg.reload()
    load(pg,"nubank_fatura.csv");pg.screenshot(path="/tmp/mf_rev.png")
    # altera categoria de Loja Xpto -> Compras e depois importa
    pg.select_option(".ir:nth-of-type(7) select[data-a=cat]","Compras e vestuário") if False else None
    pg.evaluate("document.querySelector('#impgo').click()")
    print("após 1ª importação:",pg.evaluate("TX().length"),"txs; imports",pg.evaluate("S.imports.length"),"CUR",pg.evaluate("CUR"))
    # reimporta mesmo arquivo
    load(pg,"nubank_fatura.csv");s=stats(pg);print("reimport:",[r[1] for r in s["rows"]],"aviso arquivo:",pg.evaluate("!!IMP.prior"))
    print("botão:",pg.evaluate("$('#impgo').disabled"),pg.evaluate("$('#impgo').textContent"));pg.screenshot(path="/tmp/mf_dup.png")
    pg.evaluate("impClose()")
    # lançamento manual parecido com linha de outro arquivo (Uber 18,90 em 02/11 vs manual 1/11)
    pg.evaluate("S.txs.push(touch({id:'m1',date:'2026-11-01',desc:'uber',cat:'Transporte',pag:'Pix',valor:18.9}))")
    load(pg,"inter_fatura.csv");s=stats(pg);print("inter fatura c/ manual:",s["rows"])
    pg.evaluate("impClose()")
    # arquivo sobreposto: ofx com 2 linhas, importa; depois reimporta (ids FITID)
    load(pg,"conta.ofx");pg.evaluate("impGo()");print("ofx importado, txs:",pg.evaluate("TX().length"))
    load(pg,"conta.ofx");print("ofx de novo:",[r[1] for r in stats(pg)["rows"]]);pg.evaluate("impClose()")
    # exclui uma importada, reimporta -> 'del'
    pg.evaluate("deleteTx(TX().find(t=>t.desc==='PIX PADARIA').id)")
    load(pg,"conta.ofx");print("após excluir:",[(r[1],r[2]) for r in stats(pg)["rows"]]);pg.evaluate("impClose()")
    # merge de sync preserva k
    k=pg.evaluate("(()=>{const t=TX().find(t=>t.k);const o=JSON.parse(JSON.stringify(payload()));const c=blank();S=migrate(c);mergeIn(o);return [TX().filter(t=>t.k).length,TX().length]})()")
    print("merge em aparelho vazio (com k, total):",k)
    # flip + similar + modo mapa
    load(pg,"inter_extrato.csv")
    pg.click(".ir[data-i='0'] [data-a=flip]");print("flip:",pg.evaluate("[IMP.rows[0].mov,IMP.rows[0].cat]"))
    pg.select_option("#ikind","fatura");print("kind fatura:",pg.evaluate("IMP.rows.map(r=>r.mov[0]+r.valor)"))
    pg.click("[data-a=tomap]");pg.screenshot(path="/tmp/mf_map.png");pg.click("[data-a=mapok]") if False else None
    print("ERRS",errs);b.close()
