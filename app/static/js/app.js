// CanaryLoop UI interactions: add/delete release items via the API.
const form = document.getElementById("add-form");
const errorBox = document.getElementById("form-error");

async function refresh() {
  const res = await fetch("/api/items");
  const data = await res.json();
  const list = document.getElementById("item-list");
  list.innerHTML = "";
  for (const item of data.items) {
    const li = document.createElement("li");
    li.dataset.testid = "item";
    li.dataset.id = item.id;
    li.innerHTML = `<span class="name"></span> <span class="channel"></span> `;
    li.querySelector(".name").textContent = item.name;
    li.querySelector(".channel").textContent = item.channel;
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "delete-btn";
    btn.textContent = "Delete";
    btn.dataset.delete = item.id;
    li.appendChild(btn);
    list.appendChild(li);
  }
  if (!data.items.length) {
    list.innerHTML = '<li class="empty">No items yet.</li>';
  }
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  errorBox.hidden = true;
  const name = document.getElementById("item-name").value.trim();
  const channel = document.getElementById("item-channel").value;
  const res = await fetch("/api/items", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, channel }),
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    errorBox.textContent = data.error || "Could not add item";
    errorBox.hidden = false;
    return;
  }
  form.reset();
  await refresh();
});

document.getElementById("item-list").addEventListener("click", async (e) => {
  const id = e.target.dataset && e.target.dataset.delete;
  if (!id) return;
  await fetch(`/api/items/${id}`, { method: "DELETE" });
  await refresh();
});
