// CivicFix Frontend Application Logic
// Orchestrated with AWS Strands Agents SDK

let currentSelectedFile = null;
let currentAnalysisData = null;

document.addEventListener("DOMContentLoaded", () => {
  initTabs();
  initDropzone();
  initForm();
  fetchSystemStatus();
  loadRecentCases();

  // Handle URL query parameters for direct tracking (e.g. ?track=CF-XXXX)
  const urlParams = new URLSearchParams(window.location.search);
  const trackId = urlParams.get("track");
  if (trackId) {
    switchTab("trackTab");
    document.getElementById("trackInput").value = trackId;
    trackCase(trackId);
  }
});

/* ---------------- TAB MANAGEMENT ---------------- */
function initTabs() {
  const tabs = document.querySelectorAll(".nav-tab");
  tabs.forEach(tab => {
    tab.addEventListener("click", () => {
      const targetId = tab.dataset.tab;
      switchTab(targetId);
    });
  });
}

function switchTab(targetId) {
  document.querySelectorAll(".nav-tab").forEach(t => {
    t.classList.toggle("active", t.dataset.tab === targetId);
  });
  document.querySelectorAll(".tab-content").forEach(c => {
    c.classList.toggle("active", c.id === targetId);
  });

  if (targetId === "recentTab") {
    loadRecentCases();
  }
}

/* ---------------- SYSTEM STATUS BADGE ---------------- */
async function fetchSystemStatus() {
  try {
    const res = await fetch("/api/system/status");
    if (!res.ok) return;
    const data = await res.json();
    
    const badgeText = document.getElementById("storageModeText");
    const badgeEl = document.getElementById("storageModeBadge");

    if (data.aws_cloud_configured) {
      badgeText.innerHTML = `AWS Mode: <strong>S3 + DynamoDB</strong> (${data.aws_region})`;
      badgeEl.style.borderColor = "rgba(255, 153, 0, 0.4)";
      badgeEl.style.background = "rgba(255, 153, 0, 0.15)";
    } else {
      badgeText.innerHTML = `Storage: <strong>Local Mode</strong> (SQLite)`;
      badgeEl.style.borderColor = "rgba(148, 163, 184, 0.3)";
    }
  } catch (err) {
    console.warn("Could not fetch system status:", err);
  }
}

/* ---------------- IMAGE DROPZONE ---------------- */
function initDropzone() {
  const dropzone = document.getElementById("imageDropzone");
  const fileInput = document.getElementById("imageInput");
  const previewWrapper = document.getElementById("previewWrapper");
  const previewImg = document.getElementById("imagePreview");
  const dropzoneContent = document.getElementById("dropzoneContent");
  const removeBtn = document.getElementById("removeImgBtn");

  ["dragenter", "dragover"].forEach(eventName => {
    dropzone.addEventListener(eventName, (e) => {
      e.preventDefault();
      dropzone.classList.add("drag-over");
    });
  });

  ["dragleave", "drop"].forEach(eventName => {
    dropzone.addEventListener(eventName, (e) => {
      e.preventDefault();
      dropzone.classList.remove("drag-over");
    });
  });

  dropzone.addEventListener("drop", (e) => {
    const files = e.dataTransfer.files;
    if (files && files.length > 0) {
      handleFileSelection(files[0]);
    }
  });

  fileInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files.length > 0) {
      handleFileSelection(e.target.files[0]);
    }
  });

  removeBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    currentSelectedFile = null;
    fileInput.value = "";
    previewImg.src = "";
    previewWrapper.classList.add("hidden");
    dropzoneContent.classList.remove("hidden");
  });
}

function handleFileSelection(file) {
  if (!file.type.startsWith("image/")) {
    alert("Please upload a valid image file (JPG, PNG, WEBP).");
    return;
  }
  currentSelectedFile = file;

  const reader = new FileReader();
  reader.onload = (e) => {
    const previewImg = document.getElementById("imagePreview");
    previewImg.src = e.target.result;
    document.getElementById("dropzoneContent").classList.add("hidden");
    document.getElementById("previewWrapper").classList.remove("hidden");
  };
  reader.readAsDataURL(file);
}

