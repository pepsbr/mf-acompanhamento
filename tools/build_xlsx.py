from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, FormulaRule, DataBarRule
from openpyxl.chart import PieChart, BarChart, LineChart, Reference
from openpyxl.comments import Comment
import datetime as dt

F = "Arial"
BRL = '"R$" #,##0.00;[Red]-"R$" #,##0.00;"-"'
PCT = '0.0%;[Red]-0.0%;"-"'
NAVY = "1F3A5F"
hdr_font = Font(name=F, bold=True, color="FFFFFF", size=10)
hdr_fill = PatternFill("solid", fgColor=NAVY)
inp_fill = PatternFill("solid", fgColor="FFF2CC")
sub_fill = PatternFill("solid", fgColor="E8EEF5")
blue = Font(name=F, color="0000FF", size=10)
black = Font(name=F, size=10)
bold = Font(name=F, bold=True, size=10)
title_font = Font(name=F, bold=True, size=16, color=NAVY)
thin = Side(style="thin", color="D0D7E2")
box = Border(left=thin, right=thin, top=thin, bottom=thin)

GRUPOS = [("Essencial", 0.50), ("Estilo de vida", 0.20), ("Futuro (investimentos)", 0.20),
          ("Generosidade", 0.10), ("Dívidas e juros", 0.00)]
CATS = [
    ("Salário", "Entrada", "Receita", "Fixo"),
    ("Renda extra", "Entrada", "Receita", "Variável"),
    ("13º e férias", "Entrada", "Receita", "Variável"),
    ("Reembolsos", "Entrada", "Receita", "Variável"),
    ("Outras entradas", "Entrada", "Receita", "Variável"),
    ("Moradia", "Saída", "Essencial", "Fixo"),
    ("Contas da casa", "Saída", "Essencial", "Fixo"),
    ("Mercado", "Saída", "Essencial", "Variável"),
    ("Transporte", "Saída", "Essencial", "Variável"),
    ("Saúde", "Saída", "Essencial", "Variável"),
    ("Educação", "Saída", "Essencial", "Fixo"),
    ("Alimentação fora e delivery", "Saída", "Estilo de vida", "Variável"),
    ("Lazer e passeios", "Saída", "Estilo de vida", "Variável"),
    ("Compras e vestuário", "Saída", "Estilo de vida", "Variável"),
    ("Assinaturas e apps", "Saída", "Estilo de vida", "Fixo"),
    ("Cuidados pessoais", "Saída", "Estilo de vida", "Variável"),
    ("Presentes", "Saída", "Estilo de vida", "Variável"),
    ("Viagens", "Saída", "Estilo de vida", "Variável"),
    ("Outros gastos", "Saída", "Estilo de vida", "Variável"),
    ("Dízimo e ofertas", "Saída", "Generosidade", "Fixo"),
    ("Investimentos e reserva", "Saída", "Futuro (investimentos)", "Fixo"),
    ("Dívidas e parcelamentos", "Saída", "Dívidas e juros", "Fixo"),
    ("Tarifas, juros e multas", "Saída", "Dívidas e juros", "Variável"),
]
PAG = ["Pix", "Débito", "Crédito", "Dinheiro", "Boleto", "Outro"]
NROWS = 1500
CAT_MAX = 60  # linhas reservadas para categorias

wb = Workbook()

def header(ws, row, cols, start=1):
    for i, c in enumerate(cols):
        cell = ws.cell(row=row, column=start + i, value=c)
        cell.font = hdr_font; cell.fill = hdr_fill; cell.border = box
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

