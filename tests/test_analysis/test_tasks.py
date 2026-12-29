from datetime import date
from unittest.mock import patch

import pytest
import responses
from constance import config

from hope_live.analysis.models import (
    CompletionAggregate,
    DemographicAggregate,
    FinancialAggregate,
    GrievanceAggregate,
    RiskAggregate,
    RiskCategory,
    RiskDefinition,
    RiskSeverity,
    RiskTrend,
)
from hope_live.analysis.tasks import (
    _delete_retired_risk_aggregates,
    _determine_target_years,
    _find_dataset_id_for_year,
    _invalidate_aggregates_cache,
    _is_year_partitioned,
    _transform_completion_rows,
    clear_daily_aggregates,
    save_aggregates,
    sync_daily_aggregates,
)
from tests.extras.testutils.factories.analysis import (
    CompletionAggregateFactory,
    DemographicAggregateFactory,
    FinancialAggregateFactory,
    GrievanceAggregateFactory,
    RiskAggregateFactory,
)


@pytest.mark.django_db
def test_save_aggregates_basic():
    rows = [
        {
            "date": "2023-01-01",
            "time_grain": "daily",
            "country_slug": "test",
            "dimension_type": "sector",
            "dimension_value": "health",
            "total_usd": 100,
            "total_qty": 10,
            "payment_count": 5,
            "total_beneficiaries": 50,
            "total_children": 20,
            "total_pwd": 5,
        },
        {
            "country_slug": "missing_date",  # Should be skipped
        },
    ]
    save_aggregates(rows, 2023, "FinancialAggregate", ["total_usd", "total_qty", "payment_count"])
    assert FinancialAggregate.objects.count() == 1


@pytest.mark.django_db
def test_save_aggregates_batching():
    rows = [
        {
            "date": "2023-01-01",
            "time_grain": "daily",
            "country_slug": f"country_{i}",
            "dimension_type": "sector",
            "dimension_value": "health",
        }
        for i in range(1005)
    ]
    with patch("hope_live.analysis.tasks.BATCH_SIZE", 1000):
        save_aggregates(rows, 2023, "FinancialAggregate", ["total_usd"])
    assert FinancialAggregate.objects.count() == 1005


def test_find_dataset_id_for_year():
    datasets = [{"id": 1, "arguments": {"year": 2023}}, {"id": 2, "arguments": {"year": 2024}}]
    assert _find_dataset_id_for_year(datasets, 2023) == 1
    assert _find_dataset_id_for_year(datasets, 2025) is None


def test_is_year_partitioned():
    assert _is_year_partitioned([{"id": 1, "arguments": {"year": 2025}}]) is True
    assert _is_year_partitioned([{"id": 1, "arguments": {}}]) is False
    assert _is_year_partitioned([]) is False


def test_determine_target_years():
    assert _determine_target_years([{"arguments": {"year": 2024}}, {"arguments": {"year": 2025}}], None) == [2024, 2025]
    assert _determine_target_years([{"arguments": {"year": 2024}}], [2030]) == [2030]
    # Un-partitioned queries are processed once, whatever year was requested.
    assert _determine_target_years([{"arguments": {}}], [2030]) == [date.today().year]


def test_find_dataset_id_for_year_unpartitioned():
    """A query with a single dataset and no `year` argument is processed once."""
    datasets = [{"id": 7, "arguments": {}}]
    assert _find_dataset_id_for_year(datasets, 2026) == 7


def test_find_dataset_id_for_year_multiple_unpartitioned_is_ambiguous():
    datasets = [{"id": 7, "arguments": {}}, {"id": 8, "arguments": {}}]
    assert _find_dataset_id_for_year(datasets, 2026) is None


def test_invalidate_aggregates_cache():
    with patch("hope_live.analysis.tasks.cache.delete_pattern") as delete_pattern:
        _invalidate_aggregates_cache()

    assert delete_pattern.call_count == 2
    arguments = [call.args[0] for call in delete_pattern.call_args_list]
    assert "cache_page" in arguments[0]
    assert "cache_header" in arguments[1]


