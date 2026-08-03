const API_BASE = "http://127.0.0.1:8000";

// Handle state persistence across pages using localStorage
let state = {
  profileId: localStorage.getItem("persona_profile_id") || null,
  filenames: JSON.parse(localStorage.getItem("persona_filenames")) || [],
  provider: localStorage.getItem("persona_provider") || "gemini",
  apiKey: localStorage.getItem("persona_api_key") || "",
  isSimulatorMode: localStorage.getItem("persona_is_simulator") === "true",
  chatHistory: JSON.parse(localStorage.getItem("persona_chat_history")) || []
};

// Update localStorage
function saveState() {
  localStorage.setItem("persona_profile_id", state.profileId || "");
  localStorage.setItem("persona_filenames", JSON.stringify(state.filenames));
  localStorage.setItem("persona_provider", state.provider);
  localStorage.setItem("persona_api_key", state.apiKey);
  localStorage.setItem("persona_is_simulator", state.isSimulatorMode);
  localStorage.setItem("persona_chat_history", JSON.stringify(state.chatHistory));
  updateUIStateIndicators();
}

function updateUIStateIndicators() {
  const profileStatusEl = document.getElementById("profileStatusBar");
  if (profileStatusEl) {
    if (state.profileId) {
      const modeStr = state.isSimulatorMode ? " (Local Sim)" : " (Live AI)";
      const filesCount = state.filenames.length;
      profileStatusEl.innerHTML = `
        <span class="active-badge">Active Digital Twin</span>
        <div style="margin-top:4px; font-size:11px;">Profile ID: ${state.profileId.slice(0, 8)}...</div>
        <div style="font-size:11px;">Files Uploaded: ${filesCount} ${modeStr}</div>
      `;
    } else {
      profileStatusEl.innerHTML = `
        <span class="inactive-badge">❌ No Profile Loaded</span>
        <div style="margin-top:4px; font-size:11px;">Upload documents in sidebar or profile builder to activate.</div>
      `;
    }
  }
}

// Check active sidebar link based on current page path
function highlightActiveNav() {
  const currentPath = window.location.pathname;
  const navLinks = document.querySelectorAll(".nav-link");
  navLinks.forEach(link => {
    const href = link.getAttribute("href");
    if (currentPath.includes(href)) {
      link.classList.add("active");
    } else {
      link.classList.remove("active");
    }
  });
}

// Simple text formatter for AI markdown responses
function formatResponseText(text) {
  return text
    .replace(/\n/g, "<br>")
    .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.*?)\*/g, "<em>$1</em>")
    .replace(/### (.*?)(?:<br>|$)/g, "<h4>$1</h4>")
    .replace(/- (.*?)(?:<br>|$)/g, "• $1<br>");
}

// UI element listeners and page specific startup scripts
document.addEventListener("DOMContentLoaded", () => {
  highlightActiveNav();
  updateUIStateIndicators();

  // Settings Configuration logic
  const settingsForm = document.getElementById("settingsForm");
  if (settingsForm) {
    // Load existing settings values into inputs
    const providerSelect = document.getElementById("llmProviderSelect");
    const keyInput = document.getElementById("apiKeyInput");
    
    if (providerSelect) providerSelect.value = state.provider;
    if (keyInput) keyInput.value = state.apiKey;

    settingsForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const prov = providerSelect.value;
      const key = keyInput.value.trim();

      state.provider = prov;
      state.apiKey = key;
      saveState();

      const statusEl = document.getElementById("settingsStatus");
      if (statusEl) statusEl.textContent = "Saving config...";

      try {
        const formData = new FormData();
        formData.append("provider", prov);
        formData.append("api_key", key);

        const res = await fetch(`${API_BASE}/settings/configure`, {
          method: "POST",
          body: formData
        });
        if (res.ok) {
          if (statusEl) {
            statusEl.textContent = `Successfully updated provider to ${prov.toUpperCase()}!`;
            statusEl.style.color = "var(--text-success)";
          }
        } else {
          throw new Error("HTTP update failed");
        }
      } catch (err) {
        console.warn("Could not save to backend. Working locally.");
        if (statusEl) {
          statusEl.textContent = "Saved configuration locally. (Backend is offline)";
          statusEl.style.color = "var(--accent-secondary)";
        }
      }
    });
  }

  // File Upload Logic
  const uploadForm = document.getElementById("uploadForm");
  const fileInput = document.getElementById("fileInput");
  const uploadStatus = document.getElementById("uploadStatus");
  const uploadBtn = document.getElementById("uploadBtn");

  if (uploadForm) {
    uploadForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!fileInput.files.length) {
        if (uploadStatus) uploadStatus.textContent = "Select at least one document.";
        return;
      }

      if (uploadStatus) uploadStatus.textContent = "Processing and parsing files...";
      if (uploadBtn) uploadBtn.disabled = true;

      const formData = new FormData();
      const fileNames = [];
      for (const file of fileInput.files) {
        formData.append("files", file);
        fileNames.push(file.name);
      }

      try {
        const res = await fetch(`${API_BASE}/upload`, {
          method: "POST",
          body: formData
        });
        if (!res.ok) throw new Error(await res.text());
        const data = await res.json();
        
        state.profileId = data.profile_id;
        state.filenames = fileNames;
        state.isSimulatorMode = false;
        saveState();

        if (uploadStatus) {
          uploadStatus.textContent = "Digital Twin Activated! You can now chat or simulate interviews.";
          uploadStatus.style.color = "var(--text-success)";
        }
      } catch (err) {
        console.warn("Upload connection failed. Initiating simulator fallback...");
        // Enter simulator mode
        state.profileId = "simulated-twin-" + Math.floor(Math.random() * 10000);
        state.filenames = fileNames;
        state.isSimulatorMode = true;
        saveState();

        if (uploadStatus) {
          uploadStatus.textContent = "Profile active in Simulator Mode (Backend Offline).";
          uploadStatus.style.color = "var(--accent-secondary)";
        }
      } finally {
        if (uploadBtn) uploadBtn.disabled = false;
      }
    });
  }
});
