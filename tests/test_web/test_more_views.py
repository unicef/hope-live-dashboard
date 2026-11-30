import datetime as dt
import re

import pytest
import responses
from django.test import RequestFactory

from hope_live.analysis.models import (
    CompletionAggregate,
    DemographicAggregate,
    FinancialAggregate,
    ProgramType,
    TimeGrain,
)
from hope_live.web.views import AboutView, ContactView, IndexView, format_large_number


@pytest.mark.django_db
def test_simple_template_views(user_factory):
    user = user_factory()
    request = RequestFactory().get("/")
    request.user = user

    views_to_test = [
        ContactView,
        AboutView,
    ]

    for view_class in views_to_test:
        view = view_class.as_view()
        response = view(request)
        assert response.status_code == 200


@pytest.mark.django_db
def test_index_view(user_factory):
    user = user_factory()
    request = RequestFactory().get("/")
    request.user = user

    view = IndexView.as_view()
    response = view(request)

    assert response.status_code == 200


@pytest.mark.django_db
def test_index_view_social_workers_legacy_dimension_fallback(user_factory):
    """Before the feed emits `program_type` as a column, the cohort lived in its own dimension."""
    DemographicAggregate.objects.create(
        date="2022-01-01",
        time_grain=TimeGrain.MONTHLY,
        country_slug="south-sudan",
        dimension_type="program_type",
        dimension_value="SOCIAL",
        total_beneficiaries=8_284,
        total_households=8_284,
    )

    user = user_factory()
    request = RequestFactory().get("/")
    request.user = user

    view = IndexView()
    view.setup(request)
    context = view.get_context_data()

    assert context["total_social_workers"] == "8.3K"


@pytest.mark.django_db
def test_index_view_social_workers_defaults_to_zero(user_factory):
    user = user_factory()
    request = RequestFactory().get("/")
    request.user = user

    view = IndexView()
    view.setup(request)
    context = view.get_context_data()

    assert context["total_social_workers"] == "0"


def test_format_large_number():
    assert format_large_number(1_200_000_000) == "1.2B"
    assert format_large_number(1_000_000_000) == "1B"
    assert format_large_number(15_400_000) == "15.4M"
    assert format_large_number(15_000_000) == "15M"
    assert format_large_number(450_000) == "450K"
    assert format_large_number(450) == "450"
    assert format_large_number(0) == "0"


@pytest.mark.django_db
def test_index_view_dynamic_context(user_factory):
    # Setup test aggregates
    FinancialAggregate.objects.create(
        date="2026-05-15",
        time_grain=TimeGrain.DAILY,
        country_slug="kenya",
        dimension_type="sector",
        dimension_value="health",
        total_usd=1_500_000,
        payment_count=5,
    )
    FinancialAggregate.objects.create(
        date="2026-06-01",
        time_grain=TimeGrain.DAILY,
        country_slug="somalia",
        dimension_type="program",
        dimension_value="DCT-Somalia",
        total_usd=3_000_000,
        payment_count=10,
    )

    DemographicAggregate.objects.create(
        date="2026-05-20",
        time_grain=TimeGrain.DAILY,
        country_slug="kenya",
        dimension_type="sector",
        dimension_value="health",
        total_beneficiaries=50_000,
        total_children=35_000,
        total_pwd=5_000,
        total_households=10_000,
    )

    # Social-worker programme: one record represents one worker
    DemographicAggregate.objects.create(
        date="2026-05-20",
        time_grain=TimeGrain.DAILY,
        country_slug="kenya",
        dimension_type="sector",
        dimension_value="protection",
        total_beneficiaries=1_200,
        total_children=0,
        total_pwd=0,
        total_households=1_200,
        program_type=ProgramType.SOCIAL,
    )

    CompletionAggregate.objects.create(
        date="2026-05-20",
        time_grain=TimeGrain.DAILY,
        country_slug="kenya",
        dimension_type="status",
        dimension_value="RECONCILED",
        payment_count=80,
    )
    CompletionAggregate.objects.create(
        date="2026-05-20",
        time_grain=TimeGrain.DAILY,
        country_slug="kenya",
        dimension_type="status",
        dimension_value="OPEN",
        payment_count=20,
    )

    user = user_factory()
    request = RequestFactory().get("/")
    request.user = user

    view = IndexView()
    view.setup(request)
    context = view.get_context_data()

    # Assert correct calculations and formatting
    assert context["total_cash_disbursed"] == "1.5M"  # from sector filter
    assert context["total_individuals_reached"] == "50K"  # from sector filter
    assert context["total_children"] == "35K"
    assert context["total_households"] == "10K"
    # Social workers are reported separately and never counted as households
    assert context["total_social_workers"] == "1.2K"
    assert context["total_countries"] == 2  # kenya, somalia
    assert context["total_countries_glance"] == 2
    assert context["total_programs_glance"] == 1  # DCT-Somalia
    assert context["total_sources_glance"] == "HOPE Database"
    assert context["latest_data_str"] == "June 2026"
    assert context["latest_data_exact"] == "01 Jun 2026"
    assert context["reconciliation_rate"] == 80.0


