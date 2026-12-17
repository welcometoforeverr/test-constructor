"""Shared presentation settings for generic views."""


class DataMixin:
    title_page = "CulinaryLab"
    paginate_by = 5
    extra_context = None

    def get_mixin_context(self, **kwargs):
        return {"page_title": self.title_page, **kwargs}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.get_mixin_context())
        return context
