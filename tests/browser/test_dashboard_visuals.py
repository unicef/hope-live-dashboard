import datetime
import math
import re

import pytest

from tests.extras.testutils.factories.analysis import (
    CompletionAggregateFactory,
    DemographicAggregateFactory,
    FinancialAggregateFactory,
    GrievanceAggregateFactory,
    RiskAggregateFactory,
    RiskDefinitionFactory,
)

pytestmark = [pytest.mark.selenium, pytest.mark.django_db]


@pytest.fixture(autouse=True)
def clear_aggregate_api_cache():
    """The aggregates API is `cache_page`-cached in Redis for six hours.

    Each dashboard now loads two aggregate feeds (e.g. the financial page also pulls
    completion data for the pipeline funnel, and completion pulls financial data for the
    delivery success rates). Without clearing, a test would be served a previous test's cached
    payload — including empty payloads cached when that test had no rows for the feed.
    """
    from django.core.cache import cache

    cache.clear()


@pytest.fixture
def financial_aggregates(db):
    year = datetime.datetime.now().year
    countries = ["kenya", "somalia", "nigeria", "ukraine", "bangladesh"]
    # Current year sector and matching status rows
    for i, country in enumerate(countries):
        FinancialAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="daily",
            country_slug=country,
            dimension_type="sector",
            dimension_value=f"Health-{i}",
            total_usd=10000,
            payment_count=5,
        )
        FinancialAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="daily",
            country_slug=country,
            dimension_type="status",
            dimension_value="DISTRIBUTION SUCCESSFUL",
            total_usd=10000,
            entitlement_usd=10000,
            payment_count=5,
        )
    # Previous year sector and matching status rows
    for i, country in enumerate(countries):
        FinancialAggregateFactory(
            date=datetime.date(year - 1, 1, i + 1),
            time_grain="daily",
            country_slug=country,
            dimension_type="sector",
            dimension_value=f"Health-{i}",
            total_usd=20000,
            payment_count=10,
        )
        FinancialAggregateFactory(
            date=datetime.date(year - 1, 1, i + 1),
            time_grain="daily",
            country_slug=country,
            dimension_type="status",
            dimension_value="DISTRIBUTION SUCCESSFUL",
            total_usd=20000,
            entitlement_usd=20000,
            payment_count=10,
        )
    # Additional dimensions (program, delivery_type, financial_service_provider)
    for dim_type, prefix in [
        ("program", "Program"),
        ("delivery_type", "Delivery"),
        ("financial_service_provider", "FSP"),
    ]:
        for i, country in enumerate(countries[:3]):
            FinancialAggregateFactory(
                date=datetime.date(year, 1, i + 1),
                time_grain="daily",
                country_slug=country,
                dimension_type=dim_type,
                dimension_value=f"{prefix}-{i}",
                total_usd=5000,
                payment_count=2,
            )
            FinancialAggregateFactory(
                date=datetime.date(year - 1, 1, i + 1),
                time_grain="daily",
                country_slug=country,
                dimension_type=dim_type,
                dimension_value=f"{prefix}-{i}",
                total_usd=5000,
                payment_count=2,
            )


@pytest.fixture
def demographic_aggregates(db):
    year = datetime.datetime.now().year
    countries = ["kenya", "somalia", "nigeria", "ukraine", "bangladesh"]
    # Current year
    for i, country in enumerate(countries):
        DemographicAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="monthly",
            country_slug=country,
            dimension_type="sector",
            dimension_value=f"Education-{i}",
            total_beneficiaries=200,
            total_children=100,
            total_pwd=10,
            total_households=150,
        )
    # Region dimension used by the Region Share chart.
    for i, country in enumerate(countries):
        DemographicAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="monthly",
            country_slug=country,
            dimension_type="region",
            dimension_value=["MENAR", "ESAR", "WCAR", "ECAR", "SAR"][i],
            total_beneficiaries=200,
            total_children=100,
            total_pwd=10,
            total_households=150,
        )
    # Age/gender composition rows used by the age and gender chart.
    age_gender_counts = {
        "Female 0-5": 30,
        "Female 6-11": 25,
        "Female 12-17": 20,
        "Female 18-59": 40,
        "Female 60+": 10,
        "Male 0-5": 28,
        "Male 6-11": 24,
        "Male 12-17": 19,
        "Male 18-59": 35,
        "Male 60+": 9,
    }
    for label, count in age_gender_counts.items():
        DemographicAggregateFactory(
            date=datetime.date(year, 1, 1),
            time_grain="monthly",
            country_slug="kenya",
            dimension_type="age_gender",
            dimension_value=label,
            total_beneficiaries=count,
            total_children=0,
            total_pwd=0,
            total_households=0,
        )
    # Previous year
    for i, country in enumerate(countries):
        DemographicAggregateFactory(
            date=datetime.date(year - 1, 1, i + 1),
            time_grain="monthly",
            country_slug=country,
            dimension_type="sector",
            dimension_value=f"Education-{i}",
            total_beneficiaries=400,
            total_children=200,
            total_pwd=20,
            total_households=300,
        )


@pytest.fixture
def completion_aggregates(db):
    year = datetime.datetime.now().year
    countries = ["kenya", "somalia", "nigeria", "ukraine", "bangladesh"]
    # Current year
    for i, country in enumerate(countries):
        CompletionAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="daily",
            country_slug=country,
            dimension_type="status",
            dimension_value=f"RECONCILED-{i}",
            payment_count=3,
            total_usd=5000,
        )
    # Previous year
    for i, country in enumerate(countries):
        CompletionAggregateFactory(
            date=datetime.date(year - 1, 1, i + 1),
            time_grain="daily",
            country_slug=country,
            dimension_type="status",
            dimension_value=f"RECONCILED-{i}",
            payment_count=6,
            total_usd=10000,
        )


@pytest.fixture
def grievance_aggregates(db):
    year = datetime.datetime.now().year
    # Current year category
    for i in range(5):
        GrievanceAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="daily",
            country_slug="country-test",
            dimension_type="category",
            dimension_value=f"Feedback-{i}",
            ticket_count=10,
        )
    # Previous year category
    for i in range(5):
        GrievanceAggregateFactory(
            date=datetime.date(year - 1, 1, i + 1),
            time_grain="daily",
            country_slug="country-test",
            dimension_type="category",
            dimension_value=f"Feedback-{i}",
            ticket_count=20,
        )
    # Priority
    for i in range(3):
        GrievanceAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="daily",
            country_slug="country-test",
            dimension_type="priority",
            dimension_value=f"Priority-{i}",
            ticket_count=5,
        )
        GrievanceAggregateFactory(
            date=datetime.date(year - 1, 1, i + 1),
            time_grain="daily",
            country_slug="country-test",
            dimension_type="priority",
            dimension_value=f"Priority-{i}",
            ticket_count=10,
        )
    # Issue Type
    for i in range(3):
        GrievanceAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="daily",
            country_slug="country-test",
            dimension_type="issue_type",
            dimension_value=f"Issue-{i}",
            ticket_count=5,
        )
        GrievanceAggregateFactory(
            date=datetime.date(year - 1, 1, i + 1),
            time_grain="daily",
            country_slug="country-test",
            dimension_type="issue_type",
            dimension_value=f"Issue-{i}",
            ticket_count=10,
        )


@pytest.fixture
def grievance_status_aggregates(db):
    year = datetime.datetime.now().year
    status_counts = {"OPEN": 20, "CLOSED": 5, "PENDING": 20, "RESOLVED": 5}
    previous_counts = {"OPEN": 40, "CLOSED": 10, "PENDING": 40, "RESOLVED": 10}
    for idx, status in enumerate(status_counts):
        GrievanceAggregateFactory(
            date=datetime.date(year, 1, idx + 1),
            time_grain="daily",
            country_slug="country-test",
            dimension_type="status",
            dimension_value=status,
            ticket_count=status_counts[status],
        )
        # Previous year status aggregates
        GrievanceAggregateFactory(
            date=datetime.date(year - 1, 1, idx + 1),
            time_grain="daily",
            country_slug="country-test",
            dimension_type="status",
            dimension_value=status,
            ticket_count=previous_counts[status],
        )


@pytest.fixture
def social_worker_aggregates(db):
    """Social-worker cohort rows, kept separate so standard-programme totals stay unchanged."""
    year = datetime.datetime.now().year
    for i in range(2):
        FinancialAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="daily",
            country_slug="kenya",
            dimension_type="sector",
            dimension_value=f"Protection-{i}",
            total_usd=1000,
            payment_count=7,
            program_type="SOCIAL",
        )
    for i in range(2):
        FinancialAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="daily",
            country_slug="kenya",
            dimension_type="status",
            dimension_value="DISTRIBUTION SUCCESSFUL",
            total_usd=1000,
            payment_count=7,
            program_type="SOCIAL",
        )


