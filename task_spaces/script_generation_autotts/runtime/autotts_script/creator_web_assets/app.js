const state = {
  currentJob: null,
  selectedOutput: null,
  selectedEpisode: null,
  pollTimer: null,
  outputCache: new Map(),
  accessToken: "",
  currentGateId: null,
};

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];

document.addEventListener("DOMContentLoaded", () => {
  bindUI();
  refreshHistory();
  const jobId = new URLSearchParams(location.search).get("job");
  if (jobId) openJob(jobId);
});

function bindUI() {
  $("#story-prompt").addEventListener("input", (event) => {
    $("#prompt-count").textContent = event.target.value.length.toLocaleString("zh-CN");
  });
  $("#toggle-key").addEventListener("click", () => {
    const input = $("#api-key");
    const show = input.type === "password";
    input.type = show ? "text" : "password";
    $("#toggle-key").textContent = show ? "隐藏" : "显示";
    $("#toggle-key").setAttribute("aria-label", show ? "隐藏 API Key" : "显示 API Key");
  });
  $("#create-form").addEventListener("submit", createJob);
  $("#refresh-history").addEventListener("click", refreshHistory);
  $("#back-home").addEventListener("click", showCreateView);
  $("#brand-home").addEventListener("click", showCreateView);
  $("#new-job-top").addEventListener("click", showCreateView);
  $("#cancel-job").addEventListener("click", cancelCurrentJob);
  $("#resume-job").addEventListener("click", openResumeDialog);
  $("#resume-form").addEventListener("submit", resumeCurrentJob);
  $("#resume-close").addEventListener("click", closeResumeDialog);
  $("#resume-cancel").addEventListener("click", closeResumeDialog);
  $("#download-script").addEventListener("click", downloadCurrentScript);
  $("#server-token").addEventListener("input", (event) => {
    state.accessToken = event.target.value;
  });
  $("#human-feedback").addEventListener("input", (event) => {
    $("#human-feedback-count").textContent = event.target.value.length.toLocaleString("zh-CN");
  });
  $("#continue-stage").addEventListener("click", () => continueStage("feedback"));
  $("#continue-without-feedback").addEventListener("click", () => continueStage("continue"));
  $("#copy-output").addEventListener("click", () => copyText($("#reader-content").textContent, "阶段内容已复制"));
  $("#copy-script").addEventListener("click", () => copyText(state.currentJob?.script || "", "完整剧本已复制"));
  $$("input[name='control-mode']").forEach((input) => input.addEventListener("change", renderControlModeNote));
  renderControlModeNote();
  $$(".studio-tabs button").forEach((button) => button.addEventListener("click", () => activateTab(button.dataset.tab)));
  window.addEventListener("popstate", () => {
    const jobId = new URLSearchParams(location.search).get("job");
    jobId ? openJob(jobId, false) : showCreateView(false);
  });
}

function renderControlModeNote() {
  const mode = $("input[name='control-mode']:checked")?.value || "manual";
  $("#control-mode-note").textContent = mode === "auto"
    ? "当前选择：全自动生成。启动后会连续运行到最终 Review，不在阶段之间暂停。"
    : "当前选择：每阶段人工 Review。系统会在关键阶段等待你确认。";
}

async function createJob(event) {
  event.preventDefault();
  setFormError("");
  const button = $("#start-button");
  button.disabled = true;
  button.querySelector("span").textContent = "正在建立任务…";
  state.accessToken = $("#server-token").value;
  const payload = {
    provider: {
      base_url: $("#api-base").value.trim(),
      model: $("#api-model").value.trim(),
      judge_model: $("#judge-model").value.trim(),
      api_key: $("#api-key").value,
    },
    story: {
      title: $("#story-title").value.trim(),
      prompt: $("#story-prompt").value.trim(),
      genre: $("#story-genre").value.trim(),
      theme: $("#story-theme").value.trim(),
      characters: $("#story-characters").value,
      required_elements: $("#story-elements").value,
    },
    settings: {
      token_cap: Number($("#token-cap").value),
      timeout_seconds: Number($("#timeout-seconds").value),
      max_retries: Number($("#max-retries").value),
      manual_control: $("input[name='control-mode']:checked")?.value !== "auto",
    },
  };
  try {
    const job = await api("/api/jobs", { method: "POST", body: JSON.stringify(payload) });
    $("#api-key").value = "";
    state.currentJob = job;
    await openJob(job.id);
  } catch (error) {
    setFormError(error.message);
  } finally {
    button.disabled = false;
    button.querySelector("span").textContent = "开始创作";
  }
}

