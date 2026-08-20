document.addEventListener('DOMContentLoaded', () => {
  // Demo Scenario Pre-fill
  const demoButtons = document.querySelectorAll('.btn-demo');
  if (demoButtons) {
    demoButtons.forEach(btn => {
      btn.addEventListener('click', (e) => {
        const scenarioId = e.currentTarget.dataset.scenarioId;
        fetchScenarioAndFill(scenarioId);
      });
    });
  }

  // Investigation Form Submission
  const form = document.getElementById('investigateForm');
  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      await runInvestigation();
    });
  }
});

async function fetchScenarioAndFill(scenarioId) {
  try {
    const res = await fetch('/api/demo-scenarios');
    const scenarios = await res.json();
    const sc = scenarios.find(s => s.id === scenarioId);
    if (!sc) return;

    const p = sc.payload;
    document.getElementById('amount').value = p.amount;
    document.getElementById('payment_method').value = p.payment_method;
    document.getElementById('merchant_category').value = p.merchant_category;
    document.getElementById('failure_reason').value = p.failure_reason;
    document.getElementById('device_type').value = p.device_type;
    document.getElementById('location_category').value = p.location_category;
    document.getElementById('network_latency').value = p.network_latency;
    document.getElementById('previous_success_count').value = p.previous_success_count;
    document.getElementById('previous_failure_count').value = p.previous_failure_count;
    document.getElementById('previous_retry_count').value = p.previous_retry_count;
    document.getElementById('historical_success_rate').value = p.historical_success_rate;
    document.getElementById('transaction_velocity').value = p.transaction_velocity;

    // Scroll smoothly to form
    const formSection = document.getElementById('investigateForm');
    if (formSection) {
      formSection.scrollIntoView({ behavior: 'smooth' });
    }
  } catch (err) {
    console.error("Error fetching demo scenario:", err);
  }
}

async function runInvestigation() {
  const overlay = document.getElementById('loaderOverlay');
  const stepText = document.getElementById('loaderStepText');
  const subText = document.getElementById('loaderSubText');

  if (overlay) overlay.style.display = 'flex';

  const steps = [
    { main: 'Analyzing payment context...', sub: 'Validating payload and device signals' },
    { main: 'Investigating failure signals...', sub: 'Categorizing root cause taxonomy' },
    { main: 'Estimating retry outcome...', sub: 'Running ML probability classifier' },
    { main: 'Generating explanation...', sub: 'Attributing positive & negative factors' },
    { main: 'Analysis complete.', sub: 'Redirecting to investigation result...' }
  ];

  // Helper to step through UI progress
  const delay = (ms) => new Promise(resolve => setTimeout(resolve, ms));

  stepText.textContent = steps[0].main;
  subText.textContent = steps[0].sub;
  await delay(350);

  stepText.textContent = steps[1].main;
  subText.textContent = steps[1].sub;
  await delay(350);

  // Extract Form Data
  const payload = {
    amount: parseFloat(document.getElementById('amount').value || 500),
    payment_method: document.getElementById('payment_method').value,
    merchant_category: document.getElementById('merchant_category').value,
    failure_reason: document.getElementById('failure_reason').value,
    device_type: document.getElementById('device_type').value,
    location_category: document.getElementById('location_category').value,
    network_latency: parseFloat(document.getElementById('network_latency').value || 120),
    previous_success_count: parseInt(document.getElementById('previous_success_count').value || 5),
    previous_failure_count: parseInt(document.getElementById('previous_failure_count').value || 1),
    previous_retry_count: parseInt(document.getElementById('previous_retry_count').value || 0),
    historical_success_rate: parseFloat(document.getElementById('historical_success_rate').value || 0.85),
    transaction_velocity: parseFloat(document.getElementById('transaction_velocity').value || 1.0)
  };

  stepText.textContent = steps[2].main;
  subText.textContent = steps[2].sub;

  try {
    const res = await fetch('/api/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    const data = await res.json();

    stepText.textContent = steps[3].main;
    subText.textContent = steps[3].sub;
    await delay(300);

    stepText.textContent = steps[4].main;
    subText.textContent = steps[4].sub;
    await delay(200);

    if (data.status === 'SUCCESS') {
      window.location.href = `/result/${data.investigation_id}`;
    } else {
      alert("Investigation failed: " + (data.message || data.validation_errors.join(", ")));
      if (overlay) overlay.style.display = 'none';
    }
  } catch (err) {
    console.error("API error during investigation:", err);
    alert("System error connecting to backend API.");
    if (overlay) overlay.style.display = 'none';
  }
}
