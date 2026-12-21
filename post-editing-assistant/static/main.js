const $ = (id) => document.getElementById(id);

const levelLabel = { error: "错误", warning: "注意", info: "建议" };

function escapeHtml(s) {
  const div = document.createElement("div");
  div.textContent = s == null ? "" : String(s);
  return div.innerHTML;
}

function render(data) {
  const box = $("results");
  const sum = $("summary");
  if (!data.issues || data.issues.length === 0) {
    box.innerHTML = '<p class="empty">未发现明显问题。可补充术语表或开启 AI 建议以获得更全面的检查。</p>';
    sum.textContent = "";
    return;
  }
  const s = data.summary || {};
  sum.textContent = `共 ${data.count} 条 · 错误 ${s.error || 0} · 注意 ${s.warning || 0} · 建议 ${s.info || 0}`;

  box.innerHTML = data.issues.map((it) => {
    const level = it.level || "info";
    const original = it.original ? `<p><b>位置：</b>${escapeHtml(it.original)}</p>` : "";
    const suggestion = it.suggestion ? `<p class="sug"><b>建议：</b>${escapeHtml(it.suggestion)}</p>` : "";
    return `
      <div class="issue ${level}">
        <div class="issue-head">
          <span class="badge">${escapeHtml(levelLabel[level] || level)}</span>
          <h3>${escapeHtml(it.type || "问题")}</h3>
        </div>
        ${original}
        ${suggestion}
        <p>${escapeHtml(it.detail || "")}</p>
      </div>`;
  }).join("");
}

$("checkBtn").addEventListener("click", async () => {
  const btn = $("checkBtn");
  const payload = {
    source: $("source").value,
    target: $("target").value,
    glossary: $("glossary").value,
    use_ai: $("useAI").checked,
  };
  if (!payload.source.trim() || !payload.target.trim()) {
    alert("请先填写原文和机器译文。");
    return;
  }
  btn.disabled = true;
  btn.textContent = "检查中…";
  $("results").innerHTML = '<p class="empty">正在检查，请稍候（AI 层可能需要几十秒）…</p>';
  try {
    const resp = await fetch("/api/check", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.error || "请求失败");
    render(data);
  } catch (err) {
    $("results").innerHTML = `<p class="empty">检查失败：${escapeHtml(err.message)}</p>`;
    $("summary").textContent = "";
  } finally {
    btn.disabled = false;
    btn.textContent = "开始检查";
  }
});
