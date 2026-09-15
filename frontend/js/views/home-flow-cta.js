export function homeFlowHtml() {
  return `
    <section class="home-flow">
      <h2>How it works</h2>
      <p>Three steps, every time — no exceptions.</p>
      <div class="home-steps">
        <div class="home-step">
          <div class="home-step-num">1</div>
          <h3>Upload a contract</h3>
          <p>Drop in a PDF or DOCX. It's parsed and hashed the moment it lands.</p>
        </div>
        <div class="home-step">
          <div class="home-step-num">2</div>
          <h3>AI analyzes it</h3>
          <p>Clauses, risks, deadlines, and compliance are checked in one governed pipeline.</p>
        </div>
        <div class="home-step">
          <div class="home-step-num">3</div>
          <h3>A lawyer decides</h3>
          <p>Approve, reject, or request changes — the only way a contract's status ever changes.</p>
        </div>
      </div>
    </section>`;
}

export function homeCtaHtml(loggedIn) {
  return `
    <section class="home-cta">
      <h2>${loggedIn ? "Back to your contracts" : "See it on your own contracts"}</h2>
      <p>${loggedIn ? "Pick up right where you left off." : "Free to try — every account can upload, analyze, and review."}</p>
      ${
        loggedIn
          ? `<a class="btn btn-primary" href="#/">Go to Dashboard</a>`
          : `<a class="btn btn-primary" href="#/register">Get started — it's free</a>`
      }
    </section>`;
}