@pytest.fixture
def risk_aggregates(db):
    """Two countries x two programmes, with predictable issue totals."""
    year = datetime.datetime.now().year
    rows = [
        ("kenya", "Child Protection - THABAT", "Targeting", "critical", 10),
        ("kenya", "Education THABAT", "Payment Operations", "warning", 5),
        ("somalia", "Child Protection - THABAT", "Targeting", "critical", 7),
        ("somalia", "Education THABAT", "Payment Operations", "warning", 3),
    ]
    for index, (country, programme, module, severity, issues) in enumerate(rows):
        RiskAggregateFactory(
            date=datetime.date(year, 1, index + 1),
            time_grain="daily",
            country_slug=country,
            dimension_type="risk_code",
            dimension_value=f"CODE_{index}",
            risk_code=f"CODE_{index}",
            risk_name=f"Risk {index}",
            module=module,
            program_name=programme,
            category="operational",
            issue_count=issues,
            severity=severity,
            trend="up",
            unit_label="payments",
            percentage=None,
        )


@pytest.fixture
def risk_shared_code(db):
    """The same risk code in two countries with different programme/severity/%."""
    year = datetime.datetime.now().year
    rows = [
        ("kenya", "Kenya Programme", "critical", 10, 80),
        ("somalia", "Somalia Programme", "warning", 7, 10),
    ]
    for index, (country, programme, severity, issues, percentage) in enumerate(rows):
        RiskAggregateFactory(
            date=datetime.date(year, 1, index + 1),
            time_grain="daily",
            country_slug=country,
            dimension_type="risk_code",
            dimension_value="MISSING_ID_DOCUMENTS",
            risk_code="MISSING_ID_DOCUMENTS",
            risk_name="Missing ID Documents",
            module="Registration",
            program_name=programme,
            category="operational",
            issue_count=issues,
            severity=severity,
            trend="up",
            unit_label="% of individuals",
            percentage=percentage,
        )


def _apply_custom_range(browser, start: str, end: str) -> None:
    browser.click('button.time-preset-btn[data-preset="custom"]')
    browser.wait_for_element_visible("#custom-range-inputs")
    browser.execute_script(
        f"document.getElementById('filter-date-from').value = '{start}';"
        f"document.getElementById('filter-date-to').value = '{end}';"
    )
    browser.click("#btn-apply-custom-range")


def test_landing_shows_exact_data_date_without_public_info_tooltips(browser, financial_aggregates):
    browser.login_as_user()
    browser.open("/")
    browser.wait_for_element_visible("#latest-data-date")

    latest = browser.get_text("#latest-data-date")
    assert re.search(r"\d{2} [A-Z][a-z]{2} \d{4}", latest), latest

    assert browser.execute_script("return document.querySelectorAll('[data-chart-info]').length;") == 0
    assert browser.execute_script("return document.querySelectorAll('#spotlight-content').length;") == 0


def test_landing_filters_update_kpis_and_chips(browser, financial_aggregates, demographic_aggregates):
    browser.login_as_user()
    browser.open("/")
    browser.wait_for_element_visible("#country-filter-button")
    browser.wait_for_element_visible("#world-map-chart canvas")
    browser.wait_for_element_visible("#sector-chart canvas")
    browser.wait_for_element_visible("#mechanism-chart canvas")
    assert browser.get_value("#map-metric") == "families"

    year = datetime.datetime.now().year
    browser.select_option_by_value("#landing-year", str(year))
    browser.click("#country-filter-button")
    browser.wait_for_element_visible("#country-options input[value='kenya']")
    browser.click("#country-options input[value='kenya']")
    browser.click("#country-options input[value='somalia']")
    browser.click("#country-filter-button")

    browser.assert_text("200", "#kpi-children")
    browser.assert_text("300", "#kpi-families")
    browser.assert_text("400", "#kpi-individuals")
    browser.assert_text("$20K", "#kpi-cash")
    browser.assert_text("10", "#kpi-payments")
    browser.assert_text("$2K", "#kpi-average-transfer")
    # The at-a-glance figure is global and must not change with filters.
    browser.assert_text("$150K", "#glance-cash")
    assert (
        "country=kenya%2Csomalia" in browser.get_current_url() or "country=kenya,somalia" in browser.get_current_url()
    )

    browser.wait_for_element_visible("[data-remove-country='somalia']")
    browser.click("[data-remove-country='somalia']")
    browser.assert_text("100", "#kpi-children")
    browser.assert_text("150", "#kpi-families")
    browser.assert_text("200", "#kpi-individuals")
    browser.assert_text("$10K", "#kpi-cash")
    browser.assert_text("5", "#kpi-payments")
    browser.assert_text("$2K", "#kpi-average-transfer")
    browser.assert_text("Kenya", "#country-filter-value")

    browser.click("#landing-reset")
    browser.assert_text("1.5K", "#kpi-children")
    browser.assert_text("2.3K", "#kpi-families")
    browser.assert_text("3K", "#kpi-individuals")
    browser.assert_text("$150K", "#kpi-cash")
    browser.assert_text("75", "#kpi-payments")
    browser.assert_text("$2K", "#kpi-average-transfer")


def test_country_filter_is_available_on_dashboards(  # noqa: PLR0917
    browser,
    financial_aggregates,
    demographic_aggregates,
    completion_aggregates,
    grievance_aggregates,
    grievance_status_aggregates,
):
    browser.login_as_user()

    expected = {
        "/dashboard/": "kenya",
        "/demographic/": "kenya",
        "/completion/": "kenya",
        "/grievance/": "country-test",
    }
    for path, country in expected.items():
        browser.open(path)
        browser.wait_for_element_visible("#country-filter")
        browser.wait_for_element_visible(f"#country-filter option[value='{country}']")

    browser.open("/dashboard/")
    browser.wait_for_element_visible("#country-filter option[value='kenya']")
    browser.select_option_by_value("#country-filter", "kenya")
    browser.assert_text("5", "#paid-payments")

    # The country filter survives navigation to another dashboard.
    browser.open("/demographic/")
    browser.wait_for_element_visible("#country-filter option[value='kenya']")
    assert browser.get_value("#country-filter") == "kenya"

    # The period preset is persisted too.
    browser.click('button.time-preset-btn[data-preset="this_month"]')
    browser.open("/completion/")
    browser.wait_for_element_visible('button.time-preset-btn[data-preset="this_month"].active-preset')


def test_financial_dashboard_loads(browser, financial_aggregates):
    browser.login_as_user()
    browser.open("/dashboard/")
    browser.wait_for_element_visible("#time-filter-container")
    browser.wait_for_element_visible("#time-focus-chart canvas")
    browser.wait_for_element_visible("#sector-chart canvas")
    browser.wait_for_element_visible("#country-chart canvas")
    browser.wait_for_element_visible("#outstanding-country-chart canvas")
    browser.wait_for_element_visible("#total-amount-paid")
    browser.wait_for_element_visible("#paid-payments")
    browser.wait_for_element_visible("#outstanding-payments")
    browser.wait_for_element_visible("#outstanding-payment-records")
    browser.wait_for_element_visible("#delivery-chart canvas")
    browser.wait_for_element_visible("#region-chart canvas")
    browser.wait_for_element_visible("#program-chart canvas")
    browser.wait_for_element_visible("#fsp-chart canvas")

    browser.assert_text("Cash disbursed by sector", "#sector-title")
    browser.assert_text("Cash disbursed by delivery type", "#delivery-title")
    browser.assert_text("Cash disbursed by region", "#region-title")
    browser.assert_text("Cash disbursed (paid) by country", "#country-title")
    browser.assert_text("Cash disbursed by programme", "#program-title")
    browser.assert_text("Cash disbursed by financial service provider (FSP)", "#fsp-title")

    browser.wait_for_element_visible('[data-chart-info="financial.timeline"]')
    browser.wait_for_element_visible('[data-chart-info="financial.program"]')
    browser.click('[data-chart-info="financial.program"] [data-chart-info-toggle]')
    browser.wait_for_text_visible("top 10 programmes")

    # Month axes show a short year (Nov 25), while tooltips keep the full date.
    axis_label = browser.execute_script(
        "const o = echarts.getInstanceByDom(document.getElementById('time-focus-chart')).getOption();"
        "return o.xAxis[0].axisLabel.formatter(new Date(2025, 10, 1).getTime());"
    )
    assert axis_label == "Nov 25"

    # The header shows the latest aggregate date once the data is loaded.
    assert browser.get_text("#data-as-of") != "—"

    # Assert current year totals (default "This Year" preset)
    browser.assert_text("25", "#paid-payments")
    browser.assert_text("0", "#outstanding-payment-records")

    # Apply a custom period covering the previous year
    prev_year = datetime.datetime.now().year - 1
    _apply_custom_range(browser, f"{prev_year}-01-01", f"{prev_year}-12-31")

    # Wait and assert updated previous year totals
    browser.wait_for_text_visible("50", "#paid-payments")


