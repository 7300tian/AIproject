const backendUrlInput = document.getElementById("backendUrl");
const apiKeyInput = document.getElementById("apiKey");
const profileName = document.getElementById("profileName");
const profileTitle = document.getElementById("profileTitle");
const profileEmail = document.getElementById("profileEmail");
const profilePhone = document.getElementById("profilePhone");
const profileLocation = document.getElementById("profileLocation");
const profileSummary = document.getElementById("profileSummary");
const profileSkills = document.getElementById("profileSkills");
const experienceList = document.getElementById("experienceList");
const projectList = document.getElementById("projectList");
const educationList = document.getElementById("educationList");
const resumeFile = document.getElementById("resumeFile");
const parseResume = document.getElementById("parseResume");
const parseResult = document.getElementById("parseResult");
const jobTitle = document.getElementById("jobTitle");
const jobDescription = document.getElementById("jobDescription");
const ocrFile = document.getElementById("ocrFile");
const resultText = document.getElementById("resultText");
const saveProfile = document.getElementById("saveProfile");
const loadProfile = document.getElementById("loadProfile");
const clearProfile = document.getElementById("clearProfile");
const addExperience = document.getElementById("addExperience");
const addProject = document.getElementById("addProject");
const addEducation = document.getElementById("addEducation");
const generateResume = document.getElementById("generateResume");
const clearAll = document.getElementById("clearAll");

const STORAGE_KEY = "resume-tool-settings";
const DEFAULT_BACKEND = "http://127.0.0.1:8000";

let experiences = [];
let projects = [];
let education = [];

function getSavedProfile() {
  try {
    const value = localStorage.getItem(STORAGE_KEY);
    return value ? JSON.parse(value) : null;
  } catch (error) {
    console.error(error);
    return null;
  }
}

function createEntryCard(type, index, item) {
  const wrapper = document.createElement("div");
  wrapper.className = "entry-card";

  const fields = {
    experience: [
      { key: "company", label: "公司" },
      { key: "title", label: "岗位" },
      { key: "period", label: "时间" },
      { key: "location", label: "地点" },
    ],
    project: [
      { key: "name", label: "项目名称" },
      { key: "role", label: "角色" },
      { key: "duration", label: "周期" },
      { key: "keywords", label: "技术/工具" },
    ],
    education: [
      { key: "school", label: "学校" },
      { key: "degree", label: "学位" },
      { key: "period", label: "时间" },
    ],
  };

  const header = document.createElement("div");
  header.className = "entry-card-header";
  header.innerHTML = `<span>${type === "experience" ? "工作经历" : type === "project" ? "项目经历" : "教育经历"} ${index + 1}</span>`;
  const removeBtn = document.createElement("button");
  removeBtn.type = "button";
  removeBtn.className = "danger small";
  removeBtn.textContent = "删除";
  removeBtn.addEventListener("click", () => removeEntry(type, index));
  header.appendChild(removeBtn);
  wrapper.appendChild(header);

  fields[type].forEach((field) => {
    const label = document.createElement("label");
    label.textContent = field.label;
    const input = document.createElement("input");
    input.value = item[field.key] || "";
    input.addEventListener("input", (event) => updateEntry(type, index, field.key, event.target.value));
    wrapper.appendChild(label);
    wrapper.appendChild(input);
  });

  const textarea = document.createElement("textarea");
  textarea.rows = 4;
  textarea.placeholder = type === "education" ? "说明 / 荣誉" : type === "project" ? "项目描述 / 结果" : "职责与成果";
  textarea.value = type === "experience" ? item.description || "" : type === "project" ? item.summary || "" : item.description || "";
  textarea.addEventListener("input", (event) =>
    updateEntry(type, index, type === "project" ? "summary" : "description", event.target.value)
  );
  wrapper.appendChild(textarea);

  return wrapper;
}

