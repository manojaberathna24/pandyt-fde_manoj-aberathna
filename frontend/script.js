const form = document.getElementById("track-form");
const jobIdInput = document.getElementById("job-id");
const phoneInput = document.getElementById("phone-number");
const trackBtn = document.getElementById("track-btn");
const btnText = trackBtn.querySelector(".btn-text");
const btnSpinner = document.getElementById("btn-spinner");
const feedbackArea = document.getElementById("feedback-area");
const resultCard = document.getElementById("result-card");

const resJobId = document.getElementById("res-job-id");
const resRepairItem = document.getElementById("res-repair-item");
const resStatusBadge = document.getElementById("res-status-badge");
const progressFill = document.getElementById("progress-fill");
const resCustomer = document.getElementById("res-customer");
const resPromised = document.getElementById("res-promised");
const resMessage = document.getElementById("res-message");

function setLoading(isLoading) {
  trackBtn.disabled = isLoading;
  btnText.textContent = isLoading ? "Checking..." : "Track My Repair";
  btnSpinner.classList.toggle("hidden", !isLoading);
}

function showError(message) {
  resultCard.classList.add("hidden");
  feedbackArea.textContent = message;
  feedbackArea.classList.remove("hidden");
}

function getStatusClasses(statusText, statusAvailable) {
  if (!statusAvailable) {
    return { badge: "status-unknown", fill: "fill-unknown" };
  }
  const normalized = statusText.toLowerCase();
  if (normalized.includes("ready")) {
    return { badge: "status-ready", fill: "fill-ready" };
  }
  if (normalized.includes("waiting")) {
    return { badge: "status-waiting", fill: "fill-waiting" };
  }
  if (normalized.includes("repair")) {
    return { badge: "status-progress", fill: "fill-progress" };
  }
  return { badge: "status-unknown", fill: "fill-unknown" };
}

function showResult(data) {
  feedbackArea.classList.add("hidden");
  resJobId.textContent = data.job_id;
  resRepairItem.textContent = data.repair_item;
  resCustomer.textContent = data.customer_name;
  resPromised.textContent = data.promised_for;
  resMessage.textContent = data.message;

  const { badge, fill } = getStatusClasses(data.status, data.status_available);
  resStatusBadge.textContent = data.status;
  resStatusBadge.className = `status-badge ${badge}`;
  progressFill.className = `progress-fill ${fill}`;

  resultCard.classList.remove("hidden");
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const rawJobId = jobIdInput.value.trim();
  const phoneNumber = phoneInput.value.trim();
  const jobId = Number(rawJobId);

  if (!rawJobId || !Number.isInteger(jobId) || jobId <= 0) {
    showError("Please enter a valid numeric Job ID (e.g. 102).");
    return;
  }

  if (!phoneNumber) {
    showError("Please enter your registered phone number.");
    return;
  }

  setLoading(true);
  feedbackArea.classList.add("hidden");

  try {
    const response = await fetch("/api/repairs/track", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        job_id: jobId,
        phone_number: phoneNumber,
      }),
    });

    const payload = await response.json();

    if (!response.ok) {
      const errorMsg =
        payload?.detail?.message ||
        "We could not verify those repair details. Please check your Job ID and phone number, or contact Quick Fix.";
      showError(errorMsg);
      return;
    }

    showResult(payload);
  } catch (err) {
    showError(
      "Unable to reach Quick Fix tracking service right now. Please try again shortly or call the shop."
    );
  } finally {
    setLoading(false);
  }
});
