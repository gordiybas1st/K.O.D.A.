import { access, readFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import path from "node:path";
import { fileURLToPath } from "node:url";

const app = path.dirname(fileURLToPath(import.meta.url));
const docs = path.resolve(app, "../docs");
const html = await readFile(path.join(app, "index.html"), "utf8");
const site = JSON.parse(await readFile(path.join(app, "src/data/site.json"), "utf8"));
const assert = (condition, message) => { if (!condition) throw new Error(message); };

assert(html.includes('name="viewport"'), "Нет viewport meta");
assert(!/href=["']#["']/.test(html), "Есть пустая ссылка href=#");
const ids = new Set([...html.matchAll(/\sid="([^"]+)"/g)].map((match) => match[1]));
const anchors = [...html.matchAll(/href="#([^"]+)"/g)].map((match) => match[1]);
assert(anchors.every((id) => ids.has(id)), "Есть ссылка на несуществующий якорь");

const localResources = [...html.matchAll(/(?:src|href)="(\.\/[^"#]+)"/g)].map((match) => match[1]);
for (const resource of localResources) await access(path.resolve(app, resource));
for (const document of site.documents) await access(path.resolve(app, document.file));

const { budget } = site;
assert(budget.base === 14940, "Изменилась базовая смета");
assert(budget.base - budget.categories.reduce((sum, item) => sum + item.amount, 0) === 0, "Категории не сходятся с итогом");
assert(budget.purchases.at(-1).cumulative === budget.base, "Этапы не сходятся с итогом");
assert(budget.firstPurchase === 4207 && budget.purchases[0].amount === 4207, "M1 не равен 4 207 ₽");
assert(budget.limit - budget.base === 60, "Остаток не равен 60 ₽");
assert(budget.base + budget.servoCount * (600 - budget.baseServoPrice) === 18300, "Сценарий 600 ₽ не равен 18 300 ₽");
assert(site.phases.length === 8, "Должно быть 8 этапов M0–M7");
assert(site.documents.length === 18, "В каталоге должно быть 18 документов");

for (const relative of ["index.html", "src/main.js", "src/styles.css", "src/data/site.json", "assets/koda_visual.png"]) {
  const [source, published] = await Promise.all([
    readFile(path.join(app, relative)),
    readFile(path.join(docs, relative)),
  ]);
  assert(createHash("sha256").update(source).digest("hex") === createHash("sha256").update(published).digest("hex"), `docs/ не совпадает: ${relative}`);
}
await access(path.join(docs, ".nojekyll"));
console.log(`Сайт проверен: ${anchors.length} якорей, ${localResources.length} локальных ресурсов, ${site.documents.length} документов, смета сходится.`);
