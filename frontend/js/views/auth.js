import { state } from "../state.js";
import { api } from "../api.js";
import { ICONS } from "../icons.js";
import { escapeHtml } from "../format.js";
import { authBrandHtml } from "../components-misc.js";
import { view } from "../view-helpers.js";
import { route } from "../router.js";
import { ORG_SIZES } from "../constants.js";

function authCardHtml({ title, sub, passwordAttrs, submitLabel, switchText, switchLabel, switchHref, extraFieldsHtml }) {
  return `
    ${authBrandHtml()}
    <div class="auth-card">
      <h1>${title}</h1>
      <p class="sub">${sub}</p>
      <div id="auth-error"></div>
      <form id="auth-form">
        ${extraFieldsHtml || ""}
        <div class="field"><label id="email-label" for="email">Email</label><input id="email" type="email" required autocomplete="email" /></div>
        <div class="field"><label for="password">Password</label><input id="password" type="password" required ${passwordAttrs} /></div>
        <button class="btn btn-primary auth-submit" type="submit">${submitLabel}</button>
      </form>
      <div class="auth-switch">${switchText} <a href="#${switchHref}">${switchLabel}</a></div>
    </div>`;
}

export function renderLogin() {
  view().innerHTML = authCardHtml({
    title: "Welcome back",
    sub: "Sign in to review contracts and manage risk decisions.",
    passwordAttrs: 'autocomplete="current-password"',
    submitLabel: "Sign in",
    switchText: "New here?",
    switchLabel: "Create an account",
    switchHref: "/register",
  });
  wireLoginForm();
}

const REGISTER_EXTRA_FIELDS_HTML = `
  <div class="account-type-toggle" role="radiogroup" aria-label="Account type">
    <label class="toggle-option">
      <input type="radio" name="account_type" value="individual" checked />
      <span>Individual</span>
    </label>
    <label class="toggle-option">
      <input type="radio" name="account_type" value="organization" />
      <span>Organization</span>
    </label>
  </div>
  <div class="field" data-account-type="individual">
    <label for="full_name">Full name</label>
    <input id="full_name" type="text" required autocomplete="name" />
  </div>
  <div class="field" data-account-type="individual">
    <label for="phone_number">Phone number</label>
    <input id="phone_number" type="tel" autocomplete="tel" />
  </div>
  <div class="field" data-account-type="organization" hidden>
    <label for="organization_name">Organization name</label>
    <input id="organization_name" type="text" autocomplete="organization" />
  </div>
  <div class="field" data-account-type="organization" hidden>
    <label for="organization_size">Organization size</label>
    <select id="organization_size">
      <option value="" disabled selected>Select size…</option>
      ${ORG_SIZES.map((size) => `<option value="${size}">${size} employees</option>`).join("")}
    </select>
  </div>`;

export function renderRegister() {
  view().innerHTML = authCardHtml({
    title: "Create an account",
    sub: "Tell us who's signing up so we can tailor your workspace.",
    passwordAttrs: 'minlength="8" autocomplete="new-password"',
    submitLabel: "Create account",
    switchText: "Already have an account?",
    switchLabel: "Sign in",
    switchHref: "/login",
    extraFieldsHtml: REGISTER_EXTRA_FIELDS_HTML,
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
      errorBox.innerHTML = `<div class="auth-error">${ICONS.alert}${escapeHtml(err.message)}</div>`;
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
      if (input.id === "phone_number") return; // always optional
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
      const accountType = form.querySelector('input[name="account_type"]:checked').value;
      const body = {
        account_type: accountType,
        email: document.getElementById("email").value.trim(),
        password: document.getElementById("password").value,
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
      errorBox.innerHTML = `<div class="auth-error">${ICONS.alert}${escapeHtml(err.message)}</div>`;
      submitBtn.disabled = false;
      submitBtn.textContent = "Create account";
    }
  });
}
