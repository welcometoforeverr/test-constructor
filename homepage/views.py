from django.views.generic import TemplateView

from culinary_site.utils import DataMixin
from web_experiments.queries import dashboard_stats, experiment_catalog


class HomeView(DataMixin, TemplateView):
    template_name = "homepage/index.html"
    title_page = "Главная"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(dashboard_stats())
        if self.request.user.is_authenticated:
            context["latest"] = experiment_catalog({}).filter(
                owner=self.request.user
            )[:3]
        return context
