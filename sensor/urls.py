from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name="index"),
    path('dashboard/', views.index, name="dashboard"),
    path('analysis/', views.analysis, name="analysis"),
    path('analysis/data/', views.analysis_data, name="analysis_data"),
    path('system/', views.system_overview, name="system_overview")
]