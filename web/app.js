const STATUS = {
  ACTIVE: "активен",
  RESTRICTED: "ограничен",
  CLOSED: "закрыт",
};

const REASON = {
  OVERDUE: "просрочка",
  ARREST: "арест",
  CLIENT_REQUEST: "заявление клиента",
};

const clientsNode = document.querySelector("#clients");
const cardNode = document.querySelector("#card");
const asofNode = document.querySelector("#asof");
const form = document.querySelector("#lookup");
const input = document.querySelector("#client-id");

const promptBox = document.querySelector("#prompt");

let payload = null;
let selectedId = null;
let catalog = null;
let prompts = {};
let stepId = "spec-vhod";
let runNo = "1";
let currentNote = "";

function blank(value) {
  return value == null ? "" : String(value);
}

function project(product, asOf) {
  const reasonCode = blank(product.reasonCode);
  const reasonText = blank(product.reasonText);
  const until = blank(product.restrictedUntil);
  const item = {
    productId: product.productId,
    name: product.name,
    number: product.number,
    status: product.status,
    reasonCode: "",
    reasonText: "",
    restrictedUntil: "",
  };
  if (product.status !== "RESTRICTED") return item;
  if (reasonCode === "ARREST") {
    item.reasonCode = "ARREST";
    item.reasonText = reasonText;
    return item;
  }
  if (reasonCode === "OVERDUE" || reasonCode === "CLIENT_REQUEST") {
    if (until && until < asOf) {
      item.status = "ACTIVE";
      return item;
    }
    item.reasonCode = reasonCode;
    item.reasonText = reasonText;
    item.restrictedUntil = until;
    return item;
  }
  item.reasonCode = reasonCode;
  item.reasonText = reasonText;
  return item;
}

function sourceLine(product) {
  const until = blank(product.restrictedUntil);
  const reason = blank(product.reasonCode);
  const parts = [product.status || "нет статуса"];
  if (reason) parts.push(reason);
  parts.push(until ? `до ${until}` : "даты нет");
  return parts.join(" · ");
}

function reasonLine(item) {
  if (!item.reasonCode && !item.reasonText) return "нет";
  const label = REASON[item.reasonCode] || item.reasonCode;
  return `${item.reasonCode} · ${label} · ${item.reasonText}`;
}

function renderClients() {
  clientsNode.replaceChildren();
  for (const client of payload.clients) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = client.clientId === selectedId ? "client on" : "client";
    button.innerHTML = `<b>${client.fullName}</b><span>${client.clientId}</span>`;
    button.addEventListener("click", () => openClient(client.clientId));
    clientsNode.append(button);
  }
}

function renderCard(clientId) {
  const client = payload.clients.find((item) => item.clientId === clientId);
  cardNode.replaceChildren();
  if (!client) {
    cardNode.innerHTML = `
      <section class="panel">
        <p class="eyebrow">Ответ 404</p>
        <h2>Клиент ${escapeHtml(clientId)} не найден</h2>
        <p>Списка продуктов в теле ответа нет.</p>
      </section>`;
    prependNote();
    return;
  }

  const items = client.products.map((product) => project(product, payload.asOf));
  const section = document.createElement("section");
  section.className = "panel";
  section.innerHTML = `
    <p class="eyebrow">Ответ 200</p>
    <h2>${escapeHtml(client.fullName)}</h2>
    <p class="id">${escapeHtml(client.clientId)}</p>
    <div class="products"></div>
    <h3>Тело ответа</h3>
    <pre></pre>`;
  const list = section.querySelector(".products");
  if (!items.length) {
    const empty = document.createElement("p");
    empty.className = "empty";
    empty.textContent = "Продуктов нет. Список items пустой.";
    list.append(empty);
  }
  client.products.forEach((product, index) => {
    const item = items[index];
    const article = document.createElement("article");
    article.className = `product ${item.status.toLowerCase()}`;
    article.innerHTML = `
      <header>
        <div>
          <h3>${escapeHtml(item.name)}</h3>
          <p class="number">${escapeHtml(item.number)}</p>
        </div>
        <span class="chip">${escapeHtml(STATUS[item.status] || item.status)}</span>
      </header>
      <dl>
        <div><dt>status</dt><dd>${escapeHtml(item.status)}</dd></div>
        <div><dt>причина</dt><dd>${escapeHtml(reasonLine(item))}</dd></div>
        <div><dt>restrictedUntil</dt><dd>${escapeHtml(item.restrictedUntil || "нет")}</dd></div>
        <div><dt>источник</dt><dd>${escapeHtml(sourceLine(product))}</dd></div>
      </dl>`;
    list.append(article);
  });
  section.querySelector("pre").textContent = JSON.stringify({ items }, null, 2);
  cardNode.append(section);
  prependNote();
}

function prependNote() {
  if (!currentNote) return;
  const note = document.createElement("p");
  note.className = "expect";
  note.textContent = currentNote;
  cardNode.prepend(note);
}

