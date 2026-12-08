from rest_framework import serializers  # type: ignore[import-untyped]

from .models import CompletionAggregate, DemographicAggregate, FinancialAggregate, GrievanceAggregate, RiskAggregate


class FinancialAggregateSerializer(serializers.ModelSerializer):  # type: ignore[misc]
    class Meta:
        model = FinancialAggregate
        fields = [
            "date",
            "time_grain",  # <-- add this line
            "country_slug",
            "dimension_type",
            "dimension_value",
            "program_type",
            "total_usd",
            "entitlement_usd",
            "total_qty",
            "payment_count",
        ]


class DemographicAggregateSerializer(serializers.ModelSerializer):  # type: ignore[misc]
    class Meta:
        model = DemographicAggregate
        fields = [
            "date",
            "time_grain",
            "country_slug",
            "dimension_type",
            "dimension_value",
            "program_type",
            "total_beneficiaries",
            "total_children",
            "total_pwd",
            "total_households",
        ]


class CompletionAggregateSerializer(serializers.ModelSerializer):  # type: ignore[misc]
    class Meta:
        model = CompletionAggregate
        fields = [
            "date",
            "time_grain",
            "country_slug",
            "dimension_type",
            "dimension_value",
            "program_type",
            "payment_count",
            "total_usd",
        ]


class GrievanceAggregateSerializer(serializers.ModelSerializer):  # type: ignore[misc]
    class Meta:
        model = GrievanceAggregate
        fields = [
            "date",
            "time_grain",
            "country_slug",
            "dimension_type",
            "dimension_value",
            "program_type",
            "ticket_count",
            "avg_resolution_days",
            "ticket_source",
        ]


class RiskAggregateSerializer(serializers.ModelSerializer):  # type: ignore[misc]
    class Meta:
        model = RiskAggregate
        fields = [
            "date",
            "time_grain",
            "country_slug",
            "dimension_type",
            "dimension_value",
            "program_type",
            "module",
            "risk_code",
            "register_risk_id",
            "risk_name",
            "program_name",
            "category",
            "description",
            "issue_count",
            "amount_usd",
            "numerator",
            "denominator",
            "percentage",
            "caution_threshold",
            "warning_threshold",
            "critical_threshold",
            "severity_mode",
            "unit_label",
            "action",
            "severity",
            "trend",
            "threshold_info",
            "is_visible_on_dashboard",
        ]