def test_demographic_dashboard_loads(browser, demographic_aggregates, financial_aggregates):
    browser.login_as_user()
    browser.open("/demographic/")
    browser.wait_for_element_visible("#time-filter-container")
    browser.wait_for_element_visible("#total-individuals")
    browser.wait_for_element_visible("#total-children")
    browser.wait_for_element_visible("#total-households")
    browser.wait_for_element_visible("#total-pwd")
    browser.wait_for_element_visible("#sector-children-chart canvas")
    browser.wait_for_element_visible("#country-pwd-chart canvas")
    browser.wait_for_element_visible("#region-share-chart canvas")
    browser.wait_for_element_visible("#time-focus-chart canvas")
    browser.wait_for_element_visible("#age-gender-chart canvas")

    browser.assert_text("Children reached", "#card-children h3")
    browser.assert_text("Persons with disabilities reached", "#card-pwd h3")
    browser.assert_text("Region share of reached population", "#region-share-title")

    region_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('region-share-chart')).getOption();"
    )
    assert len(region_option["series"][0]["data"]) == 5

    country_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('country-pwd-chart')).getOption();"
    )
    assert country_option["series"][0]["type"] == "bar"
    assert len(country_option["series"][0]["data"]) == 5

    age_gender_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('age-gender-chart')).getOption();"
    )
    assert age_gender_option["xAxis"][0]["data"] == ["0-5", "6-11", "12-17", "18-59", "60+"]
    assert len(age_gender_option["series"]) == 2
    assert sum(age_gender_option["series"][0]["data"]) == 125
    assert sum(age_gender_option["series"][1]["data"]) == 115

    browser.wait_for_element_visible('[data-chart-info="demographic.timeline"]')
    browser.wait_for_element_visible('[data-chart-info="demographic.country"]')
    browser.wait_for_text_visible("Method and caveats")
    browser.click("//summary[contains(., 'Method and caveats')]")
    browser.wait_for_text_visible("Qualifying payments must belong to accepted, finished or closed payment plans")

    # Assert current year totals
    browser.assert_text("1,000", "#total-individuals")
    browser.assert_text("500", "#total-children")
    browser.assert_text("750", "#total-households")
    browser.assert_text("50", "#total-pwd")

    # Apply a custom period covering the previous year
    prev_year = datetime.datetime.now().year - 1
    _apply_custom_range(browser, f"{prev_year}-01-01", f"{prev_year}-12-31")

    # Wait and assert updated previous year totals
    browser.wait_for_text_visible("2,000", "#total-individuals")
    browser.wait_for_text_visible("1,000", "#total-children")
    browser.wait_for_text_visible("1,500", "#total-households")
    browser.wait_for_text_visible("100", "#total-pwd")


def test_demographic_country_chart_uses_top_ten_and_other(browser, db):
    year = datetime.datetime.now().year
    for i in range(12):
        DemographicAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="monthly",
            country_slug=f"country-{i}",
            dimension_type="sector",
            dimension_value=f"Sector {i}",
            total_beneficiaries=100 + i,
            total_children=50,
            total_pwd=5,
            total_households=80,
        )

    browser.login_as_user()
    browser.open("/demographic/")
    browser.wait_for_element_visible("#country-pwd-chart canvas")
    country_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('country-pwd-chart')).getOption();"
    )
    names = country_option["yAxis"][0]["data"]
    assert len(names) == 11, names
    assert names[-1] == "Other", names
    assert country_option["series"][0]["data"][-1]["isOther"] is True
    assert country_option["series"][0]["data"][-1]["value"] == 201


def test_completion_dashboard_loads(browser, completion_aggregates, financial_aggregates):
    browser.login_as_user()
    browser.open("/completion/")
    browser.wait_for_element_visible("#time-filter-container")
    browser.wait_for_element_visible("#total-reconciled")
    browser.wait_for_element_visible("#total-opened")
    browser.wait_for_element_visible("#time-focus-chart canvas")
    browser.wait_for_element_visible("#status-country-chart canvas")
    browser.wait_for_element_visible("#completion-gauge canvas")

    browser.assert_text("Pending Reconciliation", "#opened-card-title")
    browser.assert_text("Payment reconciliation dashboard", "h1")

    browser.wait_for_element_visible('[data-chart-info="completion.timeline"]')
    browser.wait_for_element_visible('[data-chart-info="completion.rates"]')

    # Country chart: absolute default, 100% share toggle flips the axis to percentages.
    browser.assert_element_not_visible("#verification-card")
    browser.click("#country-view-share")
    share_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('status-country-chart')).getOption();"
    )
    assert share_option["xAxis"][0]["max"] == 100
    assert share_option["series"][0].get("stack") == "total"
    browser.click("#country-view-absolute")
    absolute_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('status-country-chart')).getOption();"
    )
    assert absolute_option["series"][0].get("stack") == "total"
    assert absolute_option["yAxis"][0]["type"] == "category"

    # Assert current year totals
    browser.assert_text("15 (100.0% out of 15 total)", "#total-reconciled")
    # Apply a custom period covering the previous year
    prev_year = datetime.datetime.now().year - 1
    _apply_custom_range(browser, f"{prev_year}-01-01", f"{prev_year}-12-31")

    # Wait and assert updated previous year totals
    browser.wait_for_text_visible("30 (100.0% out of 30 total)", "#total-reconciled")


def test_grievance_dashboard_loads(browser, grievance_aggregates, grievance_status_aggregates, financial_aggregates):
    browser.login_as_user()
    browser.open("/grievance/")
    browser.wait_for_element_visible("#total-tickets")
    browser.wait_for_element_visible("#time-filter-container")
    browser.wait_for_text_visible("Tickets by status")
    browser.wait_for_text_visible("Tickets by priority")
    browser.wait_for_text_visible("Tickets by category")
    browser.wait_for_text_visible("Tickets by subcategory")
    browser.wait_for_text_visible("Tickets by status and country")
    browser.wait_for_element_visible('[data-chart-info="grievance.timeline"]')
    browser.wait_for_element_visible('[data-chart-info="grievance.subcategory"]')
    browser.wait_for_element_visible("#grievance-status-chart canvas")
    browser.wait_for_element_visible("#grievance-priority-chart canvas")
    browser.wait_for_element_visible("#grievance-category-chart canvas")
    browser.wait_for_element_visible("#grievance-issue-type-chart canvas")
    browser.wait_for_element_visible("#grievance-country-chart canvas")
    browser.wait_for_element_visible("#time-focus-chart canvas")
    browser.wait_for_element_visible('.grievance-show-all[data-chart="category"]')
    browser.wait_for_element_visible('.grievance-show-all[data-chart="issue-type"]')
    browser.wait_for_element_visible("#status-count-new")
    browser.wait_for_element_visible("#status-count-closed")

    # Key-status figures reconcile with the status doughnut (fixture: 5 CLOSED +
    # 5 RESOLVED in the current year).
    browser.wait_for_text_visible("10 (20.0%)", "#status-count-closed")
    browser.wait_for_text_visible("Open & Active covers")
    browser.wait_for_text_visible("Priority is an optional field")

    # Category and subcategory bars show count and share, not only the count.
    for chart_id in ("grievance-category-chart", "grievance-issue-type-chart"):
        label = browser.execute_script(
            f"const o = echarts.getInstanceByDom(document.getElementById('{chart_id}')).getOption();"
            "return o.series[0].label.formatter({value: 10});"
        )
        assert re.search(r"\(\d+\.\d%\)", label), label

    country_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('grievance-country-chart')).getOption();"
    )
    assert country_option["yAxis"][0]["type"] == "category"
    assert country_option["series"][0].get("stack") == "total"
    assert country_option["series"][1].get("stack") == "total"
    country_label = browser.execute_script(
        "const o = echarts.getInstanceByDom(document.getElementById('grievance-country-chart')).getOption();"
        "return o.series[1].label.formatter({data: {total: 10, share: 20}});"
    )
    assert "20.0%" in country_label

    # Assert current year totals
    browser.assert_text("50", "#total-tickets")

    # Apply a custom period covering the previous year
    prev_year = datetime.datetime.now().year - 1
    _apply_custom_range(browser, f"{prev_year}-01-01", f"{prev_year}-12-31")

    # Wait and assert updated previous year totals
    browser.wait_for_text_visible("100", "#total-tickets")


def test_grievance_country_chart_uses_top_ten_and_other(browser, db):
    year = datetime.datetime.now().year
    for i in range(15):
        country = f"country-{i}"
        GrievanceAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="daily",
            country_slug=country,
            dimension_type="status",
            dimension_value="NEW",
            ticket_count=5,
        )
        GrievanceAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="daily",
            country_slug=country,
            dimension_type="status",
            dimension_value="CLOSED",
            ticket_count=5,
        )
        GrievanceAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="daily",
            country_slug=country,
            dimension_type="category",
            dimension_value="Data Change",
            ticket_count=10,
        )

    browser.login_as_user()
    browser.open("/grievance/")
    browser.wait_for_element_visible("#grievance-country-chart canvas")
    country_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('grievance-country-chart')).getOption();"
    )
    names = country_option["yAxis"][0]["data"]
    assert len(names) == 11, names
    assert names[-1] == "Other", names
    assert country_option["series"][0]["data"][-1]["isOther"] is True
    assert country_option["series"][0]["data"][-1]["value"] == 25
    assert country_option["series"][1]["data"][-1]["value"] == 25


