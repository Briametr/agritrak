from collections import defaultdict
from decimal import Decimal
from datetime import timedelta
from django.utils import timezone
from django.db.models import Sum, Count, Avg
from .models import Attendance, Sale, FarmPlan, Worker

def build_farm_report(user, start_date=None, end_date=None):
    """Build factual farm KPIs; all figures come from stored application records."""
    today = timezone.localdate()
    end_date = end_date or today
    start_date = start_date or (end_date - timedelta(days=29))
    profile = user.farm_profile

    attendance = Attendance.objects.filter(work_date__range=(start_date, end_date))
    sales = Sale.objects.filter(sale_date__range=(start_date, end_date))
    plans = FarmPlan.objects.filter(scheduled_date__range=(start_date, end_date))
    if profile.role != "ADMIN":
        sections = profile.sections.all()
        attendance = attendance.filter(worker__section__in=sections)
        sales = sales.filter(section__in=sections)
        plans = plans.filter(section__in=sections)

    present = attendance.filter(status="PRESENT").count()
    absent = attendance.filter(status="ABSENT").count()
    wage_total = sum((a.payable_total for a in attendance.select_related("worker")), Decimal("0.00"))
    sales_total = Decimal("0.00")
    sale_rows = sales.select_related("commodity")
    by_commodity = defaultdict(lambda: {"quantity": Decimal("0"), "revenue": Decimal("0")})
    for sale in sale_rows:
        revenue = sale.quantity * sale.unit_price
        sales_total += revenue
        by_commodity[sale.commodity.name]["quantity"] += sale.quantity
        by_commodity[sale.commodity.name]["revenue"] += revenue

    plan_counts = {key: plans.filter(status=key).count()
                   for key in ("PLANNED", "IN_PROGRESS", "DONE", "CANCELLED")}
    return {
        "period": {"start": str(start_date), "end": str(end_date)},
        "attendance": {"present_records": present, "absent_records": absent,
                       "attendance_records": attendance.count()},
        "payroll": {"estimated_payable_kes": str(wage_total)},
        "sales": {"revenue_kes": str(sales_total),
                  "by_commodity": {k: {"quantity": str(v["quantity"]), "revenue_kes": str(v["revenue"])}
                                   for k, v in by_commodity.items()}},
        "planning": {"counts": plan_counts},
    }

def planning_recommendations(user):
    """Explainable recommendations; suggestions never change plans automatically."""
    today = timezone.localdate()
    profile = user.farm_profile
    workers = Worker.objects.filter(active=True)
    plans = FarmPlan.objects.exclude(status__in=("DONE", "CANCELLED"))
    attendance = Attendance.objects.filter(work_date=today, status="PRESENT")
    if profile.role != "ADMIN":
        sections = profile.sections.all()
        workers = workers.filter(section__in=sections)
        plans = plans.filter(section__in=sections)
        attendance = attendance.filter(worker__section__in=sections)

    recommendations = []
    unassigned = plans.filter(assigned_to__isnull=True).distinct().count()
    overdue = plans.filter(scheduled_date__lt=today).count()
    if overdue:
        recommendations.append({
            "priority": "high", "title": "Review overdue farm activities",
            "reason": f"{overdue} unfinished activity/activities have a scheduled date before today.",
            "suggestion": "Confirm whether each activity is still required, assign a responsible supervisor and update its schedule."
        })
    if unassigned:
        recommendations.append({
            "priority": "medium", "title": "Assign owners to planned activities",
            "reason": f"{unassigned} unfinished activity/activities have no assigned user.",
            "suggestion": "Assign each activity to an authorised supervisor before the work date."
        })
    active_workers = workers.count()
    present_workers = attendance.values("worker_id").distinct().count()
    if active_workers and present_workers == 0:
        recommendations.append({
            "priority": "medium", "title": "Check today's attendance",
            "reason": "No present attendance records are currently recorded for the visible farm sections.",
            "suggestion": "Ask supervisors to sync attendance records; this may simply mean devices are still offline."
        })
    if not recommendations:
        recommendations.append({
            "priority": "low", "title": "Keep the plan updated",
            "reason": "No overdue or unassigned activities were detected in the visible records.",
            "suggestion": "Review progress regularly and update activity status as work is completed."
        })
    return {"generated_at": timezone.now().isoformat(), "recommendations": recommendations,
            "note": "Recommendations are based on recorded data and require human review."}
