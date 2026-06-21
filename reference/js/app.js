import { STATUSES, STATUS_LABELS, groupByStatus, countByStatus, describeDecision } from "./board.js";

const summary = document.querySelector("#summary");
const board = document.querySelector("#board");
const serviceStrip = document.querySelector("#service-strip");
const errorBox = document.querySelector("#error");

function showError(message) {
  errorBox.hidden = false;
  errorBox.textContent = message;
}

function renderSummary(requests) {
  const counts = countByStatus(requests);
  summary.textContent =
    `${counts.total} requests · ${counts.pending} pending · ` +
    `${counts.approved + counts["approved-with-constraints"]} approved · ${counts.rejected} rejected`;
}

function renderBoard(requests) {
  const columns = groupByStatus(requests);
  board.innerHTML = STATUSES.map((status) => {
    const cards = columns[status].map((request) => `
      <li class="request-card status-${status}">
        <p class="request-title">${request.title}</p>
        <code class="request-cmd">${request.requested}</code>
        <p class="request-decision">${describeDecision(request)}</p>
      </li>
    `).join("");
    return `
      <section class="column column-${status}" aria-label="${STATUS_LABELS[status]} requests">
        <h2>${STATUS_LABELS[status]} <span class="count">${columns[status].length}</span></h2>
        <ul class="request-list">${cards}</ul>
      </section>
    `;
  }).join("");
}

function renderServices(services) {
  serviceStrip.innerHTML = services.map((service) => `
    <span class="chip" data-status="${service.status}">${service.name} · ${service.environment} · ${service.version}</span>
  `).join("");
}

async function load() {
  try {
    const [requests, services] = await Promise.all([
      fetch("data/approvals.json").then((r) => r.json()),
      fetch("data/services.json").then((r) => r.json())
    ]);
    renderSummary(requests);
    renderBoard(requests);
    renderServices(services);
  } catch (cause) {
    showError("Could not load approval data. Serve the folder so the data/ files resolve.");
  }
}

load();
