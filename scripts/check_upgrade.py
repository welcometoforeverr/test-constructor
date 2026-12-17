"""Run via manage.py shell against the disposable upgraded PR13 database."""

from django.contrib.auth.models import Group
from web_experiments.models import Experiment

records = Experiment.objects.all()
assert records.count() == 6
assert not records.filter(owner__isnull=False).exists()
assert records.filter(result__isnull=False).count() == 6
assert Group.objects.get(name="Менеджеры каталога").permissions.filter(
    codename="manage_catalog"
).exists()
print("PASS: preserved six PR13 experiments, results and owner isolation")
