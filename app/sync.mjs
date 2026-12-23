import { cp, mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const app = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(app, "..");

const documents = [
  "PROJECT_GUIDE.md",
  "PROJECT_STATUS.md",
  "NEXT_ACTIONS.md",
  "ROADMAP.md",
  "TASKS.md",
  "CHANGELOG.md",
  "KODA_SPEC.md",
  "docs/DOCUMENTATION_INDEX.md",
  "docs/mini/FUNCTIONAL_SPEC.md",
  "docs/mini/TECHNICAL_DESIGN.md",
  "docs/mini/IMPLEMENTATION_PLAN.md",
  "docs/mini/TEST_AND_ACCEPTANCE.md",
  "docs/mini/RISKS_AND_OPEN_QUESTIONS.md",
  "docs/education/LEARNING_PLAN.md",
  "docs/safety/SAFETY.md",
  "docs/engineering/DECISION_LOG.md",
  "docs/engineering/REQUIREMENTS.md",
  "docs/engineering/RISK_REGISTER.md",
  "docs/engineering/FMEA.csv",
  "docs/research/SOURCES.md",
  "procurement/MINI_N8R2.csv",
    "procurement/MINI_TOOLS.csv",
  "procurement/COMPACT.csv",
  "procurement/COMPACT_TOOLS.csv",
  "docs/mini/COMPACT.md",
  "mechanical/COMPACT_CHECK.md",
  "reports/COMPACT_CAD.csv",
    "docs/mini/N8R2.md",
  "procurement/KODA_MINI_PURCHASE_PLAN.md",
  "procurement/BUDGET.md",
  "hardware/BOM.csv",
  "reports/VERIFICATION.md",
];

await mkdir(path.join(app, "assets"), { recursive: true });
await cp(path.join(root, "references/koda_visual.png"), path.join(app, "assets/koda_visual.png"));

for (const relative of documents) {
  const source = path.join(root, relative);
  const target = path.join(app, "downloads", relative);
  await mkdir(path.dirname(target), { recursive: true });
  await cp(source, target);
}

const manifest = documents.map((relative) => ({
  path: `downloads/${relative.replaceAll("\\", "/")}`,
  bytes: 0,
}));
for (const item of manifest) {
  const data = await readFile(path.join(app, item.path));
  item.bytes = data.byteLength;
}
await writeFile(path.join(app, "src/data/manifest.json"), `${JSON.stringify(manifest, null, 2)}\n`);
console.log(`Синхронизировано: референс и ${documents.length} документов.`);