def test_financial_dashboard_cohort_toggle_and_pipeline(browser, financial_aggregates, social_worker_aggregates):
    browser.login_as_user()
    browser.open("/dashboard/")
    browser.wait_for_element_visible("#time-filter-container")
    browser.wait_for_element_visible("#paid-payments")
    browser.wait_for_element_visible("#pipeline-delivered")

    # All cohorts: standard (25) plus social-worker (14) paid status rows
    browser.wait_for_text_visible("39", "#paid-payments")

    # Social-worker cohort narrows the totals (and the pipeline funnel follows it)
    browser.click('.cohort-tab[data-cohort="SOCIAL"]')
    browser.wait_for_text_visible("14", "#paid-payments")

    # Back to all cohorts
    browser.click('.cohort-tab[data-cohort="ALL"]')
    browser.wait_for_text_visible("39", "#paid-payments")


def test_demographic_dashboard_cohort_toggle(browser, demographic_aggregates, financial_aggregates):
    browser.login_as_user()
    browser.open("/demographic/")
    browser.wait_for_element_visible("#time-filter-container")
    browser.wait_for_element_visible("#total-individuals")

    # Social-worker programmes do not collect household-level demographics
    browser.click('.cohort-tab[data-cohort="SOCIAL"]')
    browser.assert_element_not_visible("#card-households")
    browser.assert_element_not_visible("#card-children")
    browser.assert_element_not_visible("#card-pwd")
    browser.assert_text("Workers", "#btn-individuals")
    browser.assert_text("Workers reached", "#individuals-card-title")

    browser.click('.cohort-tab[data-cohort="ALL"]')
    browser.assert_element_visible("#card-households")
    browser.assert_element_visible("#card-children")
    browser.assert_element_visible("#card-pwd")
    browser.assert_text("Individuals", "#btn-individuals")
    browser.assert_text("Individuals reached", "#individuals-card-title")


def test_completion_rates_chart_loads(browser, completion_aggregates, financial_aggregates):
    year = datetime.datetime.now().year
    # Delivery-status rows so the chart has both feeds for the same countries.
    for i, country in enumerate(["kenya", "somalia", "nigeria", "ukraine", "bangladesh"]):
        for status, count in [("DISTRIBUTION SUCCESSFUL", 80 + i), ("PENDING", 20 - i)]:
            FinancialAggregateFactory(
                date=datetime.date(year, 1, 10 + i),
                time_grain="daily",
                country_slug=country,
                dimension_type="status",
                dimension_value=status,
                total_usd=1000 * count if status == "DISTRIBUTION SUCCESSFUL" else 0,
                entitlement_usd=1000 * count,
                payment_count=count,
            )

    browser.login_as_user()
    browser.open("/completion/")
    browser.wait_for_element_visible("#time-filter-container")
    browser.wait_for_element_visible("#time-focus-chart canvas")
    browser.wait_for_element_visible("#completion-rates-chart canvas")

    rates_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('completion-rates-chart')).getOption();"
    )
    assert [s["type"] for s in rates_option["series"]] == ["bar", "bar"]
    assert rates_option["xAxis"][0]["max"] == 100


def test_completion_country_charts_use_top_ten_and_other(browser, db):
    year = datetime.datetime.now().year
    countries = [f"country-{i}" for i in range(15)]
    for i, country in enumerate(countries):
        CompletionAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="daily",
            country_slug=country,
            dimension_type="status",
            dimension_value="RECONCILED",
            payment_count=10,
            total_usd=1000,
        )
        FinancialAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="daily",
            country_slug=country,
            dimension_type="status",
            dimension_value="DISTRIBUTION SUCCESSFUL",
            payment_count=10,
            total_usd=1000,
        )

    browser.login_as_user()
    browser.open("/completion/")
    browser.wait_for_element_visible("#status-country-chart canvas")
    browser.wait_for_element_visible("#completion-rates-chart canvas")

    status_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('status-country-chart')).getOption();"
    )
    status_names = status_option["yAxis"][0]["data"]
    assert len(status_names) == 11, status_names
    assert status_names[-1] == "Other", status_names
    assert status_option["series"][0]["data"][-1]["isOther"] is True
    assert status_option["series"][0]["data"][-1]["value"] == 50

    rates_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('completion-rates-chart')).getOption();"
    )
    rates_names = rates_option["yAxis"][0]["data"]
    assert len(rates_names) == 11, rates_names
    assert rates_names[0] == "Other", rates_names
    assert rates_option["series"][0]["data"][0] == 100.0
    assert rates_option["series"][1]["data"][0] == 100.0


def test_completion_verification_panel(browser, completion_aggregates, financial_aggregates):
    year = datetime.datetime.now().year
    for i, (value, count) in enumerate([("SELECTED", 100), ("VERIFIED", 92), ("PENDING", 5), ("DISCREPANCIES", 3)]):
        CompletionAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="daily",
            country_slug="kenya",
            dimension_type="verification",
            dimension_value=value,
            payment_count=count,
            total_usd=count * 100,
        )

    browser.login_as_user()
    browser.open("/completion/")
    browser.wait_for_element_visible("#verification-card")
    browser.assert_text("100", "#verification-selected")
    browser.assert_text("92", "#verification-verified")
    browser.assert_text("5", "#verification-pending")
    browser.assert_text("3", "#verification-discrepancies")
    browser.assert_text("92.0%", "#verification-rate")


def test_program_and_country_charts_use_top_ten_and_other(browser, db):
    """Programmes and countries use top 10 + Other."""
    year = datetime.datetime.now().year
    for i in range(12):
        FinancialAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="daily",
            country_slug=f"country-{i}",
            dimension_type="sector",
            dimension_value=f"Sector {i}",
            total_usd=1000 + i,
            payment_count=1,
        )
        FinancialAggregateFactory(
            date=datetime.date(year, 1, i + 1),
            time_grain="daily",
            country_slug=f"country-{i}",
            dimension_type="program",
            dimension_value=f"Programme {i}",
            total_usd=1000 + i,
            payment_count=1,
        )

    browser.login_as_user()
    browser.open("/dashboard/")
    browser.wait_for_element_visible("#time-filter-container")
    browser.wait_for_element_visible("#paid-payments")
    browser.wait_for_element_visible("#program-chart canvas")
    browser.wait_for_element_visible("#country-chart canvas")

    program_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('program-chart')).getOption();"
    )
    program_names = [item["name"] for item in program_option["series"][0]["data"]]
    assert len(program_names) == 11, program_names
    assert "Other" in program_names, program_names

    country_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('country-chart')).getOption();"
    )
    country_names = [item["name"] for item in country_option["series"][0]["data"]]
    assert len(country_names) == 11, country_names
    assert country_names[-1] == "Other", country_names
    assert country_option["series"][0]["data"][-1]["isOther"] is True

    # Expanding a chart replaces the Other bucket with every underlying category.
    browser.click('.show-all-toggle[data-chart="program"]')
    browser.wait_for_text_visible("Show top 10", '.show-all-toggle[data-chart="program"]')
    program_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('program-chart')).getOption();"
    )
    program_names = [item["name"] for item in program_option["series"][0]["data"]]
    assert len(program_names) == 12, program_names
    assert "Other" not in program_names, program_names

    browser.click('.show-all-toggle[data-chart="program"]')
    browser.wait_for_text_visible("Show all", '.show-all-toggle[data-chart="program"]')
    program_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('program-chart')).getOption();"
    )
    assert len(program_option["series"][0]["data"]) == 11


def test_risk_filters_are_searchable(browser, risk_aggregates):
    browser.login_as_user()
    browser.open("/risk/")
    browser.wait_for_element_visible("#time-filter-container")
    browser.wait_for_text_visible("4", "#total-issues")

    # Programme combobox: search, then select the match
    browser.click("#program-filter-input")
    browser.type("#program-filter-input", "Child")
    browser.wait_for_element_visible('#program-filter-list [role="option"]')
    browser.assert_text("Child Protection - THABAT", '#program-filter-list [role="option"]')
    browser.click('#program-filter-list [role="option"]')
    assert browser.get_value("#program-filter-input") == "Child Protection - THABAT"
    browser.wait_for_text_visible("2", "#total-issues")

    # Country combobox: search, then select the match
    browser.click("#country-filter-input")
    browser.type("#country-filter-input", "Kenya")
    browser.wait_for_element_visible('#country-filter-list [role="option"]')
    browser.click('#country-filter-list [role="option"]')
    assert browser.get_value("#country-filter-input") == "Kenya"
    browser.wait_for_text_visible("1", "#total-issues")

    # Clearing the programme leaves the country filter active
    browser.click("#program-filter-clear")
    browser.wait_for_text_visible("2", "#total-issues")
    assert browser.get_value("#program-filter-input") == ""


