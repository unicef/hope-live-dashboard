from typing import Any

from django.db import migrations


def clear_stale_rows(apps: Any, schema_editor: Any) -> None:
    RiskAggregate = apps.get_model("analysis", "RiskAggregate")

    # R9 (NO_FC_ASSIGNED) is computed from the Vision funds-commitment link
    # table. That table is empty in HCR environments without Vision data, which
    # made every approved plan look like it had no FC (a false 100% finding).
    # The risk chunks now skip R9 in that case, so remove the stale rows.
    RiskAggregate.objects.filter(risk_code="NO_FC_ASSIGNED").delete()

    # Rows synced before numerator/denominator support have denominator=0.
    # They are not valid ratio rows and inflate weighted percentages; count
    # mode is the only mode that legitimately has no denominator.
    RiskAggregate.objects.filter(denominator=0).exclude(severity_mode="count").delete()


class Migration(migrations.Migration):
    dependencies = [
        ("analysis", "0018_risk_thresholds"),
    ]

    operations = [
        migrations.RunPython(clear_stale_rows, migrations.RunPython.noop),
    ]
