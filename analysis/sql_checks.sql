-- SQL checks for a real estate AI growth product operating packet.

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
