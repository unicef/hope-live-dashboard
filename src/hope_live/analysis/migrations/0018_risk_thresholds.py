from typing import Any

from django.db import migrations

THRESHOLDS = {
    "ACTIVE_NA_TICKETS": "Caution >0.1–0.5%; Warning >0.5–2%; Critical >2%",
    "PAID_WITH_ACTIVE_NA_TICKETS": "Caution >1–3%; Warning >3–10%; Critical >10%",
    "UNRECONCILED_PAYMENTS_30D": "Caution >10–25%; Warning >25–50%; Critical >50%",
    "MINIMUM_IDENTITY_DATA": "Caution >10–25%; Warning >25–40%; Critical >40%",
    "PLANS_WITHOUT_VERIFICATION": "Caution >25–50%; Warning >50–80%; Critical >80%",
    "OVERDUE_VERIFICATION_TICKETS": "Caution >50–80%; Warning >80–95%; Critical >95%",
    "LOW_RECONCILIATION_RATE": (
        "Below 80% of trailing 12-month average; Caution >50–80%; "
        "Warning >80–95%; Critical >95%"
    ),
    "RECONCILED_BELOW_ENTITLEMENT": "Caution >25–50%; Warning >50–80%; Critical >80%",
    "PROGRAMMES_WITH_NO_GRIEVANCES": "Caution >25–50%; Warning >50–80%; Critical >80%",
    "SHARED_PAYMENT_RECIPIENT_ID": "Caution >10–25%; Warning >25–50%; Critical >50%",
    "UNDERAGE_COLLECTOR": "Caution >1–3%; Warning >3–8%; Critical >8%",
}


def apply_thresholds(apps: Any, schema_editor: Any) -> None:
    RiskDefinition = apps.get_model("analysis", "RiskDefinition")
    for risk_code, threshold in THRESHOLDS.items():
        RiskDefinition.objects.filter(risk_code=risk_code).update(threshold=threshold)


class Migration(migrations.Migration):
    dependencies = [
        ("analysis", "0017_risk_denominator_thresholds"),
    ]

    operations = [
        migrations.RunPython(apply_thresholds, migrations.RunPython.noop),
    ]
