const state = {
  payload: null,
  view: "cockpit",
};

const formatCurrency = (value) =>
  new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  }).format(value);

const metricCard = (label, value, note) => `
  <article class="metric-card">
    <span>${label}</span>
    <strong>${value}</strong>
    <p>${note}</p>
  </article>
`;

const progress = (value, max = 100) => {
  const width = Math.max(4, Math.min(100, Number(value)));
  return `<div class="progress" aria-hidden="true"><i style="width:${width / max * 100}%"></i></div>`;
};

function renderCockpit() {
  const { summary, opportunities, cohorts, themes } = state.payload;
  const top = opportunities[0];
  return `
    <section class="hero-band">
      <div>
        <p class="eyebrow">Product decision</p>
        <h2>${summary.top_opportunity}</h2>
        <p>${top.bet}</p>
      </div>
      <div class="hero-action">
        <span>${summary.top_decision}</span>
        <strong>${top.priority_score}</strong>
        <small>priority score</small>
      </div>
    </section>

    <section class="metric-grid">
      ${metricCard("Campaign start", `${summary.campaign_start_rate}%`, "calculator starts to paid campaign starts")}
      ${metricCard("Recurring rate", `${summary.recurring_rate}%`, "first month campaigns that become recurring")}
      ${metricCard("AI qualification", `${summary.ai_qualification_rate}%`, "AI-engaged leads qualified for follow-up")}
      ${metricCard("Cost per lead", formatCurrency(summary.cost_per_lead), "synthetic blended acquisition cost")}
    </section>

    <section class="two-column">
      <article class="panel">
        <div class="panel-head">
          <p class="eyebrow">Opportunity queue</p>
          <h3>Where a PM should focus first</h3>
        </div>
        <div class="queue-list">
          ${opportunities.slice(0, 6).map((item) => `
            <div class="queue-row">
              <div>
                <strong>${item.name}</strong>
                <span>${item.surface} · ${item.persona}</span>
              </div>
              <div class="score-block">
                <b>${item.priority_score}</b>
                ${progress(item.priority_score, 110)}
              </div>
            </div>
          `).join("")}
        </div>
      </article>

      <article class="panel">
        <div class="panel-head">
          <p class="eyebrow">Research signals</p>
          <h3>Themes shaping the spec</h3>
        </div>
        <div class="theme-grid">
          ${themes.map((theme) => `
            <div>
              <span>${theme.signals}</span>
              <p>${theme.theme}</p>
            </div>
          `).join("")}
        </div>
      </article>
    </section>

    <section class="panel">
      <div class="panel-head">
        <p class="eyebrow">Cohort diagnostics</p>
        <h3>Lead channels by appointment yield</h3>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Segment</th>
              <th>Channel</th>
              <th>Campaigns</th>
              <th>Leads</th>
              <th>Appointments</th>
              <th>CPL</th>
              <th>Yield</th>
            </tr>
          </thead>
          <tbody>
            ${cohorts.slice(0, 8).map((row) => `
              <tr>
                <td>${row.customer_segment}</td>
                <td>${row.channel}</td>
                <td>${row.campaign_starts}</td>
                <td>${row.leads}</td>
                <td>${row.appointments}</td>
                <td>${formatCurrency(row.cost_per_lead)}</td>
                <td>${row.appointment_yield}%</td>
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>
    </section>
  `;
}

function renderPrd() {
  const cards = state.payload.prdCards;
  return `
    <section class="section-intro">
      <p class="eyebrow">PRD studio</p>
      <h2>From funnel evidence to product spec</h2>
      <p>Each card is written so a PM, designer, engineer, and sales partner can debate scope, risk, and acceptance criteria in one review.</p>
    </section>
    <section class="prd-grid">
      ${cards.map((card) => `
        <article class="prd-card">
          <div class="card-topline">
            <span>${card.target_user}</span>
            <b>${card.north_star}</b>
          </div>
          <h3>${card.name}</h3>
          <p>${card.problem}</p>
          <div class="spec-box">
            <strong>Product bet</strong>
            <p>${card.bet}</p>
          </div>
          <div class="spec-box muted">
            <strong>AI prototype prompt</strong>
            <p>${card.prototype_prompt}</p>
          </div>
          <ul>
            ${card.acceptance_criteria.map((criterion) => `<li>${criterion}</li>`).join("")}
          </ul>
          <div class="risk-row">
            ${card.risks.map((risk) => `<span>${risk}</span>`).join("")}
          </div>
        </article>
      `).join("")}
    </section>
  `;
}

function renderExperiments() {
  const experiments = state.payload.experiments;
  return `
    <section class="section-intro">
      <p class="eyebrow">Experiment command center</p>
      <h2>Growth bets with metrics, guardrails, and decisions</h2>
      <p>The surface reads like a PM experiment review, showing what shipped, what needs iteration, and what should be tested next.</p>
    </section>
    <section class="experiment-grid">
      ${experiments.map((exp) => `
        <article class="experiment-card ${exp.decision.toLowerCase().replace(" ", "-")}">
          <div class="card-topline">
            <span>${exp.experiment_id}</span>
            <b>${exp.decision}</b>
          </div>
          <h3>${exp.name}</h3>
          <p>${exp.hypothesis}</p>
          <div class="experiment-metrics">
            <div>
              <span>Baseline</span>
              <strong>${Math.round(exp.baseline * 1000) / 10}%</strong>
            </div>
            <div>
              <span>Result</span>
              <strong>${Math.round(exp.result * 1000) / 10}%</strong>
            </div>
            <div>
              <span>Lift</span>
              <strong>${exp.uplift_pct}%</strong>
            </div>
          </div>
          <dl>
            <dt>Primary metric</dt>
            <dd>${exp.primary_metric}</dd>
            <dt>Guardrail</dt>
            <dd>${exp.guardrail_metric}</dd>
            <dt>Learning</dt>
            <dd>${exp.learning}</dd>
          </dl>
        </article>
      `).join("")}
    </section>
  `;
}

function render() {
  if (!state.payload) return;
  const root = document.querySelector("#view-root");
  const chip = document.querySelector("#decision-chip");
  chip.textContent = state.payload.summary.top_decision;
  const views = {
    cockpit: renderCockpit,
    prd: renderPrd,
    experiments: renderExperiments,
  };
  root.innerHTML = views[state.view]();
  document.querySelectorAll(".nav-button").forEach((button) => {
    button.classList.toggle("active", button.dataset.view === state.view);
  });
}

document.querySelectorAll(".nav-button").forEach((button) => {
  button.addEventListener("click", () => {
    state.view = button.dataset.view;
    render();
  });
});

fetch("analysis/outputs/app_payload.json")
  .then((response) => response.json())
  .then((payload) => {
    state.payload = payload;
    render();
  })
  .catch(() => {
    document.querySelector("#view-root").innerHTML = `
      <section class="panel">
        <h2>Data payload not found</h2>
        <p>Run npm run analyze, then serve this folder over a local web server.</p>
      </section>
    `;
  });
