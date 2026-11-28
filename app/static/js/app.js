/* LexiGuard AI — client application
   Plain JavaScript, no build step, no external dependencies. */
"use strict";

/* ============================================================
   Helpers
   ============================================================ */
const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

function esc(value) {
    return String(value ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

function debounce(fn, wait) {
    let t;
    return (...args) => {
        clearTimeout(t);
        t = setTimeout(() => fn(...args), wait);
    };
}

/** Fetch JSON and turn any failure into an Error with a readable message. */
async function api(path, options = {}) {
    let res;
    try {
        res = await fetch(path, options);
    } catch (_) {
        throw new Error("Cannot reach the server. Check that LexiGuard is running, then try again.");
    }
    let body = null;
    try {
        body = await res.json();
    } catch (_) { /* non-JSON response */ }

    if (!res.ok) {
        let detail = body && body.detail;
        if (Array.isArray(detail)) {
            detail = detail.map(d => d.msg || JSON.stringify(d)).join("; ");
        }
        throw new Error(detail || `Request failed (${res.status}).`);
    }
    return body;
}

function postJSON(path, payload) {
    return api(path, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
    });
}

function toast(message, kind = "info") {
    const el = document.createElement("div");
    el.className = "toast" + (kind === "error" ? " error" : "");
    el.textContent = message;
    $("#toasts").appendChild(el);
    setTimeout(() => el.remove(), kind === "error" ? 6000 : 2800);
}

async function copyToClipboard(text) {
    try {
        await navigator.clipboard.writeText(text);
        return true;
    } catch (_) {
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        let ok = false;
        try { ok = document.execCommand("copy"); } catch (_) { /* ignore */ }
        ta.remove();
        return ok;
    }
}

function setBusy(button, busy, busyLabel) {
    if (busy) {
        button.dataset.label = button.textContent;
        button.disabled = true;
        button.innerHTML = `<span class="spinner" aria-hidden="true"></span><span>${esc(busyLabel)}</span>`;
    } else {
        button.disabled = false;
        button.textContent = button.dataset.label || button.textContent;
    }
}

const sentence = s => {
    const t = String(s || "").replace(/_/g, " ").toLowerCase();
    return t.charAt(0).toUpperCase() + t.slice(1);
};

function riskBand(score) {
    return score >= 70 ? "high" : score >= 40 ? "medium" : "low";
}

/* ============================================================
   Minimal, safe Markdown renderer (escape first, then format)
   ============================================================ */
function inline(text) {
    return esc(text)
        .replace(/`([^`]+)`/g, "<code>$1</code>")
        .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
        .replace(/(^|[^*\w])\*([^*\s][^*]*?)\*(?!\*)/g, "$1<em>$2</em>");
}

function renderMarkdown(md) {
    const lines = String(md || "").replace(/\r\n/g, "\n").split("\n");
    const out = [];
    let para = [];
    let list = null; // { type: "ul" | "ol", items: [] }
    let quote = [];

    const flushPara = () => { if (para.length) { out.push(`<p>${inline(para.join(" ")).replace(/\u0001 ?/g, "<br>")}</p>`); para = []; } };
    const flushList = () => {
        if (list) {
            out.push(`<${list.type}>${list.items.map(i => `<li>${inline(i)}</li>`).join("")}</${list.type}>`);
            list = null;
        }
    };
    const flushQuote = () => { if (quote.length) { out.push(`<blockquote>${inline(quote.join(" "))}</blockquote>`); quote = []; } };
    const flushAll = () => { flushPara(); flushList(); flushQuote(); };

    for (const raw of lines) {
        const line = raw.trimEnd();
        const hardBreak = / {2,}$/.test(raw);
        let m;
        if (!line.trim()) { flushAll(); continue; }
        if ((m = line.match(/^(#{1,6})\s+(.*)$/))) {
            flushAll();
            const level = m[1].length <= 3 ? 3 : 4;
            out.push(`<h${level}>${inline(m[2])}</h${level}>`);
        } else if (/^-{3,}$/.test(line.trim())) {
            flushAll();
            out.push("<hr>");
        } else if ((m = line.match(/^>\s?(.*)$/))) {
            flushPara(); flushList();
            quote.push(m[1]);
        } else if ((m = line.match(/^\s*[-*]\s+(.*)$/))) {
            flushPara(); flushQuote();
            if (!list || list.type !== "ul") { flushList(); list = { type: "ul", items: [] }; }
            list.items.push(m[1]);
        } else if ((m = line.match(/^\s*\d+[.)]\s+(.*)$/))) {
            flushPara(); flushQuote();
            if (!list || list.type !== "ol") { flushList(); list = { type: "ol", items: [] }; }
            list.items.push(m[1]);
        } else {
            flushList(); flushQuote();
            // Trailing double-space or backslash in the source means a hard line break; keep it simple.
            para.push(line.trim() + (hardBreak ? "\u0001" : ""));
        }
    }
    flushAll();
    return out.join("");
}

/* ============================================================
   Router
   ============================================================ */
const VIEWS = ["advisor", "review", "drafter", "statutes", "activity"];
const loaders = {
    statutes: () => loadStatutes(),
    activity: () => loadActivity(),
};

function route() {
    const name = (location.hash || "#advisor").slice(1);
    const view = VIEWS.includes(name) ? name : "advisor";

    VIEWS.forEach(v => { $(`#view-${v}`).hidden = v !== view; });
    $$(".nav-link").forEach(a => {
        if (a.dataset.view === view) a.setAttribute("aria-current", "page");
        else a.removeAttribute("aria-current");
    });
    const heading = $(`#view-${view} h1`);
    document.title = `${heading.textContent} | LexiGuard AI`;
    if (loaders[view]) loaders[view]();
    window.scrollTo(0, 0);
}