@pytest.mark.django_db
def test_sync_daily_aggregates_e2e_success(mocked_responses):
    """Test the full sync process end-to-end using mocked HTTP responses."""
    api_url = config.HOPE_COUNTRY_REPORT_API_URL
    query_id = config.HOPE_COUNTRY_REPORT_QUERY_ID

    # 1. Mock the dataset list endpoint
    mocked_responses.add(
        responses.GET,
        f"{api_url}queries/{query_id}/dataset",
        json={"results": [{"id": 1, "arguments": {"year": 2023}}]},
        status=200,
    )

    # 2. Mock the paginated data endpoint (Page 1)
    mocked_responses.add(
        responses.GET,
        f"{api_url}queries/{query_id}/dataset/1/data/?page_size=1000",
        json={
            "results": [
                {
                    "date": "2023-01-01",
                    "time_grain": "daily",
                    "country_slug": "test",
                    "dimension_type": "sector",
                    "dimension_value": "health",
                    "total_usd": 100,
                }
            ],
            "next": f"{api_url}queries/{query_id}/dataset/1/data/?page=2",
        },
        status=200,
    )

    # 3. Mock the paginated data endpoint (Page 2)
    mocked_responses.add(
        responses.GET,
        f"{api_url}queries/{query_id}/dataset/1/data/?page=2",
        json={
            "results": [
                {
                    "date": "2023-01-02",
                    "time_grain": "daily",
                    "country_slug": "test",
                    "dimension_type": "sector",
                    "dimension_value": "health",
                    "total_usd": 200,
                }
            ],
            "next": None,
        },
        status=200,
    )

    # Execute the actual function
    with patch.object(sync_daily_aggregates, "update_state") as mock_update_state:
        result = sync_daily_aggregates(target_years=[2023])

    # Verify the database was populated correctly (FinancialAggregate is the default model)
    assert FinancialAggregate.objects.count() == 2
    assert FinancialAggregate.objects.filter(date="2023-01-01").exists()
    assert FinancialAggregate.objects.filter(date="2023-01-02").exists()
    assert "Successfully synced 2 rows" in result
    mock_update_state.assert_called_once()


@pytest.mark.django_db
def test_sync_daily_aggregates_extracts_years(mocked_responses):
    """Test that target years are extracted from datasets if not provided."""
    api_url = config.HOPE_COUNTRY_REPORT_API_URL
    query_id = config.HOPE_COUNTRY_REPORT_QUERY_ID

    mocked_responses.add(
        responses.GET,
        f"{api_url}queries/{query_id}/dataset",
        json={"results": [{"id": 1, "arguments": {"year": 2024}}]},
        status=200,
    )
    mocked_responses.add(
        responses.GET,
        f"{api_url}queries/{query_id}/dataset/1/data/?page_size=1000",
        json={
            "data": [
                {
                    "date": "2024-01-01",
                    "time_grain": "daily",
                    "country_slug": "test",
                    "dimension_type": "sector",
                    "dimension_value": "health",
                }
            ]
        },
        status=200,
    )

    # Execute without passing target_years
    with patch.object(sync_daily_aggregates, "update_state"):
        result = sync_daily_aggregates()

    assert FinancialAggregate.objects.count() == 1
    assert "Successfully synced 1 rows" in result


@pytest.mark.django_db
def test_sync_daily_aggregates_api_failure(mocked_responses):
    """Test graceful handling when the API returns an error."""
    api_url = config.HOPE_COUNTRY_REPORT_API_URL
    query_id = config.HOPE_COUNTRY_REPORT_QUERY_ID

    mocked_responses.add(responses.GET, f"{api_url}queries/{query_id}/dataset", status=500)

    with patch.object(sync_daily_aggregates, "update_state"):
        result = sync_daily_aggregates(target_years=[2023])

    assert FinancialAggregate.objects.count() == 0
    assert result == "Successfully synced 0 rows."