/* ---------------- DEMO QUICK-FILL PRESETS ---------------- */
function applyPreset(type) {
  const desc = document.getElementById("descInput");
  const loc = document.getElementById("locationInput");

  // Create mock sample image using canvas if user hasn't uploaded one
  if (!currentSelectedFile) {
    createSyntheticSampleImage(type);
  }

  if (type === "streetlight") {
    desc.value = "Broken streetlight unlit with sparking exposed electrical wire near the gate.";
    loc.value = "College Main Gate, North Campus";
  } else if (type === "pothole") {
    desc.value = "Deep hazardous pothole in the center lane causing wheel damage and swerving cars.";
    loc.value = "Grand Trunk Expressway, Kilometer 14";
  } else if (type === "garbage") {
    desc.value = "Massive overflowing municipal dumpster with foul waste spilling onto pedestrian sidewalk.";
    loc.value = "Central Market Plaza, Sector 4";
  } else if (type === "water") {
    desc.value = "High-pressure municipal potable water pipeline burst flooding the road.";
    loc.value = "Riverside Avenue & 7th Cross";
  }
}

function createSyntheticSampleImage(category) {
  const canvas = document.createElement("canvas");
  canvas.width = 400;
  canvas.height = 300;
  const ctx = canvas.getContext("2d");

  // Background
  ctx.fillStyle = category === "streetlight" ? "#1e293b" : category === "pothole" ? "#334155" : category === "garbage" ? "#475569" : "#0284c7";
  ctx.fillRect(0, 0, 400, 300);

  // Text label
  ctx.fillStyle = "#ffffff";
  ctx.font = "bold 22px Inter, sans-serif";
  ctx.textAlign = "center";
  ctx.fillText(`CivicFix Incident: ${category.toUpperCase()}`, 200, 140);
  
  ctx.font = "14px JetBrains Mono, monospace";
  ctx.fillStyle = "#cbd5e1";
  ctx.fillText("Real-world Problem Verification Photo", 200, 175);

  canvas.toBlob((blob) => {
    const file = new File([blob], `${category}_sample.jpg`, { type: "image/jpeg" });
    handleFileSelection(file);
  }, "image/jpeg");
}

/* ---------------- REPORT FORM SUBMISSION ---------------- */
function initForm() {
  const form = document.getElementById("reportForm");
  const analyzeBtn = document.getElementById("analyzeBtn");
  const spinner = document.getElementById("analyzeSpinner");
  const btnText = analyzeBtn.querySelector(".btn-text");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    if (!currentSelectedFile) {
      alert("Please upload or select an image of the civic problem.");
      return;
    }

    const description = document.getElementById("descInput").value.trim();
    const location = document.getElementById("locationInput").value.trim();

    // Prepare UI for processing
    analyzeBtn.disabled = true;
    spinner.classList.remove("hidden");
    btnText.textContent = "AWS Strands Agent Analyzing...";

    // Reset results & activity feed
    document.getElementById("analysisCard").classList.add("hidden");
    document.getElementById("successCard").classList.add("hidden");
    const feed = document.getElementById("activityFeed");
    feed.innerHTML = `
      <div class="activity-step in-progress">
        <span class="step-icon">⚙️</span>
        <div class="step-content">
          <div class="step-title-line">
            <span class="step-title">Initializing AWS Strands Agent</span>
            <span class="step-tool">Strands SDK</span>
          </div>
          <span class="step-detail">Orchestrator loading tools and preparing context...</span>
        </div>
      </div>
    `;

    try {
      const formData = new FormData();
      formData.append("image", currentSelectedFile);
      formData.append("description", description);
      formData.append("location", location);

      const res = await fetch("/api/analyze", {
        method: "POST",
        body: formData
      });

      if (!res.ok) {
        const errData = await res.json();
        throw new Error(errData.detail || "Analysis request failed.");
      }

      const data = await res.json();
      currentAnalysisData = data;

      // Render agent step progression
      renderAgentSteps(data.analysis.agent_steps);

      // Render analysis card
      renderAnalysisCard(data.analysis, data.image_path);

    } catch (err) {
      alert("Error: " + err.message);
      feed.innerHTML += `
        <div class="activity-step">
          <span class="step-icon">❌</span>
          <div class="step-content">
            <span class="step-title">Analysis Interrupted</span>
            <span class="step-detail">${err.message}</span>
          </div>
        </div>
      `;
    } finally {
      analyzeBtn.disabled = false;
      spinner.classList.add("hidden");
      btnText.textContent = "Analyze & Report with AWS Strands Agent";
    }
  });

  // Create Official Report Button
  document.getElementById("createReportBtn").addEventListener("click", async () => {
    if (!currentAnalysisData) return;

    const btn = document.getElementById("createReportBtn");
    btn.disabled = true;
    btn.innerHTML = `<span>Creating Case via Strands...</span>`;

    try {
      const payload = {
        title: currentAnalysisData.analysis.title,
        description: currentAnalysisData.user_description || currentAnalysisData.analysis.title,
        category: currentAnalysisData.analysis.category,
        priority: currentAnalysisData.analysis.priority,
        location: currentAnalysisData.location || "Public Facility",
        image_path: currentAnalysisData.image_path,
        reason: currentAnalysisData.analysis.reason
      };

      const res = await fetch("/api/cases", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });

      if (!res.ok) {
        const errData = await res.json();
        throw new Error(errData.detail || "Case creation failed");
      }

      const caseData = await res.json();

      // Append case creation steps to activity feed
      renderAgentSteps(caseData.agent_steps, true);

      // Show success card
      showSuccessCard(caseData.case_id, caseData.status);

      // Refresh community feed
      loadRecentCases();

    } catch (err) {
      alert("Failed to create case: " + err.message);
    } finally {
      btn.disabled = false;
      btn.innerHTML = `<span>CREATE OFFICIAL REPORT</span>`;
    }
  });

  // Track Now Button on Success Card
  document.getElementById("trackNowBtn").addEventListener("click", () => {
    const caseId = document.getElementById("createdCaseId").textContent;
    switchTab("trackTab");
    document.getElementById("trackInput").value = caseId;
    trackCase(caseId);
  });

  // Copy Case ID Button
  document.getElementById("copyCaseBtn").addEventListener("click", () => {
    const caseId = document.getElementById("createdCaseId").textContent;
    navigator.clipboard.writeText(caseId).then(() => {
      const btn = document.getElementById("copyCaseBtn");
      btn.textContent = "✓ Copied!";
      setTimeout(() => { btn.textContent = "📋 Copy"; }, 2000);
    });
  });

  // Track Tab Search
  document.getElementById("trackSearchBtn").addEventListener("click", () => {
    const caseId = document.getElementById("trackInput").value.trim();
    if (caseId) trackCase(caseId);
  });

  document.getElementById("trackInput").addEventListener("keypress", (e) => {
    if (e.key === "Enter") {
      const caseId = document.getElementById("trackInput").value.trim();
      if (caseId) trackCase(caseId);
    }
  });
}