/* ============================================================
   System status
   ============================================================ */
async function checkHealth() {
    const box = $("#system-status");
    const text = $("#system-status-text");
    try {
        const h = await api("/api/health");
        box.classList.add("is-ok");
        box.classList.remove("is-bad");
        const provider = h.llm_provider === "local" ? "Offline engine" : sentence(h.llm_provider);
        text.textContent = `Online, ${provider}`;
    } catch (_) {
        box.classList.add("is-bad");
        box.classList.remove("is-ok");
        text.textContent = "Server unreachable";
    }
}

/* ============================================================
   Legal advisor
   ============================================================ */
function initAdvisor() {
    const chat = $("#chat");
    const form = $("#advisor-form");
    const input = $("#advisor-input");
    const send = $("#advisor-send");
    let busy = false;

    const autosize = () => {
        input.style.height = "auto";
        input.style.height = Math.min(input.scrollHeight, 144) + "px";
    };
    input.addEventListener("input", autosize);
    input.addEventListener("keydown", e => {
        if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
            e.preventDefault();
            form.requestSubmit();
        }
    });

    $("#prompt-list").addEventListener("click", e => {
        const btn = e.target.closest("button[data-query]");
        if (!btn) return;
        input.value = btn.dataset.query;
        form.requestSubmit();
    });

    form.addEventListener("submit", async e => {
        e.preventDefault();
        const question = input.value.trim();
        if (!question || busy) return;

        busy = true;
        send.disabled = true;
        $("#chat-empty")?.remove();
        addUser(question);
        input.value = "";
        autosize();

        const pending = document.createElement("div");
        pending.className = "msg-pending";
        pending.innerHTML = `<span class="spinner" aria-hidden="true"></span><span>Reviewing the statute library</span>`;
        chat.appendChild(pending);
        pending.scrollIntoView({ block: "nearest" });

        try {
            const data = await postJSON("/api/advisor/query", { query: question, top_k: 3 });
            pending.remove();
            addMemo(data);
        } catch (err) {
            pending.remove();
            const el = document.createElement("div");
            el.className = "msg-error";
            el.setAttribute("role", "alert");
            el.textContent = err.message;
            chat.appendChild(el);
            el.scrollIntoView({ block: "nearest" });
        } finally {
            busy = false;
            send.disabled = false;
            input.focus();
        }
    });

    function addUser(text) {
        const el = document.createElement("div");
        el.className = "msg-user";
        el.textContent = text;
        chat.appendChild(el);
        el.scrollIntoView({ block: "nearest" });
    }

    function addMemo(data) {
        const risk = data.risk_assessment || "";
        const band = /HIGH/.test(risk) ? "high" : /MODERATE/.test(risk) ? "medium" : "low";
        const cites = (data.citations || []).map(c => typeof c === "string" ? { code_reference: c } : c);

        const el = document.createElement("article");
        el.className = "memo";
        el.innerHTML = `
            <div class="memo-head">
                <span>${esc(data.domain || "Legal analysis")}</span>
                ${risk ? `<span class="tag ${band}"><i class="sample-dot risk-${band}" aria-hidden="true"></i>${esc(sentence(risk))}</span>` : ""}
            </div>
            <div class="memo-body prose">${renderMarkdown(data.opinion)}</div>
            ${cites.length ? `
            <div class="memo-cites">
                <h3>Authorities cited</h3>
                <ul>${cites.map(c => `<li>${c.title ? esc(c.title) + ", " : ""}<span>${esc(c.code_reference || c.id || "")}</span></li>`).join("")}</ul>
            </div>` : ""}
            <div class="memo-head" style="border-top:1px solid var(--line);border-bottom:0">
                <span>Source: ${esc(data.provider_used || "Local engine")}</span>
            </div>`;
        chat.appendChild(el);
        el.scrollIntoView({ block: "nearest" });
    }
}

