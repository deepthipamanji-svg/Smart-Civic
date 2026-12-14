from django.shortcuts import render
from complaints.models import Category, Complaint

def home(request):
    return render(request, "home.html", {
        "categories": Category.objects.all(),
        "total": Complaint.objects.count(),
        "resolved": Complaint.objects.filter(status="resolved").count(),
    })