@pytest.mark.django_db
def test_sync_daily_aggregates_no_data_for_year(mocked_responses):
    """Test when a dataset exists but returns no rows."""
    api_url = config.HOPE_COUNTRY_REPORT_API_URL
    query_id = config.HOPE_COUNTRY_REPORT_QUERY_ID

    mocked_responses.add(
        responses.GET,
        f"{api_url}queries/{query_id}/dataset",
        json={"results": [{"id": 1, "arguments": {"year": 2023}}]},
        status=200,
    )
    mocked_responses.add(
        responses.GET,
        f"{api_url}queries/{query_id}/dataset/1/data/?page_size=1000",
        json={"results": []},
        status=200,
    )

    with patch.object(sync_daily_aggregates, "update_state"):
        result = sync_daily_aggregates(target_years=[2023])

    assert FinancialAggregate.objects.count() == 0
    assert "Successfully synced 0 rows" in result


@pytest.mark.django_db
def test_sync_daily_aggregates_empty_partitioned_feed_deletes_stale_rows(mocked_responses):
    """An empty successful feed replaces the existing year with no rows."""
    FinancialAggregateFactory(date=date(2023, 1, 1))
    assert FinancialAggregate.objects.filter(date__year=2023).count() == 1

    api_url = config.HOPE_COUNTRY_REPORT_API_URL
    query_id = config.HOPE_COUNTRY_REPORT_QUERY_ID
    mocked_responses.add(
        responses.GET,
        f"{api_url}queries/{query_id}/dataset",
        json={"results": [{"id": 1, "arguments": {"year": 2023}}]},
        status=200,
    )
    mocked_responses.add(
        responses.GET,
        f"{api_url}queries/{query_id}/dataset/1/data/?page_size=1000",
        json={"results": []},
        status=200,
    )

    with patch.object(sync_daily_aggregates, "update_state"):
        result = sync_daily_aggregates(target_years=[2023])

    assert FinancialAggregate.objects.count() == 0
    assert "Successfully synced 0 rows" in result


@pytest.mark.django_db
def test_sync_daily_aggregates_empty_unpartitioned_feed_deletes_all_rows(mocked_responses):
    """An empty unpartitioned feed clears every year for that model."""
    RiskAggregateFactory(date=date(2023, 1, 1))
    RiskAggregateFactory(date=date(2024, 1, 1))
    assert RiskAggregate.objects.count() == 2

    api_url = config.HOPE_COUNTRY_REPORT_API_URL
    query_id = config.HOPE_RISK_REPORT_QUERY_ID
    mocked_responses.add(
        responses.GET,
        f"{api_url}queries/{query_id}/dataset",
        json={"results": [{"id": 99, "arguments": {}}]},
        status=200,
    )
    mocked_responses.add(
        responses.GET,
        f"{api_url}queries/{query_id}/dataset/99/data/?page_size=1000",
        json={"results": []},
        status=200,
    )

    with patch.object(sync_daily_aggregates, "update_state"):
        result = sync_daily_aggregates(target_years=[2024])

    assert RiskAggregate.objects.count() == 0
    assert "Successfully synced 0 rows" in result


@pytest.mark.django_db
def test_sync_daily_aggregates_api_failure_keeps_existing_rows(mocked_responses):
    """A failed API call must not delete existing aggregates."""
    FinancialAggregateFactory(date=date(2023, 1, 1))
    assert FinancialAggregate.objects.count() == 1

    api_url = config.HOPE_COUNTRY_REPORT_API_URL
    query_id = config.HOPE_COUNTRY_REPORT_QUERY_ID
    mocked_responses.add(responses.GET, f"{api_url}queries/{query_id}/dataset", status=500)

    with patch.object(sync_daily_aggregates, "update_state"):
        result = sync_daily_aggregates(target_years=[2023])

    assert FinancialAggregate.objects.count() == 1
    assert result == "Successfully synced 0 rows."


