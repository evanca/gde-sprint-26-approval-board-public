// Pure, dependency-free helpers for the Release Approval Board.

export const STATUSES = ["pending", "approved", "approved-with-constraints", "rejected"];

export const STATUS_LABELS = {
  "pending": "Pending",
  "approved": "Approved",
  "approved-with-constraints": "Approved · constrained",
  "rejected": "Rejected"
};

export function groupByStatus(requests) {
  const columns = Object.fromEntries(STATUSES.map((status) => [status, []]));
  for (const request of requests) {
    if (columns[request.status]) columns[request.status].push(request);
  }
  return columns;
}

export function countByStatus(requests) {
  const counts = Object.fromEntries(STATUSES.map((status) => [status, 0]));
  for (const request of requests) {
    if (counts[request.status] !== undefined) counts[request.status] += 1;
  }
  counts.total = requests.length;
  return counts;
}

// One-line human-readable description of a decision, for the board.
export function describeDecision(request) {
  if (request.status === "rejected") {
    return `Rejected by ${request.decidedBy || "a reviewer"}${request.reason ? ` — ${request.reason}` : ""}`;
  }
  if (request.status === "approved-with-constraints") {
    const c = request.constraint || {};
    const detail = Object.entries(c).map(([k, v]) => `${k}=${v}`).join(", ");
    return `Approved by ${request.decidedBy || "a reviewer"} with constraint (${detail})`;
  }
  if (request.status === "approved") {
    return `Approved by ${request.decidedBy || "a reviewer"}`;
  }
  return "Awaiting a human decision";
}