function renderList(type) {
  let container;
  let list;
  if (type === "experience") {
    container = experienceList;
    list = experiences;
  } else if (type === "project") {
    container = projectList;
    list = projects;
  } else {
    container = educationList;
    list = education;
  }

  container.innerHTML = "";
  if (!list.length) {
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.textContent = "暂无条目，点击新增开始填写。";
    container.appendChild(empty);
    return;
  }

  list.forEach((item, index) => {
    const card = createEntryCard(type, index, item);
    container.appendChild(card);
  });
}

function updateEntry(type, index, key, value) {
  if (type === "experience") {
    experiences[index][key] = value;
  } else if (type === "project") {
    projects[index][key] = value;
  } else {
    education[index][key] = value;
  }
}

function removeEntry(type, index) {
  if (type === "experience") {
    experiences.splice(index, 1);
  } else if (type === "project") {
    projects.splice(index, 1);
  } else {
    education.splice(index, 1);
  }
  renderAllLists();
}

function addEntry(type) {
  const template = {
    experience: { company: "", title: "", period: "", location: "", description: "" },
    project: { name: "", role: "", duration: "", keywords: "", summary: "" },
    education: { school: "", degree: "", period: "", description: "" },
  };
  if (type === "experience") {
    experiences.push(template.experience);
  } else if (type === "project") {
    projects.push(template.project);
  } else {
    education.push(template.education);
  }
  renderAllLists();
}

function renderAllLists() {
  renderList("experience");
  renderList("project");
  renderList("education");
}

function getProfileData() {
  return {
    backendUrl: backendUrlInput.value.trim(),
    apiKey: apiKeyInput.value.trim(),
    profile: {
      name: profileName.value.trim(),
      title: profileTitle.value.trim(),
      email: profileEmail.value.trim(),
      phone: profilePhone.value.trim(),
      location: profileLocation.value.trim(),
      summary: profileSummary.value.trim(),
    },
    skills: profileSkills.value
      .split(",")
      .map((item) => item.trim())
      .filter(Boolean),
    experiences,
    projects,
    education,
  };
}

function fillProfileData(data) {
  backendUrlInput.value = data.backendUrl || backendUrlInput.value || DEFAULT_BACKEND;
  apiKeyInput.value = data.apiKey || apiKeyInput.value || "";
  profileName.value = data.profile?.name || "";
  profileTitle.value = data.profile?.title || "";
  profileEmail.value = data.profile?.email || "";
  profilePhone.value = data.profile?.phone || "";
  profileLocation.value = data.profile?.location || "";
  profileSummary.value = data.profile?.summary || "";
  profileSkills.value = (data.skills || []).join(", ");
  experiences = Array.isArray(data.experiences) ? data.experiences : [];
  projects = Array.isArray(data.projects) ? data.projects : [];
  education = Array.isArray(data.education) ? data.education : [];
  renderAllLists();
}

function saveProfileToStorage() {
  const data = getProfileData();
  localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
  alert("个人资料已保存到本地。请在生成前先保存一次。" );
}

function loadProfileFromStorage() {
  const saved = getSavedProfile();
  if (!saved) {
    alert("本地未找到已保存资料。请先保存一次。");
    return;
  }
  fillProfileData(saved);
}

function clearProfileData() {
  profileName.value = "";
  profileTitle.value = "";
  profileEmail.value = "";
  profilePhone.value = "";
  profileLocation.value = "";
  profileSummary.value = "";
  profileSkills.value = "";
  experiences = [];
  projects = [];
  education = [];
  renderAllLists();
}

function clearAllData() {
  backendUrlInput.value = DEFAULT_BACKEND;
  apiKeyInput.value = "";
  clearProfileData();
  jobTitle.value = "";
  jobDescription.value = "";
  resultText.textContent = "";
  parseResult.textContent = "";
}

function getSavedBackendUrl() {
  const saved = getSavedProfile();
  return saved?.backendUrl || DEFAULT_BACKEND;
}

