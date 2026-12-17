"""Experiment URL routes."""
from django.urls import path

from . import views

app_name = "experiments"
urlpatterns = [
    path("", views.ExperimentListView.as_view(), name="list"),
    path("create/", views.ExperimentCreateView.as_view(), name="create"),
    path("<int:experiment_id>/edit/",
         views.ExperimentUpdateView.as_view(), name="edit"),
    path("<int:experiment_id>/cancel/", views.experiment_cancel, name="cancel"),
    path("statistics/", views.statistics, name="statistics"),
    path("<int:experiment_id>/", views.ExperimentDetailView.as_view(), name="detail"),
]
