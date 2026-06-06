const WAREHOUSE_INTEGRATION_KEY = "sk_test_mhwh_2f9c1b8a7e6d4c3b9012fedc";

function csrfHeaders() {
  const token = document.querySelector("meta[name='csrf-token']")?.content || "";
  return token ? { "X-CSRF-Token": token } : {};
}

function formatWon(value) {
  return `${Number(value).toLocaleString("ko-KR")}원`;
}

function showResult(id, data) {
  const target = document.getElementById(id);
  if (target) {
    target.textContent = typeof data === "string" ? data : JSON.stringify(data, null, 2);
  }
}

function showMessage(id, title, message, tone = "success") {
  const target = document.getElementById(id);
  if (!target) return;
  target.className = `status-card ${tone}`;
  target.textContent = "";
  const titleNode = document.createElement("strong");
  titleNode.textContent = title;
  const messageNode = document.createElement("span");
  messageNode.textContent = message;
  target.append(titleNode, messageNode);
  target.style.display = "grid";
}

async function parseResponse(response) {
  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    return response.json();
  }
  return { ok: response.ok, message: await response.text() };
}