function openClient(clientId) {
  selectedId = clientId;
  input.value = clientId;
  renderClients();
  renderCard(clientId);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const clientId = input.value.trim();
  if (!clientId) return;
  openClient(clientId);
});

function paintSeg(node, values, current, onPick, label) {
  node.replaceChildren();
  for (const value of values) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = value === current ? "on" : "";
    button.textContent = label ? label(value) : value;
    button.addEventListener("click", () => onPick(value));
    node.append(button);
  }
}

function fillDoc(node, text) {
  node.replaceChildren();
  for (const line of text.split("\n")) {
    const paragraph = document.createElement("p");
    if (line.startsWith("Видно агенту:")) paragraph.className = "fix";
    paragraph.textContent = line.length ? line : "\u00a0";
    node.append(paragraph);
  }
}

function renderRuns() {
  const step = catalog.steps.find((item) => item.id === stepId);
  const modules = [...new Set(catalog.steps.map((item) => item.module))];
  const places = catalog.steps.filter((item) => item.module === step.module).map((item) => item.place);
  paintSeg(document.querySelector("#modules"), modules, step.module, (module) => {
    stepId = catalog.steps.find((item) => item.module === module).id;
    showPrompt();
    loadRun();
  });
  paintSeg(document.querySelector("#places"), places, step.place, (place) => {
    stepId = catalog.steps.find((item) => item.module === step.module && item.place === place).id;
    loadRun();
  });
  paintSeg(
    document.querySelector("#run-nums"),
    ["1", "2"],
    runNo,
    (num) => {
      runNo = num;
      loadRun();
    },
    (num) => (num === "1" ? "Прогон 1" : "Прогон 2")
  );
}

function seenLine(harness) {
  const line = harness.split("\n").find((item) => item.startsWith("Видно агенту:"));
  return line ? line.slice("Видно агенту:".length).trim() : "";
}

function renderDelta(first, second) {
  const node = document.querySelector("#delta");
  node.replaceChildren();
  for (const [no, text] of [["1", first], ["2", second]]) {
    const line = document.createElement("p");
    if (no === runNo) line.className = "on";
    const title = document.createElement("b");
    title.textContent = no === "1" ? "Прогон 1. " : "Прогон 2. ";
    line.append(title, document.createTextNode(text.trim()));
    node.append(line);
  }
}

function showPrompt() {
  const step = catalog.steps.find((item) => item.id === stepId);
  promptBox.value = prompts[step.module] || "";
}

async function readRunFile(step, no, name) {
  const base = new URL(`../runs/${step.id}/${no}/`, window.location.href);
  const response = await fetch(new URL(name, base));
  return response.ok ? response.text() : "";
}

async function loadRun() {
  renderRuns();
  const step = catalog.steps.find((item) => item.id === stepId);
  const names = ["harness.md", "trace.md", "result.md", "check.txt", "card.txt"];
  const [pack, harness1, harness2] = await Promise.all([
    Promise.all(names.map((name) => readRunFile(step, runNo, name))),
    readRunFile(step, "1", "harness.md"),
    readRunFile(step, "2", "harness.md"),
  ]);
  const texts = Object.fromEntries(names.map((name, index) => [name, pack[index]]));
  renderDelta(seenLine(harness1), seenLine(harness2));
  fillDoc(document.querySelector("#harness"), texts["harness.md"].replace(/\s+$/, ""));
  fillDoc(document.querySelector("#trace"), texts["trace.md"].replace(/\s+$/, ""));
  fillDoc(document.querySelector("#result"), texts["result.md"].replace(/\s+$/, ""));
  const check = texts["check.txt"].trim();
  fillDoc(document.querySelector("#check"), check);
  const chip = document.querySelector("#check-chip");
  const passed = check.startsWith("Прошла");
  chip.textContent = passed ? "Прошла" : "Не прошла";
  chip.className = passed ? "chip check ok" : "chip check bad";
  currentNote = texts["card.txt"].trim();
  if (step.focus) openClient(step.focus);
  else if (selectedId) renderCard(selectedId);
}

function loadFailed() {
  cardNode.innerHTML = `
    <section class="panel">
      <h2>Данные не открылись</h2>
      <p>Запустите из корня стенда <code>python3 -m http.server 8765</code> и откройте <code>/web/</code>.</p>
    </section>`;
}

Promise.all([
  fetch(new URL("../demo-data/clients.json", window.location.href)).then((response) => {
    if (!response.ok) throw new Error(String(response.status));
    return response.json();
  }),
  fetch(new URL("../runs/index.json", window.location.href)).then((response) => {
    if (!response.ok) throw new Error(String(response.status));
    return response.json();
  }),
  fetch(new URL("../runs/prompts.json", window.location.href)).then((response) => {
    if (!response.ok) throw new Error(String(response.status));
    return response.json();
  }),
])
  .then(([data, runs, promptMap]) => {
    payload = data;
    catalog = runs;
    prompts = promptMap;
    asofNode.textContent = data.asOf;
    openClient(data.clients[0].clientId);
    showPrompt();
    return loadRun();
  })
  .catch(loadFailed);
