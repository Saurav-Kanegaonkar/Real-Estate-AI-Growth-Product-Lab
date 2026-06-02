# Methodology

The dataset is synthetic and deterministic. It is designed for portfolio demonstration, not for claiming real company performance.

The generator models a real estate SaaS growth funnel with daily campaign telemetry, user research signals, experiment readouts, and PRD requirements. Campaign metrics are sampled from bounded distributions that mimic common SaaS funnel behavior: ad spend creates impressions and clicks, clicks create calculator starts, calculator starts become paid campaign starts, campaigns create leads, AI follow-up qualifies a subset of leads, and qualified leads convert into booked appointments.

Opportunity scores combine campaign-start conversion, recurring conversion, AI qualification, appointment conversion, pipeline value, experiment uplift, severe research signals, and routing-readiness penalties. The scoring model is intentionally explainable because the target role values product judgment and experiment rigor over black-box prediction.
