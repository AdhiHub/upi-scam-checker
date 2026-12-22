const VERDICT_COPY = {
  clean: { title: "✅ No reports found", cls: "clean" },
  caution: { title: "⚠️ Caution — at least one report", cls: "caution" },
  danger: { title: "🚫 Danger — multiple scam reports", cls: "danger" },
};

function showResult(el, html, cls) {
  el.className = `result ${cls}`;
  el.innerHTML = html;
}

function setLoading(button, isLoading) {
  button.disabled = isLoading;
  button.classList.toggle("loading", isLoading);
}

document.getElementById("check-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const identifier = document.getElementById("identifier").value.trim();
  const resultEl = document.getElementById("result");
  const button = e.target.querySelector("button");

  setLoading(button, true);

  try {
    const res = await fetch(`/check/${encodeURIComponent(identifier)}`);
    const data = await res.json();

    if (!res.ok) {
      showResult(resultEl, data.detail || "Something went wrong. Please try again.", "error");
      return;
    }

    const copy = VERDICT_COPY[data.verdict];
    let html = `<h3>${copy.title}</h3><p>${data.report_count} report(s) for <strong>${data.identifier}</strong></p>`;

    if (data.reports.length > 0) {
      html += "<ul>";
      for (const r of data.reports.slice(0, 5)) {
        html += `<li><strong>${r.category.replace(/_/g, " ")}</strong>${r.description ? `: ${r.description}` : ""}</li>`;
      }
      html += "</ul>";
    }

    showResult(resultEl, html, copy.cls);
  } catch (err) {
    showResult(resultEl, "Couldn't reach the server. Please try again.", "error");
  } finally {
    setLoading(button, false);
  }
});

document.getElementById("report-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const identifier = document.getElementById("r-identifier").value.trim();
  const category = document.getElementById("r-category").value;
  const description = document.getElementById("r-description").value.trim();
  const resultEl = document.getElementById("report-result");
  const button = e.target.querySelector("button");

  setLoading(button, true);

  try {
    const res = await fetch("/report", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ identifier, category, description: description || null }),
    });
    const data = await res.json();

    if (!res.ok) {
      showResult(resultEl, data.detail || "Couldn't submit the report. Please try again.", "error");
      return;
    }

    showResult(resultEl, "Thanks — your report has been recorded and will help others.", "clean");
    e.target.reset();
  } catch (err) {
    showResult(resultEl, "Couldn't reach the server. Please try again.", "error");
  } finally {
    setLoading(button, false);
  }
});
