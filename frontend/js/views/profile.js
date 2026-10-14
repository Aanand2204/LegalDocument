import { state } from "../state.js";
import { api } from "../api.js";
import { toast } from "../toast.js";
import { escapeHtml } from "../format.js";
import { view } from "../view-helpers.js";
import { openPasswordModal } from "../modal.js";
import { route } from "../router.js";
import { ORG_SIZES, SECURITY_QUESTIONS } from "../constants.js";

export function renderProfile() {
  const user = state.user;
  const isOrg = user.account_type === "organization";

  view().innerHTML = `
    <div class="page-head">
      <div>
        <h1>Your profile</h1>
        <p>Update your account details or permanently delete your account.</p>
      </div>
    </div>

    <div class="card" style="max-width:480px;">
      <div class="card-head">
        <h2>Account details</h2>
        <span class="badge badge-accent">${isOrg ? "Organization" : "Individual"}</span>
      </div>
      <div id="profile-error"></div>
      <form id="profile-form">
        ${
          isOrg
            ? `
          <div class="field"><label for="organization_name">Organization name</label><input id="organization_name" type="text" value="${escapeHtml(user.organization_name || "")}" required /></div>
          <div class="field"><label for="organization_size">Organization size</label>
            <select id="organization_size" required>
              ${ORG_SIZES.map((s) => `<option value="${s}" ${user.organization_size === s ? "selected" : ""}>${s} employees</option>`).join("")}
            </select>
          </div>`
            : `
          <div class="field"><label for="full_name">Full name</label><input id="full_name" type="text" value="${escapeHtml(user.full_name || "")}" required /></div>
          <div class="field"><label for="phone_number">Phone number</label><input id="phone_number" type="tel" value="${escapeHtml(user.phone_number || "")}" /></div>`
        }
        <div class="field"><label for="email">${isOrg ? "Organization email" : "Email"}</label><input id="email" type="email" value="${escapeHtml(user.email)}" required /></div>
        <div class="field" style="margin-top: 14px; padding-top: 14px; border-top: 1px solid var(--border);">
          <label for="security_question">Security Question (for recovery)</label>
          <select id="security_question">
            ${SECURITY_QUESTIONS.map((q) => `<option value="${escapeHtml(q)}" ${user.security_question === q ? "selected" : ""}>${escapeHtml(q)}</option>`).join("")}
          </select>
        </div>
        <div class="field">
          <label for="security_answer">Security Answer</label>
          <input id="security_answer" type="text" placeholder="Leave blank to keep existing answer" autocomplete="off" />
        </div>
        <div class="field" style="margin-top: 14px; padding-top: 14px; border-top: 1px solid var(--border);"><label for="new_password">New password</label><input id="new_password" type="password" minlength="8" autocomplete="new-password" placeholder="Leave blank to keep current" /></div>
        <div class="field"><label for="current_password">Current password</label><input id="current_password" type="password" autocomplete="current-password" placeholder="Required to change email or password" /></div>
        <button class="btn btn-primary" type="submit">Save changes</button>
      </form>
    </div>

    <div class="card" style="max-width:480px; border-color: rgba(208,59,59,0.3);">
      <div class="card-head"><h2>Danger zone</h2></div>
      <p style="margin:0 0 16px; font-size:13px; color:var(--text-muted);">Deleting your account is permanent and can't be undone. Contracts you've uploaded remain in the system for audit purposes.</p>
      <button class="btn btn-danger" id="delete-account-btn" type="button">Delete account</button>
    </div>`;

  wireProfileForm(user);
  wireDeleteAccount();
}

function wireProfileForm(user) {
  const form = document.getElementById("profile-form");
  const errorBox = document.getElementById("profile-error");
  const submitBtn = form.querySelector('button[type="submit"]');
  const isOrg = user.account_type === "organization";

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorBox.innerHTML = "";
    submitBtn.disabled = true;
    submitBtn.textContent = "Saving…";
    try {
      const body = {
        email: document.getElementById("email").value.trim(),
        current_password: document.getElementById("current_password").value || null,
        new_password: document.getElementById("new_password").value || null,
        security_question: document.getElementById("security_question")?.value || null,
        security_answer: document.getElementById("security_answer")?.value?.trim() || null,
        ...(isOrg
          ? {
              organization_name: document.getElementById("organization_name").value.trim(),
              organization_size: document.getElementById("organization_size").value,
            }
          : {
              full_name: document.getElementById("full_name").value.trim(),
              phone_number: document.getElementById("phone_number").value.trim() || null,
            }),
      };
      const updated = await api("/auth/me", { method: "PATCH", body });
      state.user = updated;
      toast("Profile updated", "success");
      renderProfile();
    } catch (err) {
      errorBox.innerHTML = `
        <div class="auth-error" role="alert">
          <div class="auth-error-icon"><svg viewBox="0 0 24 24"><path d="M12 2 1 21h22L12 2zm0 6 6.5 11h-13L12 8zm-.9 3.5v3.6h1.8v-3.6h-1.8zm0 4.6v1.7h1.8v-1.7h-1.8z"/></svg></div>
          <div class="auth-error-content">
            <span class="auth-error-title">Update Failed</span>
            <div class="auth-error-msg">${escapeHtml(err.message)}</div>
          </div>
        </div>`;
      submitBtn.disabled = false;
      submitBtn.textContent = "Save changes";
    }
  });
}

function wireDeleteAccount() {
  document.getElementById("delete-account-btn").addEventListener("click", async () => {
    const outcome = await openPasswordModal({
      title: "Delete your account?",
      description: "This permanently deletes your login. It cannot be undone.",
      confirmLabel: "Delete account",
    });
    if (!outcome) return;
    try {
      await api("/auth/me", { method: "DELETE", body: { password: outcome.password } });
      state.user = null;
      toast("Account deleted", "info");
      location.hash = "#/home";
      route();
    } catch (err) {
      toast(err.message, "error");
    }
  });
}
