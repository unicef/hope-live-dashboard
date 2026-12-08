from typing import Any

from django.db import migrations


def clear_non_monthly_rows(apps: Any, schema_editor: Any) -> None:
    RiskAggregate = apps.get_model("analysis", "RiskAggregate")

    # The risk chunks emit one cohort row per month, dated on the first of the
    # month. Older daily snapshot rows are not part of that model and would be
    # added on top of the monthly cohorts, double-counting the denominator.
    RiskAggregate.objects.exclude(date__day=1).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("analysis", "0020_risk_threshold_calibration"),
    ]

    operations = [
        migrations.RunPython(clear_non_monthly_rows, migrations.RunPython.noop),
    ]