@pytest.mark.django_db
def test_landing_page_shows_social_workers_kpi(client, user_factory):
    client.force_login(user_factory())
    response = client.get("/")

    assert response.status_code == 200
    content = response.content.decode("utf-8")
    assert "Social Workers Reached" in content
    assert "HOPE reach" not in content
    assert "Frontline workforce assisted" not in content
    assert "Reconciled Transactions" not in content
    assert "Verified Transactions" not in content


@pytest.mark.django_db
def test_landing_page_uses_unicef_brand_assets(client, user_factory):
    client.force_login(user_factory())
    response = client.get("/")

    assert response.status_code == 200
    content = response.content.decode("utf-8")
    assert "Disclaimer: All figures shown are indicative only and may vary due to rounding" in content
    assert "© UNICEF/UNI503920/Madina Qati Musadiq" in content
    assert "unicef-logo-white-en.png" in content
    assert "hero-unicef.jpg" in content
    assert "https://www.unicef.org/documents/policy-personal-data-protection" in content
    assert "© United Nations Children’s Fund (UNICEF)" in content


@pytest.mark.django_db
def test_landing_page_uses_only_local_assets(client, user_factory):
    client.force_login(user_factory())
    content = client.get("/").content.decode("utf-8")

    script_sources = re.findall(r'<script[^>]+src="([^"]+)"', content)
    stylesheet_sources = re.findall(r'<link[^>]+href="([^"]+)"', content)

    assert script_sources
    assert all(source.startswith("/") for source in script_sources), script_sources
    assert all(source.startswith("/") for source in stylesheet_sources), stylesheet_sources


@pytest.mark.django_db
def test_landing_reconciliation_rate_without_completion_data(client, user_factory):
    client.force_login(user_factory())
    response = client.get("/")

    assert response.status_code == 200
    assert response.context["reconciliation_rate"] is None
    assert "98.7" not in response.content.decode("utf-8")


@pytest.mark.django_db
def test_language_switch_views(client, user_factory):
    client.force_login(user_factory())
    response = client.get("/")
    assert response.status_code == 200

    response_es = client.get("/es/")
    assert response_es.status_code == 200

    response_fr = client.get("/fr/")
    assert response_fr.status_code == 200
    assert "Familles bénéficiaires" in response_fr.content.decode("utf-8")


@pytest.mark.parametrize(
    ("language", "logo", "expected"),
    [
        ("es", "unicef-logo-white-es.png", "Política social"),
        ("fr", "unicef-logo-white-fr.png", "Politique sociale"),
        ("ar", "unicef-logo-white-ar.png", "السياسات الاجتماعية"),
        ("ru", "unicef-logo-white-ru.png", "Социальная политика"),
        ("zh-hans", "unicef-logo-white-zh.png", "社会政策"),
    ],
)
@pytest.mark.django_db
def test_landing_localized_logo_and_brand_strings(client, user_factory, language, logo, expected):
    client.force_login(user_factory())
    response = client.get(f"/{language}/")

    assert response.status_code == 200
    content = response.content.decode("utf-8")
    assert logo in content
    assert expected in content
    assert f'lang="{language}"' in content


@pytest.mark.django_db
def test_set_language_post(client):
    from django.urls import reverse

    url = reverse("set_language")
    response = client.post(url, data={"language": "es", "next": "/"})
    assert response.status_code == 302
    assert response.url == "/es/"


