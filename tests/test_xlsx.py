import os,sys,zipfile
from playwright.sync_api import sync_playwright
OUT=sys.argv[1] if len(sys.argv)>1 else "/tmp/meu-financeiro-teste.xlsx"
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={"width":420,"height":900},accept_downloads=True)
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8765/index.html");pg.evaluate("localStorage.clear()");pg.reload()
    pg.evaluate("""()=>{const mk=(d,desc,cat,pag,v)=>S.txs.push(touch({id:uid(),date:d,desc,cat,pag,valor:v}));
      mk('2026-12-05','Salário & bônus <x>','Salário','Pix',5000);mk('2026-12-06','Feira da semana','Mercado','Débito',320.5);
      mk('2026-12-07','Pizza "delivery"','Alimentação fora e delivery','Crédito',78.9);mk('2026-11-20','Aluguel','Moradia','Boleto',1500);
      CUR='2026-12';save();renderAll()}""")
    with pg.expect_download() as d:pg.evaluate("exportXlsx()")
    d.value.save_as(OUT);print("baixado",d.value.suggested_filename,os.path.getsize(OUT))
    print("ERRS",errs);assert not errs;b.close()
z=zipfile.ZipFile(OUT);assert z.testzip() is None;print(len(z.namelist()),"entradas ok")
import openpyxl
wb=openpyxl.load_workbook(OUT);print(wb.sheetnames)
ws=wb["Lançamentos"]
for r in range(1,7):print([ws.cell(r,c).value for c in range(1,6)],str(ws.cell(r,6).value)[:20])
assert ws["B2"].value=="Aluguel" and ws["E3"].value==5000 and ws["B3"].value=="Salário & bônus <x>" and ws["B6"].value is None
assert str(ws["F2"].value).startswith("=IF(")
c=wb["Categorias"];print([c.cell(2,k).value for k in range(1,6)],c["H2"].value,c["G2"].value)
print("Resumo C4:",wb["Resumo do Mês"]["C4"].value,"Anual C4:",wb["Visão Anual"]["C4"].value,"|",wb["Instruções"]["B13"].value)
