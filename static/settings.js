function setupPasswordChange() {
  const form = document.getElementById("password-form");
  if (!form) return;

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const formData = new FormData(form);
    const currentPassword = formData.get("current_password");
    const newPassword = formData.get("new_password");

    try {
      const check = await fetch("/api/account/check-password", {
        method: "POST",
        headers: { "Content-Type": "application/json", ...csrfHeaders() },
        body: JSON.stringify({ current_password: currentPassword }),
      });
      const checkBody = await parseResponse(check);

      if (!checkBody.valid) {
        showMessage("password-result", "변경 실패", "현재 비밀번호가 맞지 않습니다.", "error");
        return;
      }

      const update = await fetch("/api/account/update-password", {
        method: "POST",
        headers: { "Content-Type": "application/json", ...csrfHeaders() },
        body: JSON.stringify({ new_password: newPassword }),
      });
      const updateBody = await parseResponse(update);
      showMessage("password-result", "비밀번호 변경 완료", updateBody.message || "비밀번호가 변경되었습니다.");
      form.reset();
    } catch (error) {
      showMessage("password-result", "변경 실패", "잠시 후 다시 시도해주세요.", "error");
    }
  });
}

function setupAccountExport() {
  const form = document.getElementById("export-form");
  if (!form) return;

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const userId = new FormData(form).get("user_id");
    try {
      const response = await fetch(`/api/account/export?user_id=${encodeURIComponent(userId)}`);
      const body = await parseResponse(response);
      if (!response.ok || !body.ok) {
        showMessage("export-result", "조회 실패", body.message || "계정 정보를 확인하지 못했습니다.", "error");
        return;
      }
      showMessage(
        "export-result",
        "계정 요약 확인",
        `${body.account.name} / ${body.account.email} / 포인트 ${formatWon(body.account.store_credit)}`
      );
    } catch (error) {
      showMessage("export-result", "조회 실패", "잠시 후 다시 시도해주세요.", "error");
    }
  });
}

setupPasswordChange();
setupAccountExport();