def test_risk_table_uses_the_filtered_country(browser, risk_shared_code):
    """The table must not keep another country's programme/severity/percentage."""
    browser.login_as_user()
    browser.open("/risk/")
    browser.wait_for_element_visible("#time-filter-container")
    browser.wait_for_text_visible("1", "#total-issues")

    browser.click("#country-filter-input")
    browser.type("#country-filter-input", "Somalia")
    browser.wait_for_element_visible('#country-filter-list [role="option"]')
    browser.click('#country-filter-list [role="option"]')
    browser.wait_for_text_visible("1", "#total-issues")

    table = browser.get_text("#risk-top-table")
    assert "Somalia" in table
    assert "Somalia Programme" in table
    assert "Warning" in table
    assert "10.0%" in table

    assert "Kenya Programme" not in table
    assert "Critical" not in table
    assert "80%" not in table


def test_risk_amount_and_register_id_are_visible(browser, db):
    year = datetime.datetime.now().year
    RiskAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="daily",
        country_slug="kenya",
        dimension_type="risk_code",
        dimension_value="UNRECONCILED_PAYMENTS_30D",
        risk_code="UNRECONCILED_PAYMENTS_30D",
        register_risk_id="R10",
        risk_name="Unreconciled >30 Days",
        module="Payment Reconciliation",
        program_name="Programme X",
        category="fiduciary",
        issue_count=3,
        amount_usd=5000,
        numerator=5000,
        denominator=40000,
        percentage=12.5,
        caution_threshold=0,
        warning_threshold=2,
        critical_threshold=10,
        severity_mode="amount",
        action="Escalate to the FSP and reconciliation team.",
        unit_label="plans",
        severity="critical",
        trend="neutral",
        threshold_info="Caution >0–2%; Warning >2–10%; Critical >10%",
    )

    browser.login_as_user()
    browser.open("/risk/")
    browser.wait_for_element_visible("#risk-top-table")
    assert browser.get_attribute(".time-preset-btn.active-preset", "data-preset") == "last_12_months"

    table = browser.get_text("#risk-top-table")
    assert "R10" in table
    assert "12.5%" in table
    assert "$5,000" in table
    assert "$40,000" in table
    assert "Escalate to the FSP" in table

    cards = browser.get_text("#operational-modules-container")
    assert "R10" in cards
    assert "$5,000" in cards
    assert "12.5%" in cards


def test_risk_table_recalculates_weighted_percentage(browser, db):
    year = datetime.datetime.now().year
    for month, issues, percentage in ((1, 1, 10), (2, 9, 90)):
        RiskAggregateFactory(
            date=datetime.date(year, month, 1),
            country_slug="kenya",
            dimension_type="risk_code",
            dimension_value="WEIGHTED_RISK",
            risk_code="WEIGHTED_RISK",
            register_risk_id="R97",
            risk_name="Weighted Risk",
            module="Payment Operations",
            program_name="Programme X",
            category="fiduciary",
            issue_count=issues,
            numerator=issues,
            denominator=10,
            percentage=percentage,
            caution_threshold=0,
            warning_threshold=5,
            critical_threshold=15,
            severity_mode="percentage",
            unit_label="plans",
            severity="critical",
            trend="neutral",
            threshold_info="Caution >0–5%; Warning >5–15%; Critical >15%",
        )

    browser.login_as_user()
    browser.open("/risk/")
    browser.wait_for_element_visible("#risk-top-table")
    table = browser.get_text("#risk-top-table")
    assert "50.0%" in table
    assert "10" in table
    assert "20" in table


def test_risk_page_separates_normal_and_no_data(browser, db):
    year = datetime.datetime.now().year
    RiskDefinitionFactory(
        risk_code="NORMAL_RISK",
        register_risk_id="R98",
        name="Normal Risk",
        module="Payment Operations",
        category="fiduciary",
        entity="plans",
        threshold="Caution >0–2%; Warning >2–5%; Critical >5%",
        action="No action needed.",
    )
    RiskDefinitionFactory(
        risk_code="NO_DATA_RISK",
        register_risk_id="R99",
        name="No Data Risk",
        module="Payment Operations",
        category="fiduciary",
        entity="plans",
        threshold="Caution >0–2%; Warning >2–5%; Critical >5%",
        action="Check the source data.",
    )
    RiskAggregateFactory(
        date=datetime.date(year, 1, 1),
        country_slug="kenya",
        dimension_type="risk_code",
        dimension_value="NORMAL_RISK",
        risk_code="NORMAL_RISK",
        register_risk_id="R98",
        risk_name="Normal Risk",
        module="Payment Operations",
        program_name="Programme X",
        category="fiduciary",
        issue_count=0,
        numerator=0,
        denominator=10,
        percentage=0,
        caution_threshold=0,
        warning_threshold=2,
        critical_threshold=5,
        severity_mode="percentage",
        unit_label="plans",
        severity="normal",
        trend="neutral",
        threshold_info="Caution >0–2%; Warning >2–5%; Critical >5%",
        action="No action needed.",
    )

    browser.login_as_user()
    browser.open("/risk/")
    browser.wait_for_element_visible("#rag-distribution-legend")
    legend = browser.get_text("#rag-distribution-legend")
    assert "Normal" in legend
    assert "No data" in legend
    assert "50%" in legend
    browser.assert_text("0", "#total-issues")


def test_grievance_resolution_and_source_filter(browser, grievance_aggregates, grievance_status_aggregates):
    year = datetime.datetime.now().year
    GrievanceAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="daily",
        country_slug="country-test",
        dimension_type="resolution",
        dimension_value="1",
        ticket_count=10,
        avg_resolution_days=3.5,
        ticket_source="GRIEVANCE",
    )
    GrievanceAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="daily",
        country_slug="country-test",
        dimension_type="category",
        dimension_value="9",
        ticket_count=100,
        ticket_source="SYSTEM_FLAG",
    )
    GrievanceAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="daily",
        country_slug="country-test",
        dimension_type="status",
        dimension_value="OPEN",
        ticket_count=100,
        ticket_source="SYSTEM_FLAG",
    )

    browser.login_as_user()
    browser.open("/grievance/")
    browser.wait_for_element_visible("#time-filter-container")
    browser.wait_for_element_visible("#resolution-card")
    browser.assert_element_not_visible("#status-card")
    browser.assert_text("50", "#total-tickets")

    option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('grievance-resolution-chart')).getOption();"
    )
    assert option["series"][0]["type"] == "bar"

    browser.click("#source-all")
    browser.wait_for_text_visible("150", "#total-tickets")


def test_landing_sector_and_mechanism_chart_clicks(browser, financial_aggregates, demographic_aggregates):
    year = datetime.datetime.now().year
    browser.set_window_size(1600, 1400)
    browser.login_as_user()
    browser.open(f"/?year={year}")
    browser.wait_for_element_visible("#sector-chart canvas")
    browser.wait_for_element_visible("#mechanism-chart canvas")
    browser.sleep(1)
    browser.execute_script(
        "document.querySelectorAll('[id^=dj]').forEach(e=>e.style.setProperty('display','none','important'));"
    )
    browser.assert_text("$50K", "#kpi-cash")
    browser.assert_text("25", "#kpi-payments")
    browser.assert_text("500", "#kpi-children")

    def click_pie_slice(selector, dimension):
        size = browser.execute_script(
            f"const r=document.querySelector('{selector}').getBoundingClientRect();"
            "return {width:r.width, height:r.height};"
        )
        radius = min(size["width"], size["height"]) * 0.275
        for degrees in range(0, 360, 30):
            angle = math.radians(degrees)
            browser.click_with_offset(
                selector,
                radius * math.cos(angle),
                radius * math.sin(angle) - size["height"] * 0.06,
                center=True,
            )
            browser.sleep(0.25)
            if browser.execute_script(f"return !!document.querySelector('[data-remove-dimension=\"{dimension}\"]');"):
                return
        raise AssertionError(f"Could not hit a {dimension} pie slice")

    click_pie_slice("#sector-chart canvas", "sector")
    browser.wait_for_element_visible("[data-remove-dimension='sector']")
    browser.assert_text("$10K", "#kpi-cash")
    browser.assert_text("5", "#kpi-payments")
    browser.assert_text("0", "#kpi-children")
    browser.assert_text("Sector: Health", "#country-chips")
    assert "sector=Health-" in browser.get_current_url()

    click_pie_slice("#mechanism-chart canvas", "mechanism")
    browser.wait_for_element_visible("[data-remove-dimension='mechanism']")
    browser.assert_text("$5K", "#kpi-cash")
    browser.assert_text("2", "#kpi-payments")
    browser.assert_text("$2.5K", "#kpi-average-transfer")
    browser.assert_text("500", "#kpi-children")
    browser.assert_text("Delivery mechanism: Delivery", "#country-chips")
    assert "mechanism=Delivery-" in browser.get_current_url()
    assert "sector=" not in browser.get_current_url()

    browser.click("[data-remove-dimension='mechanism']")
    browser.assert_text("$50K", "#kpi-cash")
    browser.assert_text("25", "#kpi-payments")
    browser.assert_element_not_visible("#country-chips")
    assert "mechanism=" not in browser.get_current_url()


