const $ = (id) => document.getElementById(id);
function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
function button(text, click, cls) {
  const b = el("button", text, cls);
  b.onclick = click;
  return b;
}
const due = (iso) =>
  iso
    ? new Date(iso).toLocaleString("en-US", {
        timeZone: "America/Los_Angeles",
        month: "short",
        day: "numeric",
        year: "numeric",
        hour: "numeric",
        minute: "2-digit",
      }) + " PT"
    : "No deadline";
let conversation = crypto.randomUUID(),
  busy = false,
  correcting = false,
  current,
  saved = [];
async function api(path, body, method = "POST") {
  const response = await fetch(
    "/api/" + path,
    body
      ? {
          method,
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
          signal: AbortSignal.timeout(190000),
        }
      : { signal: AbortSignal.timeout(path === "people" ? 60000 : 10000) },
  );
  const data = await response.json();
  if (!response.ok)
    throw Error(
      typeof data.detail === "string"
        ? data.detail
        : "Check the fields and try again.",
    );
  return data;
}
function notice(text, retry) {
  $("notice").textContent = text;
  $("retry").hidden = !retry;
  $("retry").onclick = retry || null;
}
function renderTasks() {
  $("tasks").replaceChildren();
  if (!saved.length)
    $("tasks").append(
      el("p", "Create a task from a suggestion to keep it here.", "muted"),
    );
  for (const t of saved) {
    const row = el("div", "", "task"),
      info = el("div", t.action);
    info.append(el("small", t.state + " · " + due(t.due_at)));
    row.append(info);
    if (t.state === "open")
      row.append(
        button("Mark done", () =>
          task("tasks/" + t.id, { state: "done" }, "PATCH"),
        ),
      );
    $("tasks").append(row);
  }
}
async function task(path, body, method) {
  if (busy) return;
  setBusy(true);
  try {
    saved = await api(path, body, method);
    renderTasks();
    if (current) render(current);
    notice(method ? "Task completed." : "Task saved locally. Nothing sent.");
  } catch (e) {
    clear();
    notice(e.message, () => $("ask").requestSubmit());
  } finally {
    setBusy(false);
  }
}
function addQuote(parent, q, label) {
  const date = new Date(q.captured).toLocaleDateString("en-US", {
    timeZone: "America/Los_Angeles",
  });
  parent.append(
    el("small", label + " · " + q.title + " · " + date + " · " + q.source_id),
    el("blockquote", q.quote),
  );
}
function suggestion(c) {
  const privateLead = c.kind === "private_lead",
    panel = el("article", "", privateLead ? "private" : "");
  const top = el("div", "", "top"),
    heading = el("div");
  heading.append(el("h3", c.action), el("span", due(c.due_at), "date"));
  top.append(
    el(
      "div",
      c.target
        .split(" ")
        .map((w) => w[0])
        .slice(0, 2)
        .join(""),
      "avatar",
    ),
    heading,
  );
  const actions = el("div", "", "actions"),
    proof = el("div", "", "drawer"),
    draft = el("div", "", "drawer");
  proof.hidden = draft.hidden = true;
  if (c.commitment)
    proof.append(el("strong", "Promise"), el("p", c.commitment));
  c.evidence.forEach((q, i) =>
    addQuote(proof, q, i ? "Capability" : "Buyer need"),
  );
  const label = el("label", "Private draft · edit before copying"),
    area = el("textarea");
  area.rows = 4;
  area.value = c.draft;
  label.append(area);
  draft.append(
    label,
    button("Copy draft", async () => {
      try {
        await navigator.clipboard.writeText(area.value);
        notice("Copied. Nothing sent.");
      } catch {
        area.select();
        notice("Select and copy the draft manually.");
      }
    }),
  );
  function toggle(name, node) {
    const b = button(name, () => {
      node.hidden = !node.hidden;
      b.setAttribute("aria-expanded", String(!node.hidden));
    });
    b.setAttribute("aria-expanded", "false");
    return b;
  }
  const why = toggle("Why this?", proof);
  const exists = saved.some((t) => t.id === c.id);
  const create = button(
    exists ? "Task saved" : "✓ Create task",
    () => task("tasks", { handle: c.handle }),
    "blue",
  );
  create.disabled = exists;
  actions.append(why, toggle("Review draft", draft), create);
  panel.append(top, el("p", c.rationale, "reason"), actions, proof, draft);
  $("results").append(panel);
  const row = el("div", "", privateLead ? "row private" : "row");
  const inspect = () => {
    if (proof.hidden) why.click();
    why.focus();
    proof.scrollIntoView({ block: "nearest" });
  };
  row.append(
    button(c.target, inspect, "person"),
    el("span", "", "edge"),
    button(
      c.project || (privateLead ? "Private lead" : "Demo"),
      inspect,
      "blue",
    ),
    el("span", "", "edge"),
    button("Buyer need", inspect),
  );
  $("map").append(row);
}
function clear() {
  $("map").inert = false;
  current = null;
  $("results").replaceChildren();
  $("map").replaceChildren();
  $("trace").hidden = true;
  $("trace").open = false;
  $("trace").lastElementChild.textContent = "";
}
function render(data) {
  clear();
  current = data;
  const r = data.retrieval;
  const cards = data.opportunities.filter(
    (c) => !saved.some((t) => t.id === c.id && t.state === "done"),
  );
  cards.forEach(suggestion);
  if (!cards.length) {
    $("results").append(
      el(
        "p",
        r.sources.length
          ? "No new follow-up supported by these memories."
          : "No supporting passages found.",
        "empty",
      ),
    );
  }
  $("map").append(
    el(
      "span",
      cards.length
        ? "Select a connection to inspect its evidence."
        : "Connections appear here after a match.",
      "muted",
    ),
  );
  if (data.facts.length) {
    const details = el("details");
    details.open = !cards.length;
    details.append(el("summary", "Recalled facts"));
    data.facts.forEach((q) => addQuote(details, q, "Source"));
    $("results").append(details);
  }
  $("trace").hidden = false;
  $("trace").firstElementChild.textContent =
    "Cognee · " +
    r.sources.length +
    (r.sources.length === 1 ? " source · " : " sources · ") +
    r.writes +
    (r.writes === 1 ? " write · " : " writes · ") +
    (r.elapsed_ms / 1000).toFixed(1) +
    "s";
  $("trace").lastElementChild.textContent = [
    r.dataset,
    r.types.join(" + "),
    r.graph_entries + " graph results",
    ...r.sources,
    "Request " + r.request_id,
  ].join("\n");
  if (data.minutes_per_action) summit.results(data, cards);
}
async function status() {
  const s = await api("status");
  $("state").className = s.phase === "ready" ? "live" : "";
  $("state").textContent = s.pending
    ? "Indexing pending"
    : s.phase === "ready"
      ? "Memory ready"
      : s.phase === "error"
        ? "Check memory"
        : s.count + " saved memories";
  $("blocks").replaceChildren();
  for (const b of s.restrictions) {
    const details = el("details");
    details.append(
      el(
        "summary",
        b.target +
          " · paused" +
          (b.ready ? "" : " locally, memory update pending"),
      ),
      el("p", b.body),
    );
    $("blocks").append(details);
  }
  return s;
}
async function start() {
  const id = conversation;
  clear();
  notice("");
  try {
    const s = await status();
    saved = await api("tasks");
    renderTasks();
    if (id !== conversation || busy || current) return;
    if (s.contacts) {
      $("map").append(el("p", "Retrieving the conference directory from Cognee…", "muted"));
      const people = await api("people");
      if (id === conversation && !busy && !current) summit.start(people);
      return;
    }
    const box = el("div", "", "empty");
    box.append(
      el(
        "h3",
        s.count ? "Start a new conversation" : "Give NIA something to remember",
      ),
      el(
        "p",
        s.count
          ? "Ask a question or find connections across your saved memories."
          : "Add your portfolio and a conversation, or load the two fictional samples from the terminal.",
      ),
    );
    if (!s.count)
      box.append(el("code", "NIA_SPACE=" + s.space + " python -m nia load"));
    if (s.count) {
      const prompts = el("div", "", "prompts");
      for (const q of [
        "What have I promised?",
        "What can I offer?",
        "Who needs my help?",
      ]) {
        prompts.append(
          button(q, () => {
            $("question").value = q;
            $("ask").requestSubmit();
          }),
        );
      }
      box.append(prompts);
    }
    $("results").append(box);
    $("map").append(
      el(
        "p",
        "Your next search will build this map from retrieved evidence.",
        "muted",
      ),
    );
  } catch {
    notice("Could not open local memory.", start);
  }
}
function setBusy(on) {
  busy = on;
  for (const b of [$("add"), $("correct"), $("ask").querySelector("button")])
    b.disabled = on;
  $("results").setAttribute("aria-busy", String(on));
}
async function run(path, input) {
  if (busy) return;
  const id = conversation;
  setBusy(true);
  clear();
  const pending = el("div", "", "empty pending");
  pending.append(
    el("h3", "Checking memory"),
    el("p", "Looking for needs, offers and promises across your notes."),
  );
  $("results").append(pending);
  const writing = path === "memories";
  const started = Date.now();
  if (!writing) summit.waiting(pending);
  notice(writing ? "Saving note…" : "Finding connections…");
  const timer = setInterval(async () => {
    try {
      const s = await status();
      if (id === conversation && busy && s.phase === "finding")
        notice(Date.now() - started > 12000 ? "Still checking sources. NIA retries temporary Gemini limits automatically." : "Finding connections…");
    } catch {}
  }, 1500);
  try {
    const data = await api(path, input);
    if (id !== conversation) return;
    if (writing) $("note").reset();
    render(data);
    notice(
      writing
        ? data.receipt.state === "saved"
          ? "Memory saved."
          : "Already saved."
        : "",
    );
  } catch (e) {
    if (id === conversation) {
      clear();
      notice(e.message, () => run(path, input));
      if (writing)
        $("results").append(
          button("Edit note", () => openNote(correcting, true)),
        );
    }
  } finally {
    clearInterval(timer);
    setBusy(false);
    if (id !== conversation) await start();
    else
      try {
        await status();
        saved = await api("tasks");
        renderTasks();
      } catch {
        if (!$("retry").hidden) return;
        notice("Local server unavailable.", start);
      }
  }
}
$("ask").onsubmit = (e) => {
  e.preventDefault();
  run("discover", {
    conversation,
    question:
      $("question").value.trim() || document.querySelector("h1").textContent,
  });
};
$("fresh").onclick = () => {
  conversation = crypto.randomUUID();
  $("question").value = "";
  $("note").reset();
  $("question").focus();
  start();
  if (busy) notice("Finishing prior request…");
};
function openNote(correct, keep = false) {
  correcting = correct;
  if (!keep) $("note").reset();
  $("heading").textContent = correct ? "Correct memory" : "Add memory";
  $("hint").textContent = correct
    ? "Set permission for one person. The original note stays in memory."
    : "What did you learn, offer or promise?";
  $("label").hidden = correct;
  $("restriction").hidden = !correct;
  $("target").required = correct;
  $("editor").showModal();
  $(correct ? "target" : "body").focus();
}
$("add").onclick = () => openNote(false);
$("correct").onclick = () => openNote(true);
$("cancel").onclick = () => $("editor").close();
$("note").onsubmit = (e) => {
  e.preventDefault();
  $("editor").close();
  run("memories", {
    kind: correcting ? $("policy").value : "note",
    title: $("title").value,
    target: $("target").value,
    text: $("body").value,
  });
};
start();
