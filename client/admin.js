const backendUrlInput = document.getElementById("backendUrl");
const adminTokenInput = document.getElementById("adminToken");
const newOwnerInput = document.getElementById("newOwner");
const newQuotaInput = document.getElementById("newQuota");
const createKeyButton = document.getElementById("createKey");
const refreshKeysButton = document.getElementById("refreshKeys");
const createResult = document.getElementById("createResult");
const keysContainer = document.getElementById("keysContainer");

const STORAGE_KEY = "resume-tool-admin-settings";
const DEFAULT_BACKEND = "http://127.0.0.1:8000";

function getSavedSettings() {
  try {
    const value = localStorage.getItem(STORAGE_KEY);
    return value ? JSON.parse(value) : null;
  } catch (error) {
    console.error(error);
    return null;
  }
}

function saveSettings() {
  const settings = {
    backendUrl: backendUrlInput.value.trim(),
    adminToken: adminTokenInput.value.trim(),
  };
  localStorage.setItem(STORAGE_KEY, JSON.stringify(settings));
}

function loadSettings() {
  const saved = getSavedSettings();
  if (saved) {
    backendUrlInput.value = saved.backendUrl || DEFAULT_BACKEND;
    adminTokenInput.value = saved.adminToken || "";
  } else {
    backendUrlInput.value = DEFAULT_BACKEND;
  }
}

function getAdminHeaders() {
  return {
    "Content-Type": "application/json",
    "x-admin-token": adminTokenInput.value.trim(),
  };
}

async function createApiKey() {
  const backendUrl = backendUrlInput.value.trim() || DEFAULT_BACKEND;
  if (!adminTokenInput.value.trim()) {
    alert("请输入管理员令牌。");
    return;
  }

  const owner = newOwnerInput.value.trim() || undefined;
  const quota = newQuotaInput.value.trim() ? Number(newQuotaInput.value.trim()) : undefined;

  const payload = { owner, quota };
  try {
    const res = await fetch(`${backendUrl}/admin/api-keys`, {
      method: "POST",
      headers: getAdminHeaders(),
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      const text = await res.text();
      createResult.textContent = `创建失败：${res.status} ${text}`;
      return;
    }
    const data = await res.json();
    saveSettings();
    createResult.textContent = `创建成功：\nAPI Key: ${data.key}\nOwner: ${data.owner}\nQuota: ${data.quota}`;
    loadApiKeys();
  } catch (error) {
    createResult.textContent = `请求错误：${error.message}`;
  }
}

function renderApiKeys(keys) {
  if (!keys.length) {
    keysContainer.innerHTML = "<p>未查询到任何 API Key。</p>";
    return;
  }

  const rows = keys
    .map((item) => {
      return `
        <div class="key-item">
          <div><strong>ID:</strong> ${item.id}</div>
          <div><strong>Key:</strong> <code>${item.key}</code></div>
          <div><strong>Owner:</strong> ${item.owner || "-"}</div>
          <div><strong>Quota:</strong> ${item.quota}</div>
          <div><strong>Enabled:</strong> ${item.enabled}</div>
          <div><strong>Created:</strong> ${new Date(item.created_at).toLocaleString()}</div>
        </div>
      `;
    })
    .join("");

  keysContainer.innerHTML = `<div class="key-list">${rows}</div>`;
}

async function loadApiKeys() {
  const backendUrl = backendUrlInput.value.trim() || DEFAULT_BACKEND;
  if (!adminTokenInput.value.trim()) {
    keysContainer.innerHTML = "<p>请输入管理员令牌后刷新列表。</p>";
    return;
  }

  try {
    const res = await fetch(`${backendUrl}/admin/api-keys`, {
      method: "GET",
      headers: getAdminHeaders(),
    });
    if (!res.ok) {
      const text = await res.text();
      keysContainer.innerHTML = `<p>查询失败：${res.status} ${text}</p>`;
      return;
    }

    const data = await res.json();
    renderApiKeys(data);
  } catch (error) {
    keysContainer.innerHTML = `<p>请求错误：${error.message}</p>`;
  }
}

createKeyButton.addEventListener("click", createApiKey);
refreshKeysButton.addEventListener("click", () => {
  saveSettings();
  loadApiKeys();
});

window.addEventListener("load", () => {
  loadSettings();
  loadApiKeys();
});