# ---------------- Instruções ----------------
ws = wb.active; ws.title = "Instruções"
ws.sheet_view.showGridLines = False
ws["B2"] = "Meu Financeiro — Planilha de Custos Pessoais"; ws["B2"].font = title_font
lines = [
    ("Como usar", True),
    ("1. Aba Categorias: preencha o orçamento mensal de cada categoria (células amarelas) e ajuste as metas por grupo.", False),
    ("2. Aba Lançamentos: registre cada entrada e saída (data, descrição, categoria, forma de pagamento, valor). As colunas cinzas se preenchem sozinhas.", False),
    ("3. Aba Resumo do Mês: escolha o mês na célula amarela e veja entradas, saídas, gastos por categoria, por grupo, por semana e onde reduzir.", False),
    ("4. Aba Visão Anual: escolha o ano e acompanhe mês a mês cada categoria.", False),
    ("", False),
    ("Legenda", True),
    ("Amarelo = você preenche   •   Texto azul = valor digitado   •   Texto preto = fórmula (não editar)", False),
    ("Valores sempre positivos: a categoria já diz se é entrada ou saída.", False),
    ("As 3 linhas de exemplo em Lançamentos (descrição com '(exemplo)') podem ser apagadas.", False),
    ("", False),
    ("Grupos (tipo de custo)", True),
    ("Essencial: o que mantém a casa funcionando (moradia, contas, mercado, transporte, saúde, educação).", False),
    ("Estilo de vida: o que dá prazer mas é ajustável (delivery, lazer, compras, assinaturas, viagens).", False),
    ("Futuro: investimentos e reserva de emergência — pague-se primeiro.", False),
    ("Generosidade: dízimo e ofertas.", False),
    ("Dívidas e juros: parcelas, juros e multas — a meta ideal é zero.", False),
    ("As metas padrão (50/20/20/10) são uma adaptação da regra 50/30/20; ajuste na aba Categorias.", False),
    ("", False),
    ("App", True),
    ("O app 'Meu Financeiro' (arquivo .html) exporta CSV no mesmo formato da aba Lançamentos: copie e cole as linhas a partir da coluna A.", False),
    ("Sincronização automática com o app (Google Planilhas)", True),
    ("1. Envie este arquivo ao Google Drive e abra com o Google Planilhas. Apague as 3 linhas de exemplo da aba Lançamentos.", False),
    ("2. Em Extensões > Apps Script, cole o script que o app copia (Ajustes > Planilha Google > Copiar script) e implante como App da Web.", False),
    ("3. Cole o endereço /exec no app. A partir daí cada lançamento, edição ou exclusão chega aqui sozinho (mão única: app > planilha).", False),
    ("O app escreve só nas colunas A a E e nas colunas L e M (controle). Não apague as colunas L e M, nem as fórmulas das colunas F a J.", False),
]
r = 4
for text, is_h in lines:
    c = ws.cell(row=r, column=2, value=text)
    c.font = Font(name=F, bold=is_h, size=12 if is_h else 10, color=NAVY if is_h else "000000")
    r += 1
ws.column_dimensions["A"].width = 3; ws.column_dimensions["B"].width = 130

# ---------------- Categorias ----------------
wc = wb.create_sheet("Categorias")
wc.sheet_view.showGridLines = False
header(wc, 1, ["Categoria", "Movimento", "Grupo", "Natureza", "Orçamento mensal (R$)"])
for i, (n, m, g, t) in enumerate(CATS, start=2):
    vals = [n, m, g, t, 0]
    for j, v in enumerate(vals, start=1):
        c = wc.cell(row=i, column=j, value=v)
        c.font = blue; c.border = box; c.fill = inp_fill
    wc.cell(row=i, column=5).number_format = BRL
for i in range(len(CATS) + 2, CAT_MAX + 2):
    for j in range(1, 6):
        c = wc.cell(row=i, column=j); c.fill = inp_fill; c.border = box; c.font = blue
    wc.cell(row=i, column=5).number_format = BRL
wc["E1"].comment = Comment("Orçamento: preencha com o limite que você quer gastar por mês em cada categoria. Começa em zero.", "Meu Financeiro")
dv_mov = DataValidation(type="list", formula1='"Entrada,Saída"', allow_blank=True)
dv_gr = DataValidation(type="list", formula1='"Receita,' + ",".join(g for g, _ in GRUPOS) + '"', allow_blank=True)
dv_nat = DataValidation(type="list", formula1='"Fixo,Variável"', allow_blank=True)
for dv, col in ((dv_mov, "B"), (dv_gr, "C"), (dv_nat, "D")):
    wc.add_data_validation(dv); dv.add(f"{col}2:{col}{CAT_MAX+1}")

header(wc, 1, ["Grupo", "Meta (% da renda)"], start=7)
for i, (g, p) in enumerate(GRUPOS, start=2):
    a = wc.cell(row=i, column=7, value=g); a.font = black; a.border = box
    b = wc.cell(row=i, column=8, value=p); b.font = blue; b.fill = inp_fill; b.border = box; b.number_format = PCT
