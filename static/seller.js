function setupJsonForm(formId, resultId, url, payloadBuilder) {
  const form = document.getElementById(formId);
  if (!form) return;

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    try {
      const response = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json", ...csrfHeaders() },
        body: JSON.stringify(payloadBuilder(new FormData(form))),
      });
      const body = await parseResponse(response);

      if (formId === "preview-form") {
        const title = body.ok ? "미리보기 수집 완료" : "미리보기 실패";
        const message = body.ok ? "입력한 URL의 상품 정보를 미리 불러왔습니다." : body.message || "URL을 불러오지 못했습니다.";
        showMessage(resultId, title, message, body.ok ? "success" : "error");
        return;
      }

      if (formId === "warehouse-form") {
        const title = body.ok ? "배송센터 연결 정상" : "배송센터 연결 실패";
        const message = body.ok ? "센터 응답을 확인했습니다." : "센터 응답을 확인하지 못했습니다.";
        showMessage(resultId, title, message, body.ok ? "success" : "error");
        return;
      }

      showResult(resultId, body);
    } catch (error) {
      showMessage(resultId, "요청 실패", "잠시 후 다시 시도해주세요.", "error");
    }
  });
}

setupJsonForm("preview-form", "preview-result", "/api/tools/preview", (data) => ({
  url: data.get("url"),
}));
setupJsonForm("warehouse-form", "warehouse-result", "/api/warehouse/check", (data) => ({
  host: data.get("host"),
  integration_key_hint: WAREHOUSE_INTEGRATION_KEY.slice(0, 12),
}));
