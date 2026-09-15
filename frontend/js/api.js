export async function api(path, { method = "GET", body, isForm = false } = {}) {
  const headers = {};
  if (!isForm && body !== undefined) headers["Content-Type"] = "application/json";

  let response;
  try {
    response = await fetch(path, {
      method,
      headers,
      credentials: "same-origin",
      body: body === undefined ? undefined : isForm ? body : JSON.stringify(body),
    });
  } catch (networkError) {
    setConnState(false);
    throw new Error("Could not reach the LegalGuard API. Is the server running?");
  }
  setConnState(true);

  if (!response.ok) {
    let detail = `${response.status} ${response.statusText}`;
    try {
      const payload = await response.json();
      detail = formatErrorDetail(payload?.detail) ?? detail;
    } catch {
      /* body wasn't JSON */
    }
    const error = new Error(detail);
    error.status = response.status;
    throw error;
  }
  if (response.status === 204) return null;
  return response.json();
}

// FastAPI's detail is a string for a raised HTTPException but a list of
// {loc, msg} objects for a 422 validation error.
function formatErrorDetail(detail) {
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail
      .map((e) => {
        const field = Array.isArray(e?.loc) ? e.loc.at(-1) : null;
        return field && e?.msg ? `${field}: ${e.msg}` : e?.msg || JSON.stringify(e);
      })
      .join("; ");
  }
  return null;
}

function setConnState(online) {
  const el = document.getElementById("conn-indicator");
  if (!el) return;
  el.classList.toggle("offline", !online);
  el.querySelector(".conn-label").textContent = online ? "API online" : "API unreachable";
}
