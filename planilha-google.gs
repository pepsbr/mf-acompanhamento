/* Meu Financeiro: espelho automático no Google Planilhas.
   Cole este código em Extensões > Apps Script e implante como "App da Web". */
const TOKEN = "__TOKEN__";
const ABA = "Lançamentos";

function doGet() { return out({ ok: true, app: "meu-financeiro" }); }

function doPost(e) {
  const lock = LockService.getScriptLock();
  try {
    lock.waitLock(30000);
    const d = JSON.parse(e.postData.contents);
    if (d.token !== TOKEN) return out({ ok: false, error: "senha incorreta" });
    const ss = SpreadsheetApp.getActive();
    let sh = ss.getSheetByName(ABA);
    if (!sh) {
      sh = ss.insertSheet(ABA);
      sh.getRange(1, 1, 1, 5).setValues([["Data", "Descrição", "Categoria", "Forma de pagamento", "Valor"]]);
      sh.setFrozenRows(1);
    }
    if (sh.getRange(1, 12).getValue() === "") sh.getRange(1, 12, 1, 2).setValues([["ID do app", "Versão"]]);
    const r = aplicar(sh, d.txs || []);
    if (d.cats) categorias(ss, d.cats);
    return out({ ok: true, novos: r.novos, atualizados: r.atu, removidos: r.rem });
  } catch (err) {
    return out({ ok: false, error: String(err) });
  } finally {
    try { lock.releaseLock(); } catch (x) {}
  }
}

function aplicar(sh, txs) {
  const nr = Math.max(sh.getLastRow() - 1, 1);
  const A = sh.getRange(2, 1, nr, 5).getValues();
  const X = sh.getRange(2, 12, nr, 2).getValues();
  const map = {}, pool = [];
  for (let i = 0; i < nr; i++) {
    if (X[i][0] !== "") map[X[i][0]] = i;
    else if (A[i][0] === "" && A[i][1] === "" && A[i][4] === "") pool.push(i);
  }
  let novos = 0, atu = 0, rem = 0;
  for (const t of txs) {
    const linha = [new Date(Date.UTC(+t.date.slice(0, 4), +t.date.slice(5, 7) - 1, +t.date.slice(8, 10), 12)), t.desc, t.cat, t.pag, t.valor];
    const i = map[t.id];
    if (i !== undefined) {
      if ((+X[i][1] || 0) >= t.u) continue;
      if (t.d) { A[i] = ["", "", "", "", ""]; rem++; } else { A[i] = linha; atu++; }
      X[i] = [t.id, t.u];
    } else if (!t.d) {
      const j = pool.length ? pool.shift() : A.length;
      if (j === A.length) { A.push(linha); X.push([t.id, t.u]); } else { A[j] = linha; X[j] = [t.id, t.u]; }
      map[t.id] = j; novos++;
    }
  }
  const n = A.length;
  if (n + 1 > sh.getMaxRows()) sh.insertRowsAfter(sh.getMaxRows(), n + 1 - sh.getMaxRows());
  sh.getRange(2, 1, n, 5).setValues(A);
  sh.getRange(2, 12, n, 2).setValues(X);
  sh.getRange(2, 1, n, 1).setNumberFormat("dd/mm/yyyy");
  sh.getRange(2, 5, n, 1).setNumberFormat("#,##0.00");
  return { novos: novos, atu: atu, rem: rem };
}

function categorias(ss, cats) {
  let sh = ss.getSheetByName("App Categorias");
  if (!sh) sh = ss.insertSheet("App Categorias");
  sh.clearContents();
  const rows = [["Categoria", "Movimento", "Grupo", "Natureza", "Orçamento"]].concat(cats.map(c => [c.name, c.mov, c.grupo, c.nat, c.orc]));
  sh.getRange(1, 1, rows.length, 5).setValues(rows);
}

function out(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