def test_landing_map_names_are_derived_from_data(browser):
    year = datetime.datetime.now().year
    FinancialAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="daily",
        country_slug="democratic-republic-of-congo",
        dimension_type="sector",
        dimension_value="HEALTH",
        total_usd=1000,
        payment_count=1,
    )
    DemographicAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="monthly",
        country_slug="democratic-republic-of-congo",
        dimension_type="sector",
        dimension_value="HEALTH",
        total_beneficiaries=10,
        total_children=5,
        total_households=3,
    )

    browser.login_as_user()
    browser.open(f"/?year={year}&country=democratic-republic-of-congo")
    browser.wait_for_element_visible("#world-map-chart canvas")
    browser.wait_for_text("1", "#kpi-payments")

    map_names = browser.execute_script(
        """
        const chart = echarts.getInstanceByDom(document.getElementById('world-map-chart'));
        return chart.getOption().series[0].data.map(item => item.name);
        """
    )
    assert "Dem. Rep. Congo" in map_names

    keys = browser.execute_script(
        """
        return {
            drc: [
                window.HopeChart.countryKey('democratic-republic-of-congo'),
                window.HopeChart.countryKey('Dem. Rep. Congo')
            ],
            southSudan: [
                window.HopeChart.countryKey('south-sudan'),
                window.HopeChart.countryKey('S. Sudan')
            ],
            centralAfricanRepublic: [
                window.HopeChart.countryKey('central-african-republic'),
                window.HopeChart.countryKey('Central African Rep.')
            ],
            palestine: [
                window.HopeChart.countryKey('palestine-state-of'),
                window.HopeChart.countryKey('Palestine')
            ],
            sudan: [
                window.HopeChart.countryKey('sudan-old'),
                window.HopeChart.countryKey('Sudan')
            ]
        };
        """
    )
    assert keys["drc"][0] == keys["drc"][1]
    assert keys["southSudan"][0] == keys["southSudan"][1]
    assert keys["centralAfricanRepublic"][0] == keys["centralAfricanRepublic"][1]
    assert keys["palestine"][0] == keys["palestine"][1]
    assert keys["sudan"][0] == keys["sudan"][1]


def test_landing_mobile_navigation_and_layout(browser, financial_aggregates, demographic_aggregates):
    browser.set_window_size(390, 844)
    browser.login_as_user()
    browser.open("/")
    browser.wait_for_element_visible("#world-map-chart canvas")
    browser.sleep(1)

    overflow = browser.execute_script("return document.documentElement.scrollWidth - window.innerWidth;")
    assert overflow <= 0

    browser.assert_element_visible("#public-mobile-menu summary")
    browser.click("#public-mobile-menu summary")
    browser.wait_for_element_visible("#public-mobile-menu a[href='#global-evidence']")
    browser.assert_element_visible("#public-mobile-menu a[href*='hope-hct/resources']")
    browser.assert_element_visible("#public-mobile-menu a[href*='contact-us']")
    browser.click("#public-mobile-menu summary")

    browser.click("#country-filter-button")
    browser.wait_for_element_visible("#country-filter-panel")
    panel = browser.execute_script(
        "return document.getElementById('country-filter-panel').getBoundingClientRect().toJSON();"
    )
    assert panel["left"] >= 0
    assert panel["right"] <= 390
    browser.execute_script("document.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape'}));")

    for selector in ("#map-zoom-home", "#map-zoom-in", "#map-zoom-out"):
        assert browser.get_attribute(selector, "aria-label")

    assert browser.execute_script("return !!document.getElementById('icon-baby');")
    assert browser.execute_script("return !!document.getElementById('icon-globe');")
    assert browser.execute_script("return document.querySelectorAll('svg use').length > 5;")

    for width, height in ((360, 800), (768, 1024), (1024, 768)):
        browser.set_window_size(width, height)
        browser.sleep(0.5)
        overflow = browser.execute_script("return document.documentElement.scrollWidth - window.innerWidth;")
        assert overflow <= 0, f"Horizontal overflow at {width}px: {overflow}px"


def test_landing_country_options_mark_missing_map_metric(browser, db):
    year = datetime.datetime.now().year
    FinancialAggregateFactory(
        date=datetime.date(year, 1, 1),
        country_slug="angola",
        dimension_type="sector",
        dimension_value="SOCIAL POLICY",
        program_type="SOCIAL",
        total_usd=1000,
        payment_count=10,
    )

    browser.login_as_user()
    browser.open("/")
    browser.wait_for_element_visible("#world-map-chart canvas")
    browser.wait_for_element_visible("#kpi-cash")
    browser.wait_for_element_visible("#country-filter-button")
    browser.click("#country-filter-button")
    browser.wait_for_element_visible("#country-options input[value='angola']")

    # Angola has cash data but no non-social-worker demographic data.
    assert "Angola (No data)" in browser.execute_script("return document.getElementById('country-options').textContent")

    browser.select_option_by_value("#map-metric", "cash")
    browser.sleep(0.5)
    assert "Angola (No data)" not in browser.execute_script(
        "return document.getElementById('country-options').textContent"
    )


def test_landing_separates_social_workers_and_adds_map_metric(browser):
    year = datetime.datetime.now().year
    DemographicAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="monthly",
        country_slug="kenya",
        dimension_type="sector",
        dimension_value="HEALTH",
        program_type="STANDARD",
        total_beneficiaries=100,
        total_children=20,
        total_households=25,
    )
    DemographicAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="monthly",
        country_slug="kenya",
        dimension_type="sector",
        dimension_value="HEALTH",
        program_type="SOCIAL",
        total_beneficiaries=40,
        total_children=0,
        total_households=0,
    )

    browser.login_as_user()
    browser.open(f"/?year={year}")
    browser.wait_for_element_visible("#trends-chart canvas")
    browser.sleep(1)

    browser.assert_text("100", "#kpi-individuals")
    browser.assert_text("40", "#kpi-social-workers")
    browser.assert_text("20", "#kpi-children")
    browser.assert_text("25", "#kpi-families")

    series_names = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('trends-chart')).getOption().series.map(s => s.name);"
    )
    assert "Social Workers" in series_names

    browser.select_option_by_value("#map-metric", "social_workers")
    browser.sleep(0.5)
    map_data = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('world-map-chart')).getOption().series[0].data;"
    )
    kenya = next(item for item in map_data if item["name"] == "Kenya")
    assert kenya["value"] == 40


def test_landing_merges_outreach_and_unknown_into_other(browser):
    year = datetime.datetime.now().year
    for value, total in (("CASH ON SITE", 100), ("OUTREACH PAYMENTS", 50), ("UNKNOWN", 25)):
        FinancialAggregateFactory(
            date=datetime.date(year, 1, 1),
            time_grain="daily",
            country_slug="kenya",
            dimension_type="delivery_type",
            dimension_value=value,
            total_usd=total,
            payment_count=1,
        )

    browser.login_as_user()
    browser.open(f"/?year={year}")
    browser.wait_for_element_visible("#mechanism-chart canvas")
    browser.sleep(1)

    chart_data = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('mechanism-chart')).getOption().series[0].data;"
    )
    cash_on_site = [item for item in chart_data if item["name"] == "Cash on Site"]
    other = [item for item in chart_data if item["name"] == "Other"]
    assert len(cash_on_site) == 1
    assert cash_on_site[0]["value"] == 150
    assert len(other) == 1
    assert other[0]["value"] == 25
    assert all("Outreach" not in item["name"] for item in chart_data)
    assert all("UNKNOWN" not in item["name"].upper() for item in chart_data)


