import csv
import json
import math
import random
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
ANALYSIS_DIR = ROOT / "analysis"
OUTPUT_DIR = ANALYSIS_DIR / "outputs"
DOCS_DIR = ROOT / "docs" / "images"
RNG = random.Random(42)


OPPORTUNITIES = [
    {
        "id": "OPP-001",
        "name": "Campaign calculator to checkout handoff",
        "surface": "Acquisition",
        "persona": "Solo agent",
        "problem": "Agents can estimate campaign volume but hesitate when setup asks for budget, zip code, and recurring terms at once.",
        "bet": "Turn the calculator result into a guided checkout path with plain-language assumptions and editable defaults.",
        "north_star": "calculator_to_campaign_start_rate",
        "owner": "Growth PM",
        "impact_weight": 0.94,
        "confidence": 0.79,
    },
    {
        "id": "OPP-002",
        "name": "AI assistant lead qualification trust loop",
        "surface": "Activation",
        "persona": "Team lead",
        "problem": "Teams want AI follow-up, but need to see why a lead was scored, routed, and scheduled before they trust it.",
        "bet": "Add a transparent AI summary, next-best action, and correction control on every new paid lead.",
        "north_star": "ai_qualified_to_appointment_rate",
        "owner": "AI Product",
        "impact_weight": 0.98,
        "confidence": 0.76,
    },
    {
        "id": "OPP-003",
        "name": "Recurring campaign setup guardrails",
        "surface": "Monetization",
        "persona": "Broker admin",
        "problem": "Admins want recurring local lead generation, but need spend controls before approving always-on campaigns.",
        "bet": "Ship market share controls, monthly budget caps, and renewal alerts inside the recurring campaign flow.",
        "north_star": "first_month_to_recurring_rate",
        "owner": "Revenue Systems",
        "impact_weight": 0.91,
        "confidence": 0.74,
    },
    {
        "id": "OPP-004",
        "name": "Lead routing readiness check",
        "surface": "Activation",
        "persona": "Operations manager",
        "problem": "Leads lose value when routing rules, CRM ownership, and AI follow-up settings are incomplete before launch.",
        "bet": "Block campaign launch only on critical routing gaps and create a one-click readiness checklist for warnings.",
        "north_star": "lead_to_first_action_within_15m_rate",
        "owner": "Product Ops",
        "impact_weight": 0.86,
        "confidence": 0.81,
    },
    {
        "id": "OPP-005",
        "name": "Seller lead nurture prototype",
        "surface": "Expansion",
        "persona": "Listing-focused agent",
        "problem": "Seller leads need a different AI conversation pattern than buyer leads, especially when no active listing exists.",
        "bet": "Prototype a seller-intent nurture sequence with market-value prompts and appointment-booking escalation.",
        "north_star": "seller_lead_consult_booked_rate",
        "owner": "AI Product",
        "impact_weight": 0.88,
        "confidence": 0.69,
    },
    {
        "id": "OPP-006",
        "name": "Self-serve onboarding instrumentation",
        "surface": "Acquisition",
        "persona": "New customer",
        "problem": "Product managers cannot see which setup step blocks new self-serve campaign buyers without cleaner event coverage.",
        "bet": "Standardize funnel events from calculator view through AI assistant activation and renewal setup.",
        "north_star": "instrumented_funnel_coverage",
        "owner": "Analytics",
        "impact_weight": 0.73,
        "confidence": 0.85,
    },
]

SEGMENTS = ["Solo agent", "Small team", "Brokerage team", "Enterprise brokerage"]
MARKETS = [
    ("85016", "Phoenix"),
    ("85251", "Scottsdale"),
    ("85032", "North Phoenix"),
    ("85281", "Tempe"),
    ("85308", "Glendale"),
    ("85254", "Paradise Valley"),
]
CHANNELS = ["Facebook zip ads", "Google local search", "IDX website", "CRM email", "Direct referral"]
THEMES = [
    "setup complexity",
    "lead quality clarity",
    "AI follow-up trust",
    "budget confidence",
    "routing readiness",
    "seller intent",
    "measurement gap",
    "recurring billing",
]


def clamp(value, low, high):
    return max(low, min(high, value))


def pct(value):
    return round(value * 100, 1)