async function refreshHistory() {
  try {
    const payload = await api("/api/jobs");
    renderHistory(payload.jobs || []);
  } catch (error) {
    $("#history-list").innerHTML = `<div class="empty-history"><span>读取失败</span><p>${escapeHTML(error.message)}</p></div>`;
  }
}

function renderHistory(jobs) {
  const root = $("#history-list");
  if (!jobs.length) {
    root.innerHTML = `<div class="empty-history"><span>还没有作品</span><p>你的创作任务会出现在这里，API Key 不会被保存。</p></div>`;
    return;
  }
  root.innerHTML = jobs.map((job) => {
    const story = job.story || {};
    const date = formatDate(job.created_at);
    const score = job.summary?.score != null ? `${Math.round(job.summary.score)} 分` : "30 集";
    return `<button class="history-item" data-job-id="${escapeHTML(job.id)}" type="button"><header><strong>${escapeHTML(story.title || "未命名创作")}</strong><time>${escapeHTML(date)}</time></header><p>${escapeHTML(story.prompt || "")}</p><footer><span class="history-status ${escapeHTML(job.status)}">${escapeHTML(job.status_label)}</span><span>${escapeHTML(score)}</span></footer></button>`;
  }).join("");
  root.querySelectorAll("[data-job-id]").forEach((button) => button.addEventListener("click", () => openJob(button.dataset.jobId)));
}

async function openJob(jobId, push = true) {
  clearTimeout(state.pollTimer);
  if (push) history.pushState({}, "", `?job=${encodeURIComponent(jobId)}`);
  $("#create-view").hidden = true;
  $("#job-view").hidden = false;
  window.scrollTo({ top: 0, behavior: "smooth" });
  try {
    const job = await api(`/api/jobs/${encodeURIComponent(jobId)}`);
    state.currentJob = job;
    renderJob(job);
    if (["queued", "running", "cancelling"].includes(job.status)) schedulePoll(job.id);
  } catch (error) {
    toast(error.message);
    showCreateView();
  }
}