async function uploadResumeFile() {
  const file = resumeFile.files[0];
  if (!file) {
    alert("请先选择一个简历文件。" );
    return;
  }

  const backendUrl = backendUrlInput.value.trim() || getSavedBackendUrl();
  const formData = new FormData();
  formData.append("file", file);

  parseResult.textContent = "正在识别简历，请稍候...";

  try {
    const response = await fetch(`${backendUrl}/api/v1/parse-resume`, {
      method: "POST",
      body: formData,
    });
    if (!response.ok) {
      parseResult.textContent = `解析失败：${response.status} ${await response.text()}`;
      return;
    }
    const data = await response.json();
    parseResult.textContent = "解析完成。内容已自动填入资料库，请检查并补充。";
    fillProfileData({
      profile: data.candidate_profile,
      skills: data.skills || [],
      experiences: data.experiences || [],
      projects: data.projects || [],
      education: data.education || [],
    });
  } catch (error) {
    parseResult.textContent = `识别错误：${error.message}`;
  }
}

async function recognizeScreenshot(file) {
  if (!file) {
    return;
  }

  const backendUrl = backendUrlInput.value.trim() || getSavedBackendUrl();
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${backendUrl}/api/v1/ocr`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const message = await response.text();
    alert(`OCR 识别失败：${message}`);
    return;
  }

  const data = await response.json();
  if (data.text) {
    jobDescription.value = data.text;
  }
}

async function requestGenerateResume() {
  const backendUrl = backendUrlInput.value.trim() || getSavedBackendUrl();
  if (!backendUrl) {
    alert("请先填写后端服务地址。比如 http://127.0.0.1:8000");
    return;
  }
  if (!apiKeyInput.value.trim()) {
    alert("请先填写 API Key。" );
    return;
  }

  const payload = {
    job_title: jobTitle.value.trim(),
    job_description: jobDescription.value.trim(),
    candidate_profile: {
      name: profileName.value.trim(),
      title: profileTitle.value.trim(),
      email: profileEmail.value.trim(),
      phone: profilePhone.value.trim(),
      summary: profileSummary.value.trim(),
      location: profileLocation.value.trim(),
    },
    experiences,
    projects,
    skills: profileSkills.value
      .split(",")
      .map((item) => item.trim())
      .filter(Boolean),
    education,
    extra_notes: "",
    output_format: "text",
  };

  resultText.textContent = "正在生成中，请稍候...";

  try {
    const response = await fetch(`${backendUrl}/api/v1/generate-resume`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "x-api-key": apiKeyInput.value.trim(),
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const body = await response.text();
      resultText.textContent = `请求失败：${response.status} ${body}`;
      return;
    }

    const data = await response.json();
    resultText.textContent = data.resume_text || "未返回简历文本";
  } catch (error) {
    resultText.textContent = `网络错误：${error.message}`;
  }
}

parseResume.addEventListener("click", uploadResumeFile);
ocrFile.addEventListener("change", async (event) => {
  const file = event.target.files[0];
  if (file) {
    await recognizeScreenshot(file);
  }
});

saveProfile.addEventListener("click", saveProfileToStorage);
loadProfile.addEventListener("click", loadProfileFromStorage);
clearProfile.addEventListener("click", clearProfileData);
addExperience.addEventListener("click", () => addEntry("experience"));
addProject.addEventListener("click", () => addEntry("project"));
addEducation.addEventListener("click", () => addEntry("education"));
generateResume.addEventListener("click", requestGenerateResume);
clearAll.addEventListener("click", clearAllData);

function loadSettingsOnStart() {
  const saved = getSavedProfile();
  if (saved) {
    fillProfileData(saved);
    backendUrlInput.value = saved.backendUrl || DEFAULT_BACKEND;
    apiKeyInput.value = saved.apiKey || "";
  } else {
    backendUrlInput.value = DEFAULT_BACKEND;
    renderAllLists();
  }
}

window.addEventListener("load", loadSettingsOnStart);
