from django import forms
from config.forms import BootstrapMixin
from .models import Complaint

class ComplaintForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ["title", "photo", "description", "category", "state", "district", "city",
                  "area", "street", "landmark", "latitude", "longitude"]
        widgets = {"photo": forms.FileInput(attrs={"accept": ".jpg,.jpeg,.png"}),
                   "description": forms.Textarea(attrs={"rows": 4})}

    def clean(self):
        data = super().clean()
        lat, lng = data.get("latitude"), data.get("longitude")
        if (lat is None) != (lng is None):
            raise forms.ValidationError("Enter both latitude and longitude, or leave both empty.")
        if lat is not None and lng is not None and not (-90 <= lat <= 90 and -180 <= lng <= 180):
            raise forms.ValidationError("Those coordinates are outside the valid range.")
        return data

class UpdateForm(BootstrapMixin, forms.ModelForm):
    remarks = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), required=False, label="Official remarks")

    class Meta:
        model = Complaint
        fields = ["status", "department", "resolution_photo"]

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["resolution_photo"].widget = forms.FileInput(attrs={"class": "form-control", "accept": ".jpg,.jpeg,.png"})
        if user.role == "staff" and not user.is_superuser:
            del self.fields["department"]
            self.fields["status"].choices = [("progress", "Work In Progress"), ("resolved", "Resolved")]

    def clean(self):
        data = super().clean()
        if data.get("status") == "rejected" and not data.get("remarks", "").strip():
            self.add_error("remarks", "Give a reason for rejecting the complaint.")
        if data.get("status") == "assigned" and not data.get("department"):
            self.add_error("status", "Choose a department before assigning.")
        return data