def test_brand_header_and_mobile_sidebar(browser, financial_aggregates):
    browser.set_window_size(1600, 1000)
    browser.login_as_user()
    browser.open("/")
    browser.wait_for_element_visible("#landing-hero")
    browser.wait_for_element_visible('aside[aria-label="Sidebar"]')
    browser.assert_element_visible('aside[aria-label="Sidebar"] a[href="/dashboard/"]')
    browser.assert_element_visible('aside[aria-label="Sidebar"] a[href="/demographic/"]')

    landing = browser.execute_script(
        """
        const header = document.querySelector('header');
        const styles = getComputedStyle(header);
        const kpis = getComputedStyle(document.getElementById('landing-kpis'));
        return {
            background: styles.backgroundColor,
            color: styles.color,
            columns: kpis.gridTemplateColumns.split(' ').length,
            heroLogo: !!document.querySelector('#landing-hero img[alt="UNICEF"]')
        };
        """
    )
    assert landing["background"] == "rgb(0, 174, 239)"
    assert landing["color"] == "rgb(0, 0, 0)"
    assert landing["columns"] == 5
    assert landing["heroLogo"] is False

    browser.open("/dashboard/")
    browser.wait_for_element_visible("#time-filter-container")
    internal = browser.execute_script(
        """
        const header = document.querySelector('header');
        const styles = getComputedStyle(header);
        const active = document.querySelector('aside a[href="/dashboard/"]');
        const inactive = document.querySelector('aside a[href="/demographic/"]');
        const kpiLabel = document.querySelector('#total-amount-paid').previousElementSibling;
        return {
            background: styles.backgroundColor,
            color: styles.color,
            activeBackground: getComputedStyle(active).backgroundColor,
            activeColor: getComputedStyle(active).color,
            inactiveColor: getComputedStyle(inactive).color,
            kpiLabelSize: parseFloat(getComputedStyle(kpiLabel).fontSize),
            chartPalette: window.HopeChart.palette,
            bodyFont: getComputedStyle(document.body).fontFamily
        };
        """
    )
    assert internal["background"] == "rgb(0, 174, 239)"
    assert internal["color"] == "rgb(0, 0, 0)"
    assert internal["activeBackground"] == "rgb(0, 71, 187)"
    assert internal["activeColor"] == "rgb(255, 255, 255)"
    assert internal["inactiveColor"] == "rgb(0, 0, 0)"
    assert internal["kpiLabelSize"] >= 12
    assert "Noto Sans" in internal["bodyFont"]
    for color in ("#00AEEF", "#0047BB", "#004C45", "#FFB500", "#FF7100"):
        assert color in internal["chartPalette"]

    browser.set_window_size(390, 844)
    browser.sleep(0.5)
    sidebar_width = browser.execute_script(
        "return document.querySelector('aside[aria-label=\"Sidebar\"]').getBoundingClientRect().width;"
    )
    assert sidebar_width <= 60

    for path in ("/dashboard/", "/demographic/", "/completion/", "/grievance/", "/risk/"):
        browser.open(path)
        browser.wait_for_element_visible("main")
        browser.sleep(0.3)
        overflow = browser.execute_script("return document.documentElement.scrollWidth - window.innerWidth;")
        assert overflow <= 1, f"{path} overflows by {overflow}px"

    browser.set_window_size(1280, 900)
    browser.open("/")
    browser.wait_for_element_visible("#landing-hero")
    landing_tablet = browser.execute_script(
        "return {header: document.querySelector('header').scrollWidth, viewport: document.documentElement.clientWidth,"
        " page: document.documentElement.scrollWidth};"
    )
    assert landing_tablet["header"] <= landing_tablet["viewport"] + 1
    assert landing_tablet["page"] <= landing_tablet["viewport"] + 1

    browser.set_window_size(1024, 900)
    browser.open("/dashboard/")
    browser.wait_for_element_visible("main")
    tablet = browser.execute_script(
        "return {header: document.querySelector('header').scrollWidth, viewport: window.innerWidth};"
    )
    assert tablet["header"] <= tablet["viewport"] + 1


def test_sidebar_is_visible_on_secondary_pages(browser):
    browser.set_window_size(1600, 1000)
    browser.login_as_user()
    for path in ("/about/", "/contacts/"):
        browser.open(path)
        browser.wait_for_element_visible('aside[aria-label="Sidebar"]')
        browser.assert_element_visible('aside[aria-label="Sidebar"] a[href="/dashboard/"]')


def test_landing_mobile_header_language_and_localized_logo(browser):
    browser.set_window_size(360, 800)
    browser.login_as_user()
    browser.open("/")
    browser.wait_for_element_visible("#landing-hero")

    layout = browser.execute_script(
        """
        const header = document.querySelector('header');
        return {
            viewport: document.documentElement.clientWidth,
            page: document.documentElement.scrollWidth,
            header: header.scrollWidth,
            desktopLanguageVisible: getComputedStyle(
                document.querySelector('#public-language').closest('form')
            ).display !== 'none'
        };
        """
    )
    assert layout["page"] <= layout["viewport"] + 1
    assert layout["header"] <= layout["viewport"] + 1
    assert layout["desktopLanguageVisible"] is False

    browser.click("#public-mobile-menu summary")
    browser.wait_for_element_visible("#mobile-language", timeout=5)
    browser.select_option_by_value("#mobile-language", "fr")
    browser.wait_for_text("Explorer les données", timeout=10)

    assert "unicef-logo-white-fr.png" in browser.get_attribute("header img", "src")


def test_internal_mobile_sidebar_language_switcher(browser):
    browser.set_window_size(390, 844)
    browser.login_as_user()
    browser.open("/dashboard/")
    browser.wait_for_element_visible("#time-filter-container")

    browser.click('label[for="nav-toggle"]')
    browser.wait_for_element_visible("#sidebar-language", timeout=5)
    browser.select_option_by_value("#sidebar-language", "fr")
    browser.wait_for_text("Aperçu financier", timeout=10)

    assert "/fr/" in browser.get_current_url()


def test_financial_pipeline_maps_cards_and_methodology(browser, db):
    browser.set_window_size(1600, 1000)
    year = datetime.datetime.now().year
    FinancialAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="daily",
        country_slug="kenya",
        dimension_type="status",
        dimension_value="DISTRIBUTION SUCCESSFUL",
        total_usd=269_270_193,
        entitlement_usd=269_270_193,
        payment_count=1000,
    )
    FinancialAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="daily",
        country_slug="kenya",
        dimension_type="status",
        dimension_value="PENDING",
        total_usd=0,
        entitlement_usd=40_239_413,
        payment_count=75,
    )
    FinancialAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="daily",
        country_slug="kenya",
        dimension_type="status",
        dimension_value="READY TO PAY",
        total_usd=0,
        entitlement_usd=5_000_000,
        payment_count=25,
    )
    CompletionAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="daily",
        country_slug="kenya",
        dimension_type="status",
        dimension_value="RECONCILED",
        total_usd=800_000,
        payment_count=80,
    )
    CompletionAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="daily",
        country_slug="kenya",
        dimension_type="status",
        dimension_value="OPEN",
        total_usd=200_000,
        payment_count=20,
    )

    browser.login_as_user()
    browser.open("/dashboard/")
    browser.wait_for_element_visible("#pipeline-delivered")
    browser.wait_for_text("$269,270,193", "#total-amount-paid")
    browser.wait_for_text("1,000", "#paid-payments")
    browser.wait_for_text("$45,239,413", "#outstanding-payments")
    browser.wait_for_text("100", "#outstanding-payment-records")
    browser.wait_for_text("80.0%", "#pipeline-rate")

    # Paid pair and Outstanding pair sit in two outer container cards on one desktop row.
    kpi_groups = browser.execute_script(
        "const paid = document.querySelector('[data-kpi-group=\"paid\"]');"
        "const out = document.querySelector('[data-kpi-group=\"outstanding\"]');"
        "return {"
        "  paidHasAmount: Boolean(paid && paid.querySelector('#total-amount-paid')),"
        "  paidHasCount: Boolean(paid && paid.querySelector('#paid-payments')),"
        "  outHasAmount: Boolean(out && out.querySelector('#outstanding-payments')),"
        "  outHasCount: Boolean(out && out.querySelector('#outstanding-payment-records')),"
        "  sameRow: paid && out && Math.abs(paid.getBoundingClientRect().top - out.getBoundingClientRect().top) < 5,"
        "  sideBySide: paid && out && paid.getBoundingClientRect().right <= out.getBoundingClientRect().left + 1"
        "};"
    )
    assert all(kpi_groups.values()), kpi_groups

    browser.assert_text("$314,509,606", "#pipeline-total")
    browser.assert_text("$269,270,193", "#pipeline-delivered")
    browser.assert_text("85.6%", "#pipeline-delivered-pct")
    browser.assert_text("$45,239,413", "#pipeline-outstanding")
    browser.assert_text("14.4%", "#pipeline-outstanding-pct")
    browser.assert_text("$215,416,154", "#pipeline-reconciled")
    browser.assert_element_absent("#pipeline-other")
    browser.assert_element_absent("#pipeline-other-bar")
    browser.assert_element_absent("#pipeline-awaiting")
    browser.assert_element_absent("#pipeline-awaiting-bar")

    # Payments-count mode aligns 1:1 with Paid payments and Outstanding payment records.
    browser.click("#btn-payments")
    browser.wait_for_text("1,100", "#pipeline-total")
    browser.assert_text("1,000", "#pipeline-delivered")
    browser.assert_text("90.9%", "#pipeline-delivered-pct")
    browser.assert_text("100", "#pipeline-outstanding")
    browser.assert_text("9.1%", "#pipeline-outstanding-pct")
    browser.assert_text("800", "#pipeline-reconciled")
    browser.click("#btn-usd")
    browser.wait_for_text("$314,509,606", "#pipeline-total")

    browser.assert_element_absent("[data-methodology-toggle]")
    browser.assert_element_absent("[data-methodology-panel]")
    browser.click('[data-chart-info="financial.pipeline"] [data-chart-info-toggle]')
    browser.wait_for_element_visible("#chart-info-financialpipeline")
    panel = browser.get_text("#chart-info-financialpipeline")
    assert "Methodology:" in panel
    assert "Note:" in panel
    assert "Formula:" not in panel
    assert "Source:" not in panel
    assert "How to read:" not in panel
    geometry = browser.execute_script(
        "const panel = document.getElementById('chart-info-financialpipeline');"
        "const sidebar = document.querySelector('aside[aria-label=\"Sidebar\"]');"
        "return {panel: panel.getBoundingClientRect().left, sidebar: sidebar.getBoundingClientRect().right};"
    )
    assert geometry["panel"] >= geometry["sidebar"]


