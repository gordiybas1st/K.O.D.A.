// Run with @oai/artifact-tool available and the project root as cwd.
import fs from 'node:fs/promises';
import {Workbook, SpreadsheetFile} from '@oai/artifact-tool';

const source = await Workbook.fromCSV(await fs.readFile('hardware/BOM.csv','utf8'), {sheetName:'CSV'});
const records = source.worksheets.getItem('CSV').getUsedRange().values.slice(1);
// Первые три привода включают квалификационный образец. Остаток только после T03–04.
const legBatch = new Set(['K-001','K-002','K-003','K-005','K-006','K-007']);
const schedule = records.flatMap(row => {
  if (!legBatch.has(row[0])) return [row];
  const first = [...row], remainder = [...row];
  first[5] = Number(row[5])/4;
  first[7] = 0;
  remainder[5] = Number(row[5])-first[5];
  remainder[9] = 'C';
  return [first,remainder];
});
const book = Workbook.create();
for (const stage of 'ABCDEFG') {
  const sh = book.worksheets.add(stage);
  const items = schedule.filter(r=>r[9]===stage);
  sh.getRange('B2').values = [['Закупки · этап '+stage]];
  sh.getRange('B2').format.font = {name:'Helvetica Neue',size:14,bold:true};
  const headers = ['Артикул','Компонент','Кол-во','Единица','Запас','Цена, ₽','Сумма, ₽','Статус','Источник цены'];
  sh.getRange('B4:J4').values = [headers];
  const end = 4+items.length;
  sh.getRange('B5:J'+end).values = items.map(r=>[r[0],r[2],Number(r[5]),r[6],Number(r[7]),r[14]?Number(r[14]):null,null,r[11],r[16]||null]);
  sh.getRange('H5:H'+end).formulas = items.map((_,i)=>['=IF(ISNUMBER(G'+(i+5)+'),(D'+(i+5)+'+F'+(i+5)+')*G'+(i+5)+',"")']);
  sh.tables.add('B4:J'+end,true,'Stage'+stage);
  sh.getRange('B4:J4').format.fill='#233B50';
  sh.getRange('B4:J4').format.font={name:'Helvetica Neue',size:10,color:'#FFFFFF',bold:true};
  for(const [col,width] of Object.entries({A:3,B:12,C:56,D:12,E:18,F:10,G:14,H:16,I:24,J:65})){
    sh.getRange(col+'1:'+col+end).format.columnWidth=width;
  }
  sh.getRange('G5:H'+end).format.numberFormat='#,##0.00';
  sh.freezePanes.freezeRows(4);
}
const file = await SpreadsheetFile.exportXlsx(book);
await file.save('procurement/SHOPPING.xlsx');
if (process.argv[2]) {
  const preview = await book.render({sheetName:'B',range:'B4:I9',format:'png',scale:1});
  await fs.writeFile(process.argv[2],new Uint8Array(await preview.arrayBuffer()));
}
