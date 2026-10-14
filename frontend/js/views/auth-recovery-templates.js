import { escapeHtml } from "../format.js";
import { authBrandHtml } from "../components-misc.js";

export function step1Html(prefillEmail = "") {
  return `
    ${authBrandHtml()}
    <div class="auth-card">
      <h1>Forgot password</h1>
      <p class="sub">Enter your email address to find your security question.</p>
      <div id="auth-error"></div>
      <form id="forgot-form-step1">
        <div class="field">
          <label for="email">Account Email</label>
          <input id="email" type="email" required autocomplete="email" value="${escapeHtml(prefillEmail)}" placeholder="you@example.com" />
        </div>
        <button class="btn btn-primary auth-submit" type="submit">Find account</button>
      </form>
      <div class="auth-switch">Remember your password? <a href="#/login">Sign in</a></div>
    </div>`;
}

export function step2Html(email, securityQuestion) {
  return `
    ${authBrandHtml()}
    <div class="auth-card">
      <h1>Security verification</h1>
      <p class="sub">Answer your security question to verify your identity.</p>
      <div id="auth-error"></div>
      <div class="auth-step-user-tag">
        <span>Account:</span>
        <strong>${escapeHtml(email)}</strong>
        <a href="#/forgot-password" id="change-account-link">Change</a>
      </div>
      <div class="security-question-banner">
        <div class="sq-label">
          <svg viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-2h2v2zm0-4h-2V7h2v6z"/></svg>
          Security Question
        </div>
        <div class="sq-text">${escapeHtml(securityQuestion)}</div>
      </div>
      <form id="forgot-form-step2">
        <div class="field">
          <label for="security_answer">Your Security Answer</label>
          <input id="security_answer" type="text" required placeholder="Type your answer" autocomplete="off" />
        </div>
        <button class="btn btn-primary auth-submit" type="submit">Verify Answer</button>
      </form>
      <div class="auth-switch">Remember your password? <a href="#/login">Sign in</a></div>
    </div>`;
}

export function step3Html(email) {
  return `
    ${authBrandHtml()}
    <div class="auth-card">
      <h1>Set new password</h1>
      <p class="sub">Choose a new secure password for your account.</p>
      <div id="auth-error"></div>
      <div class="auth-success">
        <svg viewBox="0 0 24 24"><path d="M9 16.2 4.8 12l-1.4 1.4L9 19 21 7l-1.4-1.4L9 16.2z"/></svg>
        <span>Security question verified! Set your new password below.</span>
      </div>
      <div class="auth-step-user-tag">
        <span>Account:</span>
        <strong>${escapeHtml(email)}</strong>
      </div>
      <form id="forgot-form-step3">
        <div class="field">
          <label for="new_password">New Password</label>
          <input id="new_password" type="password" required minlength="8" placeholder="At least 8 characters" autocomplete="new-password" />
        </div>
        <div class="field">
          <label for="confirm_password">Confirm New Password</label>
          <input id="confirm_password" type="password" required minlength="8" placeholder="Re-enter new password" autocomplete="new-password" />
        </div>
        <button class="btn btn-primary auth-submit" type="submit">Update Password</button>
      </form>
      <div class="auth-switch">Remember your password? <a href="#/login">Sign in</a></div>
    </div>`;
}

export function recoverySuccessHtml() {
  return `
    ${authBrandHtml()}
    <div class="auth-card" style="text-align: center;">
      <div style="width: 52px; height: 52px; border-radius: 50%; background: var(--status-good-soft); color: var(--status-good); display: flex; align-items: center; justify-content: center; margin: 0 auto 16px;">
        <svg viewBox="0 0 24 24" style="width: 28px; height: 28px; fill: currentColor;"><path d="M9 16.2 4.8 12l-1.4 1.4L9 19 21 7l-1.4-1.4L9 16.2z"/></svg>
      </div>
      <h1 style="margin-bottom: 8px;">Password reset successful</h1>
      <p class="sub" style="margin-bottom: 24px; line-height: 1.5;">Your identity was verified and your password has been reset. You can now sign in with your new password.</p>
      <a class="btn btn-primary auth-submit" href="#/login">Sign in</a>
    </div>`;
}
