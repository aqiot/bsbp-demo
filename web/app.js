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

let payload = null;
let selectedId = null;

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

fetch(new URL("../demo-data/clients.json", window.location.href))
  .then((response) => {
    if (!response.ok) throw new Error(String(response.status));
    return response.json();
  })
  .then((data) => {
    payload = data;
    asofNode.textContent = data.asOf;
    openClient(data.clients[0].clientId);
  })
  .catch(() => {
    cardNode.innerHTML = `
      <section class="panel">
        <h2>Данные не открылись</h2>
        <p>Запустите из корня репозитория <code>python3 -m http.server 8765</code> и откройте <code>/web/</code>.</p>
      </section>`;
  });
