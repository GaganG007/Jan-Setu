(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const form = $("national-catalog-form");
  if (!form) return;
  const type = $("national-type"), region = $("national-region"), district = $("national-district");
  const query = $("national-query"), recordsBox = $("national-records"), countBox = $("national-result-count");
  const more = $("national-load-more"), coverageBox = $("national-coverage"), coverageTable = $("national-coverage-by-region");
  const sourceBox = $("national-source-directory"), pageSize = 20;
  let offset = 0, total = 0, records = [], requestNumber = 0, regionNames = {};

  function esc(value) {
    return String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  }
  function safeUrl(value) {
    try { const url = new URL(String(value || "")); return url.protocol === "https:" ? url.href : ""; }
    catch { return ""; }
  }
  async function getJson(url) {
    const response = await fetch(url, {headers: {"Accept":"application/json"}});
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.detail || "Request failed");
    return data;
  }
  function setOptions(select, values, placeholder) {
    select.innerHTML = "<option value=''>" + esc(placeholder) + "</option>" +
      values.map(item => "<option value='" + esc(item.id) + "'>" + esc(item.name) + "</option>").join("");
  }
  async function loadRegions() {
    const data = await getJson("/api/v3/regions");
    const items = (data.regions || []).filter(item => item.kind === "state" || item.kind === "union_territory");
    regionNames = Object.fromEntries(items.map(item => [item.id, item.name]));
    setOptions(region, items, "All India");

    // The legacy eligibility finder also covers every State/UT, not just the
    // handful that happened to be present in its original static HTML.
    const profileState = document.querySelector("#profile select[name='state']");
    if (profileState) {
      const selected = profileState.value;
      profileState.innerHTML = "<option value=''>Choose your State / UT</option>" +
        items.map(item => "<option value='" + esc(item.name) + "'>" + esc(item.name) + "</option>").join("");
      if (items.some(item => item.name === selected)) profileState.value = selected;
    }
  }
  async function loadDistricts() {
    district.disabled = true;
    setOptions(district, [], region.value ? "Loading districts…" : "Select State / UT first");
    if (!region.value) return;
    const data = await getJson("/api/v3/districts?region=" + encodeURIComponent(region.value));
    const items = data.districts || [];
    setOptions(district, items, items.length ? "All districts" : "No verified districts indexed");
    district.disabled = items.length === 0;
  }
  function renderCoverage(data) {
    const rows = data.by_region || [];
    const schemes = rows.reduce((sum, row) => sum + (row.schemes || 0), 0);
    const services = rows.reduce((sum, row) => sum + (row.services || 0), 0);
    const verified = rows.reduce((sum, row) => sum + (row.verified || 0), 0);
    coverageBox.innerHTML =
      "<div class='coverage-stat'><b>" + esc(data.states_total || 0) + "</b><span>States</span></div>" +
      "<div class='coverage-stat'><b>" + esc(data.union_territories_total || 0) + "</b><span>Union Territories</span></div>" +
      "<div class='coverage-stat'><b>" + esc(schemes + services) + "</b><span>Indexed records</span></div>" +
      "<div class='coverage-stat'><b>" + esc(verified) + "</b><span>Verified and public</span></div>" +
      "<p class='coverage-note'>" + esc(schemes) + " schemes · " + esc(services) +
      " services. Empty regions are not yet populated; this is not a claim of exhaustive coverage.</p>";
    coverageTable.innerHTML = "<div class='national-coverage-scroll'><table><thead><tr><th>State / UT</th><th>Schemes</th><th>Services</th><th>Verified</th><th>Review</th></tr></thead><tbody>" +
      rows.filter(row => row.id !== "india").map(row => "<tr><th scope='row'>" + esc(row.name) + "</th><td>" +
      esc(row.schemes || 0) + "</td><td>" + esc(row.services || 0) + "</td><td>" + esc(row.verified || 0) +
      "</td><td>" + esc(row.needs_review || 0) + "</td></tr>").join("") + "</tbody></table></div>";
  }
  function renderSources(sources) {
    sourceBox.innerHTML = "<h4>Official discovery sources</h4><div class='source-directory-grid'>" +
      (sources || []).map(source => {
        const site = safeUrl(source.website_url), docs = safeUrl(source.documentation_url);
        return "<article class='source-directory-card'><b>" + esc(source.name) + "</b><p>" + esc(source.coverage || "") +
          "</p><small>" + esc(source.integration_status || "reference") + "</small><div>" +
          (site ? "<a class='source' target='_blank' rel='noopener noreferrer' href='" + esc(site) + "'>Open ↗</a>" : "") +
          (docs ? "<a class='source' target='_blank' rel='noopener noreferrer' href='" + esc(docs) + "'>API / docs ↗</a>" : "") +
          "</div></article>";
      }).join("") + "</div>";
  }
  function recordCard(record) {
    const sourceLinks = (record.sources || []).map(source => {
      const url = safeUrl(source.url);
      return url ? "<a class='source' target='_blank' rel='noopener noreferrer' href='" + esc(url) + "'>" +
        esc(source.title || source.publisher || "Official source") + " ↗</a>" : "";
    }).join("");
    const official = safeUrl(record.official_url), application = safeUrl(record.application_url);
    const scope = ({central:"Central Government",state:"State Government",union_territory:"Union Territory",district:"District-specific",local_body:"Local government"})[record.scope] || record.scope;
    const place = record.region_id === "india" ? "All India" : (regionNames[record.region_id] || record.region_id) +
      (record.district_name ? " · " + record.district_name : "");
    const items = (list, tag) => "<" + tag + ">" + (list || []).map(item =>
      "<li>" + esc(typeof item === "string" ? item : JSON.stringify(item)) + "</li>").join("") + "</" + tag + ">";
    return "<article class='national-record-card'><div class='national-record-meta'><span class='pill'>" +
      esc(record.record_type === "scheme" ? "Government scheme" : "Citizen service") +
      "</span><span class='verified-label'>✓ Verified record</span></div><h3>" + esc(record.title) +
      "</h3><p class='national-record-summary'>" + esc(record.summary || "") + "</p><p class='field-hint'>" +
      esc(scope) + " · " + esc(place) + " · " + esc(record.department || "") + "</p>" +
      (record.benefits ? "<p><b>Benefits:</b> " + esc(record.benefits) + "</p>" : "") +
      "<details><summary>Eligibility, documents and application steps</summary><h4>Eligibility</h4>" +
      items(record.eligibility,"ul") + "<h4>Required documents</h4>" + items(record.documents,"ul") +
      "<h4>Application steps</h4>" + items(record.steps,"ol") +
      "<p><b>Fees:</b> " + esc(record.fees || "Not specified in the verified record.") + "</p>" +
      "<p><b>Processing time:</b> " + esc(record.processing_time || "Not specified in the verified record.") + "</p>" +
      "<p><b>Validity:</b> " + esc(record.validity || "Not specified in the verified record.") + "</p></details>" +
      "<div class='national-record-actions'>" +
      (application ? "<a class='button small' target='_blank' rel='noopener noreferrer' href='" + esc(application) + "'>Apply / portal ↗</a>" : "") +
      (official ? "<a class='source' target='_blank' rel='noopener noreferrer' href='" + esc(official) + "'>Official information ↗</a>" : "") +
      sourceLinks + "</div></article>";
  }
  async function search(append = false) {
    const requestId = ++requestNumber;
    if (!append) { offset = 0; records = []; recordsBox.innerHTML = "<p>Searching verified records…</p>"; }
    const params = new URLSearchParams({limit:String(pageSize),offset:String(offset)});
    if (type.value) params.set("type", type.value);
    if (region.value) params.set("region", region.value);
    if (district.value) params.set("district", district.value);
    if (query.value.trim()) params.set("q", query.value.trim());
    try {
      const data = await getJson("/api/v3/catalog?" + params.toString());
      if (requestId !== requestNumber) return;
      total = data.total || 0; records = append ? records.concat(data.records || []) : (data.records || []);
      recordsBox.innerHTML = records.length ? records.map(recordCard).join("") :
        "<div class='empty-icon'>✳</div><h3>No verified records found.</h3><p>Try another term or a broader location. Unverified entries remain hidden until reviewed.</p>";
      countBox.textContent = "Showing " + records.length + " of " + total + " verified records.";
      more.hidden = records.length >= total;
    } catch (error) {
      recordsBox.innerHTML = "<p class='admin-error'>" + esc(error.message) + "</p>";
      countBox.textContent = ""; more.hidden = true;
    }
  }
  form.addEventListener("submit", event => { event.preventDefault(); search(false); });
  region.addEventListener("change", async () => {
    try { await loadDistricts(); } catch { district.disabled = true; setOptions(district, [], "Could not load districts"); }
    search(false);
  });
  district.addEventListener("change", () => search(false));
  type.addEventListener("change", () => search(false));
  more.addEventListener("click", () => { offset = records.length; search(true); });
  async function init() {
    try {
      const [coverage, sources] = await Promise.all([getJson("/api/v3/coverage"),getJson("/api/v3/sources"),loadRegions()]);
      renderCoverage(coverage); renderSources(sources.sources || []); search(false);
    } catch (error) { coverageBox.innerHTML = "<p class='admin-error'>" + esc(error.message) + "</p>"; }
  }
  init();
})();
