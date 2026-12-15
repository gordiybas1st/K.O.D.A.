import { cp, mkdir, rm, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const app = path.dirname(fileURLToPath(import.meta.url));
const output = path.resolve(app, "../docs");

for (const entry of ["index.html", "src", "assets", "downloads"]) {
  const target = path.join(output, entry);
  await rm(target, { recursive: true, force: true });
  await mkdir(path.dirname(target), { recursive: true });
  await cp(path.join(app, entry), target, { recursive: true });
}
await writeFile(path.join(output, ".nojekyll"), "");
console.log("GitHub Pages: публикационные файлы обновлены в docs/.");