def write_csv(path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def build_campaign_funnel():
    rows = []
    start = date(2026, 2, 1)
    for day_index in range(112):
        current = start + timedelta(days=day_index)
        weekday_factor = 0.9 + (0.18 if current.weekday() in (1, 2, 3) else 0)
        for opp in OPPORTUNITIES:
            market_zip, market_name = RNG.choice(MARKETS)
            segment = RNG.choice(SEGMENTS)
            channel = RNG.choice(CHANNELS)
            base_spend = {
                "Facebook zip ads": 1020,
                "Google local search": 870,
                "IDX website": 480,
                "CRM email": 240,
                "Direct referral": 135,
            }[channel]
            surface_factor = {
                "Acquisition": 1.15,
                "Activation": 0.92,
                "Monetization": 1.02,
                "Expansion": 0.86,
            }[opp["surface"]]
            spend = round(base_spend * surface_factor * RNG.uniform(0.72, 1.38), 2)
            impressions = int(spend * RNG.uniform(4.5, 14) * weekday_factor)
            clicks = int(impressions * RNG.uniform(0.014, 0.038))
            calculator_starts = int(clicks * RNG.uniform(0.18, 0.44))
            campaign_starts = int(calculator_starts * RNG.uniform(0.12, 0.30) * opp["confidence"])
            paid_recurring = int(campaign_starts * RNG.uniform(0.38, 0.67))
            leads = int(campaign_starts * RNG.uniform(1.2, 3.4) + RNG.randint(0, 3))
            ai_engaged = int(leads * RNG.uniform(0.54, 0.86))
            qualified_leads = int(ai_engaged * RNG.uniform(0.36, 0.64))
            booked_appointments = int(qualified_leads * RNG.uniform(0.23, 0.48))
            revenue = round(paid_recurring * RNG.uniform(79, 349) + campaign_starts * RNG.uniform(49, 129), 2)
            pipeline_value = round(booked_appointments * RNG.uniform(2100, 6800), 2)
            routing_gaps = int(max(0, RNG.gauss(2.4, 1.3)) if opp["id"] in {"OPP-002", "OPP-004", "OPP-006"} else max(0, RNG.gauss(1.1, 0.9)))
            setup_dropoff = pct(1 - (campaign_starts / calculator_starts)) if calculator_starts else 0
            rows.append(
                {
                    "date": current.isoformat(),
                    "opportunity_id": opp["id"],
                    "opportunity_name": opp["name"],
                    "surface": opp["surface"],
                    "persona": opp["persona"],
                    "zip_market": market_zip,
                    "market_name": market_name,
                    "customer_segment": segment,
                    "channel": channel,
                    "spend": spend,
                    "impressions": impressions,
                    "clicks": clicks,
                    "calculator_starts": calculator_starts,
                    "campaign_starts": campaign_starts,
                    "paid_recurring": paid_recurring,
                    "leads": leads,
                    "ai_engaged": ai_engaged,
                    "qualified_leads": qualified_leads,
                    "booked_appointments": booked_appointments,
                    "routing_gaps": routing_gaps,
                    "pipeline_value": pipeline_value,
                    "revenue": revenue,
                    "setup_dropoff_pct": setup_dropoff,
                }
            )
    return rows


def build_research_signals():
    rows = []
    sources = ["sales call", "support ticket", "PM interview", "beta note", "community thread", "AI prompt review"]
    severity_weights = ["low", "medium", "medium", "high", "high", "critical"]
    for idx in range(96):
        opp = RNG.choice(OPPORTUNITIES)
        theme = RNG.choice(THEMES)
        persona = RNG.choice(SEGMENTS)
        severity = RNG.choice(severity_weights)
        source = RNG.choice(sources)
        evidence = {
            "setup complexity": "User hesitated when budget, area, and recurring terms appeared in the same step.",
            "lead quality clarity": "User asked how the system knows whether the lead is buyer, seller, or just browsing.",
            "AI follow-up trust": "User wanted the AI summary before allowing automated outreach.",
            "budget confidence": "User asked for a smaller test budget before approving a monthly campaign.",
            "routing readiness": "Team lead found that ownership rules were missing after launch.",
            "seller intent": "Listing-focused agent wanted a seller-specific conversation path.",
            "measurement gap": "PM could not connect campaign calculator events to paid activation.",
            "recurring billing": "Broker admin wanted clearer renewal and cancellation controls.",
        }[theme]
        rows.append(
            {
                "signal_id": f"SIG-{idx + 1:03d}",
                "opportunity_id": opp["id"],
                "source_type": source,
                "persona": persona,
                "theme": theme,
                "severity": severity,
                "confidence": round(RNG.uniform(0.48, 0.94), 2),
                "evidence": evidence,
                "pm_takeaway": f"Convert {theme} into an acceptance criterion for {opp['name']}.",
            }
        )
    return rows


def build_experiments():
    rows = []
    definitions = [
        (
            "EXP-001",
            "Calculator result handoff",
            "If the campaign estimate becomes an editable checkout summary, more users will start a paid campaign.",
            "calculator_to_campaign_start_rate",
            0.248,
            0.319,
            "cost_per_started_campaign",
            "Ship",
            "Guided summary lifted campaign starts without increasing cost per start.",
            "OPP-001",
        ),
        (
            "EXP-002",
            "AI reason card",
            "If each AI-qualified lead includes why it was scored, teams will trust the follow-up and book more appointments.",
            "ai_qualified_to_appointment_rate",
            0.312,
            0.389,
            "manual_override_rate",
            "Ship",
            "Reason cards reduced overrides and increased appointments from AI-qualified leads.",
            "OPP-002",
        ),
        (
            "EXP-003",
            "Budget guardrail preview",
            "If admins can preview monthly caps and renewal alerts, more first-time buyers will approve recurring campaigns.",
            "first_month_to_recurring_rate",
            0.462,
            0.536,
            "support_contact_rate",
            "Iterate",
            "Recurring conversion moved, but admins still asked support to explain market share.",
            "OPP-003",
        ),
        (
            "EXP-004",
            "Launch readiness checklist",
            "If only critical gaps block launch, teams will fix routing issues faster without abandoning setup.",
            "lead_to_first_action_within_15m_rate",
            0.583,
            0.671,
            "campaign_abandonment_rate",
            "Ship",
            "Readiness checklist lifted first action speed while keeping abandonment flat.",
            "OPP-004",
        ),
        (
            "EXP-005",
            "Seller intent prompt path",
            "If seller leads receive market-value prompts, listing consultation booking should improve.",
            "seller_lead_consult_booked_rate",
            0.194,
            0.238,
            "opt_out_rate",
            "Test next",
            "Prototype prompt needs more copy review before controlled beta.",
            "OPP-005",
        ),
        (
            "EXP-006",
            "Funnel instrumentation contract",
            "If setup events use a consistent naming contract, PMs can debug activation drop-off without custom analysis.",
            "instrumented_funnel_coverage",
            0.710,
            0.930,
            "event_duplicate_rate",
            "Ship",
            "Coverage cleared the threshold and duplicate events stayed below guardrail.",
            "OPP-006",
        ),
        (
            "EXP-007",
            "AI handoff copy variant",
            "If the AI assistant explains when a human should take over, users will enable automation more often.",
            "ai_assistant_enablement_rate",
            0.602,
            0.655,
            "agent_confusion_score",
            "Iterate",
            "Enablement improved, but confusion stayed high for brokerage teams.",
            "OPP-002",
        ),
        (
            "EXP-008",
            "Zip-code market share explainer",
            "If the setup flow explains local audience share with examples, budget confidence should improve.",
            "checkout_completion_rate",
            0.338,
            0.374,
            "time_to_checkout_minutes",
            "Test next",
            "Design is ready, but copy needs legal and ads-policy review.",
            "OPP-001",
        ),
    ]
    for exp_id, name, hypothesis, metric, baseline, result, guardrail, decision, learning, opp_id in definitions:
        uplift = (result - baseline) / baseline
        rows.append(
            {
                "experiment_id": exp_id,
                "opportunity_id": opp_id,
                "name": name,
                "hypothesis": hypothesis,
                "primary_metric": metric,
                "baseline": round(baseline, 3),
                "result": round(result, 3),
                "uplift_pct": pct(uplift),
                "guardrail_metric": guardrail,
                "sample_size_proxy": RNG.randint(820, 2400),
                "confidence": round(RNG.uniform(0.68, 0.91), 2),
                "decision": decision,
                "learning": learning,
            }
        )
    return rows


def build_prd_requirements():
    rows = []
    criteria_by_verb = {
        "Instrument": "Event coverage captures the north-star metric across calculator, campaign, AI follow-up, appointment, and recurring setup stages.",
        "Guide": "The primary flow recommends the next step, owner, and setup action without requiring a support handoff.",
        "Explain": "The user can see the reason, confidence, and correction path before AI follow-up or paid campaign changes take effect.",
        "Measure": "The PM readout can be segmented by customer type, channel, market, and weekly cohort.",
    }
    for opp in OPPORTUNITIES:
        for seq, verb in enumerate(["Instrument", "Guide", "Explain", "Measure"], start=1):
            req_id = f"REQ-{opp['id'].split('-')[1]}-{seq}"
            rows.append(
                {
                    "requirement_id": req_id,
                    "opportunity_id": opp["id"],
                    "opportunity_name": opp["name"],
                    "requirement": f"{verb} the {opp['surface'].lower()} workflow for {opp['persona'].lower()} users.",
                    "user_story": f"As a {opp['persona'].lower()}, I need the product to help me understand and act on {opp['name'].lower()}.",
                    "acceptance_criteria": criteria_by_verb[verb],
                    "risk": RNG.choice(["AI trust", "ads policy", "routing data quality", "pricing clarity", "measurement drift"]),
                    "ai_prototype_prompt": f"Draft a low-fidelity prototype for {opp['name']} that addresses this user problem: {opp['problem']}",
                }
            )
    return rows


def summarize(campaign_rows, research_rows, experiment_rows, prd_rows):
    by_opp = defaultdict(lambda: Counter())
    numeric = defaultdict(lambda: defaultdict(float))
    for row in campaign_rows:
        opp_id = row["opportunity_id"]
        for key in [
            "spend",
            "clicks",
            "calculator_starts",
            "campaign_starts",
            "paid_recurring",
            "leads",
            "ai_engaged",
            "qualified_leads",
            "booked_appointments",
            "routing_gaps",
            "pipeline_value",
            "revenue",
        ]:
            numeric[opp_id][key] += float(row[key])
        by_opp[opp_id]["rows"] += 1

    signal_counts = Counter(row["opportunity_id"] for row in research_rows)
    severe_signal_counts = Counter(row["opportunity_id"] for row in research_rows if row["severity"] in {"high", "critical"})
    exp_by_opp = defaultdict(list)
    for row in experiment_rows:
        exp_by_opp[row["opportunity_id"]].append(row)

    opportunities = []
    for opp in OPPORTUNITIES:
        totals = numeric[opp["id"]]
        campaign_start_rate = totals["campaign_starts"] / totals["calculator_starts"] if totals["calculator_starts"] else 0
        recurring_rate = totals["paid_recurring"] / totals["campaign_starts"] if totals["campaign_starts"] else 0
        ai_qualification_rate = totals["qualified_leads"] / totals["ai_engaged"] if totals["ai_engaged"] else 0
        appointment_rate = totals["booked_appointments"] / totals["qualified_leads"] if totals["qualified_leads"] else 0
        cpl = totals["spend"] / totals["leads"] if totals["leads"] else 0
        revenue_per_campaign = totals["revenue"] / totals["campaign_starts"] if totals["campaign_starts"] else 0
        experiment_lift = sum(float(exp["uplift_pct"]) for exp in exp_by_opp[opp["id"]]) / max(1, len(exp_by_opp[opp["id"]]))
        gap_penalty = totals["routing_gaps"] / max(1, by_opp[opp["id"]]["rows"])
        priority_score = (
            pct(campaign_start_rate) * 0.18
            + pct(recurring_rate) * 0.20
            + pct(ai_qualification_rate) * 0.16
            + pct(appointment_rate) * 0.14
            + math.log1p(totals["pipeline_value"]) * 2.3
            + experiment_lift * 0.42
            + severe_signal_counts[opp["id"]] * 1.4
            - gap_penalty * 1.7
        ) * opp["impact_weight"]
        opportunities.append(
            {
                "opportunity_id": opp["id"],
                "name": opp["name"],
                "surface": opp["surface"],
                "persona": opp["persona"],
                "problem": opp["problem"],
                "bet": opp["bet"],
                "north_star": opp["north_star"],
                "owner": opp["owner"],
                "priority_score": round(priority_score, 1),
                "campaign_start_rate": pct(campaign_start_rate),
                "recurring_rate": pct(recurring_rate),
                "ai_qualification_rate": pct(ai_qualification_rate),
                "appointment_rate": pct(appointment_rate),
                "cost_per_lead": round(cpl, 2),
                "revenue_per_campaign": round(revenue_per_campaign, 2),
                "pipeline_value": round(totals["pipeline_value"], 2),
                "research_signals": signal_counts[opp["id"]],
                "severe_signals": severe_signal_counts[opp["id"]],
                "routing_gaps_per_day": round(gap_penalty, 1),
                "recommended_decision": "Ship next" if priority_score >= 68 else "Validate" if priority_score >= 60 else "Instrument first",
            }
        )
    opportunities.sort(key=lambda item: item["priority_score"], reverse=True)

    cohort_summary = defaultdict(lambda: defaultdict(float))
    cohort_counts = Counter()
    for row in campaign_rows:
        key = f"{row['customer_segment']} | {row['channel']}"
        cohort_counts[key] += 1
        cohort_summary[key]["spend"] += float(row["spend"])
        cohort_summary[key]["leads"] += float(row["leads"])
        cohort_summary[key]["campaign_starts"] += float(row["campaign_starts"])
        cohort_summary[key]["booked_appointments"] += float(row["booked_appointments"])
        cohort_summary[key]["revenue"] += float(row["revenue"])

    cohorts = []
    for key, values in cohort_summary.items():
        segment, channel = key.split(" | ")
        cpl = values["spend"] / values["leads"] if values["leads"] else 0
        appointment_yield = values["booked_appointments"] / values["campaign_starts"] if values["campaign_starts"] else 0
        cohorts.append(
            {
                "customer_segment": segment,
                "channel": channel,
                "campaign_starts": int(values["campaign_starts"]),
                "leads": int(values["leads"]),
                "appointments": int(values["booked_appointments"]),
                "cost_per_lead": round(cpl, 2),
                "appointment_yield": pct(appointment_yield),
                "revenue": round(values["revenue"], 2),
            }
        )
    cohorts.sort(key=lambda item: (item["appointment_yield"], -item["cost_per_lead"]), reverse=True)

    theme_counts = Counter(row["theme"] for row in research_rows)
    top_themes = [{"theme": theme, "signals": count} for theme, count in theme_counts.most_common(8)]

    totals = defaultdict(float)
    for row in campaign_rows:
        for key in ["spend", "calculator_starts", "campaign_starts", "paid_recurring", "leads", "ai_engaged", "qualified_leads", "booked_appointments", "revenue", "pipeline_value"]:
            totals[key] += float(row[key])
    summary = {
        "campaign_start_rate": pct(totals["campaign_starts"] / totals["calculator_starts"]),
        "recurring_rate": pct(totals["paid_recurring"] / totals["campaign_starts"]),
        "ai_qualification_rate": pct(totals["qualified_leads"] / totals["ai_engaged"]),
        "appointment_rate": pct(totals["booked_appointments"] / totals["qualified_leads"]),
        "cost_per_lead": round(totals["spend"] / totals["leads"], 2),
        "total_revenue": round(totals["revenue"], 2),
        "pipeline_value": round(totals["pipeline_value"], 2),
        "top_opportunity": opportunities[0]["name"],
        "top_decision": opportunities[0]["recommended_decision"],
    }

    prd_cards = []
    reqs_by_opp = defaultdict(list)
    for row in prd_rows:
        reqs_by_opp[row["opportunity_id"]].append(row)
    for opp in opportunities[:4]:
        prd_cards.append(
            {
                "opportunity_id": opp["opportunity_id"],
                "name": opp["name"],
                "problem": opp["problem"],
                "bet": opp["bet"],
                "north_star": opp["north_star"],
                "target_user": opp["persona"],
                "acceptance_criteria": [req["acceptance_criteria"] for req in reqs_by_opp[opp["opportunity_id"]]][:4],
                "prototype_prompt": reqs_by_opp[opp["opportunity_id"]][0]["ai_prototype_prompt"],
                "risks": sorted({req["risk"] for req in reqs_by_opp[opp["opportunity_id"]]}),
            }
        )

    return summary, opportunities, cohorts[:12], top_themes, prd_cards


def write_docs(summary, opportunities, cohorts, themes, experiments, prd_cards):
    top = opportunities[0]
    executive = f"""# Executive Findings

## What I Analyzed

I generated and analyzed synthetic product telemetry for a real estate SaaS growth workflow spanning campaign discovery, calculator usage, paid campaign starts, AI-assisted lead qualification, appointment booking, and recurring monetization.

## Findings

- The highest-priority product bet is {top["name"]}, with a priority score of {top["priority_score"]}.
- Portfolio campaign start rate is {summary["campaign_start_rate"]}% and first-month recurring conversion is {summary["recurring_rate"]}%.
- AI-qualified lead flow is healthy enough to productize, with {summary["ai_qualification_rate"]}% AI qualification and {summary["appointment_rate"]}% appointment conversion from qualified leads.
- The strongest research themes are {themes[0]["theme"]}, {themes[1]["theme"]}, and {themes[2]["theme"]}.

## Recommendation

Ship the top-ranked product bet as a controlled growth experiment, then instrument recurring campaign setup and AI trust controls before scaling the funnel.
"""
    (ANALYSIS_DIR / "executive_findings.md").write_text(executive)

    plan = """# Analysis Plan

1. Model the self-serve real estate lead-generation funnel from campaign estimate through recurring setup.
2. Join product telemetry, research signals, PRD requirements, and experiment readouts at opportunity grain.
3. Score product bets by funnel upside, AI-assistant leverage, research severity, experiment lift, and operational readiness.
4. Convert the top product opportunities into PM-ready specs, acceptance criteria, and experiment decisions.
"""
    (ANALYSIS_DIR / "analysis_plan.md").write_text(plan)

    methodology = """# Methodology

The dataset is synthetic and deterministic. It is designed for portfolio demonstration, not for claiming real company performance.

The generator models a real estate SaaS growth funnel with daily campaign telemetry, user research signals, experiment readouts, and PRD requirements. Campaign metrics are sampled from bounded distributions that mimic common SaaS funnel behavior: ad spend creates impressions and clicks, clicks create calculator starts, calculator starts become paid campaign starts, campaigns create leads, AI follow-up qualifies a subset of leads, and qualified leads convert into booked appointments.

Opportunity scores combine campaign-start conversion, recurring conversion, AI qualification, appointment conversion, pipeline value, experiment uplift, severe research signals, and routing-readiness penalties. The scoring model is intentionally explainable because the target role values product judgment and experiment rigor over black-box prediction.
"""
    (ANALYSIS_DIR / "methodology.md").write_text(methodology)

    sql = """-- SQL checks for a real estate AI growth product operating packet.

-- 1. Campaign activation by opportunity.
select
  opportunity_id,
  opportunity_name,
  sum(calculator_starts) as calculator_starts,
  sum(campaign_starts) as campaign_starts,
  100.0 * sum(campaign_starts) / nullif(sum(calculator_starts), 0) as campaign_start_rate
from campaign_funnel
group by 1, 2
order by campaign_start_rate desc;

-- 2. AI follow-up quality by surface.
select
  surface,
  sum(ai_engaged) as ai_engaged,
  sum(qualified_leads) as qualified_leads,
  sum(booked_appointments) as booked_appointments,
  100.0 * sum(qualified_leads) / nullif(sum(ai_engaged), 0) as ai_qualification_rate,
  100.0 * sum(booked_appointments) / nullif(sum(qualified_leads), 0) as appointment_rate
from campaign_funnel
group by 1;

-- 3. Research severity by theme.
select
  theme,
  count(*) as signals,
  sum(case when severity in ('high', 'critical') then 1 else 0 end) as severe_signals
from research_signals
group by 1
order by severe_signals desc, signals desc;

-- 4. Experiment decisions ready for product review.
select
  experiment_id,
  name,
  primary_metric,
  baseline,
  result,
  uplift_pct,
  decision
from experiment_readouts
order by confidence desc, uplift_pct desc;
"""
    (ANALYSIS_DIR / "sql_checks.sql").write_text(sql)

    data_readme = """# Data Sources

All datasets are synthetic and generated by `scripts/score_operating_data.py`.

- `campaign_funnel.csv`: daily self-serve campaign, lead, AI follow-up, appointment, and recurring monetization telemetry.
- `research_signals.csv`: user research, support, sales, beta, and prompt-review signals for product discovery.
- `experiment_readouts.csv`: growth experiment hypotheses, metrics, guardrails, results, and PM decisions.
- `prd_requirements.csv`: product requirements, user stories, acceptance criteria, risks, and AI prototype prompts.

The synthetic distributions are modeled on real estate lead-generation and SaaS activation workflows, including local ad campaigns, campaign calculators, AI-assisted lead follow-up, CRM routing, and recurring campaign setup.
"""
    (DATA_DIR / "README.md").write_text(data_readme)

    dictionary = """# Data Dictionary

| Table | Grain | Purpose |
|---|---|---|
| `campaign_funnel.csv` | opportunity x day | Measures acquisition, activation, AI engagement, appointments, revenue, and routing readiness. |
| `research_signals.csv` | discovery signal | Captures user, sales, support, beta, community, and AI prompt-review evidence. |
| `experiment_readouts.csv` | experiment | Tracks hypotheses, primary metrics, guardrails, results, confidence, and decisions. |
| `prd_requirements.csv` | requirement | Converts product bets into user stories, acceptance criteria, risks, and prototype prompts. |
| `analysis/outputs/growth_priority_queue.csv` | opportunity | Ranked product opportunities for PM review. |
| `analysis/outputs/app_payload.json` | artifact payload | Data used by the static web app. |
"""
    (ROOT / "data_dictionary.md").write_text(dictionary)

    status = """# Status

- Status: upgraded through the Portfolio Artifact Upgrade Workflow.
- Artifact type: AI-native growth PM lab with funnel diagnostics, PRD surface, and experiment command center.
- Data: deterministic synthetic product telemetry and research signals, documented in the README and methodology.
- Public README: written in company-domain language without the target company name.
"""
    (ROOT / "STATUS.md").write_text(status)

    readme = f"""# Real Estate AI Growth Product Lab

This portfolio artifact is a product-management lab for an AI-powered real estate SaaS platform. It focuses on the problem a growth PM would own: moving agents and broker teams from campaign interest to active local lead-generation campaigns, trusted AI-assisted follow-up, booked appointments, and recurring monetization.

## What This Artifact Demonstrates

The project is intentionally more than a dashboard. It combines a funnel diagnostic, a PRD studio, and an experiment command center so a PM can move from evidence to product decision.

![Growth cockpit](docs/images/cockpit.png)

The growth cockpit shows acquisition, activation, AI qualification, appointment conversion, cost per lead, and recurring revenue signals for a self-serve local lead-generation funnel.

![PRD studio](docs/images/prd-studio.png)

The PRD studio turns the highest-ranked product opportunities into PM-ready problem statements, target users, acceptance criteria, risks, and AI prototype prompts.

![Experiment command center](docs/images/experiments.png)

The experiment command center shows hypotheses, primary metrics, guardrails, readouts, and ship decisions for growth experiments across acquisition, activation, and monetization.

## Product Problem

Real estate professionals need fast, local lead generation, but the product has to earn trust at several points: campaign setup, budget confidence, lead quality, AI follow-up, routing readiness, and recurring campaign approval. The artifact models those decision points and prioritizes the product bets that would most improve conversion and revenue without hiding operational risk.

## Data

All data is synthetic and generated by `scripts/score_operating_data.py`. It is not real company performance data.

- `data/campaign_funnel.csv`: 672 opportunity-day rows across campaign discovery, calculator starts, paid campaign starts, leads, AI engagement, qualification, appointments, recurring setup, revenue, and pipeline value.
- `data/research_signals.csv`: 96 discovery signals from sales calls, support tickets, PM interviews, beta notes, community threads, and AI prompt reviews.
- `data/experiment_readouts.csv`: 8 growth experiments with hypotheses, metrics, guardrails, sample-size proxies, confidence, decisions, and learnings.
- `data/prd_requirements.csv`: 24 requirements with user stories, acceptance criteria, risks, and AI prototype prompts.

The distributions are modeled on common SaaS and real estate lead-generation structures: ad spend drives impressions and clicks, calculator starts convert into paid campaigns, campaigns generate buyer and seller leads, AI follow-up qualifies leads, qualified leads book appointments, and some campaigns convert into recurring subscriptions. Randomness is seeded for reproducibility.

## Role Connection

This artifact demonstrates the work expected from an AI-native Product Management Intern: using AI-shaped research signals, writing product specs, analyzing funnel data, designing experiments, partnering across product, sales, marketing, and engineering, and turning ambiguous growth problems into clear product decisions.

## Current Readout

- Top product bet: {summary["top_opportunity"]}
- Recommended decision: {summary["top_decision"]}
- Campaign start rate: {summary["campaign_start_rate"]}%
- First-month recurring rate: {summary["recurring_rate"]}%
- AI qualification rate: {summary["ai_qualification_rate"]}%
- Cost per lead: ${summary["cost_per_lead"]}

## Scope

This artifact does:

- Provide a deterministic synthetic dataset for a real estate AI growth funnel.
- Rank product opportunities with an explainable scoring model.
- Convert the top opportunities into PRD cards and experiment readouts.
- Present three distinct product surfaces for interview discussion.

This artifact does not:

- Claim to represent real company data.
- Connect to production ad platforms, CRM systems, or billing systems.
- Replace a full statistical experiment platform.
- Use private customer, company, or job-posting data.

## Run Locally

```bash
npm run analyze
npm run start
```

Then open `http://localhost:4187`.
"""
    (ROOT / "README.md").write_text(readme)


def main():
    DATA_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    campaign_rows = build_campaign_funnel()
    research_rows = build_research_signals()
    experiment_rows = build_experiments()
    prd_rows = build_prd_requirements()
    summary, opportunities, cohorts, themes, prd_cards = summarize(campaign_rows, research_rows, experiment_rows, prd_rows)

    write_csv(
        DATA_DIR / "campaign_funnel.csv",
        campaign_rows,
        [
            "date",
            "opportunity_id",
            "opportunity_name",
            "surface",
            "persona",
            "zip_market",
            "market_name",
            "customer_segment",
            "channel",
            "spend",
            "impressions",
            "clicks",
            "calculator_starts",
            "campaign_starts",
            "paid_recurring",
            "leads",
            "ai_engaged",
            "qualified_leads",
            "booked_appointments",
            "routing_gaps",
            "pipeline_value",
            "revenue",
            "setup_dropoff_pct",
        ],
    )
    write_csv(
        DATA_DIR / "research_signals.csv",
        research_rows,
        ["signal_id", "opportunity_id", "source_type", "persona", "theme", "severity", "confidence", "evidence", "pm_takeaway"],
    )
    write_csv(
        DATA_DIR / "experiment_readouts.csv",
        experiment_rows,
        [
            "experiment_id",
            "opportunity_id",
            "name",
            "hypothesis",
            "primary_metric",
            "baseline",
            "result",
            "uplift_pct",
            "guardrail_metric",
            "sample_size_proxy",
            "confidence",
            "decision",
            "learning",
        ],
    )
    write_csv(
        DATA_DIR / "prd_requirements.csv",
        prd_rows,
        ["requirement_id", "opportunity_id", "opportunity_name", "requirement", "user_story", "acceptance_criteria", "risk", "ai_prototype_prompt"],
    )
    write_csv(OUTPUT_DIR / "growth_priority_queue.csv", opportunities, list(opportunities[0].keys()))
    write_csv(OUTPUT_DIR / "cohort_diagnostics.csv", cohorts, list(cohorts[0].keys()))
    write_csv(OUTPUT_DIR / "experiment_readouts.csv", experiment_rows, list(experiment_rows[0].keys()))
    write_csv(
        OUTPUT_DIR / "prd_cards.csv",
        [
            {
                "opportunity_id": card["opportunity_id"],
                "name": card["name"],
                "target_user": card["target_user"],
                "north_star": card["north_star"],
                "problem": card["problem"],
                "bet": card["bet"],
                "prototype_prompt": card["prototype_prompt"],
                "risks": "; ".join(card["risks"]),
                "acceptance_criteria": " | ".join(card["acceptance_criteria"]),
            }
            for card in prd_cards
        ],
        ["opportunity_id", "name", "target_user", "north_star", "problem", "bet", "prototype_prompt", "risks", "acceptance_criteria"],
    )
    (OUTPUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2))
    payload = {
        "summary": summary,
        "opportunities": opportunities,
        "cohorts": cohorts,
        "themes": themes,
        "experiments": experiment_rows,
        "prdCards": prd_cards,
    }
    (OUTPUT_DIR / "app_payload.json").write_text(json.dumps(payload, indent=2))
    write_docs(summary, opportunities, cohorts, themes, experiment_rows, prd_cards)

    print(f"Generated {len(campaign_rows)} campaign rows, {len(research_rows)} research signals, {len(experiment_rows)} experiments, and {len(prd_rows)} requirements.")
    print(f"Top opportunity: {summary['top_opportunity']} ({summary['top_decision']})")


if __name__ == "__main__":
    main()