@pytest.mark.django_db
def test_sync_daily_aggregates_unpartitioned_query(mocked_responses):
    """Queries that are not split by year (e.g. the risk feed) are still synced."""
    api_url = config.HOPE_COUNTRY_REPORT_API_URL
    query_id = config.HOPE_RISK_REPORT_QUERY_ID

    mocked_responses.add(
        responses.GET,
        f"{api_url}queries/{query_id}/dataset",
        json={"results": [{"id": 99, "arguments": {}}]},
        status=200,
    )
    mocked_responses.add(
        responses.GET,
        f"{api_url}queries/{query_id}/dataset/99/data/?page_size=1000",
        json={
            "results": [
                {
                    "date": "2024-01-01",
                    "time_grain": "daily",
                    "country_slug": "test",
                    "dimension_type": "risk_code",
                    "dimension_value": "CODE_A",
                    "module": "registration",
                    "risk_code": "CODE_A",
                    "risk_name": "Risk A",
                    "program_name": "Program X",
                    "issue_count": 5,
                    "severity": "critical",
                    "trend": "up",
                    "unit_label": "payments",
                    "threshold_info": ">=150%",
                }
            ],
            "next": None,
        },
        status=200,
    )

    with patch.object(sync_daily_aggregates, "update_state"):
        result = sync_daily_aggregates(target_years=[2024])

    assert RiskAggregate.objects.count() == 1
    assert RiskAggregate.objects.get().risk_code == "CODE_A"
    assert "Successfully synced 1 rows" in result


# ---- Risk aggregate tests ----

RISK_UPDATE_FIELDS = [
    "issue_count",
    "amount_usd",
    "numerator",
    "denominator",
    "percentage",
    "caution_threshold",
    "warning_threshold",
    "critical_threshold",
    "severity_mode",
    "action",
    "module",
    "risk_code",
    "register_risk_id",
    "risk_name",
    "category",
    "unit_label",
    "severity",
    "trend",
    "threshold_info",
]


def _risk_row(**overrides):
    row = {
        "date": "2024-01-01",
        "time_grain": "daily",
        "country_slug": "test",
        "dimension_type": "risk_code",
        "dimension_value": "CODE_A",
        "module": "registration",
        "risk_code": "CODE_A",
        "register_risk_id": "R1",
        "risk_name": "Risk A",
        "program_name": "Program X",
        "issue_count": 10,
        "amount_usd": 1250.50,
        "numerator": 10,
        "denominator": 50,
        "percentage": 50.5,
        "caution_threshold": 0,
        "warning_threshold": 5,
        "critical_threshold": 15,
        "severity_mode": "percentage",
        "action": "Review the risk.",
        "unit_label": "payments",
        "severity": "CRITICAL",
        "trend": "UP",
        "threshold_info": ">=150%",
    }
    row.update(overrides)
    return row


@pytest.mark.django_db
def test_save_aggregates_risk():
    save_aggregates([_risk_row(category="compliance")], 2024, "RiskAggregate", RISK_UPDATE_FIELDS)

    agg = RiskAggregate.objects.get()
    assert agg.risk_code == "CODE_A"
    assert agg.module == "registration"
    assert agg.program_name == "Program X"
    assert agg.category == "compliance"
    assert agg.severity == RiskSeverity.CRITICAL
    assert agg.trend == RiskTrend.UP
    assert agg.issue_count == 10
    assert agg.amount_usd == 1250.50
    assert agg.numerator == 10
    assert agg.denominator == 50
    assert agg.caution_threshold == 0
    assert agg.warning_threshold == 5
    assert agg.critical_threshold == 15
    assert agg.severity_mode == "percentage"
    assert agg.action == "Review the risk."
    assert agg.register_risk_id == "R1"
    assert agg.threshold_info == ">=150%"


@pytest.mark.django_db
def test_save_aggregates_risk_defaults_and_normalization():
    save_aggregates(
        [_risk_row(risk_code="code_b", program_name="", severity="", trend="")],
        2024,
        "RiskAggregate",
        RISK_UPDATE_FIELDS,
    )

    agg = RiskAggregate.objects.get()
    assert agg.risk_code == "code_b"
    assert agg.program_name == ""
    assert agg.severity == RiskSeverity.NORMAL
    assert agg.trend == RiskTrend.NEUTRAL
    assert agg.unit_label == "payments"


