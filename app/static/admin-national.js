(() => {
  const importForm = document.querySelector("#national-import-form");
  if (!importForm) return;

  const $ = selector => document.querySelector(selector);
  const metrics = $("#national-admin-metrics");
  const resultBox = $("#national-import-result");
  const queue = $("#national-review-list");
  const runsBox = $("#national-import-runs");
  const auditBox = $("#national-audit-list");
  const commitButton = $("#national-commit-button");
  let pendingImport = null;

  const escapeHtml = value => String(value ?? "").replace(/[&<>"']/g, character => ({
    "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"
  })[character]);
  const safeUrl = value => {
    try {
      const url = new URL(value);
      return url.protocol === "https:" ? url.href : "";
    } catch (error) { return ""; }
  };
  async function requestJson(url, options = {}) {
    const response = await fetch(url, options);
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.detail || data.message || "Request failed.");
    return data;
  }
  function renderMetrics(data) {
    const regions = data.by_region || [];
    const verified = regions.reduce((sum, item) => sum + Number(item.verified || 0), 0);
    const review = regions.reduce((sum, item) => sum + Number(item.needs_review || 0), 0);
    const outdated = regions.reduce((sum, item) => sum + Number(item.outdated || 0), 0);
    metrics.innerHTML =
      "<div><b>" + escapeHtml(data.states_total) + "</b><span>States</span></div>" +
      "<div><b>" + escapeHtml(data.union_territories_total) + "</b><span>Union Territories</span></div>" +
      "<div><b>" + escapeHtml(data.records_total) + "</b><span>Scheme/service records</span></div>" +
      "<div><b>" + escapeHtml(verified) + "</b><span>Verified scheme/service</span></div>" +
      "<div><b>" + escapeHtml(review) + "</b><span>Needs review</span></div>" +
      "<div><b>" + escapeHtml(outdated) + "</b><span>Outdated records</span></div>" +
      "<div><b>" + escapeHtml(data.location_units_total || 0) + "</b><span>LGD location units</span></div>" +
      "<div><b>" + escapeHtml(data.verified_location_units || 0) + "</b><span>Verified location codes</span></div>" +
      "<div><b>" + escapeHtml(data.needs_review_location_units || 0) + "</b><span>LGD units in review</span></div>";
  }
  function renderQueue(records) {
    if (!records.length) {
      queue.innerHTML = "<p class='field-hint'>No records in this status.</p>";
      return;
    }
    queue.innerHTML = records.map(record => {
      const source = (record.sources || [])[0] || {};
      const url = safeUrl(source.url);
      const editor = {...record};
      ["status","last_verified","review_note","verification_evidence_url"].forEach(key => delete editor[key]);
      const status = record.status || "needs_review";
      const region = record.region_id === "india" ? "Central / All India" : record.region_id;
      const options = ["needs_review","verified","outdated","archived"].map(value =>
        "<option value='" + value + "' " + (status === value ? "selected" : "") + ">" + value.replaceAll("_"," ") + "</option>"
      ).join("");
      return "<article class='national-review-card' data-record-id='" + escapeHtml(record.id) + "'>" +
        "<div class='national-review-top'><span class='pill'>" + escapeHtml(record.record_type) + "</span><span class='pill " + (status === "needs_review" ? "warn" : "") + "'>" + escapeHtml(status.replaceAll("_"," ")) + "</span></div>" +
        "<h4>" + escapeHtml(record.title) + "</h4>" +
        "<p class='national-review-meta'>" + escapeHtml(region) + " · " + escapeHtml(record.scope) + " · " + escapeHtml(record.department) + "</p>" +
        "<p>" + escapeHtml(record.summary) + "</p>" +
        (url ? "<p><a class='source' target='_blank' rel='noopener noreferrer' href='" + escapeHtml(url) + "'>" + escapeHtml(source.title || "Official source") + " ↗</a></p>" : "<p class='review-due'>No source URL found</p>") +
        "<div class='national-review-controls'>" +
          "<label>Status<select class='national-status'>" + options + "</select></label>" +
          "<label>Evidence URL<input class='national-evidence' type='url' placeholder='https://official.gov.in/…' value='" + escapeHtml(record.verification_evidence_url || (status === "verified" ? url : "")) + "'></label>" +
        "</div>" +
        "<label class='national-review-note-label'>Reviewer note<textarea class='national-review-note' rows='2' maxlength='2000' placeholder='What official evidence did you check?'>" + escapeHtml(record.review_note || "") + "</textarea></label>" +
        "<button type='button' class='button national-save-status'>Save review status</button>" +
        "<details class='national-json-editor'><summary>Edit complete record JSON</summary>" +
          "<p class='field-hint'>Saving edits always resets the record to needs_review.</p>" +
          "<textarea class='national-record-json' rows='16' spellcheck='false'>" + escapeHtml(JSON.stringify(editor,null,2)) + "</textarea>" +
          "<label>Reason for edit<textarea class='national-edit-note' rows='2' maxlength='2000'></textarea></label>" +
          "<button type='button' class='button national-save-record'>Save edit and require review</button>" +
        "</details></article>";
    }).join("");
  }
  async function loadQueue() {
    queue.innerHTML = "<p>Loading national records…</p>";
    try {
      const status = $("#national-review-status").value;
      const data = await requestJson("/api/admin/v3/catalog?status=" + encodeURIComponent(status) + "&limit=500");
      renderQueue(data.records || []);
    } catch (error) { queue.textContent = error.message; }
  }
  async function loadRuns() {
    try {
      const data = await requestJson("/api/admin/v3/ingest/runs?limit=30");
      const runs = data.runs || [];
      runsBox.innerHTML = runs.length ? runs.map(run =>
        "<article class='national-run-card'><b>#" + escapeHtml(run.id) + " · " + escapeHtml(run.source_id) + "</b>" +
        "<span>" + escapeHtml(run.created_at) + " · " + escapeHtml(run.status) + (run.dry_run ? " · preview" : "") + "</span>" +
        "<p>Found " + escapeHtml(run.discovered) + " · added " + escapeHtml(run.inserted) +
        " · duplicates " + escapeHtml(run.duplicates) + " · invalid " + escapeHtml(run.invalid) + "</p></article>"
      ).join("") : "<p>No import runs have been recorded.</p>";
    } catch (error) { runsBox.textContent = error.message; }
  }
  async function loadAudit() {
    try {
      const data = await requestJson("/api/admin/v3/audit?limit=30");
      const events = data.events || [];
      auditBox.innerHTML = events.length ? events.map(event =>
        "<article class='national-run-card'><b>" + escapeHtml(event.action) + " · " + escapeHtml(event.record_id) + "</b>" +
        "<span>" + escapeHtml(event.actor) + " · " + escapeHtml(event.created_at) + "</span>" +
        "<p>" + escapeHtml(event.reviewer_note) + "</p></article>"
      ).join("") : "<p>No national catalogue audit events yet.</p>";
    } catch (error) { auditBox.textContent = error.message; }
  }
  async function refreshNational() {
    try {
      const data = await requestJson("/api/v3/coverage");
      renderMetrics(data);
    } catch (error) { metrics.textContent = error.message; }
    await Promise.all([loadQueue(),loadRuns(),loadAudit()]);
  }
  function renderImportResult(data) {
    const errors = (data.errors || []).map(error =>
      "<li>Row " + escapeHtml(error.index + 1) + " · " + escapeHtml(error.id || "") + " — " + escapeHtml(error.error) + "</li>"
    ).join("");
    const duplicates = (data.duplicate_records || []).slice(0,15).map(item =>
      "<li>" + escapeHtml(item.id) + " — " + escapeHtml(item.title) + "</li>"
    ).join("");
    resultBox.innerHTML =
      "<div class='national-import-summary'><b>" + (data.dry_run ? "Preview complete" : "Import complete") + "</b>" +
      "<p>Discovered: " + escapeHtml(data.discovered) + " · Valid: " + escapeHtml(data.accepted) +
      " · Inserted: " + escapeHtml(data.inserted) + " · Duplicates: " + escapeHtml(data.duplicates) +
      " · Invalid: " + escapeHtml(data.invalid) + "</p><span>" + escapeHtml(data.message) + "</span></div>" +
      (errors ? "<details open><summary>Validation errors (" + (data.errors||[]).length + ")</summary><ul>" + errors + "</ul></details>" : "") +
      (duplicates ? "<details><summary>Duplicates (" + (data.duplicates||0) + ")</summary><ul>" + duplicates + "</ul></details>" : "");
  }
  async function buildImportPayload() {
    const file = $("#national-import-file").files[0];
    if (!file) throw new Error("Choose a JSON or CSV file first.");
    const sourceId = $("#national-source-id").value.trim();
    if (!/^[a-z0-9][a-z0-9-]{0,79}$/.test(sourceId)) throw new Error("Source ID must be a lowercase slug.");
    const content = await file.text();
    let mapping;
    const mappingText = $("#national-field-map").value.trim();
    if (mappingText) {
      try { mapping = JSON.parse(mappingText); }
      catch (error) { throw new Error("Field mapping must be valid JSON."); }
      if (!mapping || Array.isArray(mapping) || typeof mapping !== "object") throw new Error("Field mapping must be a JSON object.");
    }
    return {
      source_id: sourceId,
      file_name: file.name,
      content,
      mapping,
      default_type: $("#national-default-type").value,
      dry_run: true
    };
  }
  importForm.addEventListener("submit", async event => {
    event.preventDefault();
    const previewButton = $("#national-preview-button");
    previewButton.disabled = true;
    resultBox.textContent = "Validating file and checking duplicates…";
    commitButton.disabled = true;
    pendingImport = null;
    try {
      pendingImport = await buildImportPayload();
      const data = await requestJson("/api/admin/v3/ingest",{
        method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(pendingImport)
      });
      renderImportResult(data);
      commitButton.disabled = !(data.accepted > 0);
      commitButton.textContent = "Import " + data.accepted + " reviewed preview record(s)";
      await Promise.all([loadRuns(),refreshNational()]);
    } catch (error) {
      resultBox.textContent = error.message;
    } finally {
      previewButton.disabled = false;
    }
  });
  commitButton.addEventListener("click", async () => {
    if (!pendingImport) return;
    if (!window.confirm("Import these records into the review queue? They will not be publicly visible until individually verified.")) return;
    commitButton.disabled = true;
    const payload = {...pendingImport,dry_run:false};
    try {
      const data = await requestJson("/api/admin/v3/ingest",{
        method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)
      });
      renderImportResult(data);
      pendingImport = null;
      commitButton.textContent = "Import reviewed preview";
      await refreshNational();
    } catch (error) {
      resultBox.textContent = error.message;
      commitButton.disabled = false;
    }
  });
  $("#myscheme-sync-button").addEventListener("click", async () => {
    const button = $("#myscheme-sync-button");
    button.disabled = true;
    resultBox.textContent = "Checking configured authorised myScheme connector…";
    try {
      const preview = await requestJson("/api/admin/v3/ingest/myscheme",{
        method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({dry_run:true})
      });
      renderImportResult(preview);
      pendingImport = null;
      commitButton.disabled = true;
      await refreshNational();
      if (preview.accepted > 0 && window.confirm(
        "Preview found " + preview.accepted + " valid new record(s). Import them into the protected review queue? They will not become public until verified."
      )) {
        const committed = await requestJson("/api/admin/v3/ingest/myscheme",{
          method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({dry_run:false})
        });
        renderImportResult(committed);
        await refreshNational();
      }
    } catch (error) {
      resultBox.textContent = error.message;
    } finally {
      button.disabled = false;
    }
  });
  queue.addEventListener("click", async event => {
    const statusButton = event.target.closest(".national-save-status");
    const recordButton = event.target.closest(".national-save-record");
    if (!statusButton && !recordButton) return;
    const button = statusButton || recordButton;
    const card = button.closest("[data-record-id]");
    const id = encodeURIComponent(card.dataset.recordId);
    const original = button.textContent;
    button.disabled = true;
    button.textContent = "Saving…";
    try {
      let url,method,payload;
      if (statusButton) {
        url = "/api/admin/v3/catalog/" + id + "/verification";
        method = "POST";
        payload = {
          status:card.querySelector(".national-status").value,
          evidence_url:card.querySelector(".national-evidence").value,
          reviewer_note:card.querySelector(".national-review-note").value
        };
      } else {
        let record;
        try { record = JSON.parse(card.querySelector(".national-record-json").value); }
        catch (error) { throw new Error("Record JSON is invalid."); }
        url = "/api/admin/v3/catalog/" + id;
        method = "PUT";
        payload = {record,reviewer_note:card.querySelector(".national-edit-note").value};
      }
      await requestJson(url,{method,headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
      resultBox.textContent = "Saved. The review queue and audit history have been updated.";
      await refreshNational();
    } catch (error) {
      resultBox.textContent = error.message;
      button.disabled = false;
      button.textContent = original;
    }
  });
  $("#national-review-status").addEventListener("change",loadQueue);
  $("#refresh-national").addEventListener("click",refreshNational);
  refreshNational();
})();
