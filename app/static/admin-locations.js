(() => {
  const form = document.querySelector("#lgd-import-form");
  if (!form) return;
  const $ = selector => document.querySelector(selector);
  const resultBox = $("#lgd-import-result");
  const queue = $("#lgd-review-list");
  const auditBox = $("#lgd-audit-list");
  const commitButton = $("#lgd-commit-button");
  let pendingPayload = null;

  const escapeHtml = value => String(value ?? "").replace(/[&<>"']/g, character => ({
    "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"
  })[character]);

  async function requestJson(url, options = {}) {
    const response = await fetch(url, options);
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.detail || data.message || "Request failed.");
    return data;
  }

  async function buildPayload() {
    const file = $("#lgd-import-file").files[0];
    if (!file) throw new Error("Choose an LGD JSON or CSV file first.");
    const sourceId = $("#lgd-source-id").value.trim();
    if (!/^[a-z0-9][a-z0-9-]{0,79}$/.test(sourceId)) throw new Error("Source ID must be a lowercase slug.");
    const sourceUrl = $("#lgd-source-url").value.trim();
    let parsedUrl;
    try { parsedUrl = new URL(sourceUrl); } catch (error) { throw new Error("Enter a valid HTTPS official dataset URL."); }
    if (parsedUrl.protocol !== "https:" || !["data.gov.in","lgdirectory.gov.in","panchayat.gov.in"].some(host => parsedUrl.hostname === host || parsedUrl.hostname.endsWith("." + host))) {
      throw new Error("The dataset source must be on data.gov.in, lgdirectory.gov.in or panchayat.gov.in.");
    }
    let mapping;
    const mappingText = $("#lgd-field-map").value.trim();
    if (mappingText) {
      try { mapping = JSON.parse(mappingText); } catch (error) { throw new Error("Field mapping must be valid JSON."); }
      if (!mapping || Array.isArray(mapping) || typeof mapping !== "object") throw new Error("Field mapping must be a JSON object.");
    }
    return {
      source_id:sourceId,
      source_dataset_title:$("#lgd-dataset-title").value.trim(),
      source_url:sourceUrl,
      source_updated_on:$("#lgd-source-updated").value || null,
      default_unit_type:$("#lgd-default-type").value,
      file_name:file.name,
      content:await file.text(),
      mapping,
      dry_run:true
    };
  }

  function renderImportResult(data) {
    const errors=(data.errors || []).map(error =>
      "<li>Row " + escapeHtml(Number(error.index || 0)+1) + " · " +
      escapeHtml(error.lgd_code || "") + " — " + escapeHtml(error.error) + "</li>"
    ).join("");
    const duplicates=(data.duplicate_records || []).map(item =>
      "<li>" + escapeHtml(item.lgd_code) + " — " + escapeHtml(item.name) + "</li>"
    ).join("");
    resultBox.innerHTML =
      "<div class='national-import-summary'><b>" + (data.dry_run ? "LGD preview complete" : "LGD import complete") + "</b>" +
      "<p>Found: " + escapeHtml(data.discovered) + " · New: " + escapeHtml(data.accepted) +
      " · Changed: " + escapeHtml(data.updated) + " · Inserted: " + escapeHtml(data.inserted) +
      " · Updated: " + escapeHtml(data.committed_updates) + " · Duplicates: " +
      escapeHtml(data.duplicates) + " · Invalid: " + escapeHtml(data.invalid) + "</p>" +
      "<span>" + escapeHtml(data.message) + "</span></div>" +
      (errors ? "<details open><summary>Validation errors (" + (data.errors || []).length + ")</summary><ul>" + errors + "</ul></details>" : "") +
      (duplicates ? "<details><summary>Unchanged duplicates (" + (data.duplicates || 0) + ")</summary><ul>" + duplicates + "</ul></details>" : "");
  }

  function renderQueue(records) {
    if (!records.length) {
      queue.innerHTML="<p class='field-hint'>No LGD location records in this review state.</p>";
      return;
    }
    queue.innerHTML=records.map(record => {
      const options=["needs_review","verified","outdated","archived"].map(status =>
        "<option value='" + status + "' " + (record.status === status ? "selected" : "") + ">" +
        status.replaceAll("_"," ") + "</option>"
      ).join("");
      const region=record.region_id || "";
      return "<article class='national-review-card lgd-review-card' data-lgd-code='" + escapeHtml(record.lgd_code) + "'>" +
        "<div class='national-review-top'><span class='pill'>" + escapeHtml(record.unit_type) + "</span>" +
        "<span class='pill " + (record.status === "needs_review" ? "warn" : "") + "'>" + escapeHtml(record.status.replaceAll("_"," ")) + "</span></div>" +
        "<h4>" + escapeHtml(record.name_english) + (record.name_local ? " / " + escapeHtml(record.name_local) : "") + "</h4>" +
        "<p class='national-review-meta'>LGD code: " + escapeHtml(record.lgd_code) + " · " + escapeHtml(region) +
        (record.district_name ? " · " + escapeHtml(record.district_name) : "") + "</p>" +
        "<p>Dataset: " + escapeHtml(record.source_dataset_title) + " · Updated: " + escapeHtml(record.source_updated_on || "not supplied") + "</p>" +
        "<p><a class='source' target='_blank' rel='noopener noreferrer' href='" + escapeHtml(record.source_url) + "'>Open official dataset ↗</a></p>" +
        "<div class='national-review-controls'>" +
        "<label>Status<select class='lgd-status'>" + options + "</select></label>" +
        "<label>Evidence URL<input class='lgd-evidence' type='url' value='" + escapeHtml(record.verification_evidence_url || record.source_url) + "'></label></div>" +
        "<label class='national-review-note-label'>Reviewer note<textarea class='lgd-review-note' rows='2' maxlength='2000' placeholder='Confirm LGD code, name, parent hierarchy and dataset release.'>" + escapeHtml(record.review_note || "") + "</textarea></label>" +
        "<button type='button' class='button lgd-save-status'>Save location review</button></article>";
    }).join("");
  }

  async function loadQueue() {
    queue.innerHTML="<p>Loading LGD location review queue…</p>";
    try {
      const params=new URLSearchParams({status:$("#lgd-review-status").value,limit:"500"});
      const data=await requestJson("/api/admin/v3/locations?"+params.toString());
      renderQueue(data.locations || []);
    } catch(error) { queue.textContent=error.message; }
  }

  async function loadAudit() {
    try {
      const data=await requestJson("/api/admin/v3/locations/audit?limit=50");
      const events=data.events || [];
      auditBox.innerHTML=events.length ? events.map(event =>
        "<article class='national-run-card'><b>" + escapeHtml(event.action) + " · LGD " +
        escapeHtml(event.lgd_code) + "</b><span>" + escapeHtml(event.actor) + " · " +
        escapeHtml(event.created_at) + "</span><p>" + escapeHtml(event.reviewer_note) + "</p></article>"
      ).join("") : "<p>No location audit events yet.</p>";
    } catch(error) { auditBox.textContent=error.message; }
  }

  async function refresh() {
    await Promise.all([loadQueue(),loadAudit()]);
  }

  form.addEventListener("submit",async event=>{
    event.preventDefault();
    $("#lgd-preview-button").disabled=true;
    commitButton.disabled=true;
    resultBox.textContent="Checking LGD file structure, region mapping and duplicate codes…";
    pendingPayload=null;
    try {
      pendingPayload=await buildPayload();
      const data=await requestJson("/api/admin/v3/locations/ingest",{
        method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(pendingPayload)
      });
      renderImportResult(data);
      commitButton.disabled=!(data.accepted>0 || data.updated>0);
      commitButton.textContent="Import " + (data.accepted + data.updated) + " LGD location change(s) to review";
    } catch(error) {
      resultBox.textContent=error.message;
    } finally {
      $("#lgd-preview-button").disabled=false;
    }
  });

  commitButton.addEventListener("click",async()=>{
    if(!pendingPayload)return;
    if(!window.confirm("Commit this LGD dataset preview? New and changed location records will remain private until individually verified."))return;
    commitButton.disabled=true;
    try {
      const payload={...pendingPayload,dry_run:false};
      const data=await requestJson("/api/admin/v3/locations/ingest",{
        method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)
      });
      renderImportResult(data);
      pendingPayload=null;
      commitButton.textContent="Import preview to review queue";
      await refresh();
    } catch(error) {
      resultBox.textContent=error.message;
      commitButton.disabled=false;
    }
  });

  queue.addEventListener("click",async event=>{
    const button=event.target.closest(".lgd-save-status");
    if(!button)return;
    const card=button.closest("[data-lgd-code]");
    const code=encodeURIComponent(card.dataset.lgdCode);
    const previous=button.textContent;
    button.disabled=true;
    button.textContent="Saving…";
    try {
      const payload={
        status:card.querySelector(".lgd-status").value,
        evidence_url:card.querySelector(".lgd-evidence").value,
        reviewer_note:card.querySelector(".lgd-review-note").value
      };
      await requestJson("/api/admin/v3/locations/"+code+"/verification",{
        method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)
      });
      resultBox.textContent="LGD location review status saved and audit logged.";
      await refresh();
    } catch(error) {
      resultBox.textContent=error.message;
      button.disabled=false;
      button.textContent=previous;
    }
  });

  $("#lgd-review-status").addEventListener("change",loadQueue);
  $("#refresh-lgd").addEventListener("click",refresh);
  refresh();
})();
