from functools import wraps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from departments.models import Department
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ComplaintForm, UpdateForm
from .models import Category, Complaint

def citizen_only(view):
    @login_required
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if request.user.role != "citizen":
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapper

def visible_to(user):
    if user.is_superuser or user.role == "admin":
        return Complaint.objects.all()
    if user.role == "staff":
        return Complaint.objects.filter(department__isnull=False, department=user.department)
    return Complaint.objects.filter(citizen=user)

@login_required
def dashboard(request):
    qs = visible_to(request.user)
    resolved = qs.filter(status="resolved").count()
    progress = qs.filter(status="progress").count()
    pending = qs.exclude(status__in=["resolved", "rejected", "progress"]).count()
    return render(request, "complaints/dashboard.html", {
        "by_status": [(label, qs.filter(status=key).count()) for key, label in Complaint.Status.choices],
        "stats": [("Total", qs.count()), ("Pending", pending), ("In progress", progress), ("Resolved", resolved)],
        "complaints": qs[:5],
        "notes": request.user.notifications.all()[:5]})

@login_required
def complaint_list(request):
    qs = visible_to(request.user)
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(code__icontains=q)
    for param, lookup in [("status", "status"), ("category", "category_id"), ("department", "department_id"),
                          ("district", "district__icontains"), ("area", "area__icontains"), ("date", "created_at__date")]:
        value = request.GET.get(param, "").strip()
        if value:
            try:
                qs = qs.filter(**{lookup: value})
            except (ValueError, ValidationError):
                qs = qs.none()
    return render(request, "complaints/list.html", {"complaints": qs, "q": q, "f": request.GET,
        "statuses": Complaint.Status.choices, "categories": Category.objects.all(), "departments": Department.objects.all()})

@citizen_only
def report(request):
    form = ComplaintForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        with transaction.atomic():
            complaint = form.save(commit=False)
            complaint.citizen = request.user
            complaint.save()
            complaint.set_status("submitted", request.user)
        messages.success(request, f"Complaint submitted. Your ID is {complaint.code}. Track it on this page.")
        return redirect("detail", code=complaint.code)
    return render(request, "complaints/report.html", {"form": form})

@login_required
def detail(request, code):
    complaint = get_object_or_404(visible_to(request.user), code=code)
    form = None
    if request.user.is_superuser or request.user.role in ("admin", "staff"):
        form = UpdateForm(request.POST or None, request.FILES or None, user=request.user,
                          instance=Complaint.objects.get(pk=complaint.pk))
        if form.is_valid():
            form.instance.set_status(form.cleaned_data["status"], request.user, form.cleaned_data["remarks"])
            messages.success(request, "Complaint updated.")
            return redirect("detail", code=code)
    return render(request, "complaints/detail.html", {"c": complaint, "form": form})

def public_map(request):
    qs = Complaint.objects.exclude(status__in=["submitted", "review", "rejected"]).exclude(latitude=None).exclude(longitude=None)
    points = [{"lat": float(c.latitude), "lng": float(c.longitude), "status": c.status,
               "label": f"{c.category.name}, {c.area}: {c.get_status_display()}"} for c in qs.select_related("category")]
    return render(request, "map.html", {"points": points})
