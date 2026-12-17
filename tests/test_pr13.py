import pytest
from django.urls import resolve
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from django.views.generic import TemplateView


@pytest.mark.parametrize("path, base", [
    ("/", TemplateView),
    ("/experiments/", ListView),
    ("/experiments/1/", DetailView),
    ("/experiments/create/", CreateView),
    ("/experiments/1/edit/", UpdateView),
])
def test_generic_routes(path, base):
    assert issubclass(resolve(path).func.view_class, base)


def test_filtered_context(legacy_seed, journal_client):
    client = journal_client
    response = client.get("/experiments/?min_score=10")
    assert response.context["active_count"] == 0
    assert response.context["page_obj"].paginator.per_page == 5
    assert "<title>Эксперименты — CulinaryLab</title>" in response.content.decode()
