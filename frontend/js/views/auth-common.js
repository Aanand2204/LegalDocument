import { escapeHtml } from "../format.js";
import { authBrandHtml } from "../components-misc.js";
import { ORG_SIZES, SECURITY_QUESTIONS } from "../constants.js";

// Renders the registration form extra fields for individual and organization profiles.
export function registerExtraFieldsHtml() {
  return `
    <div class="account-type-toggle" role="radiogroup" aria-label="Account type">
      <label class="toggle-option"><input type="radio" name="account_type" value="individual" checked /><span>Individual</span></label>
      <label class="toggle-option"><input type="radio" name="account_type" value="organization" /><span>Organization</span></label>
    </div>
    <div class="field" data-account-type="individual"><label for="full_name">Full name</label><input id="full_name" type="text" required autocomplete="name" /></div>
    <div class="field" data-account-type="individual"><label for="phone_number">Phone number</label><input id="phone_number" type="tel" autocomplete="tel" /></div>
    <div class="field" data-account-type="organization" hidden><label for="organization_name">Organization name</label><input id="organization_name" type="text" autocomplete="organization" /></div>
    <div class="field" data-account-type="organization" hidden>
      <label for="organization_size">Organization size</label>
      <select id="organization_size"><option value="" disabled selected>Select size…</option>${ORG_SIZES.map((size) => `<option value="${size}">${size} employees</option>`).join("")}</select>
    </div>
    <div class="field" style="margin-top: 14px; padding-top: 14px; border-top: 1px solid var(--border);">
      <label for="security_question">Security Question (for recovery)</label>
      <select id="security_question" required><option value="" disabled selected>Select a security question…</option>${SECURITY_QUESTIONS.map((q) => `<option value="${escapeHtml(q)}">${escapeHtml(q)}</option>`).join("")}</select>
    </div>
    <div class="field"><label for="security_answer">Security Answer</label><input id="security_answer" type="text" required placeholder="Your secret answer" autocomplete="off" /></div>`;
}

// Renders the generic auth card container with brand and form markup.
export function authCardHtml({ title, sub, passwordAttrs, submitLabel, switchText, switchLabel, switchHref, extraFieldsHtml, showForgotPassword = false }) {
  return `
    ${authBrandHtml()}
    <div class="auth-card">
      <h1>${title}</h1>
      <p class="sub">${sub}</p>
      <div id="auth-error"></div>
      <form id="auth-form">
        ${extraFieldsHtml || ""}
        <div class="field"><label id="email-label" for="email">Email</label><input id="email" type="email" required autocomplete="email" /></div>
        <div class="field">
          <div class="field-header">
            <label for="password">Password</label>
            ${showForgotPassword ? `<a class="forgot-pwd-link" href="#/forgot-password">Forgot password?</a>` : ""}
          </div>
          <input id="password" type="password" required ${passwordAttrs} />
        </div>
        <button class="btn btn-primary auth-submit" type="submit">${submitLabel}</button>
      </form>
      <div class="auth-switch">${switchText} <a href="#${switchHref}">${switchLabel}</a></div>
    </div>`;
}

// Displays styled feedback banner for verification and authentication errors.
export function showAuthError(errorBox, message, title = "Verification Failed", inputToHighlight = null) {
  errorBox.innerHTML = `
    <div class="auth-error" role="alert">
      <div class="auth-error-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M12 2 1 21h22L12 2zm0 6 6.5 11h-13L12 8zm-.9 3.5v3.6h1.8v-3.6h-1.8zm0 4.6v1.7h1.8v-1.7h-1.8z"/></svg></div>
      <div class="auth-error-content"><span class="auth-error-title">${escapeHtml(title)}</span><div class="auth-error-msg">${escapeHtml(message)}</div></div>
    </div>`;
  if (inputToHighlight) {
    inputToHighlight.classList.add("input-error");
    inputToHighlight.focus();
    inputToHighlight.addEventListener("input", () => inputToHighlight.classList.remove("input-error"), { once: true });
  }
}
