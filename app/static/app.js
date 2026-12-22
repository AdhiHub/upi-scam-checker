const VERDICT_COPY = {
  clean: { title: "✅ No reports found", cls: "clean" },
  caution: { title: "⚠️ Caution — at least one report", cls: "caution" },
  danger: { title: "🚫 Danger — multiple scam reports", cls: "danger" },
};

const PHONE_RE = /^(\+?91[\s-]?)?[6-9]\d{9}$/;
const UPI_RE = /^[\w.-]{2,}@[a-zA-Z]{2,}$/;

function showResult(el, html, cls) {
  el.className = `result ${cls}`;
  el.innerHTML = html;
}

function setLoading(button, isLoading) {
  button.disabled = isLoading;
  button.classList.toggle("loading", isLoading);
}

function setProgress(state) {
  const bar = document.getElementById("progress-bar");
  if (state === "start") {
    bar.className = "progress-bar active";
  } else {
    bar.className = "progress-bar done";
  }
}

// Smart identifier-type indicator — shows a small "Phone" / "UPI ID" chip
// as the user types, so they get instant feedback that their input is recognized.
const identifierInput = document.getElementById("identifier");
const typeChip = document.getElementById("type-chip");

identifierInput.addEventListener("input", () => {
  const value = identifierInput.value.trim();
  if (PHONE_RE.test(value.replace(/[\s-]/g, ""))) {
    typeChip.textContent = "📱 Phone";
    typeChip.classList.remove("hidden");
  } else if (UPI_RE.test(value)) {
    typeChip.textContent = "💳 UPI ID";
    typeChip.classList.remove("hidden");
  } else {
    typeChip.classList.add("hidden");
  }
});

document.getElementById("check-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const identifier = document.getElementById("identifier").value.trim();
  const resultEl = document.getElementById("result");
  const button = e.target.querySelector("button");

  setLoading(button, true);
  setProgress("start");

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
    resultEl.scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (err) {
    showResult(resultEl, "Couldn't reach the server. Please try again.", "error");
  } finally {
    setLoading(button, false);
    setProgress("done");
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
  setProgress("start");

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
    typeChip.classList.add("hidden");
  } catch (err) {
    showResult(resultEl, "Couldn't reach the server. Please try again.", "error");
  } finally {
    setLoading(button, false);
    setProgress("done");
  }
});