t = len(GRUPOS) + 2
wc.cell(row=t, column=7, value="Total").font = bold
c = wc.cell(row=t, column=8, value=f"=SUM(H2:H{t-1})"); c.font = bold; c.number_format = PCT
wc.cell(row=t + 1, column=7, value="Premissa: 50/20/20/10 adaptado da regra 50/30/20. Ajuste à sua realidade.").font = Font(name=F, italic=True, size=9, color="666666")
header(wc, 10, ["Formas de pagamento"], start=7)
for i, p in enumerate(PAG, start=11):
    c = wc.cell(row=i, column=7, value=p); c.font = blue; c.fill = inp_fill; c.border = box
for col, w in zip("ABCDEFGH", [30, 12, 24, 12, 20, 3, 26, 18]):
    wc.column_dimensions[col].width = w
wc.freeze_panes = "A2"

# ---------------- Lançamentos ----------------
wl = wb.create_sheet("Lançamentos")
cols = ["Data", "Descrição", "Categoria", "Forma de pagamento", "Valor (R$)",
        "Movimento", "Grupo", "Natureza", "Mês", "Semana do mês"]
header(wl, 1, cols)
examples = [
    (dt.date(2026, 12, 5), "Salário (exemplo)", "Salário", "Pix", 5000),
    (dt.date(2026, 12, 6), "Feira da semana (exemplo)", "Mercado", "Débito", 320.5),
    (dt.date(2026, 12, 7), "Pizza delivery (exemplo)", "Alimentação fora e delivery", "Crédito", 78.9),
]
gray = PatternFill("solid", fgColor="F2F2F2")
for r in range(2, NROWS + 2):
    ex = examples[r - 2] if r - 2 < len(examples) else None
    for j in range(1, 6):
        c = wl.cell(row=r, column=j, value=(ex[j - 1] if ex else None))
        c.font = blue; c.border = box
    wl.cell(row=r, column=1).number_format = "dd/mm/yyyy"
    wl.cell(row=r, column=5).number_format = BRL
    look = lambda col: f'=IF($C{r}="","",IFERROR(INDEX(Categorias!${col}$2:${col}${CAT_MAX+1},MATCH($C{r},Categorias!$A$2:$A${CAT_MAX+1},0)),"?"))'
    wl.cell(row=r, column=6, value=look("B"))
    wl.cell(row=r, column=7, value=look("C"))
    wl.cell(row=r, column=8, value=look("D"))
    wl.cell(row=r, column=9, value=f'=IF($A{r}="","",DATE(YEAR($A{r}),MONTH($A{r}),1))')
    wl.cell(row=r, column=10, value=f'=IF($A{r}="","",INT((DAY($A{r})-1)/7)+1)')
    for j in range(6, 11):
        c = wl.cell(row=r, column=j); c.font = black; c.fill = gray; c.border = box
    wl.cell(row=r, column=9).number_format = "mmm/yyyy"
dv_cat = DataValidation(type="list", formula1=f"=Categorias!$A$2:$A${CAT_MAX+1}", allow_blank=True)
dv_pag = DataValidation(type="list", formula1="=Categorias!$G$11:$G$16", allow_blank=True)
dv_val = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=True,
                        error="Use valores positivos; a categoria define se é entrada ou saída.", showErrorMessage=True)
dv_dt = DataValidation(type="date", operator="greaterThan", formula1="36526", allow_blank=True,
                       error="Digite uma data válida (dd/mm/aaaa).", showErrorMessage=True)
for dv, rng in ((dv_cat, "C"), (dv_pag, "D"), (dv_val, "E"), (dv_dt, "A")):
    wl.add_data_validation(dv); dv.add(f"{rng}2:{rng}{NROWS+1}")
for col, w in zip("ABCDEFGHIJ", [12, 34, 28, 18, 14, 11, 22, 11, 11, 10]):
    wl.column_dimensions[col].width = w
wl.freeze_panes = "A2"
wl.auto_filter.ref = f"A1:J{NROWS+1}"
wl["F1"].comment = Comment("Colunas F a J são automáticas (fórmulas).", "Meu Financeiro")

L = lambda col: f"'Lançamentos'!${col}$2:${col}${NROWS+1}"

