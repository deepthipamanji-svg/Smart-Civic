from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path
from accounts import views as accounts
from accounts.forms import LoginForm
from complaints import views as c
from core.views import home
from analytics import views as a

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),
    path("register/", accounts.register, name="register"),
    path("login/", auth.LoginView.as_view(authentication_form=LoginForm), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("profile/", accounts.profile, name="profile"),
    path("dashboard/", c.dashboard, name="dashboard"),
    path("map/", c.public_map, name="map"),
    path("analytics/", a.analytics, name="analytics"),
    path("analytics/export/", a.export_csv, name="export"),
    path("report/", c.report, name="report"),
    path("complaints/", c.complaint_list, name="complaints"),
    path("complaints/<str:code>/", c.detail, name="detail"),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
