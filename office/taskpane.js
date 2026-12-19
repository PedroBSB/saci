/* SACI task pane for Word, Excel and PowerPoint (Office.js). Plain JavaScript, no build step.
 * Works in two modes:
 * 1. Local (`saci plugins serve` on https://localhost:8766): same origin, access token injected into the page.
 * 2. Hosted (Microsoft Marketplace / static HTTPS host): connects to the user's local SACI server
 *    (default https://localhost:8766) or a configured HTTPS SACI endpoint using the token from `saci plugins token`. */
/* global Office, Word, Excel, PowerPoint */
"use strict";

(function () {
  const $ = (id) => document.getElementById(id);
  const DEFAULT_SERVER = "https://localhost:8766";
  const STORAGE_KEY = "saci.office.connection.v1";
  const metaToken = document.querySelector('meta[name="saci-token"]');
  const injectedToken = metaToken ? String(metaToken.content || "").trim() : "";
  const hosted = !injectedToken;
  let conn = { url: "", token: injectedToken };
  let app = null; // "word" | "excel" | "powerpoint"
  let last = null; // {response, scope, source}
  let controller = null;

  function loadConnection() {
    if (!hosted) return { url: "", token: injectedToken };
    const fallback = { url: DEFAULT_SERVER, token: "" };
    try {
      if (typeof localStorage === "undefined") return fallback;
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return fallback;
      const parsed = JSON.parse(raw);
      return {
        url: typeof parsed.url === "string" && parsed.url.trim() ? normalizeServerUrl(parsed.url) : DEFAULT_SERVER,
        token: typeof parsed.token === "string" ? parsed.token.trim() : "",
      };
    } catch (_) {
      return fallback;
    }
  }

  function saveConnection(next) {
    conn = next;
    try {
      if (typeof localStorage !== "undefined") {
        localStorage.setItem(STORAGE_KEY, JSON.stringify({ url: conn.url, token: conn.token }));
      }
    } catch (_) { /* storage blocked in private/sandboxed frame */ }
  }

  function normalizeServerUrl(raw) {
    const trimmed = String(raw || "").trim().replace(/\/+$/, "");
    if (!trimmed) throw new Error("Enter a SACI server URL (for example https://localhost:8766).");
    let parsed;
    try {
      parsed = new URL(trimmed);
    } catch (_) {
      throw new Error("Enter a valid URL (for example https://localhost:8766).");
    }
    if (parsed.username || parsed.password) {
      throw new Error("Do not include credentials in the server URL.");
    }
    const isLoopback = parsed.hostname === "localhost" || parsed.hostname === "127.0.0.1" || parsed.hostname === "[::1]";
    if (parsed.protocol !== "https:" && !(parsed.protocol === "http:" && isLoopback)) {
      throw new Error("Use https:// for remote servers (or https://localhost:8766 / http://127.0.0.1:8765 locally).");
    }
    const basePath = parsed.pathname && parsed.pathname !== "/" ? parsed.pathname.replace(/\/+$/, "") : "";
    return parsed.origin + basePath;
  }

  function isLocalServer(url) {
    if (!url) return true;
    try {
      const host = new URL(url).hostname;
      return host === "localhost" || host === "127.0.0.1" || host === "[::1]";
    } catch (_) {
      return true;
    }
  }

  function updatePrivacyNote() {
    const el = $("privacy-note");
    if (!el) return;
    el.textContent = isLocalServer(conn.url)
      ? "Runs on this computer. Nothing is sent to a cloud."
      : "Connected to your configured SACI server.";
  }

  const ACTIONS = {
    word: [
      ["Summarise", "Summarise this text in a few sentences.", "text", "after"],
      ["More formal", "Rewrite this text in a more formal tone. Keep its meaning.", "text", "replace"],
      ["Fix grammar", "Correct the spelling and grammar of this text. Change nothing else.", "text", "replace"],
      ["Shorter", "Rewrite this text shorter and clearer.", "text", "replace"],
      ["Bullet points", "Turn this text into short bullet points.", "text", "after"],
      ["Continue", "Continue this text with one more paragraph in the same style.", "text", "after"],
    ],
    excel: [
      ["Formula", "Make a formula: ", "formula", null],
      ["Explain data", "Explain what these cells contain and point out anything unusual.", "text", null],
      ["Summary table", "Make a summary table of these cells (totals or counts per group).", "table", null],
      ["Clean up", "Clean up these cells: fix inconsistent spelling, case and formats. Keep the same rows and columns.", "table", null],
    ],
    powerpoint: [
      ["New slides", "Create 5 slides about: ", "slides", null],
      ["Summarise", "Summarise this in a few sentences.", "text", null],
      ["Rewrite", "Rewrite this text clearer and more concise.", "text", "replace"],
      ["Slides from text", "Turn this text into slides.", "slides", null],
    ],
  };

  function note(text, bad) {
    $("note").textContent = text || "";
    $("note").classList.toggle("bad", Boolean(bad));
  }

  async function api(path, body, signal) {
    if (hosted && !conn.token) {
      throw new Error("Paste your SACI access token under Connection first (run `saci plugins token`).");
    }
    const target = hosted ? conn.url + path : path;
    let res;
    try {
      res = await fetch(target, {
        method: body ? "POST" : "GET",
        headers: Object.assign({ "X-SACI-Token": conn.token }, body ? { "Content-Type": "application/json" } : {}),
        body: body ? JSON.stringify(body) : undefined,
        cache: "no-store",
        signal,
      });
    } catch (e) {
      if (e && e.name === "AbortError") throw e;
      if (hosted) {
        const hint = isLocalServer(conn.url)
          ? `Could not reach SACI at ${conn.url}. Start \`saci plugins serve\` and make sure the local certificate is trusted.`
          : `Could not reach SACI at ${conn.url}. Check the server URL and network connection.`;
        throw new Error(hint);
      }
      throw e;
    }
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `SACI answered ${res.status}`);
    return data;
  }

  // ---- reading the document ------------------------------------------------------------------------------------

  async function read(scope) {
    if (app === "word") {
      return Word.run(async (ctx) => {
        const r = scope === "document" ? ctx.document.body : ctx.document.getSelection();
        r.load("text");
        await ctx.sync();
        return { text: r.text, location: scope };
      });
    }
    if (app === "excel") {
      return Excel.run(async (ctx) => {
        const r = scope === "document"
          ? ctx.workbook.worksheets.getActiveWorksheet().getUsedRange(true)
          : ctx.workbook.getSelectedRange();
        r.load(["address", "rowCount", "columnCount"]);
        await ctx.sync();
        if (r.rowCount * r.columnCount > 50000) {
          throw new Error("Select up to 50,000 cells. No partial rows were sent.");
        }
        r.load(["address", "text"]);
        await ctx.sync();
        return { text: r.text.map((row) => row.join("\t")).join("\n"), location: r.address };
      });
    }
    // PowerPoint: the selected text; else the text of the selected slides / of every slide
    if (scope === "selection") {
      const selected = Office.context.requirements.isSetSupported("PowerPointApi", "1.5")
        ? await PowerPoint.run(async (ctx) => {
            const range = ctx.presentation.getSelectedTextRangeOrNullObject();
            range.load("text");
            await ctx.sync();
            return range.isNullObject ? "" : range.text;
          })
        : await new Promise((resolve) =>
            Office.context.document.getSelectedDataAsync(Office.CoercionType.Text, (r) =>
              resolve(r.status === Office.AsyncResultStatus.Succeeded ? String(r.value || "") : "")));
      if (selected.trim()) return { text: selected, location: "selected text" };
    }
    if (!Office.context.requirements.isSetSupported("PowerPointApi", "1.4")) {
      throw new Error("Select some text first (this PowerPoint cannot read whole slides).");
    }
    return PowerPoint.run(async (ctx) => {
      const useSelected = scope === "selection";
      if (useSelected && !Office.context.requirements.isSetSupported("PowerPointApi", "1.5")) {
        throw new Error("Select text or choose the whole presentation. Reading selected slides requires PowerPointApi 1.5.");
      }
      const slides = useSelected ? ctx.presentation.getSelectedSlides() : ctx.presentation.slides;
      slides.load("items");
      await ctx.sync();
      const parts = [];
      for (let i = 0; i < slides.items.length; i++) {
        const shapes = slides.items[i].shapes;
        shapes.load("items/type,items/name");
        await ctx.sync();
        const texts = [];
        for (const shape of shapes.items) {
          if (!["GeometricShape", "TextBox", "Placeholder"].includes(shape.type)) continue;
          const range = shape.textFrame.textRange;
          range.load("text");
          texts.push(range);
        }
        try { await ctx.sync(); } catch (_) { /* a shape without text */ }
        parts.push(`Slide ${i + 1}:\n` + texts.map((t) => { try { return t.text; } catch (_) { return ""; } }).filter(Boolean).join("\n"));
      }
      return { text: parts.join("\n\n"), location: useSelected ? "selected slides" : "all slides" };
    });
  }

  // ---- writing results -------------------------------------------------------------------------------------------

  const lines = (text) => text.split(/\r?\n/);

  async function wordInsert(text, mode) {
    if (!text.trim()) throw new Error("Enter some text to insert.");
    await Word.run(async (ctx) => {
      const whole = last.scope === "document";
      const target = whole ? ctx.document.body : ctx.document.getSelection();
      if (mode === "replace") {
        target.load("text");
        await ctx.sync();
        if (target.text !== last.source) throw new Error("The text changed. Select the original text or ask again.");
        target.insertText(text, "Replace");
      } else if (whole) {
        for (const line of lines(text)) target.insertParagraph(line, "End");
      } else {
        let at = target;
        for (const line of lines(text)) at = at.insertParagraph(line, "After");
      }
      await ctx.sync();
    });
  }

  async function excelWrite(values, where) {
    if (!values || !values.length) throw new Error("Nothing to write.");
    await Excel.run(async (ctx) => {
      let anchor;
      if (where === "sheet") {
        const sheet = ctx.workbook.worksheets.add();
        sheet.activate();
        anchor = sheet.getRange("A1");
      } else {
        anchor = ctx.workbook.getSelectedRange().getCell(0, 0);
      }
      const width = Math.max(...values.map((r) => r.length));
      // The Formula button is the only action that should evaluate a formula.
      const literal = (s) => /^[=+-]/.test(s) && !/^[+-]\d+(?:\.\d+)?$/.test(s) ? "'" + s : s;
      const rows = values.map((r) => r.map(literal).concat(Array(width - r.length).fill("")));
      const range = anchor.getResizedRange(rows.length - 1, width - 1);
      range.values = rows;
      range.select();
      await ctx.sync();
    });
  }

  async function excelFormula(formula) {
    if (!/^=\S[^\r\n]*$/.test(formula)) throw new Error("Enter one formula starting with =.");
    await Excel.run(async (ctx) => {
      const cell = ctx.workbook.getSelectedRange().getCell(0, 0);
      cell.load("address");
      await ctx.sync();
      const destination = cell.address.split("!").pop().replace(/\$/g, "").toUpperCase();
      const arithmetic = /^=([A-Z]{1,3}\d+)\s*[-+*/]\s*([A-Z]{1,3}\d+)$/.exec(formula.replace(/\$/g, "").toUpperCase());
      if (arithmetic && arithmetic.slice(1).includes(destination)) {
        throw new Error("Select a different cell for the result. This cell is an input to the formula.");
      }
      cell.formulas = [[formula]];
      await ctx.sync();
    });
  }

  async function setSelected(text, after = false) {
    if (!text.trim()) throw new Error("Enter some text to insert.");
    if (last.location !== "selected text") throw new Error("Select text on the slide and ask again.");
    const result = after ? last.source + "\n" + text : text;
    const changed = "The text changed. Select the original text or ask again.";
    if (Office.context.requirements.isSetSupported("PowerPointApi", "1.5")) {
      return PowerPoint.run(async (ctx) => {
        const range = ctx.presentation.getSelectedTextRangeOrNullObject();
        range.load("text");
        await ctx.sync();
        if (range.isNullObject || range.text !== last.source) throw new Error(changed);
        range.text = result;
        await ctx.sync();
      });
    }
    const selected = await read("selection");
    if (selected.location !== last.location || selected.text !== last.source) throw new Error(changed);
    return new Promise((resolve, reject) =>
      Office.context.document.setSelectedDataAsync(result, { coercionType: Office.CoercionType.Text }, (r) =>
        r.status === Office.AsyncResultStatus.Succeeded ? resolve() : reject(new Error(r.error.message))));
  }

  async function addSlides(slides) {
    if (!slides.length || slides.some((s) => !s.title.trim())) throw new Error("Start each slide with # and a title.");
    if (!Office.context.requirements.isSetSupported("PowerPointApi", "1.4")) {
      throw new Error("This PowerPoint cannot add slides from an add-in (PowerPointApi 1.4 needed). Copy the text instead.");
    }
    await PowerPoint.run(async (ctx) => {
      const master = ctx.presentation.slideMasters.getItemAt(0);
      master.load("id");
      const layouts = master.layouts;
      layouts.load("items/name,items/id");
      await ctx.sync();
      const layout = layouts.items.find((l) => /title and content|title, content|title and body/i.test(l.name)) || layouts.items[1] || layouts.items[0];
      for (const slide of slides) {
        ctx.presentation.slides.add(layout ? { slideMasterId: master.id, layoutId: layout.id } : {});
        await ctx.sync();
        const all = ctx.presentation.slides;
        all.load("items");
        await ctx.sync();
        const added = all.items[all.items.length - 1];
        added.shapes.load("items/type,items/name");
        await ctx.sync();
        const boxes = added.shapes.items.filter((s) => ["Placeholder", "TextBox", "GeometricShape"].includes(s.type));
        const title = boxes[0] || added.shapes.addTextBox("", { left: 40, top: 30, width: 640, height: 60 });
        const body = boxes[1] || added.shapes.addTextBox("", { left: 40, top: 110, width: 640, height: 360 });
        title.textFrame.textRange.text = slide.title;
        body.textFrame.textRange.text = slide.bullets.join("\n");
        await ctx.sync();
      }
    });
  }

  // ---- UI --------------------------------------------------------------------------------------------------------

  function showResult(response) {
    $("result").hidden = false;
    var next = $("follow");
    var suggestion = response.follow_up;
    next.hidden = !suggestion;
    next.textContent = suggestion ? "Next · " + suggestion : "";
    next.onclick = function () {
      if (!suggestion || $("ask").disabled) return;
      $("prompt").value = suggestion + "\n\nPrevious result\n" + $("answer").value;
      $("output").value = "text";
      $("prompt").focus();
    };
    const output = last.output;
    const preview = $("preview");
    preview.replaceChildren();
    let text = response.answer || "";
    if (output === "formula" && response.formula) text = response.formula;
    if (output === "table" && response.table) {
      text = response.table.map((r) => r.join("\t")).join("\n");
      const table = document.createElement("table");
      for (const row of response.table.slice(0, 30)) {
        const tr = table.insertRow();
        for (const cell of row) tr.insertCell().textContent = cell;
      }
      preview.append(table);
    }
    if (output === "slides" && response.slides && response.slides.length) {
      text = response.slides.map((s) => `# ${s.title}\n` + s.bullets.map((b) => `- ${b}`).join("\n")).join("\n\n");
      for (const s of response.slides) {
        const div = document.createElement("div");
        div.className = "slide";
        const b = document.createElement("b");
        b.textContent = s.title;
        div.append(b, ...s.bullets.map((x) => Object.assign(document.createElement("div"), { textContent: "• " + x })));
        preview.append(div);
      }
    }
    $("answer").value = text;
    const buttons = $("inserts");
    buttons.replaceChildren();
    const add = (label, fn, primary) => {
      const b = document.createElement("button");
      b.type = "button";
      b.textContent = label;
      if (primary) b.className = "primary";
      b.onclick = () => run(fn, label);
      buttons.append(b);
    };
    const current = () => $("answer").value;
    if (app === "word") {
      add(last.scope === "document" ? "Replace document" : "Replace selection", () => wordInsert(current(), "replace"), last.mode === "replace");
      add("Insert after", () => wordInsert(current(), "after"), last.mode !== "replace");
    } else if (app === "excel") {
      const table = () => parseTable(current());
      if (output === "formula") add("Insert formula in selected cell", () => excelFormula(current().trim()), true);
      add("Write at selected cell", () => excelWrite(table(), "cell"), output !== "formula");
      add("Write to a new sheet", () => excelWrite(table(), "sheet"));
    } else {
      if (output === "slides") add("Add as slides", () => addSlides(parseSlides(current())), true);
      if (last.location === "selected text") {
        add("Replace selection", () => setSelected(current()), output !== "slides" && last.mode === "replace");
        add("Insert after selection", () => setSelected(current(), true));
      }
    }
    add("Copy", () => navigator.clipboard.writeText(current()));
  }

  // the answer box can be edited: tables and slides are read back from it
  function parseTable(text) {
    if (!text.trim()) return [];
    const rows = lines(text).filter((l) => l.includes("\t") || (l.trim() && !/^[\s|:-]+$/.test(l)));
    return rows.map((l) => (l.includes("\t") ? l.split("\t") : l.includes("|") ? l.replace(/^\s*\||\|\s*$/g, "").split("|").map((c) => c.trim()) : [l]));
  }
  function parseSlides(text) {
    const slides = [];
    for (const line of lines(text)) {
      const l = line.trim();
      if (!l) continue;
      if (l.startsWith("#")) slides.push({ title: l.replace(/^#+\s*/, ""), bullets: [] });
      else if (slides.length) slides[slides.length - 1].bullets.push(l.replace(/^[-*•]\s*/, ""));
    }
    return slides;
  }

  async function run(fn, label) {
    try {
      await fn();
      note(`${label}: done.`);
    } catch (e) {
      note(`${label}: ${e.message}`, true);
    }
  }

  async function ask(task, output, mode) {
    if ($("ask").disabled) return;
    task = task.trim();
    if (!task) { note("Write a request first.", true); return; }
    const scope = $("scope").value;
    $("ask").disabled = true;
    $("result").hidden = true;
    let content;
    try {
      content = await read(scope);
    } catch (e) {
      note(`Could not read the ${scope}: ${e.message}`, true);
      $("ask").disabled = false;
      return;
    }
    if (!content.text.trim() && output !== "slides" && output !== "formula") {
      note(scope === "selection" ? "Nothing selected: the request is sent without document text." : "The document is empty.");
    }
    controller = new AbortController();
    $("stop").hidden = false;
    const started = Date.now();
    const tick = setInterval(() => note(`SACI is working… ${Math.round((Date.now() - started) / 1000)} s`), 1000);
    note("SACI is working…");
    try {
      const response = await api("/api/plugin", { task, text: content.text, output, app, location: content.location }, controller.signal);
      last = { scope, output, mode, source: content.text, location: content.location };
      showResult(response);
      note(response.long_document ? "Long document: SACI read it into its memory first." : "");
    } catch (e) {
      note(e.name === "AbortError" ? "Stopped." : e.message, true);
    } finally {
      clearInterval(tick);
      $("ask").disabled = false;
      $("stop").hidden = true;
    }
  }

  function checkStatus(clearNote) {
    const status = $("status");
    const settings = $("settings");
    status.textContent = "connecting…";
    status.className = "status";
    return api("/api/plugin/status").then(
      (s) => {
        status.textContent = `ready · ${s.model}`;
        status.className = "status ok";
        if (hosted && settings) settings.open = false;
        if (clearNote) note("");
      },
      (e) => {
        status.textContent = "not connected";
        status.className = "status bad";
        if (hosted && settings) settings.open = true;
        note(e.message, true);
      });
  }

  function setupConnection() {
    conn = loadConnection();
    updatePrivacyNote();
    const settings = $("settings");
    if (!hosted || !settings) return;
    settings.hidden = false;
    const urlInput = $("server-url");
    const tokenInput = $("token");
    const saveBtn = $("save");
    const resetBtn = $("reset");
    if (urlInput) urlInput.value = conn.url;
    if (tokenInput) tokenInput.value = conn.token;
    if (saveBtn) {
      saveBtn.onclick = () => {
        try {
          const url = normalizeServerUrl(urlInput ? urlInput.value : DEFAULT_SERVER);
          const tok = tokenInput ? tokenInput.value.trim() : "";
          if (!tok) throw new Error("Paste the access token printed by `saci plugins token`.");
          saveConnection({ url, token: tok });
          if (urlInput) urlInput.value = url;
          updatePrivacyNote();
          return checkStatus(true);
        } catch (e) {
          note(e.message, true);
        }
      };
    }
    if (resetBtn) {
      resetBtn.onclick = () => {
        saveConnection({ url: DEFAULT_SERVER, token: "" });
        if (urlInput) urlInput.value = DEFAULT_SERVER;
        if (tokenInput) tokenInput.value = "";
        updatePrivacyNote();
        settings.open = true;
        const status = $("status");
        status.textContent = "setup needed";
        status.className = "status";
        note("Connection reset. Run `saci plugins serve` and paste the token from `saci plugins token`.");
      };
    }
  }

  function setup() {
    setupConnection();
    if (hosted && !conn.token) {
      const status = $("status");
      const settings = $("settings");
      status.textContent = "setup needed";
      status.className = "status";
      if (settings) settings.open = true;
      note("Start `saci plugins serve` on this computer, then paste your token under Connection.");
    } else {
      checkStatus();
    }
    const output = $("output");
    const allowed = { word: ["text"], excel: ["text", "formula", "table"], powerpoint: ["text", "slides"] }[app];
    for (const o of [...output.options]) if (!allowed.includes(o.value)) o.remove();
    if (app === "excel") $("prompt").placeholder = "Ask SACI… e.g. a formula for the total of column C";
    if (app === "powerpoint") $("prompt").placeholder = "Ask SACI… e.g. 5 slides about our quarterly results";
    const box = $("actions");
    for (const [label, task, out, mode] of ACTIONS[app]) {
      const b = document.createElement("button");
      b.type = "button";
      b.textContent = label;
      b.onclick = () => {
        if ($("ask").disabled) return;
        output.value = out;
        // "Make a formula: " / "Create 5 slides about: " need the user's words
        if (task.endsWith(": ")) {
          const words = $("prompt").value.trim();
          if (!words) { $("prompt").value = task; $("prompt").focus(); output.value = out; return; }
          return ask(words.startsWith(task) ? words : task + words, out, mode);
        }
        return ask(task, out, mode);
      };
      box.append(b);
    }
    $("ask").onclick = () => ask($("prompt").value, output.value, null);
    $("prompt").addEventListener("keydown", (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) $("ask").click(); });
    $("stop").onclick = () => controller && controller.abort();
  }

  Office.onReady((info) => {
    app = { Word: "word", Excel: "excel", PowerPoint: "powerpoint" }[info.host];
    if (!app) {
      note("Open SACI from Word, Excel or PowerPoint.", true);
      return;
    }
    setup();
  });
})();