# ---------------- Resumo do Mês ----------------
wr = wb.create_sheet("Resumo do Mês")
wr.sheet_view.showGridLines = False
wr["B2"] = "Resumo do Mês"; wr["B2"].font = title_font
wr["B4"] = "Mês de referência"; wr["B4"].font = bold
wr["C4"] = dt.date(2026, 12, 1); wr["C4"].number_format = "mmmm/yyyy"
wr["C4"].fill = inp_fill; wr["C4"].font = Font(name=F, bold=True, color="0000FF", size=11); wr["C4"].border = box
wr["D4"] = "← digite o 1º dia do mês (ex.: 01/12/2026)"; wr["D4"].font = Font(name=F, italic=True, size=9, color="666666")
M = "$C$4"

kp = [("Entradas", f'=SUMIFS({L("E")},{L("I")},{M},{L("F")},"Entrada")', BRL),
      ("Saídas", f'=SUMIFS({L("E")},{L("I")},{M},{L("F")},"Saída")', BRL),
      ("Saldo", "=C6-C7", BRL),
      ("Taxa de poupança", '=IF(C6=0,0,C8/C6)', PCT),
      ("Investido no mês", f'=SUMIFS({L("E")},{L("I")},{M},{L("G")},"Futuro (investimentos)")', BRL),
      ("Nº de lançamentos", f'=COUNTIFS({L("I")},{M})', "0")]
for i, (k, f, fmt) in enumerate(kp, start=6):
    a = wr.cell(row=i, column=2, value=k); a.font = bold; a.fill = sub_fill; a.border = box
    b = wr.cell(row=i, column=3, value=f); b.number_format = fmt; b.font = Font(name=F, bold=True, size=11); b.border = box
wr.conditional_formatting.add("C8", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="C00000", bold=True)))
wr.conditional_formatting.add("C8", CellIsRule(operator="greaterThanOrEqual", formula=["0"], font=Font(color="007A33", bold=True)))

# Por categoria
r0 = 14
wr.cell(row=r0 - 1, column=2, value="Gastos por categoria").font = Font(name=F, bold=True, size=12, color=NAVY)
header(wr, r0, ["Categoria", "Grupo", "Natureza", "Orçado", "Realizado", "Diferença", "% das saídas", "Status", "aux_rank"])
saidas = [c for c in CATS if c[1] == "Saída"]
first = r0 + 1
for i, (n, m, g, t) in enumerate(saidas):
    r = first + i
    idx = CATS.index((n, m, g, t)) + 2
    wr.cell(row=r, column=2, value=f"=Categorias!A{idx}")
    wr.cell(row=r, column=3, value=f"=Categorias!C{idx}")
    wr.cell(row=r, column=4, value=f"=Categorias!D{idx}")
    wr.cell(row=r, column=5, value=f"=Categorias!E{idx}").number_format = BRL
    wr.cell(row=r, column=6, value=f'=SUMIFS({L("E")},{L("I")},{M},{L("C")},B{r})').number_format = BRL
    wr.cell(row=r, column=7, value=f"=E{r}-F{r}").number_format = BRL
    wr.cell(row=r, column=8, value=f"=IF($C$7=0,0,F{r}/$C$7)").number_format = PCT
    wr.cell(row=r, column=9, value=f'=IF(E{r}=0,IF(F{r}>0,"Sem orçamento","-"),IF(F{r}>E{r},"Estourou",IF(F{r}>=0.8*E{r},"Atenção","OK")))')
    wr.cell(row=r, column=10, value=f"=F{r}+ROW()/1000000")
    for j in range(2, 11):
        c = wr.cell(row=r, column=j); c.border = box
        if c.font != bold: c.font = Font(name=F, size=10, color="008000" if j in (2, 3, 4, 5) else "000000")
last = first + len(saidas) - 1
tr = last + 1
wr.cell(row=tr, column=2, value="Total").font = bold
for col in "EFG":
    c = wr[f"{col}{tr}"]; c.value = f"=SUM({col}{first}:{col}{last})"; c.number_format = BRL; c.font = bold
wr[f"H{tr}"] = f"=SUM(H{first}:H{last})"; wr[f"H{tr}"].number_format = PCT; wr[f"H{tr}"].font = bold
wr.column_dimensions["J"].hidden = True
rng = f"I{first}:I{last}"
wr.conditional_formatting.add(rng, FormulaRule(formula=[f'I{first}="Estourou"'], font=Font(color="C00000", bold=True), fill=PatternFill("solid", fgColor="FDE2E2")))
wr.conditional_formatting.add(rng, FormulaRule(formula=[f'I{first}="Atenção"'], font=Font(color="9C5700", bold=True), fill=PatternFill("solid", fgColor="FFF2CC")))
wr.conditional_formatting.add(rng, FormulaRule(formula=[f'I{first}="OK"'], font=Font(color="007A33", bold=True)))
wr.conditional_formatting.add(f"F{first}:F{last}", DataBarRule(start_type="num", start_value=0, end_type="max", color="5B8DEF"))