/* ============================================================
   Contract review
   ============================================================ */
function initReview() {
    const form = $("#review-form");
    const text = $("#contract-text");
    const nameInput = $("#doc-name");
    const fileInput = $("#contract-file");
    const btn = $("#analyze-btn");
    const count = $("#char-count");
    const MAX_CHARS = 200000;
    let lastResult = null;
    let activeFilter = "ALL";

    const updateCount = () => {
        const n = text.value.length;
        count.textContent = `${n.toLocaleString()} characters`;
        count.style.color = n > MAX_CHARS ? "var(--high)" : "";
    };
    text.addEventListener("input", updateCount);

    $("#sample-list").addEventListener("click", async e => {
        const b = e.target.closest("button[data-sample]");
        if (!b) return;
        try {
            const data = await api(`/api/analyzer/sample/${encodeURIComponent(b.dataset.sample)}`);
            text.value = data.content;
            nameInput.value = b.textContent.trim();
            updateCount();
            toast("Sample loaded");
        } catch (err) {
            toast(err.message, "error");
        }
    });

    fileInput.addEventListener("change", async () => {
        const file = fileInput.files[0];
        if (!file) return;
        if (file.size > 2_000_000) {
            toast("That file is over 2 MB. Upload a smaller text file.", "error");
        } else {
            text.value = await file.text();
            nameInput.value = file.name.replace(/\.[^.]+$/, "");
            updateCount();
        }
        fileInput.value = "";
    });

    form.addEventListener("submit", async e => {
        e.preventDefault();
        const body = text.value.trim();
        if (!body) {
            toast("Paste a contract or load a sample first.", "error");
            text.focus();
            return;
        }
        if (body.length > MAX_CHARS) {
            toast("This contract is over 200,000 characters. Split it and review in parts.", "error");
            return;
        }
        setBusy(btn, true, "Reviewing");
        try {
            lastResult = await postJSON("/api/analyzer/analyze-text", {
                contract_text: body,
                document_name: nameInput.value.trim() || "Untitled agreement",
            });
            activeFilter = "ALL";
            render(lastResult);
        } catch (err) {
            toast(err.message, "error");
        } finally {
            setBusy(btn, false);
        }
    });

    $(".filters").addEventListener("click", e => {
        const chip = e.target.closest(".chip");
        if (!chip || !lastResult) return;
        activeFilter = chip.dataset.filter;
        $$(".chip").forEach(c => {
            const on = c === chip;
            c.classList.toggle("is-on", on);
            c.setAttribute("aria-pressed", String(on));
        });
        renderClauses();
    });

    $("#clauses").addEventListener("click", async e => {
        const copy = e.target.closest("[data-copy-index]");
        if (!copy) return;
        e.preventDefault();
        const clause = lastResult.clauses[Number(copy.dataset.copyIndex)];
        if (clause && await copyToClipboard(clause.redline_proposal)) toast("Suggested language copied");
        else toast("Copy failed. Select the text and copy it manually.", "error");
    });

    function render(data) {
        const band = riskBand(data.overall_risk_score);
        $("#review-empty").hidden = true;
        $("#review-results").hidden = false;

        const verdict = $("#verdict");
        verdict.className = `verdict ${band}`;
        $("#result-title").textContent = data.document_name;
        const level = $("#risk-level");
        level.className = `risk-word ${band}`;
        level.textContent = sentence(data.overall_risk_level);
        $("#risk-summary").textContent = data.summary;
        $("#risk-score").textContent = data.overall_risk_score;
        $("#meter").setAttribute("aria-label", `Risk score ${data.overall_risk_score} out of 100`);
        const fill = $("#meter-fill");
        fill.style.width = "0%";
        requestAnimationFrame(() => requestAnimationFrame(() => { fill.style.width = data.overall_risk_score + "%"; }));

        $("#count-total").textContent = data.total_clauses;
        $("#count-high").textContent = data.high_risk_count;
        $("#count-med").textContent = data.medium_risk_count;
        $("#count-low").textContent = data.low_risk_count;
        $$(".chip").forEach(c => {
            const on = c.dataset.filter === "ALL";
            c.classList.toggle("is-on", on);
            c.setAttribute("aria-pressed", String(on));
        });

        renderClauses();
        $("#review-output").scrollIntoView({ behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
    }

    function renderClauses() {
        const list = $("#clauses");
        const items = lastResult.clauses
            .map((c, i) => ({ c, i }))
            .filter(({ c }) => activeFilter === "ALL" || c.risk_level === activeFilter);

        if (!items.length) {
            list.innerHTML = `<li class="no-results panel">No clauses at this risk level.</li>`;
            return;
        }

        list.innerHTML = items.map(({ c, i }) => {
            const band = c.risk_level.toLowerCase();
            const open = band !== "low" ? " open" : "";
            const flags = (c.danger_flags || []).map(f => `<span class="flag">${esc(f)}</span>`).join("");
            const title = String(c.title).replace(/^(\d+\.|section\s+\d+[:.]?|article\s+\w+[:.]?)\s*/i, "").replace(/:$/, "");
            return `
            <li>
              <details class="clause ${band}"${open}>
                <summary>
                    <span class="clause-title">
                        <strong>${esc(titleCase(title))}</strong>
                        <span>${esc(c.clause_id)}, ${esc(sentence(c.category))}</span>
                    </span>
                    <span class="clause-meta">
                        <span class="tag ${band}"><i class="sample-dot risk-${band}" aria-hidden="true"></i>${esc(sentence(c.risk_level))} risk, ${esc(c.risk_score)}</span>
                        <svg class="chev" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 6l5 5 5-5" fill="none"/></svg>
                    </span>
                </summary>
                <div class="clause-body">
                    <p class="clause-text">${esc(c.text)}</p>
                    ${flags ? `<div class="flags">${flags}</div>` : ""}
                    <div class="notes">
                        <div class="note"><h4>Why it matters</h4><p>${esc(c.critique)}</p></div>
                        <div class="note"><h4>What to do</h4><p>${esc(c.recommendation)}</p></div>
                    </div>
                    ${c.redline_proposal ? `
                    <div class="redline">
                        <div class="redline-head"><span>Suggested replacement language</span>
                            <button type="button" class="btn btn-secondary" data-copy-index="${i}">Copy</button></div>
                        <p>${esc(c.redline_proposal)}</p>
                    </div>` : ""}
                </div>
              </details>
            </li>`;
        }).join("");
    }

    function titleCase(s) {
        // Contracts often shout headings in capitals; show them in readable case.
        if (s !== s.toUpperCase()) return s;
        const small = new Set(["and", "of", "the", "for", "to", "in", "or"]);
        return s.toLowerCase().split(" ").map((w, i) =>
            i > 0 && small.has(w) ? w : w.charAt(0).toUpperCase() + w.slice(1)).join(" ");
    }
}

/* ============================================================
   Document drafter
   ============================================================ */
function initDrafter() {
    const select = $("#template-select");
    const fields = $("#template-fields");
    const form = $("#drafter-form");
    const btn = $("#draft-btn");
    const output = $("#draft-output");
    const copyBtn = $("#draft-copy");
    const dlBtn = $("#draft-download");
    const printBtn = $("#draft-print");
    let templates = [];
    let current = null;

    const today = () => {
        const d = new Date();
        const pad = n => String(n).padStart(2, "0");
        return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
    };

    api("/api/drafter/templates").then(list => {
        templates = list;
        select.innerHTML = list.map(t => `<option value="${esc(t.id)}">${esc(t.name)}</option>`).join("");
        renderFields();
    }).catch(err => {
        select.innerHTML = `<option>Templates unavailable</option>`;
        btn.disabled = true;
        toast(err.message, "error");
    });

    select.addEventListener("change", renderFields);

    function renderFields() {
        const tpl = templates.find(t => t.id === select.value);
        if (!tpl) return;
        $("#template-desc").textContent = tpl.description;
        fields.innerHTML = tpl.fields.map(f => {
            const id = `f-${f.name}`;
            const val = f.type === "date" ? today() : (f.default || "");
            const long = f.type === "text" && String(val).length > 60;
            const control = long
                ? `<textarea id="${id}" name="${esc(f.name)}" rows="3">${esc(val)}</textarea>`
                : `<input id="${id}" name="${esc(f.name)}" type="${f.type === "number" ? "number" : f.type === "date" ? "date" : "text"}" value="${esc(val)}"${f.type === "number" ? ' min="0"' : ""}>`;
            return `<div class="field"><label for="${id}">${esc(f.label)}</label>${control}</div>`;
        }).join("");
    }

    form.addEventListener("submit", async e => {
        e.preventDefault();
        const values = {};
        $$("input, textarea", fields).forEach(el => { values[el.name] = el.value; });
        setBusy(btn, true, "Drafting");
        try {
            const doc = await postJSON("/api/drafter/generate", { template_id: select.value, field_values: values });
            current = doc;
            output.textContent = doc.generated_text;
            output.hidden = false;
            $("#sheet-empty").hidden = true;
            $("#sheet-title").textContent = doc.document_title;
            [copyBtn, dlBtn, printBtn].forEach(b => { b.disabled = false; });
            if (window.matchMedia("(max-width: 960px)").matches) $("#sheet").scrollIntoView({ behavior: "smooth" });
        } catch (err) {
            toast(err.message, "error");
        } finally {
            setBusy(btn, false);
        }
    });

    copyBtn.addEventListener("click", async () => {
        if (await copyToClipboard(output.textContent)) toast("Draft copied");
        else toast("Copy failed. Select the text and copy it manually.", "error");
    });

    dlBtn.addEventListener("click", () => {
        const blob = new Blob([output.textContent], { type: "text/plain;charset=utf-8" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `${(current?.document_title || "draft").replace(/[^a-z0-9]+/gi, "-").replace(/^-|-$/g, "").toLowerCase()}.txt`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);
        toast("Draft downloaded");
    });

    printBtn.addEventListener("click", () => window.print());
}

/* ============================================================
   Statute library
   ============================================================ */
function initStatutes() {
    const search = $("#statute-search");
    const domain = $("#statute-domain");

    api("/api/statutes/domains").then(d => {
        domain.innerHTML = `<option value="">All areas of law</option>` +
            d.domains.map(x => `<option value="${esc(x)}">${esc(x)}</option>`).join("");
    }).catch(() => { /* filter stays on "all" */ });

    search.addEventListener("input", debounce(loadStatutes, 250));
    domain.addEventListener("change", loadStatutes);
}

async function loadStatutes() {
    const list = $("#statute-list");
    const q = new URLSearchParams();
    const s = $("#statute-search").value.trim();
    const d = $("#statute-domain").value;
    if (s) q.set("search", s);
    if (d) q.set("domain", d);

    try {
        const data = await api(`/api/statutes/?${q}`);
        $("#statute-count").textContent = `${data.total_results} ${data.total_results === 1 ? "authority" : "authorities"}`;
        if (!data.statutes.length) {
            list.innerHTML = `<li class="no-results">Nothing matches that search. Try a broader keyword or choose all areas of law.</li>`;
            return;
        }
        list.innerHTML = data.statutes.map(x => `
            <li class="statute"><details>
                <summary>
                    <h2>${esc(x.title)}</h2>
                    <span class="area">${esc(x.domain)}</span>
                    <span class="cite">${esc(x.code_reference)}</span>
                </summary>
                <div class="statute-body">
                    <div><h3>Rule</h3><p>${esc(x.summary)}</p></div>
                    ${x.analysis_guidance ? `<div><h3>How courts apply it</h3><p>${esc(x.analysis_guidance)}</p></div>` : ""}
                    <div><h3>Standard mitigation</h3><p>${esc(x.standard_mitigation)}</p></div>
                </div>
            </details></li>`).join("");
    } catch (err) {
        list.innerHTML = `<li class="no-results">${esc(err.message)}</li>`;
    }
}

/* ============================================================
   Activity log
   ============================================================ */
const EVENT_LABELS = {
    LEGAL_QUERY: "Question",
    CONTRACT_ANALYSIS: "Contract review",
    CONTRACT_UPLOAD_ANALYSIS: "Contract review",
    DOCUMENT_DRAFTED: "Draft",
    SYSTEM_STARTUP: "System",
    AUDIT_CLEARED: "System",
};

async function loadActivity() {
    try {
        const [stats, logs] = await Promise.all([api("/api/audit/stats"), api("/api/audit/logs")]);
        $("#stat-queries").textContent = stats.total_queries_served;
        $("#stat-contracts").textContent = stats.contracts_analyzed;
        $("#stat-drafted").textContent = stats.documents_generated;
        $("#stat-risk").textContent = stats.contracts_analyzed ? `${stats.average_contract_risk_score}/100` : "None yet";

        $("#log-body").innerHTML = logs.events.map(ev => {
            const t = new Date(ev.timestamp);
            const when = isNaN(t) ? ev.timestamp : t.toLocaleString([], { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
            return `<tr><td>${esc(when)}</td><td>${esc(EVENT_LABELS[ev.event_type] || sentence(ev.event_type))}</td><td>${esc(ev.summary)}</td><td>${esc(ev.id)}</td></tr>`;
        }).join("");
    } catch (err) {
        toast(err.message, "error");
    }
}

function initActivity() {
    $("#clear-log").addEventListener("click", async () => {
        if (!confirm("Clear the activity log? This cannot be undone.")) return;
        try {
            await api("/api/audit/clear", { method: "POST" });
            toast("Activity log cleared");
            loadActivity();
        } catch (err) {
            toast(err.message, "error");
        }
    });
}

/* ============================================================
   Boot
   ============================================================ */
document.addEventListener("DOMContentLoaded", () => {
    initAdvisor();
    initReview();
    initDrafter();
    initStatutes();
    initActivity();
    window.addEventListener("hashchange", route);
    route();
    checkHealth();
});
