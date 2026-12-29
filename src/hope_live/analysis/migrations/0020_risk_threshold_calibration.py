from typing import Any

from django.db import migrations

THRESHOLDS = {
    "PLANS_WITHOUT_VERIFICATION": "Caution >10–25%; Warning >25–50%; Critical >50%",
    "LOW_RECONCILIATION_RATE": (
        "Below 80% of trailing 12-month average; Caution >10–20%; "
        "Warning >20–30%; Critical >30%"
    ),
}


def apply_thresholds(apps: Any, schema_editor: Any) -> None:
    RiskDefinition = apps.get_model("analysis", "RiskDefinition")
    RiskAggregate = apps.get_model("analysis", "RiskAggregate")
    for risk_code, threshold in THRESHOLDS.items():
        RiskDefinition.objects.filter(risk_code=risk_code).update(threshold=threshold)
    RiskAggregate.objects.filter(risk_code="PLANS_WITHOUT_VERIFICATION").update(
        caution_threshold=10,
        warning_threshold=25,
        critical_threshold=50,
        threshold_info=THRESHOLDS["PLANS_WITHOUT_VERIFICATION"],
    )
    RiskAggregate.objects.filter(risk_code="LOW_RECONCILIATION_RATE").update(
        caution_threshold=10,
        warning_threshold=20,
        critical_threshold=30,
        threshold_info=THRESHOLDS["LOW_RECONCILIATION_RATE"],
    )


class Migration(migrations.Migration):
    dependencies = [
        ("analysis", "0019_clear_stale_risk_rows"),
    ]

    operations = [
        migrations.RunPython(apply_thresholds, migrations.RunPython.noop),
    ]