# Por grupo (direita)
gc = 12  # coluna L
wr.cell(row=r0 - 1, column=gc, value="Por grupo (tipo de custo)").font = Font(name=F, bold=True, size=12, color=NAVY)
header(wr, r0, ["Grupo", "Realizado", "% da renda", "Meta", "Desvio (pp)"], start=gc)
for i, (g, _) in enumerate(GRUPOS):
    r = r0 + 1 + i
    wr.cell(row=r, column=gc, value=f"=Categorias!G{2+i}").font = Font(name=F, size=10, color="008000")
    wr.cell(row=r, column=gc + 1, value=f'=SUMIFS({L("E")},{L("I")},{M},{L("G")},L{r})').number_format = BRL
    wr.cell(row=r, column=gc + 2, value=f"=IF($C$6=0,0,M{r}/$C$6)").number_format = PCT
    wr.cell(row=r, column=gc + 3, value=f"=Categorias!H{2+i}").number_format = PCT
    wr.cell(row=r, column=gc + 4, value=f"=N{r}-O{r}").number_format = PCT
    for j in range(gc, gc + 5): wr.cell(row=r, column=j).border = box
gl = r0 + len(GRUPOS)
wr.conditional_formatting.add(f"P{r0+1}:P{r0+2}", CellIsRule(operator="greaterThan", formula=["0"], font=Font(color="C00000", bold=True)))
wr.conditional_formatting.add(f"P{r0+5}", CellIsRule(operator="greaterThan", formula=["0"], font=Font(color="C00000", bold=True)))
wr.conditional_formatting.add(f"P{r0+3}", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="C00000", bold=True)))
wr.cell(row=gl + 1, column=gc, value="Vermelho = acima da meta (gastos) ou abaixo da meta (investimentos).").font = Font(name=F, italic=True, size=9, color="666666")

# Fixo x Variável
fr = gl + 3
wr.cell(row=fr, column=gc, value="Fixo x Variável").font = Font(name=F, bold=True, size=12, color=NAVY)
header(wr, fr + 1, ["Natureza", "Realizado", "% das saídas"], start=gc)
for i, nat in enumerate(["Fixo", "Variável"]):
    r = fr + 2 + i
    wr.cell(row=r, column=gc, value=nat)
    wr.cell(row=r, column=gc + 1, value=f'=SUMIFS({L("E")},{L("I")},{M},{L("H")},L{r},{L("F")},"Saída")').number_format = BRL
    wr.cell(row=r, column=gc + 2, value=f"=IF($C$7=0,0,M{r}/$C$7)").number_format = PCT
    for j in range(gc, gc + 3): wr.cell(row=r, column=j).border = box

# Por semana
sr = fr + 5
wr.cell(row=sr, column=gc, value="Saídas por semana do mês").font = Font(name=F, bold=True, size=12, color=NAVY)
header(wr, sr + 1, ["Semana", "Saídas", "Entradas"], start=gc)
for w in range(1, 6):
    r = sr + 1 + w
    wr.cell(row=r, column=gc, value=f"Semana {w} (dias {7*(w-1)+1}–{min(7*w,31)})")
    wr.cell(row=r, column=gc + 1, value=f'=SUMIFS({L("E")},{L("I")},{M},{L("J")},{w},{L("F")},"Saída")').number_format = BRL
    wr.cell(row=r, column=gc + 2, value=f'=SUMIFS({L("E")},{L("I")},{M},{L("J")},{w},{L("F")},"Entrada")').number_format = BRL
    for j in range(gc, gc + 3): wr.cell(row=r, column=j).border = box
sw_first, sw_last = sr + 2, sr + 6

# Por forma de pagamento
pr = sw_last + 2
wr.cell(row=pr, column=gc, value="Saídas por forma de pagamento").font = Font(name=F, bold=True, size=12, color=NAVY)
header(wr, pr + 1, ["Forma", "Saídas"], start=gc)
for i in range(len(PAG)):
    r = pr + 2 + i
    wr.cell(row=r, column=gc, value=f"=Categorias!G{11+i}").font = Font(name=F, size=10, color="008000")
    wr.cell(row=r, column=gc + 1, value=f'=SUMIFS({L("E")},{L("I")},{M},{L("D")},L{r},{L("F")},"Saída")').number_format = BRL
    for j in range(gc, gc + 2): wr.cell(row=r, column=j).border = box