@pytest.mark.django_db
def test_delete_retired_risk_aggregates():
    RiskAggregateFactory(
        risk_code="MISSING_ID_DOCUMENTS",
        dimension_value="MISSING_ID_DOCUMENTS",
    )
    RiskAggregateFactory(
        risk_code="CODE_A",
        dimension_value="CODE_A",
    )

    _delete_retired_risk_aggregates()

    assert not RiskAggregate.objects.filter(risk_code="MISSING_ID_DOCUMENTS").exists()
    assert RiskAggregate.objects.filter(risk_code="CODE_A").exists()


@pytest.mark.django_db
def test_save_aggregates_risk_program_grouping():
    rows = [
        _risk_row(dimension_value="CODE_A", program_name="Program X", issue_count=1),
        _risk_row(dimension_value="CODE_A", program_name="Program Y", issue_count=2),
    ]
    save_aggregates(rows, 2024, "RiskAggregate", RISK_UPDATE_FIELDS)

    assert RiskAggregate.objects.count() == 2
    assert RiskAggregate.objects.filter(program_name="Program X").count() == 1
    assert RiskAggregate.objects.filter(program_name="Program Y").count() == 1


@pytest.mark.django_db
def test_save_aggregates_risk_category_resolution():
    RiskDefinition.objects.create(risk_code="CODE_A", name="Risk A", category=RiskCategory.FIDUCIARY)
    save_aggregates([_risk_row()], 2024, "RiskAggregate", RISK_UPDATE_FIELDS)

    agg = RiskAggregate.objects.get()
    assert agg.category == RiskCategory.FIDUCIARY


@pytest.mark.django_db
def test_sync_daily_aggregates_with_risk_dataset(mocked_responses):
    """Risk dataset (query #10) is fetched and persisted into RiskAggregate."""
    api_url = config.HOPE_COUNTRY_REPORT_API_URL
    query_id = config.HOPE_RISK_REPORT_QUERY_ID

    mocked_responses.add(
        responses.GET,
        f"{api_url}queries/{query_id}/dataset",
        json={"results": [{"id": 1, "arguments": {"year": 2024}}]},
        status=200,
    )
    mocked_responses.add(
        responses.GET,
        f"{api_url}queries/{query_id}/dataset/1/data/?page_size=1000",
        json={
            "results": [
                {
                    "date": "2024-01-01",
                    "time_grain": "daily",
                    "country_slug": "test",
                    "dimension_type": "risk_module",
                    "dimension_value": "reconciliation_gap",
                    "module": "reconciliation",
                    "risk_code": "reconciliation_gap",
                    "risk_name": "Reconciliation gap",
                    "program_name": "Program X",
                    "issue_count": 5,
                    "percentage": 80.5,
                    "unit_label": "payments",
                    "severity": "warning",
                    "trend": "up",
                }
            ],
            "next": None,
        },
        status=200,
    )

    with patch.object(sync_daily_aggregates, "update_state"):
        result = sync_daily_aggregates(target_years=[2024])

    assert RiskAggregate.objects.count() == 1
    agg = RiskAggregate.objects.get()
    assert agg.module == "reconciliation"
    assert agg.risk_code == "reconciliation_gap"
    assert agg.program_name == "Program X"
    assert agg.severity == RiskSeverity.WARNING
    assert agg.trend == RiskTrend.UP
    assert "Successfully synced 1 rows" in result


@pytest.mark.django_db
def test_clear_daily_aggregates_clears_risk(user_factory):
    user = user_factory(is_superuser=True)
    RiskAggregateFactory()
    assert RiskAggregate.objects.count() == 1

    result = clear_daily_aggregates(user.id)

    assert RiskAggregate.objects.count() == 0
    assert "Successfully deleted 1" in result


# ---- Parametrized clear tests ----

