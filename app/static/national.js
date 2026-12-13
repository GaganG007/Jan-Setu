(() => {
  const regionSelect = document.querySelector("#national-region");
  const assistantRegionSelect = document.querySelector("#assistant-region");
  const assistantDistrictSelect = document.querySelector("#assistant-district");
  const directoryDistrictSelect = document.querySelector("#national-district");
  const regionNames = new Map();
  const form = document.querySelector("#national-catalog-form");
  const recordsBox = document.querySelector("#national-records");
  const coverageBox = document.querySelector("#national-coverage");
  const sourcesBox = document.querySelector("#national-source-directory");
  const coverageByRegionBox = document.querySelector("#national-coverage-by-region");
  const resultCountBox = document.querySelector("#national-result-count");
  const loadMoreButton = document.querySelector("#national-load-more");
  const localityRegionSelect = document.querySelector("#locality-region");
  const localityForm = document.querySelector("#locality-form");
  const localityResults = document.querySelector("#locality-results");
  const localityCount = document.querySelector("#locality-result-count");
  const localityLoadMore = document.querySelector("#locality-load-more");
  const pageSize = 30;
  let localityOffset = 0;
  let localityTotal = 0;
  let currentOffset = 0;
  let currentTotal = 0;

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
    (data.regions || []).forEach(region => regionNames.set(region.id, region.name));
    populateRegionSelect(regionSelect, data.regions || [], "All indexed regions", true);
    populateRegionSelect(assistantRegionSelect, data.regions || [], "Ask me when location is needed", true);
    if (localityRegionSelect) populateRegionSelect(localityRegionSelect, data.regions || [], "Select State / UT", false);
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

  async function loadDirectoryDistricts(regionId) {
    if (!directoryDistrictSelect) return;
    directoryDistrictSelect.replaceChildren();
    const first = document.createElement("option");
    first.value = "";
    first.textContent = regionId ? "All districts" : "Choose State/UT first";
    directoryDistrictSelect.append(first);
    directoryDistrictSelect.disabled = !regionId || regionId === "india";
    if (!regionId || regionId === "india") return;
    try {
      const response = await fetch("/api/v3/districts?region=" + encodeURIComponent(regionId));
      if (!response.ok) throw new Error("Could not load districts.");
      const data = await response.json();
      (data.districts || []).forEach(district => {
        const option = document.createElement("option");
        option.value = district.id;
        option.textContent = district.name;
        directoryDistrictSelect.append(option);
      });
    } catch (error) {
      first.textContent = "District list unavailable";
    }
  }

  async function loadCoverage() {
    try {
      const response = await fetch("/api/v3/coverage");
      if (!response.ok) throw new Error("Coverage unavailable");
      const data = await response.json();
      const rows = data.by_region || [];
      const verified = rows.reduce((total, region) => total + Number(region.verified || 0), 0);
      const review = rows.reduce((total, region) => total + Number(region.needs_review || 0), 0);
      const outdated = rows.reduce((total, region) => total + Number(region.outdated || 0), 0);
      coverageBox.innerHTML =
        "<b>" + escapeHtml(data.states_total) + " States · " +
        escapeHtml(data.union_territories_total) + " UTs</b>" +
        "<span>" + escapeHtml(verified) + " schemes/services verified · " +
        escapeHtml(review) + " awaiting review · " +
        escapeHtml(data.verified_location_units || 0) + " location codes verified</span>";

      if (coverageByRegionBox) {
        coverageByRegionBox.innerHTML =
          "<div class='national-coverage-scroll'><table><thead><tr>" +
          "<th>Region</th><th>Schemes</th><th>Services</th><th>Location codes</th><th>Verified</th><th>Review</th><th>Outdated</th>" +
          "</tr></thead><tbody>" +
          rows.map(region => {
            const label = regionNames.get(region.id) || (region.id === "india" ? "Central / All India" : region.id);
            return "<tr><th scope='row'>" + escapeHtml(label) + "</th>" +
              "<td>" + escapeHtml(region.schemes || 0) + "</td>" +
              "<td>" + escapeHtml(region.services || 0) + "</td>" +
              "<td>" + escapeHtml(region.locations || 0) + "</td>" +
              "<td>" + escapeHtml(region.verified || 0) + "</td>" +
              "<td>" + escapeHtml(region.needs_review || 0) + "</td>" +
              "<td>" + escapeHtml(region.outdated || 0) + "</td></tr>";
          }).join("") +
          "</tbody></table></div>";
      }
    } catch (error) {
      coverageBox.textContent = "Coverage statistics are currently unavailable.";
      if (coverageByRegionBox) coverageByRegionBox.textContent = "Regional coverage is currently unavailable.";
    }
  }

  function renderItems(items) {
    if (!Array.isArray(items) || !items.length) return "<p class='national-missing'>Not specified in the verified record.</p>";
    return "<ul>" + items.map(item => {
      const value = typeof item === "string" ? item : JSON.stringify(item);
      return "<li>" + escapeHtml(value) + "</li>";
    }).join("") + "</ul>";
  }

  function renderRecords(data, append = false) {
    const records = data.records || [];
    if (!records.length) {
      if (!append) {
        recordsBox.innerHTML =
          "<div class='national-empty'><b>No verified records match this search yet.</b>" +
          "<p>Unverified imports are not shown as confirmed public guidance. You can browse official directories while the reviewed catalogue expands.</p>" +
          "<a target='_blank' rel='noopener noreferrer' href='https://www.myscheme.gov.in/'>myScheme ↗</a> · " +
          "<a target='_blank' rel='noopener noreferrer' href='https://web.umang.gov.in/'>UMANG ↗</a> · " +
          "<a target='_blank' rel='noopener noreferrer' href='https://www.india.gov.in/services/'>National Portal Services ↗</a></div>";
      }
      return;
    }
    const cards = records.map(record => {
      const source = (record.sources || [])[0] || {};
      const applicationUrl = safeUrl(record.application_url);
      const officialUrl = safeUrl(record.official_url || source.url);
      const regionLabel = regionNames.get(record.region_id) || record.region_id || record.scope;
      const localLabel = record.district_name ? " · " + record.district_name : "";
      const typeLabel = record.record_type === "service" ? "Government service" : "Government scheme";
      const meta = [typeLabel, regionLabel + localLabel, record.department, record.category].filter(Boolean).map(escapeHtml).join(" · ");
      const sourceLinks = (record.sources || []).map(item => {
        const href = safeUrl(item.url);
        return href ? "<a target='_blank' rel='noopener noreferrer' href='" + escapeHtml(href) + "'>" +
          escapeHtml(item.title || item.publisher || "Official source") + " ↗</a>" : "";
      }).filter(Boolean).join(" · ");
      const detail = "<details class='national-record-details'><summary>Eligibility, documents and application process</summary>" +
        "<h5>Eligibility</h5>" + renderItems(record.eligibility) +
        "<h5>Required documents</h5>" + renderItems(record.documents) +
        "<h5>Application steps</h5>" + renderItems(record.steps) +
        "<dl class='national-record-facts'>" +
        "<div><dt>Benefits</dt><dd>" + escapeHtml(record.benefits || "Not specified in the verified record.") + "</dd></div>" +
        "<div><dt>Fees</dt><dd>" + escapeHtml(record.fees || "Not specified in the verified record.") + "</dd></div>" +
        "<div><dt>Processing time</dt><dd>" + escapeHtml(record.processing_time || "Not specified in the verified record.") + "</dd></div>" +
        "<div><dt>Validity</dt><dd>" + escapeHtml(record.validity || "Not specified in the verified record.") + "</dd></div>" +
        "</dl></details>";
      return "<article class='national-record-card'>" +
        "<div class='national-record-meta'>" + meta + "</div>" +
        "<h4>" + escapeHtml(record.title) + "</h4>" +
        "<p>" + escapeHtml(record.summary) + "</p>" + detail +
        "<div class='national-record-footer'>" +
        "<span>Verified " + escapeHtml(record.last_verified || "date unavailable") + "</span>" +
        "<span>" + (applicationUrl ? "<a target='_blank' rel='noopener noreferrer' href='" + escapeHtml(applicationUrl) + "'>Apply / service portal ↗</a>" : "") +
        (officialUrl ? " · <a target='_blank' rel='noopener noreferrer' href='" + escapeHtml(officialUrl) + "'>Official source ↗</a>" : "") + "</span>" +
        "</div><div class='national-card-sources'>" + sourceLinks + "</div></article>";
    }).join("");
    if (append) recordsBox.insertAdjacentHTML("beforeend", cards);
    else recordsBox.innerHTML = cards;
  }

  async function searchCatalog(event) {
    if (event) event.preventDefault();
    currentOffset = 0;
    currentTotal = 0;
    await fetchCatalogPage(false);
  }

  async function fetchCatalogPage(append) {
    const params = new URLSearchParams();
    const type = document.querySelector("#national-type").value;
    const region = regionSelect.value;
    const district = directoryDistrictSelect?.value || "";
    const query = document.querySelector("#national-query").value.trim();
    if (type) params.set("type", type);
    if (region) params.set("region", region);
    if (district) params.set("district", district);
    if (query) params.set("q", query);
    params.set("limit", String(pageSize));
    params.set("offset", String(currentOffset));

    if (!append) {
      recordsBox.innerHTML = "<p>Searching verified national records…</p>";
      if (resultCountBox) resultCountBox.textContent = "";
    }
    if (loadMoreButton) loadMoreButton.disabled = true;
    try {
      const response = await fetch("/api/v3/catalog?" + params.toString());
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Directory search failed.");
      renderRecords(data, append);
      currentOffset += (data.records || []).length;
      currentTotal = Number(data.total || 0);
      if (resultCountBox) {
        resultCountBox.textContent = "Showing " + currentOffset + " of " + currentTotal + " verified records";
      }
      if (loadMoreButton) {
        loadMoreButton.hidden = currentOffset >= currentTotal;
        loadMoreButton.disabled = false;
      }
    } catch (error) {
      if (!append) recordsBox.textContent = error.message || "Directory search failed. Please retry.";
      else if (resultCountBox) resultCountBox.textContent = error.message || "Could not load more records.";
      if (loadMoreButton) loadMoreButton.disabled = false;
    }
  }

  function renderLocalities(data, append = false) {
    const records = data.records || [];
    if (!records.length) {
      if (!append && localityResults) {
        localityResults.innerHTML = "<div class='national-empty'><b>No verified LGD locality records are indexed for this selection yet.</b>" +
          "<p>JanSethu does not invent district or Panchayat codes. Import the official LGD dataset through the protected admin desk after checking its publisher metadata.</p>" +
          "<a target='_blank' rel='noopener noreferrer' href='https://lgdirectory.gov.in/'>Local Government Directory ↗</a> · " +
          "<a target='_blank' rel='noopener noreferrer' href='https://data.gov.in/catalog/local-government-directory-lgd'>Open Government Data LGD catalogue ↗</a></div>";
      }
      return;
    }
    const cards = records.map(record => {
      const region = regionNames.get(record.region_id) || record.region_id;
      const sourceUrl = safeUrl(record.source_url);
      return "<article class='locality-card'><div class='national-record-meta'>" +
        escapeHtml(record.unit_type.replaceAll("_"," ")) + " · " + escapeHtml(region) + "</div>" +
        "<h5>" + escapeHtml(record.name_english) + (record.name_local ? " / " + escapeHtml(record.name_local) : "") + "</h5>" +
        "<p>LGD code: <b>" + escapeHtml(record.lgd_code) + "</b>" +
        (record.district_name ? " · District: " + escapeHtml(record.district_name) : "") +
        (record.parent_lgd_code ? " · Parent code: " + escapeHtml(record.parent_lgd_code) : "") + "</p>" +
        "<div class='national-record-footer'><span>Verified " + escapeHtml(record.last_verified || "date unavailable") + "</span>" +
        (sourceUrl ? "<a target='_blank' rel='noopener noreferrer' href='" + escapeHtml(sourceUrl) + "'>LGD dataset source ↗</a>" : "") +
        "</div></article>";
    }).join("");
    if (append) localityResults.insertAdjacentHTML("beforeend", cards);
    else localityResults.innerHTML = cards;
  }

  async function searchLocalities(event) {
    if (event) event.preventDefault();
    localityOffset = 0;
    localityTotal = 0;
    await fetchLocalities(false);
  }

  async function fetchLocalities(append) {
    if (!localityResults) return;
    const region = localityRegionSelect?.value || "";
    if (!region) {
      localityResults.innerHTML = "<p>Select a State/UT to browse the verified LGD directory.</p>";
      if (localityCount) localityCount.textContent = "";
      if (localityLoadMore) localityLoadMore.hidden = true;
      return;
    }
    const params = new URLSearchParams({region,limit:String(pageSize),offset:String(localityOffset)});
    const type = document.querySelector("#locality-type")?.value || "";
    const query = document.querySelector("#locality-query")?.value.trim() || "";
    if (type) params.set("type",type);
    if (query) params.set("q",query);
    if (!append) localityResults.innerHTML = "<p>Searching verified LGD location codes…</p>";
    if (localityLoadMore) localityLoadMore.disabled = true;
    try {
      const response = await fetch("/api/v3/locations?"+params.toString());
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Could not search the LGD directory.");
      renderLocalities(data,append);
      localityOffset += (data.records || []).length;
      localityTotal = Number(data.total || 0);
      if (localityCount) localityCount.textContent = "Showing " + localityOffset + " of " + localityTotal + " verified locality units";
      if (localityLoadMore) {
        localityLoadMore.hidden = localityOffset >= localityTotal;
        localityLoadMore.disabled = false;
      }
    } catch(error) {
      if (!append) localityResults.textContent = error.message;
      if (localityLoadMore) localityLoadMore.disabled = false;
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
  loadMoreButton?.addEventListener("click", () => fetchCatalogPage(true));
  localityForm?.addEventListener("submit", searchLocalities);
  localityRegionSelect?.addEventListener("change", () => searchLocalities());
  document.querySelector("#locality-type")?.addEventListener("change", () => searchLocalities());
  localityLoadMore?.addEventListener("click", () => fetchLocalities(true));
  regionSelect.addEventListener("change", async () => {
    await loadDirectoryDistricts(regionSelect.value);
    searchCatalog();
  });
  directoryDistrictSelect?.addEventListener("change", () => searchCatalog());
  assistantRegionSelect.addEventListener("change", () => loadDistricts(assistantRegionSelect.value));
  document.querySelector(".assistant-suggestions")?.addEventListener("click", event => {
    const button = event.target.closest("[data-assistant-query]");
    if (!button) return;
    const queryInput = document.querySelector("#assistant-query");
    const assistantForm = document.querySelector("#assistant-form");
    if (queryInput && assistantForm) {
      queryInput.value = button.dataset.assistantQuery || "";
      assistantForm.requestSubmit();
    }
  });
  document.querySelector("#national-type").addEventListener("change", () => searchCatalog());
  loadRegions().then(() => {
    loadCoverage();
    loadSources();
    loadDistricts(assistantRegionSelect.value);
    loadDirectoryDistricts(regionSelect.value);
    searchCatalog();
  }).catch(error => {
    coverageBox.textContent = error.message;
  });
})();