/* ---------------- AGENT ACTIVITY STREAMER ---------------- */
function renderAgentSteps(steps, append = false) {
  const feed = document.getElementById("activityFeed");
  if (!append) {
    feed.innerHTML = "";
  }

  steps.forEach((s) => {
    const stepEl = document.createElement("div");
    stepEl.className = `activity-step ${s.status || 'completed'}`;
    stepEl.innerHTML = `
      <span class="step-icon">✓</span>
      <div class="step-content">
        <div class="step-title-line">
          <span class="step-title">${escapeHtml(s.step)}</span>
          <span class="step-tool">${escapeHtml(s.tool)}</span>
        </div>
        <span class="step-detail">${escapeHtml(s.detail)}</span>
      </div>
    `;
    feed.appendChild(stepEl);
  });

  feed.scrollTop = feed.scrollHeight;
}

/* ---------------- RENDER ANALYSIS CARD ---------------- */
function renderAnalysisCard(analysis, imagePath) {
  const card = document.getElementById("analysisCard");
  card.classList.remove("hidden");

  document.getElementById("analysisTitle").textContent = analysis.title;
  document.getElementById("analysisCategory").textContent = analysis.category;
  document.getElementById("analysisPriorityText").textContent = analysis.priority;

  const badge = document.getElementById("priorityBadge");
  badge.textContent = analysis.priority;
  badge.className = `priority-badge ${analysis.priority}`;

  document.getElementById("analysisReason").textContent = analysis.reason;

  const hazardsList = document.getElementById("hazardsList");
  hazardsList.innerHTML = "";
  if (analysis.identified_hazards && analysis.identified_hazards.length > 0) {
    analysis.identified_hazards.forEach(h => {
      const li = document.createElement("li");
      li.textContent = h;
      hazardsList.appendChild(li);
    });
    document.getElementById("hazardsBox").classList.remove("hidden");
  } else {
    document.getElementById("hazardsBox").classList.add("hidden");
  }

  card.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

/* ---------------- SUCCESS CARD ---------------- */
function showSuccessCard(caseId, status) {
  document.getElementById("analysisCard").classList.add("hidden");
  const successCard = document.getElementById("successCard");
  successCard.classList.remove("hidden");

  document.getElementById("createdCaseId").textContent = caseId;
  document.getElementById("createdStatus").textContent = status;

  successCard.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

/* ---------------- CASE TRACKING ---------------- */
async function trackCase(caseId) {
  try {
    const res = await fetch(`/api/cases/${encodeURIComponent(caseId)}`);
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Case not found");
    }

    const data = await res.json();
    const caseObj = data.case;
    const timeline = data.timeline;

    const detailsCard = document.getElementById("caseDetailsCard");
    detailsCard.classList.remove("hidden");

    document.getElementById("trackCaseId").textContent = caseObj.case_id;
    document.getElementById("trackCaseTitle").textContent = caseObj.title;
    document.getElementById("trackCategory").textContent = caseObj.category;
    document.getElementById("trackLocation").textContent = caseObj.location;
    document.getElementById("trackCreatedAt").textContent = new Date(caseObj.created_at).toLocaleString();
    document.getElementById("trackStorageEngine").textContent = data.storage_mode || "Local Development SQLite";
    document.getElementById("trackDescription").textContent = caseObj.description;
    document.getElementById("trackReason").textContent = caseObj.reason || "Case evaluated by CivicFix Agent.";

    const pBadge = document.getElementById("trackPriorityBadge");
    pBadge.textContent = caseObj.priority;
    pBadge.className = `priority-badge ${caseObj.priority}`;

    const sPill = document.getElementById("trackStatusPill");
    sPill.textContent = caseObj.status;

    const imgEl = document.getElementById("trackImage");
    imgEl.src = caseObj.image_path;

    // Render Stepper
    renderTimelineStepper(timeline);

    detailsCard.scrollIntoView({ behavior: "smooth" });

  } catch (err) {
    alert("Tracking Error: " + err.message);
  }
}

function renderTimelineStepper(timeline) {
  const container = document.getElementById("stepperContainer");
  container.innerHTML = "";

  timeline.forEach((step, idx) => {
    const node = document.createElement("div");
    node.className = `step-node ${step.state}`;
    
    let icon = idx + 1;
    if (step.state === "completed") icon = "✓";

    node.innerHTML = `
      <div class="node-circle">${icon}</div>
      <div class="node-title">${escapeHtml(step.title)}</div>
      <div class="node-sub">${escapeHtml(step.description)}</div>
      ${step.timestamp ? `<div class="node-sub font-mono">${new Date(step.timestamp).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</div>` : ""}
    `;
    container.appendChild(node);
  });
}

/* ---------------- COMMUNITY FEED ---------------- */
async function loadRecentCases() {
  const grid = document.getElementById("recentCasesGrid");
  try {
    const res = await fetch("/api/cases?limit=12");
    if (!res.ok) return;
    const data = await res.json();
    
    if (!data.cases || data.cases.length === 0) {
      grid.innerHTML = `<p class="loading-text">No cases recorded yet. Submit the first report above!</p>`;
      return;
    }

    grid.innerHTML = "";
    data.cases.forEach(c => {
      const card = document.createElement("div");
      card.className = "recent-case-card";
      card.onclick = () => {
        switchTab("trackTab");
        document.getElementById("trackInput").value = c.case_id;
        trackCase(c.case_id);
      };

      card.innerHTML = `
        <div class="flex-between" style="margin-bottom: 0.5rem;">
          <span class="case-id-title">${escapeHtml(c.case_id)}</span>
          <span class="priority-badge ${c.priority}" style="font-size: 0.7rem; padding: 0.15rem 0.5rem;">${escapeHtml(c.priority)}</span>
        </div>
        <h4 style="font-size: 0.95rem; margin-bottom: 0.35rem;">${escapeHtml(c.title)}</h4>
        <p style="font-size: 0.8rem; color: var(--text-muted); margin-bottom: 0.5rem;">📍 ${escapeHtml(c.location)}</p>
        <div class="flex-between" style="font-size: 0.75rem; border-top: 1px solid var(--border); padding-top: 0.5rem;">
          <span class="category-tag">${escapeHtml(c.category)}</span>
          <span class="status-pill" style="font-size: 0.7rem;">${escapeHtml(c.status)}</span>
        </div>
      `;
      grid.appendChild(card);
    });
  } catch (err) {
    grid.innerHTML = `<p class="loading-text">Could not load community feed.</p>`;
  }
}

/* ---------------- HELPER ---------------- */
function escapeHtml(str) {
  if (!str) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}