CLEAR_MODELS = [
    pytest.param(FinancialAggregateFactory, FinancialAggregate, id="financial"),
    pytest.param(DemographicAggregateFactory, DemographicAggregate, id="demographic"),
    pytest.param(CompletionAggregateFactory, CompletionAggregate, id="completion"),
    pytest.param(GrievanceAggregateFactory, GrievanceAggregate, id="grievance"),
]


@pytest.mark.django_db
@pytest.mark.parametrize(("factory_cls", "model_cls"), CLEAR_MODELS)
def test_clear_daily_aggregates_success(user_factory, factory_cls, model_cls):
    user = user_factory(is_superuser=True)
    factory_cls()
    assert model_cls.objects.count() == 1

    result = clear_daily_aggregates(user.id)
    assert model_cls.objects.count() == 0
    assert "Successfully deleted 1" in result


@pytest.mark.django_db
@pytest.mark.parametrize(("factory_cls", "model_cls"), CLEAR_MODELS)
def test_clear_daily_aggregates_non_superuser(user_factory, factory_cls, model_cls):
    user = user_factory(is_superuser=False)
    factory_cls()

    with pytest.raises(PermissionError, match="Permission denied"):
        clear_daily_aggregates(user.id)

    assert model_cls.objects.count() == 1


@pytest.mark.django_db
def test_clear_daily_aggregates_invalid_user():
    with pytest.raises(ValueError, match="Error: User not found."):
        clear_daily_aggregates(9999)


@pytest.mark.django_db
def test_clear_daily_aggregates_invalidates_api_cache(user_factory):
    user = user_factory(is_superuser=True)
    FinancialAggregateFactory()

    with patch("hope_live.analysis.tasks._invalidate_aggregates_cache") as invalidate:
        result = clear_daily_aggregates(user.id)

    invalidate.assert_called_once()
    assert "Successfully deleted" in result


@pytest.mark.django_db
def test_transform_and_save_completion_split_statuses():
    """Schema-6 completion statuses map onto split reconciled, pending, and unsuccessful rows."""
    raw_rows = [
        {
            "date": "2024-02-01",
            "time_grain": "monthly",
            "country_slug": "kenya",
            "dimension_type": "reconciliation_status",
            "dimension_value": "reconciled",
            "payment_count": 12,
            "total_usd": 10500,
        },
        {
            "date": "2024-02-01",
            "time_grain": "monthly",
            "country_slug": "kenya",
            "dimension_type": "reconciliation_status",
            "dimension_value": "pending",
            "payment_count": 4,
            "total_usd": 4000,
        },
        {
            "date": "2024-02-01",
            "time_grain": "monthly",
            "country_slug": "kenya",
            "dimension_type": "reconciliation_status",
            "dimension_value": "partial_remainder",
            "payment_count": 0,
            "total_usd": 500,
        },
        {
            "date": "2024-02-01",
            "time_grain": "monthly",
            "country_slug": "kenya",
            "dimension_type": "reconciliation_status",
            "dimension_value": "unsuccessful",
            "payment_count": 2,
            "total_usd": 2000,
        },
        {
            "date": "2024-02-01",
            "time_grain": "monthly",
            "country_slug": "kenya",
            "dimension_type": "reconciliation_status",
            "dimension_value": "not_delivered",
            "payment_count": 1,
            "total_usd": 1000,
        },
    ]

    transformed = _transform_completion_rows([dict(r) for r in raw_rows])
    assert [r["dimension_type"] for r in transformed] == ["status"] * 5
    assert [r["dimension_value"] for r in transformed] == [
        "Reconciled",
        "Open",
        "Partial remainder",
        "Unsuccessful",
        "Not delivered",
    ]

    save_aggregates(raw_rows, 2024, "CompletionAggregate", ["payment_count", "total_usd"])
    stored = {
        agg.dimension_value: (agg.payment_count, float(agg.total_usd)) for agg in CompletionAggregate.objects.all()
    }
    assert stored == {
        "RECONCILED": (12, 10500.0),
        "OPEN": (4, 4000.0),
        "PARTIAL REMAINDER": (0, 500.0),
        "UNSUCCESSFUL": (2, 2000.0),
        "NOT DELIVERED": (1, 1000.0),
    }
