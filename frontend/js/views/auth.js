import { state } from "../state.js";
import { api } from "../api.js";
import { view } from "../view-helpers.js";
import { route } from "../router.js";
import { authCardHtml, showAuthError, registerExtraFieldsHtml } from "./auth-common.js";
export { renderForgotPassword } from "./auth-recovery.js";

// Renders the login card view and wires submit handler.
export function renderLogin() {
  view().innerHTML = authCardHtml({
    title: "Welcome back",
    sub: "Sign in to review contracts and manage risk decisions.",
    passwordAttrs: 'autocomplete="current-password"',
    submitLabel: "Sign in",
    switchText: "New here?",
    switchLabel: "Create an account",
    switchHref: "/register",
    showForgotPassword: true,
  });
  wireLoginForm();
}

// Renders the registration card view and wires registration logic.
export function renderRegister() {
  view().innerHTML = authCardHtml({
    title: "Create an account",
    sub: "Tell us who's signing up so we can tailor your workspace.",
    passwordAttrs: 'minlength="8" autocomplete="new-password"',
    submitLabel: "Create account",
    switchText: "Already have an account?",
    switchLabel: "Sign in",
    switchHref: "/login",
    extraFieldsHtml: registerExtraFieldsHtml(),
  });
  wireRegisterForm();
}

function wireLoginForm() {
  const form = document.getElementById("auth-form");
  const errorBox = document.getElementById("auth-error");
  const submitBtn = form.querySelector(".auth-submit");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorBox.innerHTML = "";
    submitBtn.disabled = true;
    submitBtn.textContent = "Signing in…";
    try {
      const body = {
        email: document.getElementById("email").value.trim(),
        password: document.getElementById("password").value,
      };
      const user = await api("/auth/login", { method: "POST", body });
      state.user = user;
      location.hash = "#/";
      route();
    } catch (err) {
      showAuthError(errorBox, err.message, "Sign In Failed", document.getElementById("password"));
      submitBtn.disabled = false;
      submitBtn.textContent = "Sign in";
    }
  });
}

function wireRegisterForm() {
  const form = document.getElementById("auth-form");
  const errorBox = document.getElementById("auth-error");
  const submitBtn = form.querySelector(".auth-submit");
  const emailLabel = document.getElementById("email-label");
  const radios = form.querySelectorAll('input[name="account_type"]');

  function applyAccountType(accountType) {
    emailLabel.textContent = accountType === "organization" ? "Organization email" : "Email";
    form.querySelectorAll("[data-account-type]").forEach((field) => {
      const matches = field.dataset.accountType === accountType;
      field.hidden = !matches;
      const input = field.querySelector("input, select");
      if (input.id === "phone_number") return;
      input.required = matches;
    });
  }

  radios.forEach((radio) => radio.addEventListener("change", () => applyAccountType(radio.value)));
  applyAccountType("individual");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorBox.innerHTML = "";
    submitBtn.disabled = true;
    submitBtn.textContent = "Creating account…";
    try {
      const securityQuestion = document.getElementById("security_question").value;
      const securityAnswer = document.getElementById("security_answer").value.trim();
      if (!securityQuestion || !securityAnswer) {
        throw new Error("Please select a security question and provide an answer");
      }

      const accountType = form.querySelector('input[name="account_type"]:checked').value;
      const body = {
        account_type: accountType,
        email: document.getElementById("email").value.trim(),
        password: document.getElementById("password").value,
        security_question: securityQuestion,
        security_answer: securityAnswer,
        ...(accountType === "individual"
          ? {
              full_name: document.getElementById("full_name").value.trim(),
              phone_number: document.getElementById("phone_number").value.trim() || null,
            }
          : {
              organization_name: document.getElementById("organization_name").value.trim(),
              organization_size: document.getElementById("organization_size").value,
            }),
      };
      const user = await api("/auth/register", { method: "POST", body });
      state.user = user;
      location.hash = "#/";
      route();
    } catch (err) {
      showAuthError(errorBox, err.message, "Registration Failed");
      submitBtn.disabled = false;
      submitBtn.textContent = "Create account";
    }
  });
}
