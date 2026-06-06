function setupReturnForm() {
  const listArea = document.getElementById("order-list-area");
  const form = document.getElementById("return-form");
  if (!listArea || !form) return;

  fetch("/api/account/orders")
    .then((r) => parseResponse(r))
    .then((body) => {
      if (!body.ok || body.orders.length === 0) {
        listArea.innerHTML = '<p class="muted">주문 내역이 없습니다.</p>';
        return;
      }
      const rows = body.orders.map((o) => `
        <label style="display:flex;justify-content:space-between;align-items:center;padding:1rem;border:1px solid var(--line);border-radius:6px;cursor:pointer;gap:1rem;">
          <input type="radio" name="order_select" value="${o.id}" data-total="${o.total}" style="flex-shrink:0;">
          <span style="flex:1;">${o.id}</span>
          <span class="muted" style="flex-shrink:0;">${formatWon(o.total)}</span>
          <span class="muted" style="flex-shrink:0;font-size:0.85rem;">${o.created_at.slice(0, 10)}</span>
        </label>`).join("");
      listArea.innerHTML = `<div class="stack" style="margin-bottom:1.5rem;">${rows}</div>`;

      listArea.querySelectorAll("input[type=radio]").forEach((radio) => {
        radio.addEventListener("change", () => {
          form.querySelector("[name=order_id]").value = radio.value;
          form.style.display = "flex";
        });
      });
    })
    .catch(() => {
      listArea.innerHTML = '<p class="muted">주문 내역을 불러오지 못했습니다.</p>';
    });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const orderId = form.querySelector("[name=order_id]").value;
    const selected = listArea.querySelector(`input[value="${orderId}"]`);
    const refundAmount = Number(selected?.dataset.total || 0);

    try {
      const response = await fetch("/api/returns/request", {
        method: "POST",
        headers: { "Content-Type": "application/json", ...csrfHeaders() },
        body: JSON.stringify({ order_id: orderId, refund_amount: refundAmount }),
      });
      const body = await parseResponse(response);
      showMessage("return-result", "반품 접수 완료", `${body.message || "접수가 완료되었습니다."} 현재 포인트는 ${formatWon(body.store_credit || 0)}입니다.`);
    } catch (error) {
      showMessage("return-result", "요청 실패", "잠시 후 다시 시도해주세요.", "error");
    }
  });
}

setupReturnForm();
