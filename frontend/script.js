const API_BASE = "http://localhost:8000";

let currentJobId = null;

const jobStatus = document.getElementById("jobStatus");
const uploadStatus = document.getElementById("uploadStatus");
const matchStatus = document.getElementById("matchStatus");
const resumeList = document.getElementById("resumeList");
const resultsTable = document.getElementById("resultsTable");

function setStatus(el, message, type = "") {
  el.textContent = message;
  el.className = "status " + type;
}

document.getElementById("saveJobBtn").addEventListener("click", async () => {
  const title = document.getElementById("jobTitle").value.trim();
  const description = document.getElementById("jobDescription").value.trim();
  if (!title || !description) {
    setStatus(jobStatus, "Please fill in both title and description.", "error");
    return;
  }
  setStatus(jobStatus, "Saving...");
  try {
    const res = await fetch(`${API_BASE}/api/jobs`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, description }),
    });
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    currentJobId = data.job_id;
    setStatus(jobStatus, `Saved. Job ID: ${data.job_id}`, "ok");
  } catch (err) {
    setStatus(jobStatus, `Failed to save job: ${err.message}`, "error");
  }
});

document.getElementById("uploadBtn").addEventListener("click", async () => {
  const files = document.getElementById("resumeFiles").files;
  if (!files.length) {
    setStatus(uploadStatus, "Choose at least one resume file.", "error");
    return;
  }
  setStatus(uploadStatus, `Uploading ${files.length} file(s)...`);

  for (const file of files) {
    const formData = new FormData();
    formData.append("file", file);
    try {
      const res = await fetch(`${API_BASE}/api/resumes`, {
        method: "POST",
        body: formData,
      });
      if (!res.ok) throw new Error(await res.text());
      const data = await res.json();
      renderResume(data);
    } catch (err) {
      setStatus(uploadStatus, `Failed on ${file.name}: ${err.message}`, "error");
      return;
    }
  }
  setStatus(uploadStatus, "All resumes uploaded and parsed.", "ok");
});

function renderResume(resume) {
  const div = document.createElement("div");
  div.className = "resume-item";
  const skills = resume.profile.skills?.length
    ? resume.profile.skills.join(", ")
    : "none extracted";
  div.innerHTML = `
    <div class="name">${resume.profile.name || resume.filename}</div>
    <div class="meta">Skills: ${skills}</div>
    <div class="meta">Experience: ${resume.profile.experience_years ?? "n/a"} yrs</div>
  `;
  resumeList.appendChild(div);
}

document.getElementById("matchBtn").addEventListener("click", async () => {
  if (!currentJobId) {
    setStatus(matchStatus, "Save a job description first.", "error");
    return;
  }
  const threshold = document.getElementById("threshold").value;
  setStatus(matchStatus, "Scoring candidates with the LLM...");

  try {
    const res = await fetch(
      `${API_BASE}/api/shortlist?job_id=${currentJobId}&threshold=${threshold}`
    );
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    renderResults(data.results);
    setStatus(
      matchStatus,
      `${data.results.length} candidate(s) at or above score ${threshold}.`,
      "ok"
    );
  } catch (err) {
    setStatus(matchStatus, `Matching failed: ${err.message}`, "error");
  }
});

function renderResults(results) {
  const tbody = resultsTable.querySelector("tbody");
  tbody.innerHTML = "";
  results.forEach((r) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${r.candidate_name || "Unknown"}</td>
      <td>${r.filename}</td>
      <td><span class="score-pill">${r.score}/10</span></td>
      <td>${r.justification}</td>
    `;
    tbody.appendChild(tr);
  });
  resultsTable.hidden = results.length === 0;
}
