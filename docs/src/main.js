const money = new Intl.NumberFormat("ru-RU");
const $ = (selector) => document.querySelector(selector);
const escapeHTML = (value) => String(value).replace(/[&<>'"]/g, (character) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;",
}[character]));

function setupMenu() {
  const toggle = $("#menu-toggle");
  const nav = $("#site-nav");
  const setOpen = (open) => {
    nav.classList.toggle("is-open", open);
    toggle.setAttribute("aria-expanded", String(open));
    toggle.setAttribute("aria-label", open ? "Закрыть меню" : "Открыть меню");
    document.body.classList.toggle("menu-open", open);
  };
  toggle.addEventListener("click", () => setOpen(toggle.getAttribute("aria-expanded") !== "true"));
  nav.addEventListener("click", (event) => {
    if (event.target.closest("a")) setOpen(false);
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
      setOpen(false);
      toggle.focus();
    }
  });
  window.addEventListener("resize", () => {
    if (window.innerWidth >= 1020) setOpen(false);
  });
}

function renderBudget(data) {
  const totalOutput = $("#budget-total");
  const priceInput = $("#servo-price");
  const priceOutput = $("#servo-price-output");
  const state = $("#budget-state");
  const remaining = $("#budget-remaining");
  const progress = $("#budget-progress");
  const fill = $("#budget-progress-fill");

  priceInput.max = String(data.maxServoPrice);
  const update = () => {
    const price = Number(priceInput.value);
    const total = data.base + data.servoCount * (price - data.baseServoPrice);
    const difference = data.limit - total;
    const isOver = difference < 0;
    totalOutput.textContent = `${money.format(total)} ₽`;
    priceOutput.textContent = `${money.format(price)} ₽`;
    state.textContent = isOver ? "лимит превышен" : "в пределах 15 000 ₽";
    state.classList.toggle("is-over", isOver);
    remaining.textContent = isOver
      ? `Превышение лимита: ${money.format(Math.abs(difference))} ₽`
      : `Остаток до лимита: ${money.format(difference)} ₽`;
    progress.setAttribute("aria-valuenow", String(Math.min(total, data.limit)));
    progress.setAttribute("aria-valuetext", `${money.format(total)} рублей из ${money.format(data.limit)}`);
    progress.classList.toggle("is-over", isOver);
    fill.style.width = `${Math.min(100, (total / data.limit) * 100)}%`;
  };
  priceInput.addEventListener("input", update);
  update();

  const max = Math.max(...data.categories.map((category) => category.amount));
  $("#budget-categories").innerHTML = data.categories.map((category) => `
    <div class="budget-category">
      <span>${escapeHTML(category.name)}</span>
      <strong>${money.format(category.amount)} ₽</strong>
      <div class="budget-bar" aria-hidden="true"><i style="width:${(category.amount / max) * 100}%"></i></div>
    </div>
  `).join("");

  $("#purchase-rows").innerHTML = data.purchases.map((purchase) => `
    <tr>
      <td data-label="Этап">${escapeHTML(purchase.stage)}</td>
      <td data-label="Что покупается">${escapeHTML(purchase.title)}</td>
      <td data-label="Сумма">${money.format(purchase.amount)} ₽</td>
      <td data-label="Накопленно">${money.format(purchase.cumulative)} ₽</td>
      <td data-label="Разрешение">${escapeHTML(purchase.gate)}</td>
    </tr>
  `).join("");
}

function renderTimeline(phases) {
  $("#timeline").innerHTML = phases.map((phase) => `
    <article class="phase">
      <span class="phase-id">${escapeHTML(phase.id)}</span>
      <div class="phase-main"><h3>${escapeHTML(phase.title)}</h3><p>${escapeHTML(phase.text)}</p></div>
      <p class="phase-output"><strong>Выход и критерий</strong>${escapeHTML(phase.output)}</p>
      <div class="phase-meta"><span>${escapeHTML(phase.hours)}</span><span>${escapeHTML(phase.owner)}</span></div>
    </article>
  `).join("");
}