function showCreateView(push = true) {
  clearTimeout(state.pollTimer);
  if (push) history.pushState({}, "", location.pathname);
  $("#job-view").hidden = true;
  $("#create-view").hidden = false;
  state.currentJob = null;
  refreshHistory();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function schedulePoll(jobId) {
  clearTimeout(state.pollTimer);
  state.pollTimer = setTimeout(async () => {
    if (!state.currentJob || state.currentJob.id !== jobId) return;
    try {
      const job = await api(`/api/jobs/${encodeURIComponent(jobId)}`);
      state.currentJob = job;
      renderJob(job);
      if (["queued", "running", "cancelling"].includes(job.status)) schedulePoll(jobId);
      else refreshHistory();
    } catch (error) {
      toast(`状态更新失败：${error.message}`);
      schedulePoll(jobId);
    }
  }, 1800);
}

function renderJob(job) {
  const story = job.story || {};
  $("#job-title").textContent = story.title || "未命名创作";
  $("#job-brief").textContent = story.prompt || "";
  $("#job-status-pill").textContent = job.status_label || job.status;
  $("#active-label").textContent = job.active_label || job.status_label;
  $("#progress-value").textContent = `${job.progress || 0}%`;
  $("#progress-orbit").style.setProperty("--progress", `${(job.progress || 0) * 3.6}deg`);
  renderStages(job.stages || []);
  renderUsage(job.usage || {});
  renderOutputs(job.outputs || []);
  renderScript(job);
  renderJudge(job.judge);
  renderEvents(job.recent_events || []);
  renderHumanReview(job.control || {});
  const liveOutput = (job.outputs || [])[0];
  const gate = job.control?.gate;
  if (gate?.output_text) {
    renderOutputReader({
      label: gate.title || "待确认阶段输出",
      usage: {},
      model: job.provider?.model || "",
      text: gate.output_text,
    }, true);
  }
  $("#live-heading").textContent = gate?.title || liveOutput?.label || job.active_label || "等待第一个阶段输出";
  const canCancel = ["queued", "running"].includes(job.status);
  $("#cancel-job").hidden = !canCancel;
  $("#resume-job").hidden = !["failed", "interrupted", "cancelled"].includes(job.status);
  const download = $("#download-script");
  download.hidden = !job.download_ready;
  download.dataset.downloadUrl = `/api/jobs/${encodeURIComponent(job.id)}/download`;
  if (job.error) {
    $("#live-heading").textContent = job.error;
    if (!["running", "queued", "cancelling"].includes(job.status)) activateTab("events");
  }
}

function renderStages(stages) {
  $("#stage-list").innerHTML = stages.map((stage, index) => {
    const node = stage.status === "done" ? "✓" : String(index + 1).padStart(2, "0");
    const progress = stage.fraction != null && stage.status !== "done" ? `<div class="stage-mini-progress"><i style="width:${Math.round(stage.fraction * 100)}%"></i></div>` : "";
    return `<li class="stage-item ${escapeHTML(stage.status)}"><span class="stage-node">${node}</span><div class="stage-copy"><strong>${escapeHTML(stage.name)}</strong><small>${escapeHTML(stage.detail)}</small>${progress}</div></li>`;
  }).join("");
}

function renderUsage(usage) {
  $("#usage-total").textContent = formatNumber(usage.total_tokens || 0);
  $("#usage-calls").textContent = `${usage.call_count || 0} 次调用`;
  $("#usage-completion").textContent = `生成 ${formatNumber(usage.completion_tokens || 0)} tokens`;
}

function renderOutputs(outputs) {
  const feed = $("#output-feed");
  if (!outputs.length) {
    feed.innerHTML = `<div class="output-feed-empty">每完成一次模型调用，这里就会出现一张阶段卡片。</div>`;
    return;
  }
  feed.innerHTML = outputs.map((item) => `<button class="output-item ${state.selectedOutput === item.call_index ? "active" : ""}" data-output-index="${item.call_index}" type="button"><span class="category-tag">${categoryName(item.category)}</span><strong>${escapeHTML(item.label)}</strong><small>#${item.call_index + 1} · ${formatNumber(item.usage?.total_tokens || 0)} tokens</small></button>`).join("");
  feed.querySelectorAll("[data-output-index]").forEach((button) => button.addEventListener("click", () => selectOutput(Number(button.dataset.outputIndex))));
  const available = outputs.some((item) => item.call_index === state.selectedOutput);
  if (!available) state.selectedOutput = outputs[0].call_index;
  const current = outputs.find((item) => item.call_index === state.selectedOutput) || outputs[0];
  const cached = state.outputCache.get(`${state.currentJob.id}:${current.call_index}`);
  renderOutputReader(cached || current, Boolean(cached));
}

async function selectOutput(callIndex) {
  state.selectedOutput = callIndex;
  const cached = state.outputCache.get(`${state.currentJob.id}:${callIndex}`);
  if (cached) {
    renderOutputs(state.currentJob.outputs || []);
    return;
  }
  try {
    const item = await api(`/api/jobs/${encodeURIComponent(state.currentJob.id)}/outputs/${callIndex}`);
    state.outputCache.set(`${state.currentJob.id}:${callIndex}`, item);
    renderOutputs(state.currentJob.outputs || []);
  } catch (error) {
    toast(error.message);
  }
}

function renderOutputReader(item, full) {
  if (!item) return;
  $("#reader-stage").textContent = item.label;
  $("#reader-usage").textContent = `${formatNumber(item.usage?.total_tokens || 0)} tokens · ${item.model || ""}`;
  $("#reader-content").textContent = full ? item.text : item.preview;
}

function renderScript(job) {
  const episodes = job.episodes || [];
  $("#episode-count-badge").textContent = episodes.length;
  $("#script-empty").hidden = Boolean(job.script);
  $("#script-browser").hidden = !job.script;
  if (!job.script) return;
  if (state.selectedEpisode == null || !episodes.some((episode) => episode.number === state.selectedEpisode)) state.selectedEpisode = episodes[0]?.number || 0;
  const nav = $("#episode-nav");
  nav.innerHTML = `<button class="${state.selectedEpisode === 0 ? "active" : ""}" data-episode="0" type="button">完整剧本</button>` + episodes.map((episode) => `<button class="${state.selectedEpisode === episode.number ? "active" : ""}" data-episode="${episode.number}" type="button">第 ${episode.number} 集</button>`).join("");
  nav.querySelectorAll("[data-episode]").forEach((button) => button.addEventListener("click", () => {
    state.selectedEpisode = Number(button.dataset.episode);
    renderScript(state.currentJob);
  }));
  const episode = episodes.find((item) => item.number === state.selectedEpisode);
  $("#script-reader-title").textContent = episode ? `第 ${episode.number} 集` : "完整剧本";
  $("#script-reader").textContent = episode ? episode.text : job.script;
}

function renderJudge(judge) {
  $("#judge-empty").hidden = Boolean(judge);
  $("#judge-report").hidden = !judge;
  if (!judge) return;
  const score = Math.round(Number(judge.overall_score || 0));
  const strengths = asList(judge.strengths);
  const suggestions = asList(judge.revision_suggestions);
  const issues = Array.isArray(judge.issues) ? judge.issues : [];
  $("#judge-report").innerHTML = `<div class="score-card"><div class="score-number"><strong>${score}</strong><span>/ 100</span></div><div class="score-copy"><h3>${scoreLabel(score)}</h3><p>固定剧本 rubric 综合检查任务遵循、逻辑因果、主题、人物、结构、场面与原创性。此分数是辅助阅读，不替代人工审稿。</p></div></div><div class="judge-columns"><section class="judge-block"><h4>做得好的地方</h4>${listHTML(strengths, "暂未返回摘要")}</section><section class="judge-block"><h4>优先修改建议</h4>${listHTML(suggestions, "暂未返回建议")}</section></div><section class="issues"><h4>具体问题</h4>${issues.length ? issues.map((issue) => `<article class="issue-item"><header><span>${escapeHTML(issue.location || "全剧")}</span><span>${escapeHTML(issue.severity || "issue")}</span></header><p>${escapeHTML(issue.description || "")}</p>${issue.suggestion ? `<p><strong>建议：</strong>${escapeHTML(issue.suggestion)}</p>` : ""}</article>`).join("") : `<p class="muted">没有返回具体问题。</p>`}</section>`;
}

function renderEvents(events) {
  $("#event-list").innerHTML = events.length ? events.map((event) => `<div class="event-item"><time>${escapeHTML(formatTime(event.timestamp))}</time><div><strong>${escapeHTML(event.label || event.event)}</strong>${event.detail ? `<p>${escapeHTML(event.detail)}</p>` : ""}</div></div>`).join("") : `<div class="pane-empty"><span>等待事件</span><p>任务启动后，这里会显示阶段切换、AI Review、人工意见、修复与交付记录。</p></div>`;
}

function renderHumanReview(control) {
  const panel = $("#human-review");
  const gate = control?.gate;
  panel.hidden = !gate;
  if (!gate) {
    state.currentGateId = null;
    $("#human-feedback").value = "";
    $("#human-feedback-count").textContent = "0";
    setHumanReviewError("");
    return;
  }
  const continuing = ["continuing", "revising"].includes(control.state);
  panel.classList.toggle("continuing", continuing);
  $("#human-review-title").textContent = gate.title || "当前阶段已完成";
  $("#human-review-description").textContent = continuing
    ? (control.state === "revising" ? "已收到修改意见，正在重做当前阶段……" : "已收到你的确认，正在进入下一阶段……")
    : (gate.description || "请确认当前阶段。 ");
  const mode = gate.mode || "legacy_next";
  const field = $("#human-feedback-field");
  field.hidden = !gate.allow_feedback;
  $("#human-feedback").placeholder = gate.feedback_placeholder || "写下你对当前剧情和下一阶段的建议……";
  $("#continue-stage").hidden = !gate.allow_feedback;
  $("#continue-stage").disabled = continuing;
  $("#continue-without-feedback").disabled = continuing;
  if (mode === "review_current") {
    $("#human-feedback-label").innerHTML = "对当前阶段的修改意见 <i>必填</i>";
    $("#human-feedback-note").textContent = "AI 会重做当前阶段，确认后才进入下一阶段";
    $("#continue-stage span").textContent = "按意见修改当前阶段";
    $("#continue-stage b").textContent = "↻";
    $("#continue-without-feedback").textContent = "确认当前阶段，继续";
  } else if (mode === "route_next") {
    $("#human-feedback-label").innerHTML = "给局部修复或下一批的剧情意见 <i>必填</i>";
    $("#human-feedback-note").textContent = "Review 未通过则用于当前批修复；通过则用于下一批";
    $("#continue-stage span").textContent = "带上我的意见继续";
    $("#continue-stage b").textContent = "→";
    $("#continue-without-feedback").textContent = "按 AI Review 结果继续";
  } else {
    $("#human-feedback-label").innerHTML = "给下一阶段的剧情意见 <i>可选</i>";
    $("#human-feedback-note").textContent = "只注入下一次调用";
    $("#continue-stage span").textContent = "采纳意见并开始下一阶段";
    $("#continue-stage b").textContent = "→";
    $("#continue-without-feedback").textContent = gate.allow_feedback ? "按当前方案继续" : "确认并继续";
  }
  if (!continuing && state.currentGateId !== gate.id) {
    state.currentGateId = gate.id;
    $("#human-feedback").value = "";
    $("#human-feedback-count").textContent = "0";
    setTimeout(() => panel.scrollIntoView({ behavior: "smooth", block: "center" }), 80);
  }
}

async function continueStage(choice) {
  const gate = state.currentJob?.control?.gate;
  if (!state.currentJob || !gate) return;
  setHumanReviewError("");
  const mode = gate.mode || "legacy_next";
  const feedback = choice === "feedback" ? $("#human-feedback").value.trim() : "";
  if (choice === "feedback" && !feedback) {
    setHumanReviewError("请先填写你的剧情意见。");
    $("#human-feedback").focus();
    return;
  }
  const action = choice === "continue"
    ? "continue"
    : (mode === "review_current" ? "revise_current" : "continue_with_feedback");
  const buttons = [$("#continue-stage"), $("#continue-without-feedback")];
  buttons.forEach((button) => { button.disabled = true; });
  try {
    const job = await api(`/api/jobs/${encodeURIComponent(state.currentJob.id)}/continue`, {
      method: "POST",
      body: JSON.stringify({ gate_id: gate.id, action, feedback }),
    });
    state.currentJob = job;
    $("#human-feedback").value = "";
    $("#human-feedback-count").textContent = "0";
    renderJob(job);
    schedulePoll(job.id);
    toast(action === "revise_current" ? "已提交修改意见，正在重做当前阶段" : (feedback ? "人工意见已提交，正在继续" : "当前阶段已确认"));
  } catch (error) {
    setHumanReviewError(error.message);
    buttons.forEach((button) => { button.disabled = false; });
  }
}

function setHumanReviewError(message) {
  const root = $("#human-review-error");
  root.hidden = !message;
  root.textContent = message;
}

async function cancelCurrentJob() {
  if (!state.currentJob || !confirm("确定停止这个任务吗？当前正在进行的单次模型请求可能需要结束后才会停止。")) return;
  try {
    const job = await api(`/api/jobs/${encodeURIComponent(state.currentJob.id)}/cancel`, { method: "POST", body: "{}" });
    state.currentJob = job;
    renderJob(job);
    toast("正在停止任务");
    schedulePoll(job.id);
  } catch (error) {
    toast(error.message);
  }
}

function openResumeDialog() {
  if (!state.currentJob) return;
  $("#resume-api-base").value = state.currentJob.provider?.base_url || "";
  $("#resume-api-model").value = state.currentJob.provider?.model || "";
  $("#resume-judge-model").value = state.currentJob.provider?.judge_model || state.currentJob.provider?.model || "";
  $("#resume-api-key").value = "";
  setResumeError("");
  $("#resume-dialog").showModal();
  $("#resume-api-key").focus();
}

function closeResumeDialog() {
  $("#resume-api-key").value = "";
  $("#resume-dialog").close();
}

async function resumeCurrentJob(event) {
  event.preventDefault();
  if (!state.currentJob) return;
  setResumeError("");
  const button = $("#resume-submit");
  button.disabled = true;
  button.textContent = "正在恢复…";
  const settings = state.currentJob.settings || {};
  const payload = {
    provider: {
      base_url: $("#resume-api-base").value.trim(),
      model: $("#resume-api-model").value.trim(),
      judge_model: $("#resume-judge-model").value.trim(),
      api_key: $("#resume-api-key").value,
    },
    settings: {
      token_cap: Number(settings.token_cap || 700000),
      timeout_seconds: Number(settings.timeout_seconds || 180),
      max_retries: Number(settings.max_retries || 1),
      manual_control: settings.manual_control !== false,
    },
  };
  try {
    const job = await api(`/api/jobs/${encodeURIComponent(state.currentJob.id)}/resume`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
    $("#resume-api-key").value = "";
    $("#resume-dialog").close();
    state.currentJob = job;
    renderJob(job);
    schedulePoll(job.id);
    toast(`已从检查点继续（第 ${job.resume_count || 1} 次）`);
  } catch (error) {
    setResumeError(error.message);
  } finally {
    button.disabled = false;
    button.textContent = "继续运行";
  }
}

function setResumeError(message) {
  const root = $("#resume-error");
  root.hidden = !message;
  root.textContent = message;
}

async function downloadCurrentScript(event) {
  event.preventDefault();
  const path = event.currentTarget.dataset.downloadUrl;
  if (!path) return;
  try {
    const response = await fetch(path, { headers: apiHeaders(false) });
    if (!response.ok) {
      let payload = {};
      try { payload = await response.json(); } catch (_) { payload = {}; }
      throw new Error(payload.error || `下载失败（${response.status}）`);
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${state.currentJob?.story?.title || "ScriptTTS_剧本"}.md`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  } catch (error) {
    toast(error.message);
  }
}

function activateTab(name) {
  $$(".studio-tabs button").forEach((button) => button.classList.toggle("active", button.dataset.tab === name));
  $$(".tab-pane").forEach((pane) => pane.classList.toggle("active", pane.dataset.pane === name));
}

async function api(path, options = {}) {
  const response = await fetch(path, { headers: { ...apiHeaders(true), ...(options.headers || {}) }, ...options });
  let payload = {};
  try { payload = await response.json(); } catch (_) { payload = {}; }
  if (!response.ok) throw new Error(payload.error || `请求失败（${response.status}）`);
  return payload;
}

function apiHeaders(jsonContent) {
  const headers = {};
  if (jsonContent) headers["Content-Type"] = "application/json";
  if (state.accessToken) headers.Authorization = `Bearer ${state.accessToken}`;
  return headers;
}

function setFormError(message) {
  const root = $("#form-error");
  root.hidden = !message;
  root.textContent = message;
}

async function copyText(text, message) {
  if (!text) return toast("当前没有可复制的内容");
  try { await navigator.clipboard.writeText(text); toast(message); }
  catch (_) { toast("浏览器未允许复制，请手动选择内容"); }
}

let toastTimer;
function toast(message) {
  const root = $("#toast");
  root.textContent = message;
  root.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => root.classList.remove("show"), 2600);
}

function categoryName(category) {
  return { contract: "故事契约", plan: "分集规划", reconcile: "计划对齐", invariants: "事实锁定", rollout: "正文生成", verify: "AI Review", repair: "局部修复", other: "工作流" }[category] || category;
}
function scoreLabel(score) { return score >= 90 ? "优秀，可以进入精修" : score >= 80 ? "良好，已有稳定初稿" : score >= 70 ? "合格，建议针对性修改" : score >= 60 ? "勉强可用，需要较多调整" : "核心要求仍需重做"; }
function asList(value) { if (Array.isArray(value)) return value.map(String).filter(Boolean); if (typeof value === "string") return value.split(/\n|；|;/).map((item) => item.trim()).filter(Boolean); return []; }
function listHTML(items, empty) { return items.length ? `<ul>${items.map((item) => `<li>${escapeHTML(item)}</li>`).join("")}</ul>` : `<p class="muted">${escapeHTML(empty)}</p>`; }
function formatNumber(value) { return Number(value || 0).toLocaleString("zh-CN"); }
function formatDate(value) { if (!value) return ""; const date = new Date(value); return Number.isNaN(date.valueOf()) ? "" : new Intl.DateTimeFormat("zh-CN", { month: "numeric", day: "numeric", hour: "2-digit", minute: "2-digit" }).format(date); }
function formatTime(value) { if (!value) return "刚刚"; const date = new Date(value); return Number.isNaN(date.valueOf()) ? value : new Intl.DateTimeFormat("zh-CN", { hour: "2-digit", minute: "2-digit", second: "2-digit" }).format(date); }
function escapeHTML(value) { return String(value ?? "").replace(/[&<>'"]/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;" }[char])); }