def test_completion_unsuccessful_delivery_and_rates(browser, db):
    """Programme Quality shows split unsuccessful delivery without double-counting partial payments."""
    year = datetime.datetime.now().year
    completion_rows = [
        ("RECONCILED", 10, 9500),
        ("OPEN", 4, 4000),
        ("PARTIAL REMAINDER", 0, 500),
        ("UNSUCCESSFUL", 2, 2000),
        ("NOT DELIVERED", 1, 1000),
    ]
    for status, count, amount in completion_rows:
        CompletionAggregateFactory(
            date=datetime.date(year, 1, 1),
            time_grain="daily",
            country_slug="kenya",
            dimension_type="status",
            dimension_value=status,
            payment_count=count,
            total_usd=amount,
        )
    # Financial rows include an active non-paid status ("READY TO PAY") merged into Outstanding.
    FinancialAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="daily",
        country_slug="kenya",
        dimension_type="status",
        dimension_value="DISTRIBUTION SUCCESSFUL",
        payment_count=8,
        total_usd=8000,
        entitlement_usd=8000,
    )
    FinancialAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="daily",
        country_slug="kenya",
        dimension_type="status",
        dimension_value="READY TO PAY",
        payment_count=2,
        total_usd=0,
        entitlement_usd=2000,
    )

    browser.login_as_user()
    browser.open("/completion/")
    browser.wait_for_element_visible("#total-unsuccessful-delivery")
    browser.wait_for_element_visible("#completion-rates-chart canvas")

    # Payments count mode: 10 reconciled, 4 pending, 3 unsuccessful (2 unsuccessful + 1 not delivered; partial=0).
    browser.wait_for_text("10 (58.8% out of 17 total)", "#total-reconciled")
    browser.assert_text("4 (23.5% out of 17 total)", "#total-opened")
    browser.assert_text("3 (17.6% out of 17 total)", "#total-unsuccessful-delivery")
    browser.assert_text("58.8%", "#completion-rate-text")
    breakdown = browser.get_text("#unsuccessful-delivery-breakdown")
    assert "Unsuccessful: 2" in breakdown
    assert "Not delivered: 1" in breakdown
    assert "Partial remainder" not in breakdown

    # Timeline and country charts include the third red unsuccessful delivery series.
    timeline_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('time-focus-chart')).getOption();"
    )
    assert len(timeline_option["series"]) == 3
    assert timeline_option["series"][2]["color"] == "#E2231A"

    country_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('status-country-chart')).getOption();"
    )
    assert len(country_option["series"]) == 3
    assert country_option["series"][2]["color"] == "#E2231A"

    # Reconciliation rate (series 0) includes unsuccessful delivery (10 / 17 = 58.8%),
    # and Delivery success rate (series 1) includes merged non-paid financial statuses (8 / 10 = 80.0%).
    rates_option = browser.execute_script(
        "return echarts.getInstanceByDom(document.getElementById('completion-rates-chart')).getOption();"
    )
    assert rates_option["series"][0]["data"][0] == pytest.approx(58.8235, rel=1e-3)
    assert rates_option["series"][1]["data"][0] == pytest.approx(80.0)

    # Amount (USD) mode includes the partial remainder ($500) in Unsuccessful delivery ($3,500 / $17,000 = 20.6%).
    browser.click("#btn-usd")
    browser.wait_for_text("$3,500.00 (20.6% out of $17,000.00 total)", "#total-unsuccessful-delivery")
    browser.assert_text("55.9%", "#completion-rate-text")
    usd_breakdown = browser.get_text("#unsuccessful-delivery-breakdown")
    assert "Partial remainder: $500.00" in usd_breakdown
    assert "Unsuccessful: $2,000.00" in usd_breakdown
    assert "Not delivered: $1,000.00" in usd_breakdown


def test_every_dashboard_has_chart_methodology_without_a_page_drawer(browser):
    browser.login_as_user()
    for path in ("/dashboard/", "/demographic/", "/completion/", "/grievance/", "/risk/"):
        browser.open(path)
        browser.wait_for_element_visible("main")
        browser.assert_element_absent("[data-methodology-toggle]")
        browser.assert_element_absent("[data-methodology-panel]")
        assert browser.execute_script("return document.querySelectorAll('[data-chart-info]').length;") > 0


def test_grievance_payee_type_tabs(browser):
    from hope_live.analysis.models import ProgramType

    year = datetime.datetime.now().year
    for cohort, count in [
        (ProgramType.STANDARD, 7),
        (ProgramType.SOCIAL, 3),
        (ProgramType.UNSPECIFIED, 2),
    ]:
        GrievanceAggregateFactory(
            date=datetime.date(year, 1, 1),
            time_grain="daily",
            country_slug="country-test",
            dimension_type="status",
            dimension_value="OPEN",
            ticket_count=count,
            program_type=cohort,
        )

    browser.login_as_user()
    browser.open("/grievance/")
    browser.wait_for_text("12", "#total-tickets")

    browser.click('.cohort-tab[data-cohort="SOCIAL"]')
    browser.wait_for_text("3", "#total-tickets")
    browser.click('.cohort-tab[data-cohort="UNSPECIFIED"]')
    browser.wait_for_text("2", "#total-tickets")
    browser.click('.cohort-tab[data-cohort="STANDARD"]')
    browser.wait_for_text("7", "#total-tickets")
    browser.click('.cohort-tab[data-cohort="ALL"]')
    browser.wait_for_text("12", "#total-tickets")


def test_completion_payee_type_tabs(browser):
    from hope_live.analysis.models import ProgramType

    year = datetime.datetime.now().year
    for cohort, count in [(ProgramType.STANDARD, 8), (ProgramType.SOCIAL, 2)]:
        CompletionAggregateFactory(
            date=datetime.date(year, 1, 1),
            time_grain="daily",
            country_slug="kenya",
            dimension_type="status",
            dimension_value="RECONCILED",
            payment_count=count,
            total_usd=1000 * count,
            program_type=cohort,
        )

    browser.login_as_user()
    browser.open("/completion/")
    browser.wait_for_text("10 (100.0% out of 10 total)", "#total-reconciled")

    browser.click('.cohort-tab[data-cohort="SOCIAL"]')
    browser.wait_for_text("2 (100.0% out of 2 total)", "#total-reconciled")
    browser.click('.cohort-tab[data-cohort="STANDARD"]')
    browser.wait_for_text("8 (100.0% out of 8 total)", "#total-reconciled")
    browser.click('.cohort-tab[data-cohort="ALL"]')
    browser.wait_for_text("10 (100.0% out of 10 total)", "#total-reconciled")


def test_landing_matches_financial_paid_totals_when_outstanding_exists(browser, db):
    """Landing Cash Delivered and Payments delivered match Financial Overview paid totals."""
    year = datetime.datetime.now().year
    # Sector row simulates legacy schema v4 where payment_count included outstanding rows (100 + 25).
    FinancialAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="daily",
        country_slug="kenya",
        dimension_type="sector",
        dimension_value="Health",
        total_usd=200_000,
        entitlement_usd=260_000,
        payment_count=125,
    )
    FinancialAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="daily",
        country_slug="kenya",
        dimension_type="status",
        dimension_value="DISTRIBUTION SUCCESSFUL",
        total_usd=200_000,
        entitlement_usd=200_000,
        payment_count=100,
    )
    FinancialAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="daily",
        country_slug="kenya",
        dimension_type="status",
        dimension_value="PENDING",
        total_usd=0,
        entitlement_usd=50_000,
        payment_count=20,
    )
    FinancialAggregateFactory(
        date=datetime.date(year, 1, 1),
        time_grain="daily",
        country_slug="kenya",
        dimension_type="status",
        dimension_value="SENT TO FSP",
        total_usd=0,
        entitlement_usd=10_000,
        payment_count=5,
    )

    browser.login_as_user()
    browser.open(f"/?year={year}&country=kenya")
    browser.wait_for_element_visible("#world-map-chart canvas")
    browser.wait_for_text("$200K", "#kpi-cash")
    browser.assert_text("$200K", "#glance-cash")
    browser.assert_text("100", "#kpi-payments")
    browser.assert_text("$2K", "#kpi-average-transfer")

    browser.open("/dashboard/")
    browser.wait_for_text("$200,000", "#total-amount-paid")
    browser.assert_text("100", "#paid-payments")
    browser.assert_text("$60,000", "#outstanding-payments")
    browser.assert_text("25", "#outstanding-payment-records")
