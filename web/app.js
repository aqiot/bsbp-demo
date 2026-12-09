const promptBox = document.querySelector("#prompt");
const board = document.querySelector("#board");
const modulesNode = document.querySelector("#modules");

const STAGES = [
  ["Вход", "input"],
  ["Шаг", "step"],
  ["Выход", "output"],
];

let launch = null;
let prompts = null;
let moduleName = "Спека";

function paintModules() {
  modulesNode.replaceChildren();
  for (const item of launch.modules) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = item.name;
    button.className = item.name === moduleName ? "on" : "";
    button.addEventListener("click", () => {
      moduleName = item.name;
      render();
    });
    modulesNode.append(button);
  }
}

function rootTable(run, other) {
  const known = new Set((other.roots || []).map((row) => row.from));
  const table = document.createElement("table");
  const head = document.createElement("tr");
  for (const name of ["что", "сказано в", "откуда", "зачем"]) {
    const cell = document.createElement("th");
    cell.textContent = name;
    head.append(cell);
  }
  table.append(head);
  for (const row of run.roots) {
    const line = document.createElement("tr");
    if (!known.has(row.from)) line.className = "add";
    for (const key of ["what", "who", "from", "why"]) {
      const cell = document.createElement("td");
      cell.textContent = row[key];
      line.append(cell);
    }
    table.append(line);
  }
  return table;
}

function codeBlock(label, text) {
  const wrap = document.createElement("div");
  const caption = document.createElement("p");
  caption.className = "caption";
  caption.textContent = label;
  const pre = document.createElement("pre");
  pre.textContent = text;
  wrap.append(caption, pre);
  return wrap;
}

function fillInput(cell, run, other) {
  cell.append(rootTable(run, other));
  if (run.code) cell.append(codeBlock(run.codeLabel, run.code));
}

function fillStep(cell, run) {
  const list = document.createElement("ol");
  for (const line of run.steps) {
    const item = document.createElement("li");
    item.textContent = line;
    list.append(item);
  }
  cell.append(list);
}

function markdownTable(lines) {
  const table = document.createElement("table");
  table.className = "sheet";
  let header = true;
  for (const line of lines) {
    const cells = line.split("|").slice(1, -1).map((cell) => cell.trim());
    if (!cells.length || cells.every((cell) => /^:?-+:?$/.test(cell))) continue;
    const row = document.createElement("tr");
    for (const text of cells) {
      const cell = document.createElement(header ? "th" : "td");
      cell.textContent = text;
      row.append(cell);
    }
    table.append(row);
    header = false;
  }
  return table;
}

function checklistView(text) {
  const wrap = document.createElement("div");
  const title = document.createElement("p");
  title.className = "caption";
  title.textContent = "out/checklist.md";
  wrap.append(title);
  const tableLines = [];
  for (const line of text.split("\n")) {
    if (line.startsWith("|")) {
      tableLines.push(line);
      continue;
    }
    const clean = line.replace(/^#+\s*/, "").replaceAll("`", "").trim();
    if (!clean) continue;
    const note = document.createElement("p");
    note.className = "note";
    note.textContent = clean;
    wrap.append(note);
  }
  wrap.append(markdownTable(tableLines));
  return wrap;
}

function fillOutput(cell, run) {
  if (current().name === "Чек-лист") cell.append(checklistView(run.output));
  else cell.append(codeBlock(current().file, run.output));
  const chip = document.createElement("p");
  chip.className = run.ok ? "chip ok" : "chip bad";
  chip.textContent = run.ok ? "Прошла" : "Не прошла";
  const detail = document.createElement("p");
  detail.textContent = run.check;
  cell.append(chip, detail);
}

function current() {
  return launch.modules.find((item) => item.name === moduleName);
}

function fitPrompt() {
  promptBox.style.height = "auto";
  const border = promptBox.offsetHeight - promptBox.clientHeight;
  promptBox.style.height = `${promptBox.scrollHeight + border}px`;
}

function render() {
  const item = current();
  promptBox.value = prompts[item.name] || "";
  fitPrompt();
  paintModules();
  board.replaceChildren();
  const [left, right] = item.runs;
  STAGES.forEach(([title, kind], index) => {
    const stage = document.createElement("section");
    stage.className = index === 0 ? "stage" : "stage next";
    const label = document.createElement("h3");
    label.textContent = title;
    const cellA = document.createElement("article");
    const cellB = document.createElement("article");
    cellA.dataset.run = "Прогон 1";
    cellB.dataset.run = "Прогон 2";
    if (kind === "input") {
      fillInput(cellA, left, right);
      fillInput(cellB, right, left);
    } else if (kind === "step") {
      fillStep(cellA, left);
      fillStep(cellB, right);
    } else {
      fillOutput(cellA, left);
      fillOutput(cellB, right);
    }
    stage.append(label, cellA, cellB);
    board.append(stage);
  });
}

window.addEventListener("resize", () => {
  if (prompts) fitPrompt();
});

function failed() {
  board.textContent = "Данные не открылись. Запустите сервер из корня стенда и откройте /web/.";
}

Promise.all([
  fetch(new URL("../runs/launch.json", window.location.href), { cache: "no-store" }).then((response) => {
    if (!response.ok) throw new Error(String(response.status));
    return response.json();
  }),
  fetch(new URL("../runs/prompts.json", window.location.href), { cache: "no-store" }).then((response) => {
    if (!response.ok) throw new Error(String(response.status));
    return response.json();
  }),
])
  .then(([data, promptMap]) => {
    launch = data;
    prompts = promptMap;
    render();
  })
  .catch(failed);
