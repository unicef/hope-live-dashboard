from typing import Any

from django.db import migrations

RETIRED_RISK_CODES = [
    "ACTIVE_ADJUDICATION_TICKETS",
    "EXCEEDED_DISPERSION_DATE",
    "EXCEEDING_RECONCILIATION_WINDOW",
    "HIGH_FAILED_VERIFICATION_RATE",
    "MISSING_ID_DOCUMENTS",
    "NOT_READY_FOR_PAYMENT",
    "PENDING_MERGE_5D",
    "POSSIBLE_DUPLICATES",
    "RDIS_WITH_ERRORS",
    "UNASSIGNED_CASES",
    "UNFINISHED_VERIFICATION_PLANS",
    "UNRESOLVED_GRIEVANCES_30D",
]

RISK_DEFINITIONS = [
    {
        "risk_code": "ACTIVE_NA_TICKETS",
        "register_risk_id": "R4",
        "module": "Payment Operations",
        "name": "Active NA Tickets",
        "description": "Active needs-adjudication tickets in the selected population.",
        "metric": "Households with at least one active needs-adjudication ticket",
        "entity": "Household",
        "threshold": "Flag >0; caution >0–0.5%; warning >0.5–2%; critical >2%",
        "action": "Review and resolve active needs-adjudication tickets before payment.",
        "source_system": "HOPE Country Report",
        "category": "fiduciary",
        "default_severity": "caution",
        "scope": "both",
        "active": True,
    },
    {
        "risk_code": "PAID_WITH_ACTIVE_NA_TICKETS",
        "register_risk_id": "R7",
        "module": "Payment Operations",
        "name": "Paid with Active NA Tickets",
        "description": "Paid households that still have active needs-adjudication tickets.",
        "metric": "Paid households with at least one active needs-adjudication ticket",
        "entity": "Household",
        "threshold": "Flag >0; caution >0–0.5%; warning >0.5–2%; critical >2%",
        "action": "Prioritise adjudication and review the related payments.",
        "source_system": "HOPE Country Report",
        "category": "fiduciary",
        "default_severity": "warning",
        "scope": "both",
        "active": True,
    },
    {
        "risk_code": "NO_FC_ASSIGNED",
        "register_risk_id": "R9",
        "module": "Payment Operations",
        "name": "No FC Assigned",
        "description": "Approved payment plans without a valid Fund Commitment.",
        "metric": "Approved payment plans without a valid fund commitment",
        "entity": "Payment plan",
        "threshold": "Flag >0; caution >0–2%; warning >2–5%; critical >5%",
        "action": "Link the approved plan to a valid fund commitment before disbursement.",
        "source_system": "HOPE Country Report",
        "category": "fiduciary",
        "default_severity": "warning",
        "scope": "both",
        "active": True,
    },
    {
        "risk_code": "UNRECONCILED_PAYMENTS_30D",
        "register_risk_id": "R10",
        "module": "Payment Reconciliation",
        "name": "Unreconciled >30 Days",
        "description": "Entitlement not reconciled more than 30 days after reconciliation start.",
        "metric": "Unreconciled entitlement older than 30 days",
        "entity": "Payment plan",
        "threshold": "Flag >0; caution >0–2%; warning >2–10%; critical >10%",
        "action": "Escalate to the FSP and reconciliation team.",
        "source_system": "HOPE Country Report",
        "category": "fiduciary",
        "default_severity": "warning",
        "scope": "both",
        "active": True,
    },
    {
        "risk_code": "MINIMUM_IDENTITY_DATA",
        "register_risk_id": "R12",
        "module": "Registration & Population",
        "name": "Minimum Identity Data",
        "description": "Active individuals missing minimum identity data.",
        "metric": "Active individuals missing ID, gender, name or date of birth",
        "entity": "Individual",
        "threshold": "Flag >0; caution >0–5%; warning >5–20%; critical >20%",
        "action": "Complete identity data at registration or through a data update.",
        "source_system": "HOPE Country Report",
        "category": "compliance",
        "default_severity": "warning",
        "scope": "both",
        "active": True,
    },
    {
        "risk_code": "PLANS_WITHOUT_VERIFICATION",
        "register_risk_id": "R13",
        "module": "Payment Verification",
        "name": "Plans Without Verification",
        "description": "Approved payment plans without an active or finished verification plan.",
        "metric": "Approved payment plans without an active/finished verification plan",
        "entity": "Payment plan",
        "threshold": "Flag >0; caution >0–10%; warning >10–25%; critical >25%",
        "action": "Create or complete a payment verification plan for the approved plan.",
        "source_system": "HOPE Country Report",
        "category": "fiduciary",
        "default_severity": "warning",
        "scope": "both",
        "active": True,
    },
    {
        "risk_code": "OVERDUE_VERIFICATION_TICKETS",
        "register_risk_id": "R15",
        "module": "Payment Verification",
        "name": "Overdue Verification Tickets",
        "description": "Active payment-verification tickets unresolved for more than 30 days.",
        "metric": "Active verification tickets older than 30 days",
        "entity": "Payment-verification ticket",
        "threshold": "Flag >0; caution >0–5%; warning >5–15%; critical >15%",
        "action": "Assign and resolve the overdue verification tickets.",
        "source_system": "HOPE Country Report",
        "category": "fiduciary",
        "default_severity": "warning",
        "scope": "both",
        "active": True,
    },
    {
        "risk_code": "LOW_RECONCILIATION_RATE",
        "register_risk_id": "R19",
        "module": "Payment Reconciliation",
        "name": "Low Reconciliation vs Average",
        "description": "Payment plans materially below the comparable reconciliation average.",
        "metric": "Plans below 80% of the comparable average reconciliation rate",
        "entity": "Payment plan",
        "threshold": "Flag >0; caution >0–5%; warning >5–15%; critical >15%",
        "action": "Review the plan's reconciliation performance with the country office.",
        "source_system": "HOPE Country Report",
        "category": "fiduciary",
        "default_severity": "caution",
        "scope": "both",
        "active": True,
    },
    {
        "risk_code": "RECONCILED_BELOW_ENTITLEMENT",
        "register_risk_id": "R20",
        "module": "Payment Reconciliation",
        "name": "Reconciled Below Entitlement",
        "description": "Payment plans where the reconciled amount is below entitlement.",
        "metric": "Plans where delivered amount is below entitled amount",
        "entity": "Payment plan",
        "threshold": "Flag >0; caution >0–5%; warning >5–15%; critical >15%",
        "action": "Investigate the reconciliation gap and recover or adjust the balance.",
        "source_system": "HOPE Country Report",
        "category": "fiduciary",
        "default_severity": "warning",
        "scope": "both",
        "active": True,
    },
    {
        "risk_code": "PROGRAMMES_WITH_NO_GRIEVANCES",
        "register_risk_id": "R24",
        "module": "Grievances & Safeguarding",
        "name": "Programmes with No Grievances",
        "description": "Active programmes with no grievances registered in the period.",
        "metric": "Active programmes with zero registered grievances",
        "entity": "Programme",
        "threshold": "Flag >0; caution >0–10%; warning >10–25%; critical >25%",
        "action": "Check grievance-channel awareness and reporting in the programme.",
        "source_system": "HOPE Country Report",
        "category": "programmatic",
        "default_severity": "caution",
        "scope": "both",
        "active": True,
    },
]


def apply_phase1(apps: Any, schema_editor: Any) -> None:
    RiskDefinition = apps.get_model("analysis", "RiskDefinition")
    RiskAggregate = apps.get_model("analysis", "RiskAggregate")

    RiskDefinition.objects.filter(risk_code__in=RETIRED_RISK_CODES).delete()
    RiskAggregate.objects.filter(risk_code__in=RETIRED_RISK_CODES).delete()

    for data in RISK_DEFINITIONS:
        RiskDefinition.objects.update_or_create(risk_code=data["risk_code"], defaults=data)


def revert_phase1(apps: Any, schema_editor: Any) -> None:
    RiskDefinition = apps.get_model("analysis", "RiskDefinition")
    RiskAggregate = apps.get_model("analysis", "RiskAggregate")

    RiskDefinition.objects.filter(risk_code__in=[d["risk_code"] for d in RISK_DEFINITIONS]).delete()
    RiskAggregate.objects.filter(risk_code__in=[d["risk_code"] for d in RISK_DEFINITIONS]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("analysis", "0014_risk_phase1"),
    ]

    operations = [
        migrations.RunPython(apply_phase1, revert_phase1),
    ]