# Onde reduzir: top 5
orow = tr + 3
wr.cell(row=orow, column=2, value="Onde reduzir — 5 maiores categorias de gasto").font = Font(name=F, bold=True, size=12, color=NAVY)
header(wr, orow + 1, ["#", "Categoria", "Realizado", "Natureza", "Se cortar 15%: economia/mês", "Economia/ano"], start=2)
for k in range(1, 6):
    r = orow + 1 + k
    wr.cell(row=r, column=2, value=k)
    m = f"MATCH(LARGE($J${first}:$J${last},B{r}),$J${first}:$J${last},0)"
    wr.cell(row=r, column=3, value=f'=IF(INDEX($F${first}:$F${last},{m})=0,"-",INDEX($B${first}:$B${last},{m}))')
    wr.cell(row=r, column=4, value=f"=INDEX($F${first}:$F${last},{m})").number_format = BRL
    wr.cell(row=r, column=5, value=f'=IF(D{r}=0,"-",INDEX($D${first}:$D${last},{m}))')
    wr.cell(row=r, column=6, value=f"=D{r}*$C${orow+8}").number_format = BRL
    wr.cell(row=r, column=7, value=f"=F{r}*12").number_format = BRL
    for j in range(2, 8): wr.cell(row=r, column=j).border = box
wr.cell(row=orow + 8, column=2, value="Corte simulado").font = bold
cc = wr.cell(row=orow + 8, column=3, value=0.15); cc.number_format = PCT; cc.fill = inp_fill; cc.font = blue; cc.border = box
wr.cell(row=orow + 8, column=4, value="← ajuste o % de corte. Comece pelas categorias 'Variável': são as mais fáceis de reduzir.").font = Font(name=F, italic=True, size=9, color="666666")

for col, w in zip("ABCDEFGHIJKLMNOP", [3, 28, 22, 11, 14, 14, 14, 13, 14, 8, 3, 28, 15, 13, 12, 12]):
    wr.column_dimensions[col].width = w

# Charts
pie = PieChart(); pie.title = "Saídas por grupo"
pie.add_data(Reference(wr, min_col=gc + 1, min_row=r0, max_row=r0 + len(GRUPOS)), titles_from_data=True)
pie.set_categories(Reference(wr, min_col=gc, min_row=r0 + 1, max_row=r0 + len(GRUPOS)))
pie.height, pie.width = 7.5, 11
pie.roundedCorners = False; pie.legend.overlay = False; pie.title.overlay = False
wr.add_chart(pie, f"R{r0}")

bar = BarChart(); bar.type = "bar"; bar.title = "Realizado x Orçado por categoria"
bar.add_data(Reference(wr, min_col=5, max_col=6, min_row=r0, max_row=last), titles_from_data=True)
bar.set_categories(Reference(wr, min_col=2, min_row=first, max_row=last))
bar.height, bar.width = 12, 16
bar.roundedCorners = False; bar.legend.overlay = False; bar.title.overlay = False
bar.x_axis.delete = False; bar.y_axis.delete = False; bar.y_axis.numFmt = '"R$" #,##0'
bar.x_axis.scaling.orientation = "maxMin"
wr.add_chart(bar, f"R{r0+16}")

wk = BarChart(); wk.title = "Saídas por semana"
wk.add_data(Reference(wr, min_col=gc + 1, min_row=sw_first - 1, max_row=sw_last), titles_from_data=True)
wk.set_categories(Reference(wr, min_col=gc, min_row=sw_first, max_row=sw_last))
wk.height, wk.width = 7.5, 11
wk.roundedCorners = False; wk.legend = None; wk.title.overlay = False
wk.x_axis.delete = False; wk.y_axis.delete = False; wk.y_axis.numFmt = '"R$" #,##0'
wr.add_chart(wk, f"R{r0+42}")

