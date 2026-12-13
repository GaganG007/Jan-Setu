(() => {
  const regionSelect = document.querySelector("#national-region");
  const assistantRegionSelect = document.querySelector("#assistant-region");
  const assistantDistrictSelect = document.querySelector("#assistant-district");
  const form = document.querySelector("#national-catalog-form");
  const recordsBox = document.querySelector("#national-records");
  const coverageBox = document.querySelector("#national-coverage");
  const sourcesBox = document.querySelector("#national-source-directory");

  if (!regionSelect || !assistantRegionSelect || !form || !recordsBox) return;

  const escapeHtml = (value) => String(value ?? "").replace(/[&<>"']/g, character => ({
    "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"
  })[character]);

  const safeUrl = (value) => {
    try {
      const url = new URL(value);
      return url.protocol === "https:" ? url.href : "";
    } catch (error) {
      return "";
    }
  };

  function populateRegionSelect(select, regions, firstLabel, includeCentral) {
    select.replaceChildren();
    const first = document.createElement("option");
    first.value = "";
    first.textContent = firstLabel;
    select.append(first);
    regions.filter(region => region.id !== "india").forEach(region => {
      const option = document.createElement("option");
      option.value = region.id;
      option.textContent = region.name + (region.kind === "union_territory" ? " (UT)" : "");
      select.append(option);
    });
    if (includeCentral) {
      const option = document.createElement("option");
      option.value = "india";
      option.textContent = "Central Government / All India";
      select.insertBefore(option, select.children[1] || null);
    }
  }

  async function loadRegions() {
    const response = await fetch("/api/v3/regions");
    if (!response.ok) throw new Error("Could not load the India region directory.");
    const data = await response.json();
    populateRegionSelect(regionSelect, data.regions || [], "All indexed regions", true);
    populateRegionSelect(assistantRegionSelect, data.regions || [], "Ask me when location is needed", true);
  }

  async function loadDistricts(regionId) {
    if (!assistantDistrictSelect) return;
    assistantDistrictSelect.replaceChildren();
    const first = document.createElement("option");
    first.value = "";
    first.textContent = regionId ? "Select district if applicable" : "Select your State/UT first";
    assistantDistrictSelect.append(first);
    assistantDistrictSelect.disabled = !regionId;
    if (!regionId || regionId === "india") return;
    try {
      const response = await fetch("/api/v3/districts?region=" + encodeURIComponent(regionId));
      if (!response.ok) throw new Error("Could not load districts.");
      const data = await response.json();
      (data.districts || []).forEach(district => {
        const option = document.createElement("option");
        option.value = district.id;
        option.textContent = district.name;
        assistantDistrictSelect.append(option);
      });
    } catch (error) {
      first.textContent = "District options unavailable";
    }
  }

  async function loadCoverage() {
    try {
      const response = await fetch("/api/v3/coverage");
      if (!response.ok) throw new Error("Coverage unavailable");
      const data = await response.json();
      const verified = (data.by_region || []).reduce((total, region) => total + Number(region.verified || 0), 0);
      const review = (data.by_region || []).reduce((total, region) => total + Number(region.needs_review || 0), 0);
      coverageBox.innerHTML =
        "<b>" + escapeHtml(data.states_total) + " States · " +
        escapeHtml(data.union_territories_total) + " UTs</b>" +
        "<span>" + escapeHtml(verified) + " verified · " +
        escapeHtml(review) + " awaiting review</span>";
    } catch (error) {
      coverageBox.textContent = "Coverage statistics are currently unavailable.";
    }
  }

  function renderRecords(data) {
    const records = data.records || [];
    if (!records.length) {
      recordsBox.innerHTML =
        "<div class='national-empty'><b>No verified records match this search yet.</b>" +
        "<p>We do not show unverified imports as confirmed public guidance. Browse official directories while JanSethu expands its reviewed catalogue.</p>" +
        "<a target='_blank' rel='noopener noreferrer' href='https://www.myscheme.gov.in/'>myScheme ↗</a> · " +
        "<a target='_blank' rel='noopener noreferrer' href='https://web.umang.gov.in/'>UMANG ↗</a> · " +
        "<a target='_blank' rel='noopener noreferrer' href='https://www.india.gov.in/services/'>National Portal Services ↗</a></div>";
      return;
    }
    recordsBox.innerHTML = records.map(record => {
      const source = (record.sources || [])[0] || {};
      const url = safeUrl(record.application_url || record.official_url || source.url);
      const regionLabel = record.region_name || record.region_id || record.scope;
      const typeLabel = record.record_type === "service" ? "Government service" : "Government scheme";
      const meta = [typeLabel, regionLabel, record.department, record.category].filter(Boolean).map(escapeHtml).join(" · ");
      return "<article class='national-record-card'>" +
        "<div class='national-record-meta'>" + meta + "</div>" +
        "<h4>" + escapeHtml(record.title) + "</h4>" +
        "<p>" + escapeHtml(record.summary) + "</p>" +
        "<div class='national-record-footer'>" +
        "<span>Verified " + escapeHtml(record.last_verified || "date unavailable") + "</span>" +
        (url ? "<a target='_blank' rel='noopener noreferrer' href='" + escapeHtml(url) + "'>Official source ↗</a>" : "") +
        "</div></article>";
    }).join("");
  }

  async function searchCatalog(event) {
    if (event) event.preventDefault();
    recordsBox.innerHTML = "<p>Searching verified national records…</p>";
    const params = new URLSearchParams();
    const type = document.querySelector("#national-type").value;
    const region = regionSelect.value;
    const query = document.querySelector("#national-query").value.trim();
    if (type) params.set("type", type);
    if (region) params.set("region", region);
    if (query) params.set("q", query);
    params.set("limit", "30");
    try {
      const response = await fetch("/api/v3/catalog?" + params.toString());
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Directory search failed.");
      renderRecords(data);
    } catch (error) {
      recordsBox.textContent = error.message || "Directory search failed. Please retry.";
    }
  }

  async function loadSources() {
    if (!sourcesBox) return;
    try {
      const response = await fetch("/api/v3/sources");
      if (!response.ok) return;
      const data = await response.json();
      sourcesBox.innerHTML = "<h4>Official discovery directories</h4>" +
        (data.sources || []).map(source => {
          const url = safeUrl(source.website_url);
          return "<a class='national-source-link' target='_blank' rel='noopener noreferrer' href='" +
            escapeHtml(url) + "'><b>" + escapeHtml(source.name) + "</b><span>" +
            escapeHtml(source.coverage) + "</span></a>";
        }).join("");
    } catch (error) {
      sourcesBox.textContent = "";
    }
  }

  form.addEventListener("submit", searchCatalog);
  regionSelect.addEventListener("change", () => searchCatalog());
  assistantRegionSelect.addEventListener("change", () => loadDistricts(assistantRegionSelect.value));
  document.querySelector("#national-type").addEventListener("change", () => searchCatalog());
  loadRegions().then(() => {
    loadCoverage();
    loadSources();
    loadDistricts(assistantRegionSelect.value);
    searchCatalog();
  }).catch(error => {
    coverageBox.textContent = error.message;
  });
})();
