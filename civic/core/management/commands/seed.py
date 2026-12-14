from django.core.management.base import BaseCommand
from complaints.models import Category
from departments.models import Department

R, S, W, D, E, H, G = ("Roads and Infrastructure", "Sanitation Department", "Water Supply Department",
    "Drainage Department", "Electrical Department", "Public Health Department", "General Municipal Services")
DATA = [("Road Damage and Potholes", "cone-striped", R), ("Drainage and Sewage Problems", "water", D),
    ("Garbage and Waste Disposal", "trash", S), ("Water Leakage", "droplet-half", W),
    ("Street Light Problems", "lightbulb", E), ("Public Water Supply Issues", "droplet", W),
    ("Damaged Footpaths", "person-walking", R), ("Traffic Signal Problems", "stoplights", E),
    ("Public Toilet Maintenance", "badge-wc", H), ("Park and Public Place Maintenance", "tree", G),
    ("Illegal Waste Dumping", "exclamation-triangle", S), ("Other Civic Issues", "three-dots", G)]

class Command(BaseCommand):
    def handle(self, *args, **options):
        for name, icon, dept in DATA:
            d, _ = Department.objects.get_or_create(name=dept)
            Category.objects.update_or_create(name=name, defaults={"icon": f"bi-{icon}", "default_department": d})
        self.stdout.write("Loaded 12 categories and 7 departments.")