function setupLearning(learning) {
  const tabs = [...document.querySelectorAll("[data-role]")];
  const panel = $("#learning-panel");
  const render = (role) => {
    $("#learning-grid").innerHTML = learning[role].map((item, index) => `
      <article class="learning-item">
        <span>${String(index + 1).padStart(2, "0")}</span>
        <h3>${escapeHTML(item.title)}</h3>
        <p>${escapeHTML(item.text)}</p>
      </article>
    `).join("");
  };
  const activate = (tab, focus = false) => {
    tabs.forEach((item) => {
      const selected = item === tab;
      item.setAttribute("aria-selected", String(selected));
      item.tabIndex = selected ? 0 : -1;
    });
    panel.setAttribute("aria-labelledby", tab.id);
    render(tab.dataset.role);
    if (focus) tab.focus();
  };
  tabs.forEach((tab, index) => {
    tab.addEventListener("click", () => activate(tab));
    tab.addEventListener("keydown", (event) => {
      if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
      event.preventDefault();
      let next = index;
      if (event.key === "ArrowRight") next = (index + 1) % tabs.length;
      if (event.key === "ArrowLeft") next = (index - 1 + tabs.length) % tabs.length;
      if (event.key === "Home") next = 0;
      if (event.key === "End") next = tabs.length - 1;
      activate(tabs[next], true);
    });
  });
  render("software");
}

function setupDocuments(documents, manifest) {
  const search = $("#document-search");
  const filter = $("#document-filter");
  const grid = $("#document-grid");
  const empty = $("#document-empty");
  const count = $("#document-count");
  const sizes = new Map(manifest.map((item) => [item.path, item.bytes]));
  const categories = [...new Set(documents.map((document) => document.category))];
  filter.insertAdjacentHTML("beforeend", categories.map((category) => `<option value="${escapeHTML(category)}">${escapeHTML(category)}</option>`).join(""));

  const readableSize = (bytes) => bytes ? `${Math.max(1, Math.round(bytes / 1024))} КБ` : "файл";
  const apply = () => {
    const query = search.value.trim().toLocaleLowerCase("ru");
    const category = filter.value;
    const visible = documents.filter((document) => {
      const matchesText = `${document.title} ${document.description} ${document.category}`.toLocaleLowerCase("ru").includes(query);
      return matchesText && (category === "all" || document.category === category);
    });
    count.textContent = `${visible.length} из ${documents.length} документов`;
    empty.hidden = visible.length !== 0;
    grid.hidden = visible.length === 0;
    grid.innerHTML = visible.map((document) => `
      <article class="document-card">
        <div class="document-card-top"><span>${escapeHTML(document.category)}</span><span class="document-format">${escapeHTML(document.format)}</span></div>
        <h3>${escapeHTML(document.title)}</h3>
        <p>${escapeHTML(document.description)}</p>
        <a href="./${encodeURI(document.file)}" download="KODA_${escapeHTML(document.title)}.${document.format.toLowerCase() === "csv" ? "csv" : "md"}" aria-label="Скачать: ${escapeHTML(document.title)}">
          <span class="download-label"><span>Скачать · ${readableSize(sizes.get(document.file))}</span><span aria-hidden="true">↓</span></span>
        </a>
      </article>
    `).join("");
  };
  search.addEventListener("input", apply);
  filter.addEventListener("change", apply);
  $("#reset-documents").addEventListener("click", () => {
    search.value = "";
    filter.value = "all";
    apply();
    search.focus();
  });
  apply();
}

function showLoadError(error) {
  const message = "Не удалось загрузить данные. Обновите страницу или откройте документы в папке downloads/.";
  $("#timeline").innerHTML = `<p class="loading">${message}</p>`;
  $("#purchase-rows").innerHTML = `<tr><td colspan="5">${message}</td></tr>`;
  $("#document-grid").innerHTML = `<p class="loading">${message}</p>`;
  $("#document-count").textContent = "Данные недоступны";
  $("#learning-grid").innerHTML = `<p class="loading">${message}</p>`;
  $("#budget-categories").innerHTML = `<p class="loading">${message}</p>`;
  $("#servo-price").disabled = true;
  console.warn("KODA: данные сайта не загружены", error.message);
}

async function init() {
  setupMenu();
  try {
    const [siteResponse, manifestResponse] = await Promise.all([
      fetch("./src/data/site.json"),
      fetch("./src/data/manifest.json"),
    ]);
    if (!siteResponse.ok || !manifestResponse.ok) throw new Error("HTTP data error");
    const [site, manifest] = await Promise.all([siteResponse.json(), manifestResponse.json()]);
    renderBudget(site.budget);
    renderTimeline(site.phases);
    setupLearning(site.learning);
    setupDocuments(site.documents, manifest);
  } catch (error) {
    showLoadError(error);
  }
}

init();
