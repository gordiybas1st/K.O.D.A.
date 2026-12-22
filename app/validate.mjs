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
assert(budget.base === 21840, "Изменилась базовая смета");
assert(budget.base - budget.categories.reduce((sum, item) => sum + item.amount, 0) === 0, "Категории не сходятся с итогом");
assert(budget.base - budget.limit === 6840, "Проверить превышение лимита Mini");
assert(budget.base + budget.servoCount * (600 - budget.baseServoPrice) === 25200, "Сценарий 600 ₽ не равен 25 200 ₽");
assert(site.phases.length === 8, "Должно быть 8 этапов M0–M7");
assert(site.documents.length === 20, "В каталоге должно быть 20 документов");

for (const relative of ["index.html", "src/main.js", "src/styles.css", "src/data/site.json", "assets/koda_visual.png"]) {
  const [source, published] = await Promise.all([
    readFile(path.join(app, relative)),
    readFile(path.join(docs, relative)),
  ]);
  assert(createHash("sha256").update(source).digest("hex") === createHash("sha256").update(published).digest("hex"), `docs/ не совпадает: ${relative}`);
}
await access(path.join(docs, ".nojekyll"));
console.log(`Сайт проверен: ${anchors.length} якорей, ${localResources.length} локальных ресурсов, ${site.documents.length} документов, смета сходится.`);