@pytest.mark.django_db
@responses.activate
def test_fetch_hope_news():
    from django.core.cache import cache

    cache.delete("hope_news_updates_list")  # Ensure cache is empty

    from constance import config

    from hope_live.web.views import fetch_hope_news

    api_url = config.HOPE_COUNTRY_REPORT_API_URL
    query_id = getattr(config, "HOPE_NEWS_REPORT_QUERY_ID", 159)

    # Mock datasets endpoint
    responses.add(responses.GET, f"{api_url}queries/{query_id}/dataset", json=[{"id": 42}], status=200)
    # Mock dataset data endpoint
    responses.add(
        responses.GET,
        f"{api_url}queries/{query_id}/dataset/42/data/?page_size=50",
        json=[
            {
                "description": "**New features**\r\n\r\n1. Added bio details.",
                "version": "HOPE v2025.4.15.0",
                "active": True,
                "date": "2026-05-19",
            }
        ],
        status=200,
    )

    news = fetch_hope_news()
    assert len(news) == 1
    assert news[0]["version"] == "HOPE v2025.4.15.0"
    assert news[0]["snippet"] == "New features 1. Added bio details."

    # The cached list keeps every update; the limit only slices what callers show.
    assert news[0]["slug"] == "hope-v20254150"
    assert len(fetch_hope_news(limit=None)) == 1
    assert fetch_hope_news(limit=0) == []


def _fake_update() -> dict:
    return {
        "version": "HOPE v2025.4.15.0",
        "slug": "hope-v20254150",
        "date": dt.date(2026, 5, 19),
        "snippet": "New features 1. Added bio details.",
        "description": "New features and enhancements 1. Added bio details.",
    }


@pytest.mark.django_db
def test_update_detail_view_renders_the_full_release_note(client, user_factory, monkeypatch):
    client.force_login(user_factory())
    from hope_live.web import views

    monkeypatch.setattr(views, "fetch_hope_news", lambda limit=None: [_fake_update()])

    response = client.get("/updates/hope-v20254150/")
    content = response.content.decode()

    assert response.status_code == 200
    assert "HOPE v2025.4.15.0" in content
    assert "New features and enhancements 1. Added bio details." in content


@pytest.mark.django_db
def test_update_detail_view_returns_404_for_unknown_slug(client, user_factory, monkeypatch):
    client.force_login(user_factory())
    from hope_live.web import views

    monkeypatch.setattr(views, "fetch_hope_news", lambda limit=None: [_fake_update()])

    response = client.get("/updates/not-a-real-update/")

    assert response.status_code == 404


@pytest.mark.django_db
def test_landing_uses_paid_status_rows_and_full_completion_denominator(client, user_factory):
    """Landing totals match Financial Overview paid figures, excluding outstanding records."""
    client.force_login(user_factory())
    today = dt.date(2026, 3, 1)
    # Sector row carries combined paid + outstanding payment_count (schema v4 shape).
    FinancialAggregate.objects.create(
        date=today,
        time_grain=TimeGrain.DAILY,
        country_slug="kenya",
        dimension_type="sector",
        dimension_value="Health",
        total_usd=200_000,
        entitlement_usd=260_000,
        payment_count=125,
    )
    FinancialAggregate.objects.create(
        date=today,
        time_grain=TimeGrain.DAILY,
        country_slug="kenya",
        dimension_type="status",
        dimension_value="DISTRIBUTION SUCCESSFUL",
        total_usd=200_000,
        entitlement_usd=200_000,
        payment_count=100,
    )
    FinancialAggregate.objects.create(
        date=today,
        time_grain=TimeGrain.DAILY,
        country_slug="kenya",
        dimension_type="status",
        dimension_value="PENDING",
        total_usd=0,
        entitlement_usd=60_000,
        payment_count=25,
    )
    for status_val, count in [("RECONCILED", 10), ("OPEN", 4), ("UNSUCCESSFUL", 2), ("NOT DELIVERED", 1)]:
        CompletionAggregate.objects.create(
            date=today,
            time_grain=TimeGrain.DAILY,
            country_slug="kenya",
            dimension_type="status",
            dimension_value=status_val,
            payment_count=count,
            total_usd=count * 1000,
        )

    response = client.get("/")
    assert response.status_code == 200
    assert response.context["total_cash_disbursed"] == "200K"
    assert response.context["total_payments"] == "100"
    assert response.context["average_transfer"] == "2K"
    assert response.context["reconciliation_rate"] == 58.8