# ---------------- Visão Anual ----------------
wa = wb.create_sheet("Visão Anual")
wa.sheet_view.showGridLines = False
wa["B2"] = "Visão Anual"; wa["B2"].font = title_font
wa["B4"] = "Ano"; wa["B4"].font = bold
wa["C4"] = 2026; wa["C4"].fill = inp_fill; wa["C4"].font = Font(name=F, bold=True, color="0000FF", size=11); wa["C4"].border = box
MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
header(wa, 6, ["Categoria", "Grupo"] + MESES + ["Total", "Média/mês"], start=2)
r = 7
def mrow(label, crit_col, crit, row, grp=None, extra=""):
    wa.cell(row=row, column=2, value=label)
    if grp is not None: wa.cell(row=row, column=3, value=grp)
    for mi in range(12):
        col = 4 + mi
        f = f'=SUMIFS({L("E")},{L("I")},DATE($C$4,{mi+1},1),{L(crit_col)},{crit}{extra})'
        c = wa.cell(row=row, column=col, value=f); c.number_format = BRL; c.border = box
    wa.cell(row=row, column=16, value=f"=SUM(D{row}:O{row})").number_format = BRL
    wa.cell(row=row, column=17, value=f'=IF(COUNTIF(D{row}:O{row},">0")=0,0,P{row}/COUNTIF(D{row}:O{row},">0"))').number_format = BRL
    for j in (2, 3, 16, 17): wa.cell(row=row, column=j).border = box

ent_r = 7; sai_r = 8; sal_r = 9
mrow("Entradas", "F", '"Entrada"', ent_r)
mrow("Saídas", "F", '"Saída"', sai_r)
wa.cell(row=sal_r, column=2, value="Saldo")
for col in range(4, 18):
    L_ = wa.cell(row=sal_r, column=col).column_letter
    c = wa.cell(row=sal_r, column=col, value=f"={L_}{ent_r}-{L_}{sai_r}"); c.number_format = BRL; c.border = box
for rr in (ent_r, sai_r, sal_r):
    for j in range(2, 18): wa.cell(row=rr, column=j).font = bold
    for j in range(2, 18): wa.cell(row=rr, column=j).fill = sub_fill
wa.conditional_formatting.add(f"D{sal_r}:Q{sal_r}", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="C00000", bold=True)))
r = sal_r + 2
wa.cell(row=r, column=2, value="Saídas por categoria").font = Font(name=F, bold=True, size=12, color=NAVY)
r += 1
cat_first = r
for n, m, g, t in saidas:
    idx = CATS.index((n, m, g, t)) + 2
    mrow(None, "C", f"$B{r}", r)
    wa.cell(row=r, column=2, value=f"=Categorias!A{idx}").font = Font(name=F, size=10, color="008000")
    wa.cell(row=r, column=3, value=f"=Categorias!C{idx}").font = Font(name=F, size=10, color="008000")
    r += 1
cat_last = r - 1
wa.conditional_formatting.add(f"D{cat_first}:O{cat_last}",
    __import__("openpyxl").formatting.rule.ColorScaleRule(start_type="num", start_value=0, start_color="FFFFFF", end_type="max", end_color="F4A6A6"))
for col, w in zip("ABC", [3, 28, 20]): wa.column_dimensions[col].width = w
for mi in range(12): wa.column_dimensions[wa.cell(row=1, column=4 + mi).column_letter].width = 12
wa.column_dimensions["P"].width = 14; wa.column_dimensions["Q"].width = 14
wa.freeze_panes = "D7"

lc = BarChart(); lc.title = "Entradas x Saídas no ano"
lc.add_data(Reference(wa, min_col=3, max_col=15, min_row=ent_r, max_row=sai_r), from_rows=True, titles_from_data=True)
lc.set_categories(Reference(wa, min_col=4, max_col=15, min_row=6))
lc.height, lc.width = 8, 22
lc.roundedCorners = False; lc.legend.overlay = False; lc.title.overlay = False
lc.x_axis.delete = False; lc.y_axis.delete = False; lc.y_axis.numFmt = '"R$" #,##0'
wa.add_chart(lc, f"B{cat_last+3}")
# title cells for series
wa.cell(row=ent_r, column=3, value="Entradas"); wa.cell(row=sai_r, column=3, value="Saídas")
for rr in (ent_r, sai_r, sal_r): wa.cell(row=rr, column=2, value="Total do mês")
wa.cell(row=sal_r, column=3, value="Saldo")

wb.move_sheet("Lançamentos", offset=-1)  # order: Instruções, Lançamentos, Categorias, ...
wb.active = 1
wb.save("planilha/Meu Financeiro - Planilha de Custos.xlsx")
print("ok")
