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
  myProfile,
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
$("decision").ontoggle = async () => {
  if (!$("decision").open) return;
  const panel = $("decision").querySelector("div");
  panel.textContent = "Recalling the decision from Cognee…";
  try {
    const result = await api("decision");
    if (result) {
      panel.replaceChildren(el("h3", result.question), el("p", result.answer),
        el("small", "Recalled from " + result.dataset));
      return;
    }
  } catch {
    // The checkpoint link still works independently of the local index.
  }
  panel.replaceChildren(
    el("h3", "Why does NIA verify buyer and builder roles?"),
    el("p", "An early match reversed the two roles. NIA now checks who needs help and who can offer it before suggesting a recipient."),
    el("small", "Project summary · development memory unavailable"),
  );
};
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
        button("Mark done", (event) =>
          task(
            event.currentTarget,
            "tasks/" + t.id,
            { state: "done" },
            "PATCH",
          ),
        ),
      );
    $("tasks").append(row);
  }
}
async function task(trigger, path, body, method) {
  if (busy) return;
  setBusy(true);
  try {
    saved = await api(path, body, method);
    renderTasks();
    if (method) {
      for (const item of document.querySelectorAll("[data-task]")) {
        if (path === "tasks/" + item.dataset.task) item.remove();
      }
      if (current && (current.minutes_per_action || !$("results").querySelector("article"))) render(current);
      $("tasks").focus();
    }
    notice(method ? "Task completed." : "Task saved locally. Nothing sent.");
    return true;
  } catch (e) {
    notice(e.message, () => {
      trigger.focus();
      trigger.click();
    });
    return false;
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
function suggestion(c, branches) {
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
  if (c.graph_sources?.length)
    proof.append(el("small", "Also found in graph context · " +
      c.evidence.filter(q => c.graph_sources.includes(q.source_id)).map(q => q.title).join(", ")));
  c.evidence.forEach((q, i) =>
    addQuote(proof, q, current.personal
      ? i === 0 ? "From your conversation" : q.title === "Portfolio" ? "Your project" : "Related conversation"
      : i ? "Capability" : "Buyer need"),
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
    exists ? "Task saved" : "Create task",
    async () => {
      if (await task(create, "tasks", { handle: c.handle })) {
        if (document.activeElement === create) why.focus();
        create.textContent = "Task saved";
        create.disabled = true;
      }
    },
    "blue",
  );
  create.disabled = exists;
  actions.append(why, toggle("Review draft", draft), create);
  panel.append(top, el("p", c.rationale, "reason"), actions, proof, draft);
  $("results").append(panel);
  const row = button(
    "",
    () => {
      if (proof.hidden) why.click();
      why.focus();
      proof.scrollIntoView({ block: "nearest" });
    },
    privateLead ? "row private" : "row",
  );
  panel.dataset.task = row.dataset.task = c.id;
  row.append(
    el("span", c.project || (privateLead ? "Private lead" : "Demo"), "project"),
    el("span", "", "edge"),
    el("span", c.target, "person"),
  );
  row.setAttribute("aria-label", "Show evidence for " + row.firstChild.textContent + " and " + c.target);
  branches.append(row);
}
function clear() {
  $("impact").hidden = true;
  $("impact").replaceChildren();
  $("map").inert = false;
  current = null;
  $("results").replaceChildren();
  $("map").replaceChildren();
  $("trace").hidden = true;
  $("trace").open = false;
  $("trace").lastElementChild.textContent = "";
}
function revealEvidence(article) {
  const why = article.querySelector(".actions button");
  if (why.getAttribute("aria-expanded") !== "true") why.click();
  why.focus();
  article.scrollIntoView({ block: "nearest" });
}
function showImpact(input, data, before, state) {
  const impact = $("impact");
  if (input.kind === "note") {
    if (!data) return;
    const matches = data.opportunities.filter((c) =>
      c.evidence.some((q) => q.source_id === data.receipt.id),
    );
    const count = matches.length;
    const title = data.receipt.state === "duplicate"
      ? "Conversation already saved"
      : count
        ? "This conversation connects to " + count + (count === 1 ? " opportunity" : " opportunities")
        : "Conversation saved";
    impact.append(el("h2", title));
    if (!count) impact.append(el("p", "No supported matches for this conversation yet."));
    if (count && data.receipt.state === "saved") {
      const quotes = matches[0].evidence;
      const learned = quotes.find(q => q.source_id === data.receipt.id);
      impact.append(el("p", "Learned · " + learned.quote));
      for (const q of quotes.filter(q => q.source_id !== data.receipt.id))
        impact.append(el("p", "Remembered · " + q.quote));
      impact.append(el("p", "Suggested · " + matches[0].action));
    }
    const links = $("map").querySelector(".connections");
    for (const card of matches) {
      const selector = '[data-task="' + card.id + '"]';
      const link = links?.querySelector(selector);
      if (link) impact.append(link);
      else impact.append(button(card.action, () =>
        revealEvidence($("results").querySelector("article" + selector)),
      ));
    }
    if (links && !links.childElementCount) links.remove();
  } else {
    const name = input.target.trim();
    const block = state.restrictions.find((r) =>
      r.target.toLowerCase() === name.toLowerCase(),
    );
    if (!data && !block) return;
    impact.append(
      el("h2", name + (block ? " · Follow-ups paused" : " · Follow-ups allowed")),
      el("p", (block
        ? "NIA will exclude this person from new matches."
        : "NIA can consider this person for matches again.") +
        " Original notes preserved." + (block && !block.ready ? " Indexing pending." : "")),
    );
    for (const t of saved) {
      const prior = before.find((old) => old.id === t.id);
      if (!prior || t.state === "done") continue;
      if (prior.state !== t.state)
        impact.append(el("p", (t.state === "paused" ? "Paused · " : "Reopened · ") + t.action));
    }
    for (const card of data?.opportunities || []) {
      if (before.some((t) => t.id === card.id && t.state === "paused")) continue;
      impact.append(el("p", "Available · " + card.action));
    }
  }
  impact.hidden = false;
  impact.scrollIntoView({ block: "nearest" });
}
function render(data) {
  clear();
  current = data;
  const r = data.retrieval;
  const cards = data.opportunities.filter(
    (c) => !saved.some((t) => t.id === c.id && t.state === "done"),
  );
  const needs = new Map();
  for (const card of cards) {
    const need = card.evidence[0];
    const key = JSON.stringify([need.source_id, need.quote]);
    if (!needs.has(key)) {
      const group = el("div", "", "group");
      const branches = el("div", "", "branches");
      const source = el("details", "", "source");
      source.append(el("summary", "Buyer need"), el("p", need.quote));
      group.append(source, branches);
      $("map").append(group);
      needs.set(key, branches);
    }
    suggestion(card, needs.get(key));
  }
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
  myProfile = s.profile;
  $("goal").hidden = !s.contacts || !("profile" in s);
  $("goal-text").textContent = myProfile?.goal || "Set a goal to personalize your opportunities.";
  $("state").className = s.phase === "ready" ? "live" : "";
  $("state").textContent = s.pending
    ? "Indexing pending"
    : s.phase === "ready"
      ? "Network ready"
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
      if (id === conversation && !busy && !current) {
        summit.start(people);
        if (myProfile) await plan();
      }
      return;
    }
    if (!s.count) {
      $("map").append(
        button("Add your first memory", () => openNote(false), "blue"),
      );
    } else {
      const prompts = $("explore").content.cloneNode(true);
      for (const prompt of prompts.querySelectorAll("button")) {
        prompt.onclick = () => {
          if (busy) return;
          $("question").value = prompt.textContent.trim();
          $("ask").requestSubmit();
        };
      }
      $("map").append(
        prompts,
        el("p", "Choose a question to explore your memories.", "muted"),
      );
    }
    const box = el("div", "", "empty");
    box.append(
      el(
        "p",
        s.count
          ? "Ask a question to see who to follow up with and why."
          : "Add your portfolio and a conversation, or load the fictional samples from the terminal.",
      ),
    );
    if (!s.count)
      box.append(el("code", "NIA_SPACE=" + s.space + " python -m nia load"));
    $("results").append(box);
  } catch {
    notice("Could not open local memory.", start);
  }
}
function setBusy(on) {
  busy = on;
  for (const b of [$("plan"), $("edit-goal"), $("add"), $("correct"), $("ask").querySelector("button")])
    b.disabled = on;
  $("results").setAttribute("aria-busy", String(on));
  $("map").setAttribute("aria-busy", String(on));
  for (const b of document.querySelectorAll(
    "#tasks button, article .blue:not(:disabled), .prompts button",
  )) {
    b.setAttribute("aria-disabled", String(on));
  }
}
async function run(path, input) {
  if (busy) return;
  const id = conversation;
  setBusy(true);
  clear();
  const pending = el("div", "", "empty pending");
  pending.append(
    el("h3", "Checking memory"),
    el("p", "Looking for opportunities in your conversations."),
  );
  $("map").append(pending);
  const writing = path === "memories";
  const before = saved;
  let data;
  const started = Date.now();
  window.scrollTo(0, 0);
  summit.waiting(pending);
  notice(writing ? "Saving note…" : "Finding opportunities…");
  const timer = setInterval(async () => {
    try {
      const s = await status();
      if (id === conversation && busy && s.phase === "finding")
        notice(Date.now() - started > 12000 ? "Still checking sources against your goal." : "Finding opportunities…");
    } catch {}
  }, 1500);
  try {
    data = await api(path, input);
    if (id !== conversation) return;
    if (writing) {
      $("note").reset();
      $("question").value = "";
    }
    render(data);
    notice("");
  } catch (e) {
    if (id === conversation) {
      clear();
      if (myProfile && !writing) summit.recover();
      notice(e.message, () => run(path, input));
      if (writing)
        $("results").append(
          button("Edit note", () => openNote(correcting, true)),
        );
    }
  } finally {
    clearInterval(timer);
    try {
      if (id === conversation) {
        const state = await status();
        saved = await api("tasks");
        renderTasks();
        if (writing && id === conversation) showImpact(input, data, before, state);
      }
    } catch {
      if ($("retry").hidden) notice("Could not refresh task status.", start);
    } finally {
      setBusy(false);
      if (id !== conversation) await start();
    }
  }
}
function plan() {
  $("question").value = "";
  return run("discover", {conversation, question: "Which opportunities best advance my goal in the next 30 minutes?"});
}
$("plan").onclick = plan;
$("edit-goal").onclick = () => {
  $("objective").value = myProfile?.goal || "";
  $("background").value = myProfile?.background || "";
  $("profile-error").textContent = "";
  $("settings").showModal();
};
$("close-settings").onclick = () => $("settings").close();
$("preferences").onsubmit = async (event) => {
  event.preventDefault();
  if (busy) return;
  setBusy(true);
  try {
    myProfile = await api("profile", {background: $("background").value, goal: $("objective").value}, "PUT");
    $("goal-text").textContent = myProfile.goal;
    $("settings").close();
  } catch (error) {
    $("profile-error").textContent = error.message;
    return;
  } finally {
    setBusy(false);
  }
  await plan();
};
$("ask").onsubmit = (e) => {
  e.preventDefault();
  run("discover", {
    conversation,
    question:
      $("question").value.trim() || "What should I follow up on?",
  });
};
$("fresh").onclick = () => {
  conversation = crypto.randomUUID();
  $("question").value = "";
  $("note").reset();
  window.scrollTo(0, 0);
  start();
  if (busy) notice("Finishing prior request…");
};
function openNote(correct, keep = false) {
  correcting = correct;
  if (!keep) $("note").reset();
  $("heading").textContent = correct ? "Update relationship" : "Add conversation";
  $("save").textContent = correct ? "Update relationship" : "Save & discover opportunities";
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
