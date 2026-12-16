// Each point is one contact retrieved by Cognee. Only current matches link two people.
const summit = (() => {
  let people = [],
    cards = [],
    facts = [],
    personal = false,
    list = false;
  const colors = [
    "#6c4fc5",
    "#137b74",
    "#2b65cf",
    "#ab5d18",
    "#af447e",
    "#266f8e",
    "#8c6322",
    "#258356",
    "#79479d",
  ];
  const options = (field) => [...new Set(people.map((p) => p[field]))].sort();
  function ask(text) {
    if (busy) return;
    $("question").value = text;
    $("ask").requestSubmit();
  }
  function person(p) {
    const dialog = $("profile");
    const name = el("h2", p.name);
    name.id = "person-name";
    const top = el("div", "", "profile-head");
    top.append(
      name,
      button("Close", () => dialog.close()),
    );
    dialog.replaceChildren(
      top,
      el("p", p.role + " · " + p.company + " · " + p.city, "muted"),
      el("small", p.sector + " · " + p.day + " · " + p.source_id),
      el("blockquote", p.note),
    );
    if (p.paused)
      dialog.append(
        el(
          "p",
          "Follow-ups paused. This person is excluded from new recommendations.",
          "warning",
        ),
      );
    else if (p.commitment)
      dialog.append(
        el("strong", "Promise · " + due(p.due_at)),
        el("p", p.commitment),
      );
    const actions = el("div", "", "actions");
    actions.append(
      button("Update relationship", () => {
        dialog.close();
        openNote(true);
        $("target").value = p.name;
        $("body").focus();
      }),
    );
    if (!p.paused)
      actions.append(
        button(
          myProfile ? "Explore opportunity" : "Find a match",
          () => {
            dialog.close();
            ask(myProfile ? "How could " + p.name + " help advance my goal?" :
              "Who should I connect " +
                p.name +
                " with? Consider only connections involving " +
                p.name +
                ".",
            );
          },
          "blue",
        ),
      );
    dialog.append(actions);
    dialog.showModal();
  }

  function draw() {
    const query = $("lookup").value.trim().toLowerCase();
    const selected = people.filter((p) => {
      const scope = $("scope").value;
      return (
        (!$("role").value || p.role === $("role").value) &&
        (!$("sector").value || p.sector === $("sector").value) &&
        (!scope ||
          (scope === "due" && p.due_at) ||
          (scope === "promise" && p.commitment) ||
          (scope === "paused" && p.paused)) &&
        [p.name, p.company, p.city, p.sector, p.role, p.note]
          .join(" ")
          .toLowerCase()
          .includes(query)
      );
    });
    $("total").textContent =
      selected.length + " of " + people.length + " people";
    const plot = $("plot");
    plot.replaceChildren();
    const sectors = options("sector");
    // shortcut: the event map has nine positions. Use the directory for larger sector sets.
    const table =
      sectors.length > 9 ||
      list ||
      query ||
      $("scope").value ||
      $("role").value ||
      $("sector").value;
    $("view").hidden = sectors.length > 9;
    $("view").textContent = table ? "Map view" : "List view";
    plot.classList.toggle("roster", Boolean(table));
    if (!selected.length) {
      plot.append(el("p", "No contacts match these filters.", "muted"));
      return;
    }
    if (table) {
      for (const p of selected) {
        const item = button("", () => person(p), "contact-item");
        const initials = el(
          "span",
          p.name
            .split(" ")
            .map((part) => part[0])
            .join(""),
          "initials",
        );
        initials.style.color =
          colors[sectors.indexOf(p.sector) % colors.length];
        const info = el("span", p.name);
        info.append(el("small", p.role + " · " + p.company + " · " + p.city));
        item.append(
          initials,
          info,
          el(
            "small",
            p.paused
              ? "Paused"
              : p.due_at
                ? due(p.due_at)
                : p.commitment
                  ? "Promise"
                  : p.sector,
          ),
        );
        plot.append(item);
      }
      return;
    }
    const ns = "http://www.w3.org/2000/svg";
    const vector = (type, attrs, parent) => {
      const node = document.createElementNS(ns, type);
      for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
      parent.append(node);
      return node;
    };
    const graph = vector(
      "svg",
      {
        viewBox: "0 0 670 336",
        "aria-label":
          "Conference contacts by industry. Select a dot to inspect the conversation.",
      },
      plot,
    );
    const edges = vector("g", {}, graph),
      groups = vector("g", {}, graph);
    const coords = new Map();
    const active = new Set([
      ...cards.flatMap((c) => c.evidence.map((e) => e.source_id)),
      ...facts.map((f) => f.source_id),
    ]);
    const legend = cards.length
      ? "Select “Why this?” for evidence or a person for their notes."
      : "Select a person or industry · Ring = promise · Slash = paused";
    const hint = el("p", legend, "map-hint");
    graph.onpointerleave = () => {
      hint.textContent = legend;
    };
    const hub = [335, 165];
    const anchors = [
      [81, 51],
      [250, 45],
      [420, 45],
      [589, 45],
      [145, 155],
      [515, 158],
      [100, 263],
      [335, 270],
      [570, 263],
    ];
    function control(node, desc, click) {
      node.setAttribute("role", "button");
      node.setAttribute("tabindex", "0");
      node.setAttribute("aria-label", desc);
      node.addEventListener("click", click);
      node.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          click();
        }
      });
      for (const event of ["focus", "pointerenter"])
        node.addEventListener(event, () => {
          hint.textContent = desc;
        });
    }
    for (const [index, sector] of sectors.entries()) {
      const [x, y] = anchors[index];
      const color = colors[index % colors.length];
      const members = selected.filter((p) => p.sector === sector);
      vector(
        "path",
        {
          d: "M335 165 L" + x + " " + y,
          stroke: color,
          opacity: 0.26,
          "stroke-width": 1.5,
        },
        edges,
      );
      const cluster = vector("g", {}, groups);
      const label = vector(
        "text",
        { x, y: y + 59, fill: color, "text-anchor": "middle" },
        cluster,
      );
      label.textContent = sector + " · " + members.length;
      control(label, "Browse " + sector, () => {
        $("sector").value = sector;
        draw();
      });
      for (const [ix, p] of members.entries()) {
        const angle = ix * 2.39996 + index;
        const r = 12 * Math.sqrt(ix);
        const cx = x + Math.cos(angle) * r * 1.38,
          cy = y + Math.sin(angle) * r * 0.87;
        coords.set(p.source_id, [cx, cy]);
        const selectedPoint = active.has(p.source_id);
        const point = vector(
          "g",
          { transform: "translate(" + cx + " " + cy + ")" },
          cluster,
        );
        control(
          point,
          p.name +
            " · " +
            p.role +
            " at " +
            p.company +
            (p.paused ? " · paused" : ""),
          () => person(p),
        );
        if (p.commitment || selectedPoint)
          vector(
            "circle",
            {
              r: 10,
              stroke: color,
              "stroke-width": selectedPoint ? 3 : 1.4,
              fill: "white",
            },
            point,
          );
        vector(
          "circle",
          {
            r: selectedPoint ? 7.6 : 6.7,
            fill: p.paused ? "white" : color,
            stroke: p.paused ? "#6b7280" : "white",
            "stroke-width": 1.4,
          },
          point,
        );
        if (p.paused)
          vector(
            "path",
            { d: "M-4 4L4 -4", stroke: "#6b7280", "stroke-width": 2 },
            point,
          );
        vector("circle", { r: 10, fill: "transparent" }, point);
        if (active.size && !selectedPoint) point.setAttribute("opacity", ".4");
      }
    }
    const external = cards.filter((c) => !coords.has(c.evidence[0].source_id));
    if (personal && external.length) {
      vector("rect", {
        x: 302, y: 6, width: 66, height: 30, rx: 15,
        fill: "#edf3ff", stroke: "#2853dd",
      }, groups);
      vector("text", {
        x: 335, y: 26, "text-anchor": "middle", fill: "#2141bb",
      }, groups).textContent = external.length === 1
        ? external[0].target.split(" ").map((w) => w[0]).slice(0, 2).join("")
        : "Notes";
    }
    for (const c of cards) {
      const a = coords.get(c.evidence[0].source_id) || (personal ? [335, 21] : hub);
      const b = personal ? hub : coords.get(c.evidence[1].source_id) || hub;
      if (a === b) continue;
      const bend = [
        (a[0] + b[0]) / 2 + (b[1] - a[1]) * 0.5,
        (a[1] + b[1]) / 2 - (b[0] - a[0]) * 0.5,
      ];
      const controlPoint =
        Math.hypot(a[0] - b[0], a[1] - b[1]) < 110 ? bend : hub;
      vector(
        "path",
        {
          d:
            "M" +
            a.join(" ") +
            " Q" +
            controlPoint.join(" ") +
            " " +
            b.join(" "),
          class: "match-line",
          stroke: "#2853dd",
          "stroke-width": 3,
          "stroke-linecap": "round",
        },
        edges,
      );
    }
    vector(
      "circle",
      {
        cx: 335,
        cy: 165,
        r: 42,
        fill: "#234cdf",
        stroke: "#d3dffd",
        "stroke-width": 7,
      },
      graph,
    );
    vector(
      "text",
      {
        x: 335,
        y: 165,
        fill: "white",
        "text-anchor": "middle",
        class: "hub-count",
      },
      graph,
    ).textContent = "You";
    vector(
      "text",
      { x: 335, y: 183, fill: "white", "text-anchor": "middle" },
      graph,
    ).textContent = people.length + " people";
    plot.append(hint);
  }
  function reset() {
    for (const id of ["lookup", "sector", "scope", "role"]) $(id).value = "";
    list = false;
    draw();
  }
  function map() {
    $("map").replaceChildren($("conference").content.cloneNode(true));
    for (const field of ["sector", "role"]) {
      for (const v of options(field)) $(field).add(new Option(v, v));
    }
    for (const id of ["sector", "role", "scope", "lookup"])
      $(id).oninput = draw;
    $("view").onclick = () => {
      if ($("plot").classList.contains("roster")) reset();
      else {
        list = true;
        draw();
      }
    };
    $("reset").onclick = reset;
    draw();
  }
  function directory(rows) {
    people = rows.sort((a, b) => a.name.localeCompare(b.name));
    list = false;
    document.body.classList.add("conference");
    document.querySelector(".workspace").textContent =
      "Conference · " + new Set(rows.map((p) => p.day)).size + " days";
    $("question").placeholder =
      "Ask your network…";
    map();
    if (myProfile) commitments($("promises"));
  }
  function commitments(results) {
    results.replaceChildren();
    const promises = people.filter((p) => p.commitment && !p.paused);
    const dated = promises.filter((p) => p.due_at)
      .sort((a, b) => Date.parse(a.due_at) - Date.parse(b.due_at));
    const priorities = dated.filter((p) => !saved.some((t) =>
      t.target === p.name && t.due_at === p.due_at && t.state !== "open",
    )).slice(0, 3);
    const line = el("div", "", "profile-head");
    line.append(
      el("strong", promises.length + " promises · " + dated.length + " deadlines"),
      button("All promises", () => {
        reset();
        $("scope").value = "promise";
        draw();
        $("plot").scrollIntoView({ block: "nearest" });
      }, "text-action"),
    );
    results.append(line);
    if (!priorities.length) results.append(el("p", "No upcoming commitments with a date.", "muted"));
    for (const p of priorities) {
      const entry = button("", () => person(p), "deadline");
      const promise = p.commitment.replace(/ by [A-Za-z]+ \d{1,2}, \d{4} at \d{1,2}(:\d\d)? [AP]M (Pacific|PT|PST|PDT)\.?$/, ".");
      entry.append(el("strong", p.name), el("small", due(p.due_at)), el("span", promise));
      results.append(entry);
    }
  }
  function start(rows) {
    if (!rows.length) throw Error("Conference directory unavailable");
    cards = [];
    facts = [];
    personal = Boolean(myProfile);
    directory(rows);
    if (myProfile) return;
    const results = $("results");
    const promises = people.filter((p) => p.commitment && !p.paused);
    const dated = promises.filter((p) => p.due_at)
      .sort((a, b) => Date.parse(a.due_at) - Date.parse(b.due_at));
    const intro = el("div", "", "brief");
    const counts = el("div", "", "counts");
    for (const [value, label] of [
      [people.length, "People"], [promises.length, "Promises"], [dated.length, "Deadlines"],
    ]) {
      const stat = el("span");
      stat.append(el("strong", String(value)), label);
      counts.append(stat);
    }
    intro.append(
      counts,
      button("Plan my next 30 minutes →", () =>
        ask("I have 30 minutes today. Who should I follow up with first, and why?"),
        "blue",
      ),
    );
    results.replaceChildren(intro);
    const upcoming = el("div");
    commitments(upcoming);
    results.append(upcoming);
    const examples = el("div", "", "quick-asks");
    for (const question of [
      "Which investors are interested in healthcare AI?",
      "Who should meet each other?",
      "What did I promise to do?",
    ]) {
      examples.append(button(question, () => ask(question)));
    }
    results.append(examples);
  }
  function results(data, shown) {
    personal = data.personal;
    cards = shown;
    facts = data.facts;
    directory(data.directory);
    const r = data.retrieval;
    const summary = el("div", "", "plan-summary");
    summary.append(
      el(
        "strong",
        cards.length
          ? cards.length +
              (cards.length === 1 ? " action" : " actions") +
              " · about " +
              cards.length * data.minutes_per_action +
              " min"
          : facts.length +
              (facts.length === 1 ? " cited passage" : " cited passages"),
      ),
      el(
        "small",
        r.contacts +
          " contacts retrieved · " +
          r.model_sources +
          " sources reviewed" + (r.model ? " · " + r.model : ""),
      ),
    );
    if (!cards.length && facts.length)
      $("results").querySelector(".empty")?.remove();
    $("results").prepend(summary);
    const articles = $("results").querySelectorAll("article");
    cards.forEach((card, i) => {
      const panel = articles[i];
      panel.dataset.task = card.id;
      const rank = el(
        "small",
        i +
          1 +
          " of " +
          cards.length +
          " · " +
          (personal ? (card.kind === "customer" ? "Potential customer" : card.kind.charAt(0).toUpperCase() + card.kind.slice(1)) : card.due_at
            ? "Dated promise"
            : card.commitment
              ? "Open promise"
              : "Possible connection") +
          " · " +
          data.minutes_per_action +
          " min",
        "rank",
      );
      panel.prepend(rank);
      if (card.commitment)
        panel
          .querySelector(".reason")
          .after(el("p", card.commitment, "commitment"));
      if (card.participants.length > 1) {
        const link = el("div", "", "participants");
        for (const name of card.participants) {
          const contact = people.find((p) => p.name === name);
          link.append(
            contact ? button(name, () => person(contact)) : el("span", name),
          );
        }
        panel.querySelector(".top").after(link);
      }
    });
    const labels = $("results").querySelectorAll(":scope > details small");
    facts.forEach((fact, i) => {
      const contact = people.find((p) => p.source_id === fact.source_id);
      if (contact && labels[i]) {
        const label = labels[i];
        label.replaceChildren(
          button(contact.name + " ↗", () => person(contact), "text-action"),
          " · " +
            contact.role +
            " · " +
            contact.company +
            " · " +
            fact.source_id,
        );
      }
    });
    if (cards.length) {
      const links = el("div", "", "connections");
      for (const [idx, card] of cards.entries()) {
        const link = button(
          idx +
            1 +
            ". " +
            card.participants.join(" ↔ ") +
            (card.project ? " ↔ " + card.project : ""),
          () => revealEvidence(articles[idx]),
        );
        link.dataset.task = card.id;
        links.append(link);
      }
      $("map").prepend(links);
    }
    if (!myProfile && !data.receipt && matchMedia("(max-width:990px)").matches)
      summary.scrollIntoView({ block: "start" });
  }
  function waiting(panel) {
    if (!people.length) return;
    cards = [];
    facts = [];
    list = false;
    $("results").replaceChildren(panel);
    map();
    $("map").inert = true;
  }
  function recover() {
    if (people.length) start(people);
  }
  return { start, results, waiting, recover };
})();
