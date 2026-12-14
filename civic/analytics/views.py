import csv
from collections import Counter
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone
from complaints.models import Complaint

def admin_check(user):
    if not (user.is_superuser or user.role == "admin"):
        raise PermissionDenied

@login_required
def analytics(request):
    admin_check(request.user)
    items = list(Complaint.objects.select_related("category", "department"))
    def chart(title, values):
        count = Counter(values)
        keys = sorted(count)
        return {"title": title, "labels": keys, "data": [count[k] for k in keys]}
    charts = [
        chart("By category", [c.category.name for c in items]),
        chart("By month", [timezone.localtime(c.created_at).strftime("%Y-%m") for c in items]),
        chart("By status", [c.get_status_display() for c in items]),
        chart("By area", [c.area.strip().title() for c in items]),
        chart("Resolved by department", [c.department.name for c in items if c.department and c.status == "resolved"]),
        chart("Open by department", [c.department.name for c in items if c.department and c.status not in ("resolved", "rejected")])]
    return render(request, "analytics.html", {"charts": charts})

@login_required
def export_csv(request):
    admin_check(request.user)
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="complaints.csv"'
    out = csv.writer(response)
    out.writerow(["ID", "Title", "Category", "District", "Area", "Department", "Status", "Submitted"])
    safe = lambda v: "'" + v if v.startswith(("=", "+", "-", "@", "\t", "\r")) else v
    for c in Complaint.objects.all():
        out.writerow([safe(str(v)) for v in (c.code, c.title, c.category, c.district, c.area,
                      c.department or "", c.get_status_display(), timezone.localtime(c.created_at).date())])
    return response
