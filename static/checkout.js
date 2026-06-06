function setupCheckout() {
  const lines = document.querySelectorAll("#cart-lines input[type='checkbox']");
  const total = document.getElementById("cart-total");
  const button = document.getElementById("checkout-button");
  if (!button || !total) return;

  const calculate = () => {
    const amount = [...lines]
      .filter((line) => line.checked)
      .reduce((sum, line) => sum + Number(line.dataset.price), 0);
    total.dataset.amount = amount;
    total.textContent = formatWon(amount);
  };

  lines.forEach((line) => line.addEventListener("change", calculate));
  calculate();

  button.addEventListener("click", async () => {
    button.disabled = true;
    button.textContent = "주문 처리 중...";
    const items = [...lines]
      .filter((line) => line.checked)
      .map((line) => ({ product_id: Number(line.dataset.id), quantity: 1 }));

    const shipping = {
      recipient: document.querySelector("[name='recipient']")?.value || "",
      phone: document.querySelector("[name='phone']")?.value || "",
      address: document.querySelector("[name='shipping_address']")?.value || "",
      memo: document.querySelector("[name='delivery_memo']")?.value || "",
    };

    try {
      const response = await fetch("/api/checkout", {
        method: "POST",
        headers: { "Content-Type": "application/json", ...csrfHeaders() },
        body: JSON.stringify({ items, shipping, final_total: Number(total.dataset.amount || 0) }),
      });
      const body = await parseResponse(response);
      if (!response.ok || !body.ok) {
        showMessage("checkout-result", "주문 실패", body.message || "주문을 처리하지 못했습니다.", "error");
      } else {
        showMessage(
          "checkout-result",
          "주문이 완료되었습니다",
          `${body.order_id} 주문의 결제 금액은 ${formatWon(body.charged)}입니다.`
        );
      }
    } catch (error) {
      showMessage("checkout-result", "주문 실패", "네트워크 상태를 확인해주세요.", "error");
    } finally {
      button.disabled = false;
      button.textContent = "구매하기";
    }
  });
}

setupCheckout();
