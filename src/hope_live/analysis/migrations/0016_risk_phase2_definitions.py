from typing import Any

from django.db import migrations

RISK_DEFINITIONS = [
    {
        "risk_code": "SHARED_PAYMENT_RECIPIENT_ID",
        "register_risk_id": "R14",
        "module": "Payment Operations",
        "name": "Shared Payment Recipient ID",
        "description": (
            "Beneficiaries whose payment account, phone number or national ID is shared across different households."
        ),
        "metric": "Unique beneficiaries with a recipient ID shared across households",
        "entity": "Individual",
        "threshold": "Flag >0; caution >0–1%; warning >1–5%; critical >5%",
        "action": "Review the shared identifier and confirm the intended payee before the next payment.",
        "source_system": "HOPE Country Report",
        "category": "safeguarding",
        "default_severity": "warning",
        "scope": "both",
        "active": True,
    },
    {
        "risk_code": "VERIFICATION_TICKET_RATE",
        "register_risk_id": "R18",
        "module": "Payment Verification",
        "name": "Verification Ticket Rate",
        "description": (
            "Approved payment plans whose payment-verification tickets exceed 10% of the plan's "
            "households or individuals."
        ),
        "metric": "Approved plans with verification tickets above 10% of plan size",
        "entity": "Payment plan",
        "threshold": (
            "Plan flagged when tickets >10% of plan size; caution >0–5% of plans; warning >5–10%; "
            "critical >10%"
        ),
        "action": "Review the plan's verification caseload and resolve outstanding tickets.",
        "source_system": "HOPE Country Report",
        "category": "fiduciary",
        "default_severity": "warning",
        "scope": "both",
        "active": True,
    },
    {
        "risk_code": "SENSITIVE_COMPLAINTS_LINKED",
        "register_risk_id": "R21",
        "module": "Grievances & Safeguarding",
        "name": "Sensitive Complaints Linked",
        "description": "Sensitive complaints linked to a payment plan or FSP.",
        "metric": "Sensitive complaints linked to a payment",
        "entity": "Grievance",
        "threshold": "Count bands: 1–2 caution; 3–5 warning; >5 critical",
        "action": "Review the linked sensitive complaints with the safeguarding focal point.",
        "source_system": "HOPE Country Report",
        "category": "safeguarding",
        "default_severity": "warning",
        "scope": "both",
        "active": True,
    },
    {
        "risk_code": "ABOVE_AVERAGE_GRIEVANCE_RATE",
        "register_risk_id": "R22",
        "module": "Grievances & Safeguarding",
        "name": "Above-Average Grievance Rate",
        "description": "FSPs with a sensitive-complaint rate more than twice the programme average.",
        "metric": "FSPs with at least three sensitive complaints and a rate above twice the programme average",
        "entity": "FSP",
        "threshold": (
            "Flag when complaints >=3 and rate >2x average; caution >0–5% of FSPs; warning >5–10%; "
            "critical >10%"
        ),
        "action": "Review the FSP's complaint pattern and service-delivery controls.",
        "source_system": "HOPE Country Report",
        "category": "safeguarding",
        "default_severity": "warning",
        "scope": "both",
        "active": True,
    },
    {
        "risk_code": "NEW_PLAN_WITH_PENDING_SENSITIVE",
        "register_risk_id": "R23",
        "module": "Grievances & Safeguarding",
        "name": "New Plan with Pending Sensitive Grievances",
        "description": (
            "FSPs receiving a new approved payment plan while sensitive complaints remain open."
        ),
        "metric": "FSPs with a new approved plan and an open sensitive complaint",
        "entity": "FSP",
        "threshold": "Caution >0–5%; warning >5–10%; critical >10% of FSPs with new plans",
        "action": "Hold or review the new plan until the sensitive complaints are resolved.",
        "source_system": "HOPE Country Report",
        "category": "safeguarding",
        "default_severity": "warning",
        "scope": "both",
        "active": True,
    },
    {
        "risk_code": "UNDERAGE_COLLECTOR",
        "register_risk_id": "R25",
        "module": "Registration & Population",
        "name": "Underage Collector",
        "description": "Payees whose primary or alternative collector is under 18 at payment time.",
        "metric": "Payees with an underage collector",
        "entity": "Payee",
        "threshold": "Caution >0–1%; warning >1–5%; critical >5%",
        "action": "Reassign the collector and review the payment-access arrangement.",
        "source_system": "HOPE Country Report",
        "category": "safeguarding",
        "default_severity": "critical",
        "scope": "both",
        "active": True,
    },
]


def apply_phase2(apps: Any, schema_editor: Any) -> None:
    RiskDefinition = apps.get_model("analysis", "RiskDefinition")

    for data in RISK_DEFINITIONS:
        RiskDefinition.objects.update_or_create(risk_code=data["risk_code"], defaults=data)


def revert_phase2(apps: Any, schema_editor: Any) -> None:
    RiskDefinition = apps.get_model("analysis", "RiskDefinition")
    RiskAggregate = apps.get_model("analysis", "RiskAggregate")

    codes = [d["risk_code"] for d in RISK_DEFINITIONS]
    RiskDefinition.objects.filter(risk_code__in=codes).delete()
    RiskAggregate.objects.filter(risk_code__in=codes).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("analysis", "0015_risk_phase1_definitions"),
    ]

    operations = [
        migrations.RunPython(apply_phase2, revert_phase2),
    ]
