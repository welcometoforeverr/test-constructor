from uuid import uuid4

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from culinary_site.utils import DataMixin
from .forms import ExperimentFilterForm, ExperimentForm
from .models import Experiment, ExperimentResult, User
from .queries import experiment_catalog, experiment_statistics


class ExperimentListView(LoginRequiredMixin, DataMixin, ListView):
    model = Experiment
    template_name = "experiments/experiment_list.html"
    context_object_name = "experiments"
    title_page = "Эксперименты"
    allow_empty = True

    def get_queryset(self):
        self.filter_form = ExperimentFilterForm(self.request.GET)
        self.filter_form.is_valid()
        return experiment_catalog(self.filter_form.cleaned_data).filter(
            owner=self.request.user
        )

    def paginate_queryset(self, queryset, page_size):
        # Keep PR9 behaviour for invalid and out-of-range page numbers.
        paginator = self.get_paginator(queryset, page_size)
        page = paginator.get_page(self.request.GET.get("page"))
        return paginator, page, page.object_list, page.has_other_pages()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.filter_form
        context["active_count"] = self.object_list.active().count()
        return context


class ExperimentDetailView(LoginRequiredMixin, DataMixin, DetailView):
    model = Experiment
    template_name = "experiments/experiment_detail.html"
    context_object_name = "experiment"
    pk_url_kwarg = "experiment_id"

    def get_queryset(self):
        return Experiment.objects.with_details().filter(owner=self.request.user)

    def get_mixin_context(self, **kwargs):
        return super().get_mixin_context(page_title=str(self.object))

    def get(self, request, *args, **kwargs):
        try:
            return super().get(request, *args, **kwargs)
        except Http404:
            return render(request, self.template_name,
                          {"page_title": "Эксперимент не найден"}, status=404)


def statistics(request):
    overall, by_recipe, by_status = experiment_statistics()
    return render(
        request,
        "experiments/statistics.html",
        {
            "page_title": "Статистика",
            "overall": overall,
            "by_recipe": by_recipe,
            "by_status": by_status,
        },
    )


@transaction.atomic
def save_experiment_form(form):
    experiment = form.save()
    score = form.cleaned_data["taste_score"]
    ExperimentResult.objects.update_or_create(
        experiment=experiment,
        defaults={
            "taste_score": score,
            "status": ExperimentResult.outcome_for_score(score),
        },
    )
    return experiment


class ExperimentFormMixin(LoginRequiredMixin, DataMixin):
    model = Experiment
    form_class = ExperimentForm
    template_name = "includes/edit_form.html"
    extra_context = {"back_url": "experiments:list"}
    pk_url_kwarg = "experiment_id"

    def get_mixin_context(self, **kwargs):
        return super().get_mixin_context(heading=self.title_page)

    def form_valid(self, form):
        self.object = save_experiment_form(form)
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("experiments:detail", args=[self.object.pk])


class ExperimentCreateView(ExperimentFormMixin, CreateView):
    title_page = "Новый эксперимент"

    @transaction.atomic
    def form_valid(self, form):
        owner = self.request.user
        account = get_user_model().objects.select_for_update().get(pk=owner.pk)
        form.instance.owner = owner
        if not account.participant_id:
            # Console participants are not credentials. Never claim one by email.
            account.participant = User.objects.create(
                name=str(owner), email=f"{uuid4().hex}@example.invalid"
            )
            account.save(update_fields=["participant"])
        form.instance.user = account.participant
        return super().form_valid(form)


class ExperimentUpdateView(ExperimentFormMixin, UpdateView):
    title_page = "Редактировать эксперимент"

    def get_queryset(self):
        return Experiment.objects.with_details().filter(owner=self.request.user)


@login_required
@require_POST
def experiment_cancel(request, experiment_id):
    experiment = get_object_or_404(
        Experiment, pk=experiment_id, owner=request.user
    )
    experiment.cancel()
    return redirect("experiments:detail", experiment_id=experiment.pk)
