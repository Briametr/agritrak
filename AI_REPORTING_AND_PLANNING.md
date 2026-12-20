# AI-assisted reporting and planning

## Included in this starter
- `GET /api/reports/summary/?start=YYYY-MM-DD&end=YYYY-MM-DD` returns factual attendance, payroll, sales and plan summaries.
- `GET /api/planning/advice/` returns explainable rule-based planning recommendations.
- Both endpoints respect the user's assigned farm sections (administrator sees all).
- Flutter API helpers are in `mobile/lib/services/ai_service.dart`.

## Important distinction
The current implementation is an explainable analytics/recommendation foundation, not a connected generative-AI model. It works without an AI API key. It does not invent missing values, approve spending, alter schedules or make irreversible decisions.

## Recommended next integration
A generative AI provider can turn the verified report JSON into a plain-language management report and compare scenarios. Keep the API key on the Django server only. Send the model only the minimum necessary, preferably aggregated and de-identified information. Validate all generated claims against the source figures, label estimates, and require an authorised human to approve planning changes.

## Suggested AI report sections
- Executive summary
- Attendance and labour cost trends
- Sales by commodity
- Planned versus completed activities
- Risks, data gaps and unusual changes
- Recommended next actions with reasons and confidence/limitations

## Planning safeguards
AI suggestions should be advisory. The system should not automatically change worker assignments, payroll, budgets, pesticide/fertiliser use, irrigation settings or other operational decisions. Supervisors/admins must review and approve changes.
