from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from tracker import views

router = DefaultRouter()
router.register("applications", views.ApplicationViewSet, basename="application")
router.register("rounds", views.RoundViewSet, basename="round")

urlpatterns = [
    path("api/register/", views.register),
    path("api/login/", obtain_auth_token),
    path("api/stats/", views.stats),
    path("api/extract/", views.extract),
    path("api/", include(router.urls)),
]
