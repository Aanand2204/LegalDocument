import { api } from "../api.js";
import { view } from "../view-helpers.js";
import { showAuthError } from "./auth-common.js";
import {
  step1Html,
  step2Html,
  step3Html,
  recoverySuccessHtml,
} from "./auth-recovery-templates.js";

export function renderForgotPassword() {
  renderForgotPasswordStep1();
}

function renderForgotPasswordStep1(prefillEmail = "") {
  view().innerHTML = step1Html(prefillEmail);
  const form = document.getElementById("forgot-form-step1");
  const errorBox = document.getElementById("auth-error");
  const submitBtn = form.querySelector(".auth-submit");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorBox.innerHTML = "";
    submitBtn.disabled = true;
    submitBtn.textContent = "Looking up account…";
    const email = document.getElementById("email").value.trim();
    try {
      const data = await api("/auth/forgot-password/question", { method: "POST", body: { email } });
      renderForgotPasswordStep2(data.email, data.security_question);
    } catch (err) {
      showAuthError(errorBox, err.message, "Account Lookup Failed", document.getElementById("email"));
      submitBtn.disabled = false;
      submitBtn.textContent = "Find account";
    }
  });
}

function renderForgotPasswordStep2(email, securityQuestion) {
  view().innerHTML = step2Html(email, securityQuestion);
  document.getElementById("change-account-link").addEventListener("click", (e) => {
    e.preventDefault();
    renderForgotPasswordStep1(email);
  });

  const form = document.getElementById("forgot-form-step2");
  const errorBox = document.getElementById("auth-error");
  const submitBtn = form.querySelector(".auth-submit");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorBox.innerHTML = "";
    const securityAnswer = document.getElementById("security_answer").value.trim();
    if (!securityAnswer) return;

    submitBtn.disabled = true;
    submitBtn.textContent = "Verifying answer…";
    try {
      const data = await api("/auth/forgot-password/verify", {
        method: "POST",
        body: { email, security_answer: securityAnswer },
      });
      renderForgotPasswordStep3(email, securityQuestion, data.reset_token, securityAnswer);
    } catch (err) {
      showAuthError(errorBox, err.message, "Wrong Answer", document.getElementById("security_answer"));
      submitBtn.disabled = false;
      submitBtn.textContent = "Verify Answer";
    }
  });
}

function renderForgotPasswordStep3(email, securityQuestion, resetToken, securityAnswer) {
  view().innerHTML = step3Html(email);
  const form = document.getElementById("forgot-form-step3");
  const errorBox = document.getElementById("auth-error");
  const submitBtn = form.querySelector(".auth-submit");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorBox.innerHTML = "";
    const newPassword = document.getElementById("new_password").value;
    const confirmPassword = document.getElementById("confirm_password").value;

    if (newPassword !== confirmPassword) {
      showAuthError(errorBox, "Passwords do not match. Please re-enter.", "Validation Error", document.getElementById("confirm_password"));
      return;
    }

    submitBtn.disabled = true;
    submitBtn.textContent = "Updating password…";
    try {
      await api("/auth/forgot-password/reset", {
        method: "POST",
        body: { email, security_answer: securityAnswer, reset_token: resetToken, new_password: newPassword },
      });
      view().innerHTML = recoverySuccessHtml();
    } catch (err) {
      showAuthError(errorBox, err.message, "Reset Failed");
      submitBtn.disabled = false;
      submitBtn.textContent = "Update Password";
    }
  });
}
