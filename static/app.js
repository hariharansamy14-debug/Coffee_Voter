const list = document.getElementById("items");
const statusLine = document.getElementById("status");
const items = new Map(); // id -> { id, name, votes, row }

async function request(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) throw new Error(`Request failed: ${response.status}`);
  return response.json();
}

// Counts only go up, so ignore an older reply that arrives late.
function save(data) {
  const item = items.get(data.id) || { ...data, row: createRow(data) };
  item.votes = Math.max(item.votes, data.votes);
  items.set(data.id, item);
}

function createRow({ id, name }) {
  const row = document.createElement("li");
  row.innerHTML = '<div class="info"><span class="name"></span><span class="count"></span></div><button type="button">Vote</button>';
  row.querySelector(".name").textContent = name;
  const button = row.querySelector("button");
  button.setAttribute("aria-label", `Vote for ${name}`);
  button.addEventListener("click", () => vote(id));
  return row;
}

function render() {
  const sorted = [...items.values()].sort((a, b) => b.votes - a.votes || a.id - b.id);
  const top = sorted.length ? sorted[0].votes : 0;
  const focused = document.activeElement;

  sorted.forEach((item, index) => {
    const leading = top > 0 && item.votes === top;
    item.row.classList.toggle("leader", leading);
    item.row.style.setProperty("--share", `${top ? (item.votes / top) * 100 : 0}%`);
    item.row.querySelector(".count").textContent =
      `${item.votes} ${item.votes === 1 ? "vote" : "votes"}${leading ? ", leading" : ""}`;
    // Move only rows that are out of place.
    if (list.children[index] !== item.row) list.insertBefore(item.row, list.children[index] || null);
  });

  if (focused && list.contains(focused)) focused.focus({ preventScroll: true });
}

async function vote(id) {
  try {
    save(await request(`/items/${id}/vote`, { method: "POST" }));
    statusLine.textContent = "";
    render();
  } catch {
    statusLine.textContent = "Could not confirm your vote. Reload to see the saved counts.";
  }
}

async function load() {
  try {
    (await request("/items")).forEach(save);
    statusLine.textContent = "";
    render();
  } catch {
    statusLine.textContent = "Could not load coffees. Reload the page to try again.";
  }
}

load();
// Pick up votes from other people when the tab is opened again.
document.addEventListener("visibilitychange", () => { if (!document.hidden) load(); });
