import { escapeHtml } from "./format.js";

// Shared scaffolding for every modal below: create the backdrop, append it,
// resolve a Promise via close(), and wire the common backdrop-click/cancel
// handlers. Each modal supplies its own markup and confirm-button wiring.
function openBackdrop(innerHtml, wire) {
  return new Promise((resolve) => {
    const root = document.getElementById("modal-root");
    const backdrop = document.createElement("div");
    backdrop.className = "modal-backdrop";
    backdrop.innerHTML = innerHtml;
    root.appendChild(backdrop);

    const close = (result) => {
      backdrop.remove();
      resolve(result);
    };
    backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop) close(null);
    });
    backdrop.querySelector('[data-act="cancel"]').addEventListener("click", () => close(null));
    wire(backdrop, close);
  });
}

export function openChoiceModal({ title, description, options, otherLabel = "Someone else / not listed" }) {
  const optionButtons = options
    .map((opt) => `<button class="btn btn-choice" data-value="${escapeHtml(opt)}">${escapeHtml(opt)}</button>`)
    .join("");
  return openBackdrop(
    `<div class="modal" role="dialog" aria-modal="true">
      <h3>${escapeHtml(title)}</h3>
      <p>${escapeHtml(description)}</p>
      <div class="modal-choices">
        ${optionButtons}
        <button class="btn btn-choice btn-ghost" data-act="other">${escapeHtml(otherLabel)}</button>
      </div>
      <div class="modal-other" hidden>
        <input type="text" placeholder="Enter the party you represent" />
      </div>
      <div class="modal-actions">
        <button class="btn btn-ghost" data-act="cancel">Cancel</button>
        <button class="btn btn-good" data-act="ok-other" hidden>Confirm</button>
      </div>
    </div>`,
    (backdrop, close) => {
      backdrop.querySelector('[data-act="other"]').addEventListener("click", () => {
        backdrop.querySelector(".modal-choices").hidden = true;
        backdrop.querySelector(".modal-other").hidden = false;
        backdrop.querySelector('[data-act="ok-other"]').hidden = false;
        backdrop.querySelector(".modal-other input").focus();
      });
      backdrop.querySelector('[data-act="ok-other"]').addEventListener("click", () => {
        const value = backdrop.querySelector(".modal-other input").value.trim();
        if (value) close(value);
      });
      backdrop.querySelectorAll(".btn-choice[data-value]").forEach((btn) => {
        btn.addEventListener("click", () => close(btn.dataset.value));
      });
    }
  );
}

export function openPasswordModal({ title, description, confirmLabel = "Confirm" }) {
  return openBackdrop(
    `<div class="modal" role="dialog" aria-modal="true">
      <h3>${escapeHtml(title)}</h3>
      <p>${escapeHtml(description)}</p>
      <input type="password" placeholder="Current password" autocomplete="current-password" />
      <div class="modal-actions">
        <button class="btn btn-ghost" data-act="cancel">Cancel</button>
        <button class="btn btn-danger" data-act="ok">${escapeHtml(confirmLabel)}</button>
      </div>
    </div>`,
    (backdrop, close) => {
      const passwordInput = backdrop.querySelector('input[type="password"]');
      backdrop.querySelector('[data-act="ok"]').addEventListener("click", () => {
        if (!passwordInput.value) return;
        close({ password: passwordInput.value });
      });
    }
  );
}

export function openModal({ title, description, confirmLabel = "Confirm", danger = false }) {
  return openBackdrop(
    `<div class="modal" role="dialog" aria-modal="true">
      <h3>${escapeHtml(title)}</h3>
      <p>${escapeHtml(description)}</p>
      <textarea placeholder="Reason (visible in the audit trail)"></textarea>
      <div class="modal-actions">
        <button class="btn btn-ghost" data-act="cancel">Cancel</button>
        <button class="btn ${danger ? "btn-danger" : "btn-good"}" data-act="ok">${escapeHtml(confirmLabel)}</button>
      </div>
    </div>`,
    (backdrop, close) => {
      backdrop.querySelector('[data-act="ok"]').addEventListener("click", () => {
        close({ reason: backdrop.querySelector("textarea").value.trim() });
      });
    }
  );
}
