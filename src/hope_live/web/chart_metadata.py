"""Definitions and calculation notes for dashboard charts.

The strings are rendered by ``includes/chart_info.html`` through the
``chart_info`` template tag. Keeping them here avoids duplicating the same
explanation in several templates and gives xgettext one place to extract from.
"""

from django.utils.translation import gettext_lazy as _

CHART_INFO = {
    # ------------------------------------------------------------------
    # Financial
    # ------------------------------------------------------------------
    "financial.timeline": {
        "definition": _("Cash disbursed or payments over time, using the selected metric and chart filters."),
        "source": _("HOPE payments — country report financial feed."),
        "method": _(
            "Payments are dated by delivery date, then entitlement date, then status date. "
            "Only payments in accepted, finished or closed payment plans are included; failed, "
            "removed and conflicted payments are excluded. USD uses delivered quantity only; "
            "entitlement is not used for paid amounts. Payments count counts payment records."
        ),
        "note": _(
            "The metric toggle switches between USD and payment count. The selected programme "
            "cohort and chart filters apply. Quantity (QTY) is retained for reconciliation and "
            "is not displayed as a separate metric on this page."
        ),
    },
    "financial.pipeline": {
        "definition": _("Delivered and outstanding payments plus a separate reconciliation estimate."),
        "source": _("HOPE payments and the completion reconciliation rate."),
        "method": _(
            "Total payment volume is Delivered plus Outstanding. "
            "Delivered uses delivered USD for Distribution Successful, Partially Distributed "
            "and Transaction Successful. Outstanding uses entitlement USD for all other "
            "non-failed statuses. Estimated reconciled is Delivered multiplied by the "
            "completion reconciliation rate."
        ),
        "note": _("Delivered and Outstanding match the headline cards; reconciliation is an estimate."),
    },
    "financial.sector": {
        "definition": _("Cash disbursed or payments by programme sector."),
        "source": _("HOPE payments — country report financial feed."),
        "method": _(
            "Payment rows are grouped by programme sector using the same date and status filters "
            "as the financial timeline. USD uses delivered quantity only; payments count counts payment records."
        ),
    },
    "financial.delivery": {
        "definition": _("Cash disbursed or payments by delivery mechanism."),
        "source": _("HOPE payments — country report financial feed."),
        "method": _(
            "Payment rows are grouped by the delivery mechanism name using the same date and "
            "status filters as the financial timeline. USD uses delivered quantity only."
        ),
    },
    "financial.region": {
        "definition": _("Cash disbursed or payments by UNICEF region."),
        "source": _("HOPE payments — country report financial feed."),
        "method": _(
            "Payment rows are grouped by the business area region name using the same date and "
            "status filters as the financial timeline. USD uses delivered quantity only."
        ),
        "note": _(
            "Bars are ordered by value and shaded from dark (highest) to light (lowest). Axis "
            "abbreviations are defined in the footnote below the chart; full region names appear "
            "in the tooltip."
        ),
    },
    "financial.country": {
        "definition": _("Cash disbursed (paid) or payments by country."),
        "source": _("HOPE payments — country report financial feed."),
        "method": _(
            "Payment rows are grouped by the business area country slug using the same date and "
            "status filters as the financial timeline. USD uses delivered quantity only."
        ),
        "note": _(
            "Top 10 countries by the active metric plus an Other bucket for the remainder. "
            "Outstanding by country is shown beside it; use the country filter to inspect any country."
        ),
    },
    "financial.program": {
        "definition": _("Cash disbursed or payments by programme."),
        "source": _("HOPE payments — country report financial feed."),
        "method": _(
            "Payment rows are grouped by programme name using the same date and status filters as "
            "the financial timeline. USD uses delivered quantity only."
        ),
        "note": _("The chart shows the top 10 programmes, plus an Other bucket."),
    },
    "financial.fsp": {
        "definition": _("Cash disbursed or payments by financial service provider."),
        "source": _("HOPE payments — country report financial feed."),
        "method": _(
            "Payment rows are grouped by financial service provider name using the same date and "
            "status filters as the financial timeline. USD uses delivered quantity only."
        ),
        "note": _("The chart shows the top 10 providers, plus an Other bucket."),
    },
    "financial.outstanding_country": {
        "definition": _("Outstanding payment amount by country, in USD."),
        "source": _("HOPE payments — country report financial feed (status dimension)."),
        "method": _(
            "Sums entitlement USD for all non-paid statuses in the financial feed "
            "(SENT TO PAYMENT GATEWAY, SENT TO FSP, PENDING and other non-failed statuses), "
            "grouped by country."
        ),
        "note": _(
            "Always shown in USD, independent of the amount/payment-count toggle. Top 10 "
            "countries by outstanding USD plus an Other bucket; use the country filter to inspect "
            "any country."
        ),
    },
    "financial.implementing_partner": {
        "definition": _("Cash disbursed or payments by implementing partner."),
        "source": _("HOPE payments — country report financial feed."),
        "method": _(
            "Payment rows are grouped by the programme's implementing partner using the same "
            "date and status filters as the financial timeline. USD uses delivered quantity only."
        ),
        "note": _(
            "The card appears once the financial feed provides the implementing-partner "
            "dimension. Top 10 partners plus an Other bucket."
        ),
    },
    # ------------------------------------------------------------------
    # Demographic
    # ------------------------------------------------------------------
    "demographic.reached": {
        "definition": _("People reached in households with at least one qualifying payment in the period."),
        "source": _("HOPE households and payments — country report demographic feed."),
        "method": _(
            "One row per household per month after deduplication. A household counts when it "
            "has at least one qualifying payment in the period. Qualifying payments must belong "
            "to accepted, finished or closed payment plans; failed, removed, conflicted and "
            "excluded payments are excluded. Date basis: delivery date, then entitlement date, "
            "then payment status date. Household size uses KAB size when available, otherwise "
            "the recorded household size. Social-worker programmes count one worker per record."
        ),
        "note": _(
            "Children use recorded composition first, then the TFR/KAB fallback with a "
            "household-size cap. PWD uses KAB disability counts when declared, otherwise legacy "
            "disability counts. Missing composition, disability data or dates of birth "
            "understate the figures."
        ),
    },
    "demographic.children": {
        "definition": _("Children reached in households with at least one qualifying payment in the period."),
        "source": _("HOPE households and payments, plus World Bank fertility rates — country report demographic feed."),
        "method": _(
            "One row per household per month. Social-worker programmes contribute zero children. "
            "Recorded household composition children_count wins. If it is missing, use the "
            "country/year World Bank TFR from the Fertility rates query; if the payment year is "
            "absent, use the latest available year. If TFR is unavailable, use KAB children "
            "count. The fallback is capped at household_size - 1, using KAB size when available, "
            "otherwise household size; no estimate is made when household size is unknown. "
            "Totals are rounded and capped at total beneficiaries."
        ),
        "note": _(
            "TFR is a lifetime births-per-woman rate, not a current children-per-household count, "
            "so the household-size cap prevents one-person households and other small households "
            "from being overstated. Missing composition or dates of birth understate recorded "
            "counts. This is period reach, not annual unique children."
        ),
    },
    "demographic.timeline": {
        "definition": _("Individuals, households, children or persons with disabilities reached over time."),
        "source": _("HOPE household, social-worker and payment data — country report demographic feed."),
        "method": _(
            "Metrics are calculated from payees with at least one qualifying payment in the "
            "selected period. Qualifying payments must belong to accepted, finished or closed "
            "payment plans; failed, removed, conflicted and excluded payments are not included. "
            "For household payees, individuals, children and persons with disabilities are "
            "derived from the recorded household composition. For social-worker payees, one "
            "record represents one worker, so the beneficiary count is the workforce count and "
            "household, child and disability metrics do not apply. Organisation payees are "
            "included only where payee-level demographic data is available. Date basis: payment "
            "delivery date, then entitlement date, then payment status date."
        ),
        "note": _(
            "Households are deduplicated per month, so multiple qualifying payments do not "
            "multiply their size, children or PWD counts. Children use recorded composition first, "
            "then the TFR/KAB fallback capped by household size. Missing composition, disability "
            "data or dates of birth understate the totals, and PWD figures may be under-reported "
            "where programmes do not collect them."
        ),
    },
    "demographic.sector": {
        "definition": _("Share of the reached population by programme sector."),
        "source": _("HOPE household, social-worker and payment data — country report demographic feed."),
        "method": _(
            "Uses the same payee and qualifying-payment base as the reach timeline, grouped by "
            "programme sector. Shares are calculated from the active metric (individuals, "
            "households, children or persons with disabilities). Household metrics use recorded "
            "composition; social-worker programmes report workforce counts separately."
        ),
        "note": _(
            "Children use the TFR/KAB fallback described under Children; PWD under-reporting caveats also apply."
        ),
    },
    "demographic.country": {
        "definition": _("Share of the reached population by country."),
        "source": _("HOPE household, social-worker and payment data — country report demographic feed."),
        "method": _(
            "Uses the same payee and qualifying-payment base as the reach timeline, grouped by "
            "business area country. Shares are calculated from the active metric. Household "
            "metrics use recorded composition; social-worker programmes report workforce counts "
            "separately."
        ),
        "note": _(
            "Top 10 countries by the active metric plus an Other bucket. Children use the TFR/KAB "
            "fallback; PWD caveats apply. Use the country filter to inspect any country."
        ),
    },
    "demographic.region": {
        "definition": _("Share of the reached population by region."),
        "source": _("HOPE household, social-worker and payment data — country report demographic feed."),
        "method": _(
            "Uses the same payee and qualifying-payment base as the reach timeline, grouped by "
            "business-area region. Shares are calculated from the active metric (individuals, "
            "households, children or persons with disabilities)."
        ),
        "note": _("This is an intermediate view between the global cards and the country chart."),
    },
    # ------------------------------------------------------------------
    # Completion
    # ------------------------------------------------------------------
    "completion.timeline": {
        "definition": _("Reconciled, pending reconciliation and unsuccessful delivery over time."),
        "source": _("HOPE payments — country report completion feed."),
        "method": _(
            "Reconciled uses delivered USD for fully and partially delivered payments. "
            "Pending Reconciliation uses entitlement USD for Sent to FSP, Sent to Payment Gateway, "
            "Pending and other active statuses. Unsuccessful delivery combines the undelivered "
            "remainder of partial payments (entitlement minus delivered) with entitlement USD "
            "for Force failed, Transaction Erroneous and Not Distributed payments. Manually "
            "Cancelled payments are excluded."
        ),
        "note": _("Green is Reconciled, amber is Pending Reconciliation and red is Unsuccessful delivery."),
    },
    "completion.country": {
        "definition": _("Reconciled, pending reconciliation and unsuccessful delivery by country."),
        "source": _("HOPE payments — country report completion feed."),
        "method": _("Uses the same status split as the reconciliation timeline, stacked by country."),
        # xgettext:no-python-format
        "note": _(
            "Top 10 countries by the active metric plus Other for the remaining countries. "
            "Absolute values is the default; 100% share shows each country's split as percentages."
        ),
    },
    "completion.rates": {
        "definition": _("Reconciliation and delivery success rates by country."),
        "source": _("HOPE payments — financial and completion feeds."),
        "method": _(
            "Reconciliation rate is Reconciled divided by Reconciled plus Pending Reconciliation "
            "plus Unsuccessful delivery. Delivery success rate is paid divided by paid plus "
            "outstanding in the financial feed. Only countries in both feeds are shown."
        ),
        # xgettext:no-python-format
        "note": _(
            "Top 10 countries by reconciliation volume plus Other, which is a volume-weighted "
            "average of the remaining countries in both feeds. Sorted by reconciliation rate; the "
            "dashed 80% line is a reference guide, not a threshold."
        ),
    },
    "completion.verification": {
        "definition": _("Payment verification outcomes: selected, verified, pending and discrepancies."),
        "source": _("HOPE payment verification plans — country report completion feed."),
        "method": _(
            "Uses the verification-plan summaries: selected is the sample size, verified is the "
            "received count, pending is the sample size minus the responded count, and "
            "discrepancies are not-received plus received-with-issues. The date basis is the "
            "verification-plan activation date, falling back to the completion date."
        ),
        "note": _(
            "The completion rate is verified payments divided by selected payments. The panel "
            "appears when verification plans exist for the period."
        ),
    },
    # ------------------------------------------------------------------
    # Grievance
    # ------------------------------------------------------------------
    "grievance.timeline": {
        "definition": _("Grievance ticket volume over time, split into closed/resolved and open/active."),
        "source": _("HOPE grievances — country report grievance feed."),
        "method": _(
            "Counts tickets by created date. Ignored tickets are excluded and business area must "
            "be set. Closed covers the Closed and Resolved statuses; Open & Active covers New, "
            "Assigned, In Progress, On Hold and For Approval."
        ),
        "note": _(
            "HOPE integer status codes are mapped to labels before charting. System flags are a "
            "separate source and are excluded by default; use the ticket-source toggle to include "
            "them."
        ),
    },
    "grievance.status": {
        "definition": _("Grievance tickets by status."),
        "source": _("HOPE grievances — country report grievance feed."),
        "method": _("Counts tickets by the status value for the active ticket source and period."),
        "note": _(
            "Not specified means the source status field was blank. The doughnut is used until "
            "resolution-time data is available, when it is replaced by Average Grievance "
            "Resolution Time by Category."
        ),
    },
    "grievance.resolution": {
        "definition": _("Average grievance resolution time by category."),
        "source": _("HOPE grievances — country report grievance feed."),
        "method": _(
            "Average days between ticket creation and last update for closed tickets (status 6) "
            "created in the selected period, grouped by category. updated_at is used as the "
            "closure proxy because HOPE does not expose a dedicated closure timestamp."
        ),
        "note": _(
            "Only closed tickets with both timestamps are included. The status doughnut is shown "
            "instead until resolution rows exist."
        ),
    },
    "grievance.priority": {
        "definition": _("Grievance tickets by priority."),
        "source": _("HOPE grievances — country report grievance feed."),
        "method": _("Counts tickets by the priority value for the selected period and country."),
        "note": _(
            "Priority is an optional field in HOPE, so many tickets have none; these are "
            "reported as Not Set (source value 0)."
        ),
    },
    "grievance.category": {
        "definition": _("Grievance tickets by category."),
        "source": _("HOPE grievances — country report grievance feed."),
        "method": _("Counts tickets by the category value for the selected period and country."),
        "note": _("The chart shows the top 10 categories. Not specified means the category was blank."),
    },
    "grievance.subcategory": {
        "definition": _("Grievance tickets by subcategory."),
        "source": _("HOPE grievances — country report grievance feed."),
        "method": _(
            "Counts tickets by the subcategory value (stored as issue_type in HOPE) for "
            "categories that define subcategories: Data Change, Sensitive Grievance, "
            "Grievance Complaint and Needs Adjudication."
        ),
        "note": _(
            "The chart shows the top 10 subcategories. Payment Verification, feedback, "
            "referral, system-flagging and beneficiary categories have no subcategory and are "
            "excluded, so the chart total is lower than total tickets. HOPE calls this field "
            "Subcategory."
        ),
    },
    "grievance.country": {
        "definition": _("Grievance tickets by country, split into closed/resolved and open/active."),
        "source": _("HOPE grievances — country report grievance feed."),
        "method": _(
            "Uses the same ticket base as the grievance timeline, grouped by business area "
            "country. Each bar is the stacked total of closed/resolved and open/active tickets."
        ),
        "note": _(
            "Top 10 countries by ticket volume plus Other; long country names wrap on the axis. "
            "Use the country filter to inspect any country."
        ),
    },
    # ------------------------------------------------------------------
    # Landing
    # ------------------------------------------------------------------
    "landing.trends": {
        "definition": _(
            "Global delivery over time: cash disbursed and the number of "
            "individuals, families, children and social workers reached."
        ),
        "source": _("HOPE payments and household registration data, aggregated by the country report."),
        "method": _(
            "Cash sums delivered quantity in USD. "
            "Individuals sums the registered household size of reached households; "
            "Families counts those households; Children sums the children "
            "recorded in household composition; Social Workers counts frontline workers "
            "reached through social-worker programmes."
        ),
        "note": _(
            "All years is the default and shows annual totals. Selecting a single year shows its monthly breakdown."
        ),
    },
    "landing.sector": {
        "definition": _("Share of cash assistance delivered by programme sector."),
        "source": _("HOPE payments — country report financial feed."),
        "method": _(
            "Sums delivered quantity in USD for the selected year and country, grouped by "
            "programme sector. The chart shows the largest sectors and groups the remainder "
            "as Other."
        ),
        "note": _("Percentages are of total cash delivered in the selected scope."),
    },
    "landing.mechanism": {
        "definition": _("Share of cash assistance delivered by payment mechanism."),
        "source": _("HOPE payments — country report financial feed."),
        "method": _(
            "Sums delivered quantity in USD for the selected year and country, grouped by "
            "delivery mechanism. The chart shows the largest mechanisms and groups the "
            "remainder as Other."
        ),
        "note": _("Payment mechanism is the HOPE delivery mechanism attached to the payment."),
    },
    "landing.children": {
        "definition": _("Children reached through household programmes in the current data."),
        "source": _("HOPE household registration and payment data — country report demographic feed."),
        "method": _(
            "Sums the children recorded in the composition of reached households. A household is "
            "counted when it has at least one qualifying payment in the period; the children count "
            "follows the household's recorded composition."
        ),
        "note": _(
            "Where household composition or children's dates of birth are missing, the figure is "
            "understated. This is not an estimate of all children in need."
        ),
    },
    "landing.households": {
        "definition": _("Families with at least one qualifying payment in the selected period."),
        "source": _("HOPE household registration and payment data — country report demographic feed."),
        "method": _(
            "Counts reached households distinctly. Qualifying payments must belong to accepted, "
            "finished or closed payment plans; failed, removed, conflicted and excluded payments "
            "are not included."
        ),
        "note": _(
            "Families are counted from standard (household) programmes; social-worker "
            "programmes are reported separately."
        ),
    },
    "landing.individuals": {
        "definition": _("People reached through household programmes in the current data."),
        "source": _("HOPE household registration and payment data — country report demographic feed."),
        "method": _(
            "Sums the registered household size of reached households. A household is counted when "
            "it has at least one qualifying payment in the period, using the delivery date, then "
            "the entitlement date, then the payment status date."
        ),
        "note": _("Frontline (incentive) workers are reported separately and are not part of this figure."),
    },
    "landing.assistance": {
        "definition": _("Cash disbursed directly to beneficiaries in the current data."),
        "source": _("HOPE payments — country report financial feed."),
        "method": _(
            "Sums delivered quantity in USD, grouped by sector to avoid double counting. "
            "Entitlement quantity is used only when a delivery amount is not recorded."
        ),
        "note": _("The figure covers direct cash transfers, not the full operational budget."),
    },
    "landing.payments": {
        "definition": _("Number of cash transfers delivered in the current data."),
        "source": _("HOPE payments — country report financial feed."),
        "method": _(
            "Sums payment records grouped by sector to avoid double counting. A payment record "
            "is not a unique recipient or a payment plan."
        ),
        "note": _("Average transfer value divides cash disbursed by the number of payment records."),
    },
    "landing.social_workers": {
        "definition": _("Frontline social workers assisted through social-worker programmes."),
        "source": _("HOPE social-worker programme records — country report demographic feed."),
        "method": _(
            "Sums the beneficiaries recorded for social-worker programmes. In these programmes "
            "each record represents one worker, so the beneficiary total is the workforce count."
        ),
        "note": _("Social-worker programmes are not part of household, children or persons-with-disabilities counts."),
    },
}


# KPI and risk entries kept separate from the chart entries above so the
# methodology drawer can present cards and charts in one consistent order.
CHART_INFO.update(
    {
        "financial.kpi_total_paid": {
            "definition": _("Cash delivered to beneficiaries for successful payment statuses."),
            "source": _("HOPE payments — country report financial feed."),
            "method": _(
                "Sums delivered USD for Distribution Successful, Partially Distributed and "
                "Transaction Successful statuses. Entitlement is not used for paid amounts, so "
                "payments without a delivery record contribute zero."
            ),
            "note": _("This is the Delivered amount, not the reconciled amount."),
        },
        "financial.kpi_paid_payments": {
            "definition": _("Payment records contributing to Total amount paid."),
            "source": _("HOPE payments — country report financial feed."),
            "method": _(
                "Counts payment records in Distribution Successful, Partially Distributed "
                "and Transaction Successful statuses."
            ),
            "note": _("Matches Delivered in Payments count mode."),
        },
        "financial.kpi_outstanding": {
            "definition": _("Entitlement amount for all non-paid financial statuses."),
            "source": _("HOPE payments — country report financial feed."),
            "method": _(
                "Sums entitlement USD for SENT TO PAYMENT GATEWAY, SENT TO FSP, PENDING "
                "and all other non-failed statuses under the active filters."
            ),
            "note": _("Matches Outstanding in Amount (USD) mode."),
        },
        "financial.kpi_outstanding_records": {
            "definition": _("Payment records contributing to Outstanding payments."),
            "source": _("HOPE payments — country report financial feed."),
            "method": _(
                "Counts payment records across all non-paid financial statuses "
                "(SENT TO PAYMENT GATEWAY, SENT TO FSP, PENDING and other non-failed statuses)."
            ),
            "note": _("Matches Outstanding in Payments count mode."),
        },
        "demographic.kpi_individuals": {
            "definition": _("People reached through standard household programmes in the period."),
            "source": _("HOPE household and payment data — country report demographic feed."),
            "method": _(
                "Sums total_beneficiaries for STANDARD programme sector rows. Each household is "
                "counted through its recorded composition for the selected period."
            ),
            "note": _("Period reach, not annual unique people. Social-worker programmes are reported separately."),
        },
        "demographic.kpi_households": {
            "definition": _("Households reached through standard programmes in the period."),
            "source": _("HOPE household and payment data — country report demographic feed."),
            "method": _("Sums total_households for STANDARD programme sector rows in the selected period."),
            "note": _("Households, not payment records or unique payment plans."),
        },
        "demographic.kpi_pwd": {
            "definition": _("Confirmed persons with disabilities reached in the period."),
            "source": _("HOPE household and payment data — country report demographic feed."),
            "method": _("Sums total_pwd for STANDARD programme sector rows in the selected period."),
            "note": _("Some programmes do not collect disability data, so this is a minimum."),
        },
        "completion.kpi_reconciled": {
            "definition": _("Delivered payments and amounts reconciled in the period."),
            "source": _("HOPE payments — country report completion feed."),
            "method": _(
                "Sums delivered USD and payment counts for Distribution Successful, "
                "Transaction Successful and Partially Distributed payments."
            ),
            "note": _("Partially delivered payments are counted once here."),
        },
        "completion.kpi_pending": {
            "definition": _("Payments awaiting delivery or reconciliation."),
            "source": _("HOPE payments — country report completion feed."),
            "method": _(
                "Sums entitlement USD and payment counts for Sent to FSP, Sent to Payment Gateway, "
                "Pending and other active non-failed statuses."
            ),
            "note": _("Consistent with Outstanding on the Financial overview."),
        },
        "completion.kpi_unsuccessful": {
            "definition": _("Undelivered amounts and failed or not-delivered payments."),
            "source": _("HOPE payments — country report completion feed."),
            "method": _(
                "Combines the undelivered remainder of Partially Distributed payments "
                "(entitlement minus delivered) with entitlement USD for Force failed, "
                "Transaction Erroneous and Not Distributed payments. Manually Cancelled is excluded."
            ),
            "note": _("In Payments count mode, counts failed and not-delivered records only."),
        },
        "completion.kpi_rate": {
            "definition": _("Share of non-cancelled payments reconciled."),
            "source": _("HOPE payments — country report completion feed."),
            "method": _("Reconciled divided by Reconciled plus Pending Reconciliation plus Unsuccessful delivery."),
            "note": _("Completion-feed rate, separate from the financial delivery rate."),
        },
        "grievance.kpi_total": {
            "definition": _("Grievance tickets in the selected period and source."),
            "source": _("HOPE grievances — country report grievance feed."),
            "method": _("Sums ticket_count for the active ticket source, country and period."),
            "note": _("Use Include system flags to count system-generated tickets as well."),
        },
        "risk.kpi_total": {
            "definition": _("Number of risk indicators with an active flag."),
            "source": _("HOPE risk feed."),
            "method": _(
                "Aggregates numerator and denominator by risk code under the active filters, "
                "recalculates the weighted percentage and severity, and counts indicators in "
                "Caution, Warning or Critical. It does not sum affected records across indicators."
            ),
            "note": _("One indicator may affect many people, payments or plans; the card counts indicators."),
        },
        "risk.kpi_critical": {
            "definition": _("Risk indicators currently at critical severity."),
            "source": _("HOPE risk feed."),
            "method": _(
                "Recalculates weighted severity from the aggregated numerator and denominator, "
                "then counts indicators at critical."
            ),
            "note": _("Threshold bands vary by indicator and are defined in the Risk Register."),
        },
        "risk.status_guide": {
            "definition": _("RAG severity bands used by the risk dashboard."),
            "source": _("Risk Register thresholds."),
            "method": _(
                "Each indicator has its own Caution, Warning and Critical bands. Denominators "
                "below 30 use count bands. A zero denominator is No data; a positive denominator "
                "with zero issues is Normal."
            ),
            "note": _("The old fixed 80% / 100% / 150% guide does not apply to all indicators."),
        },
        "risk.modules": {
            "definition": _("Indicator status distribution by operational module."),
            "source": _("HOPE risk feed."),
            "method": _(
                "Counts indicators by weighted status in each module. The stacked bar shows "
                "Critical, Warning, Caution, Normal and No data indicator counts."
            ),
            "note": _(
                "Click a module to narrow the operational cards; the percentages are of indicators, not records."
            ),
        },
        "risk.timeline": {
            "definition": _("Daily count of flagged risk indicators."),
            "source": _("HOPE risk feed."),
            "method": _("Counts distinct risk codes with a flag on each date under the active filters."),
            "note": _("The timeline shows when flags were reported, not when the underlying operational issue began."),
        },
        "risk.indicators": {
            "definition": _("Itemized risk indicators by country and programme."),
            "source": _("HOPE risk feed."),
            "method": _(
                "One row per risk code, country and programme. Numerator and denominator are summed; "
                "the weighted percentage and status are recalculated from those totals. Threshold "
                "and recommended action are shown from the Risk Register."
            ),
            "note": _("The table respects the active country, programme, category and module filters."),
        },
        "risk.cards": {
            "definition": _("Operational risk cards grouped by module."),
            "source": _("HOPE risk feed."),
            "method": _(
                "Numerator and denominator are summed by risk code; the weighted percentage and "
                "status are recalculated. Cards are grouped under their operational module."
            ),
            "note": _("Select a module in Risk distribution by module to focus the cards."),
        },
    }
)


CHART_INFO.update(
    {
        "completion.payee_type": {
            "definition": _("Payee Type filter for payment reconciliation."),
            "source": _("HOPE payments — country report completion feed."),
            "method": _(
                "Filters reconciliation and verification rows by the payment programme cohort: "
                "STANDARD (Household) or SOCIAL (Social Worker). Payments without a programme "
                "cohort are treated as STANDARD."
            ),
            "note": _("The same cohort filter applies to reconciliation, verification and delivery-success views."),
        },
        "grievance.payee_type": {
            "definition": _("Payee Type filter for grievance tickets."),
            "source": _("HOPE grievances — country report grievance feed."),
            "method": _(
                "Each ticket is assigned to one cohort only. It is SOCIAL if any linked programme is "
                "a social-worker programme, otherwise STANDARD if any linked programme is a household "
                "programme, otherwise UNSPECIFIED. The ticket is never duplicated across cohorts."
            ),
            "note": _("Unspecified Payee Type covers tickets with no linked programme."),
        },
    }
)


CHART_INFO.update(
    {
        "demographic.age_gender": {
            "definition": _("Reach by age group and gender."),
            "source": _("HOPE household composition with KAB fallback — country report demographic feed."),
            "method": _(
                "Sums household age-group and gender counters, using KAB counters when available "
                "and legacy household composition otherwise. Households are deduplicated per month. "
                "Counts may not sum to total individuals where composition is missing."
            ),
            "note": _(
                "This is period reach, not annual unique children or people. Social-worker "
                "programmes contribute age/gender counts when their household composition is recorded."
            ),
        },
    }
)


CHART_GUIDANCE = {
    "financial.kpi_total_paid": {
        "formula": _(
            "Sum delivered USD for Distribution Successful + Partially Distributed + Transaction Successful statuses."
        ),
        "how_to_read": _(
            "This is the Delivered amount. It is not the reconciled amount and it matches the "
            "Delivered segment of the payment pipeline."
        ),
    },
    "financial.kpi_paid_payments": {
        "formula": _(
            "Count payment records for Distribution Successful + Partially Distributed + Transaction Successful."
        ),
        "how_to_read": _("Matches Delivered in Payments count mode."),
    },
    "financial.kpi_outstanding": {
        "formula": _("Sum entitlement USD for all non-paid statuses in the financial feed."),
        "how_to_read": _("Matches Outstanding in the payment pipeline."),
    },
    "financial.kpi_outstanding_records": {
        "formula": _("Count payment records for all non-paid statuses in the financial feed."),
        "how_to_read": _("Matches Outstanding in Payments count mode."),
    },
    "financial.timeline": {
        "formula": _(
            "Sum delivered USD or payment count by delivery date; fall back to entitlement date, then status date."
        ),
        "how_to_read": _("USD is delivered quantity only; entitlement is not used for paid amounts."),
    },
    "financial.pipeline": {
        "formula": _(
            "Total payment volume = Delivered + Outstanding. Estimated reconciled = Delivered × reconciliation rate."
        ),
        "how_to_read": _(
            "Delivered and Outstanding are actual financial statuses matching the headline cards. "
            "Reconciliation is a separate estimate from the completion feed."
        ),
    },
    "financial.sector": {
        "formula": _("Group delivered USD or payment count by programme sector."),
        "how_to_read": _("The metric toggle switches between USD and payment records."),
    },
    "financial.delivery": {
        "formula": _("Group delivered USD or payment count by delivery mechanism."),
        "how_to_read": _("The metric toggle switches between USD and payment records."),
    },
    "financial.region": {
        "formula": _("Group delivered USD or payment count by UNICEF region."),
        "how_to_read": _("Bars are ordered by value and shaded from highest to lowest."),
    },
    "financial.country": {
        "formula": _("Group delivered USD or payment count by country."),
        "how_to_read": _("Outstanding by country is shown separately and is always in USD."),
    },
    "financial.outstanding_country": {
        "formula": _("Sum entitlement USD for all non-paid statuses by country."),
        "how_to_read": _("Always USD, independent of the amount/payment-count toggle."),
    },
    "financial.program": {
        "formula": _("Group delivered USD or payment count by programme."),
        "how_to_read": _("Top 10 programmes plus an Other bucket."),
    },
    "financial.fsp": {
        "formula": _("Group delivered USD or payment count by financial service provider."),
        "how_to_read": _("Top 10 providers plus an Other bucket."),
    },
    "financial.implementing_partner": {
        "formula": _("Group delivered USD or payment count by implementing partner."),
        "how_to_read": _("The card appears when the feed provides the implementing-partner dimension."),
    },
    "demographic.kpi_individuals": {
        "formula": _("Sum total_beneficiaries for STANDARD programme sector rows."),
        "how_to_read": _("Period reach, not annual unique people. Social workers are reported separately."),
    },
    "demographic.kpi_households": {
        "formula": _("Sum total_households for STANDARD programme sector rows."),
        "how_to_read": _("Households, not payment records or unique payment plans."),
    },
    "demographic.children": {
        "formula": _(
            "Recorded children_count, or the country/year TFR fallback, or KAB children count; "
            "cap at household size - 1."
        ),
        "how_to_read": _(
            "Social-worker programmes contribute zero children. The TFR fallback is capped so "
            "it cannot exceed the household size minus one adult. Missing composition "
            "understates recorded counts; this is period reach."
        ),
    },
    "demographic.kpi_pwd": {
        "formula": _("Sum total_pwd for STANDARD programme sector rows."),
        "how_to_read": _("Some programmes do not collect disability data, so treat this as a minimum."),
    },
    "demographic.reached": {
        "formula": _(
            "Count households with at least one qualifying payment; individuals, children and PWD "
            "come from household composition."
        ),
        "how_to_read": _(
            "Households are deduplicated per month, so multiple payments do not multiply their "
            "size. Qualifying payments must belong to accepted, finished or closed plans."
        ),
    },
    "demographic.timeline": {
        "formula": _("Show the selected demographic metric by period."),
        "how_to_read": _(
            "Social-worker programmes report workforce counts separately; household metrics do not apply to them."
        ),
    },
    "demographic.sector": {
        "formula": _("Share of the selected metric by programme sector."),
        "how_to_read": _("Shares use the active metric and respect the cohort and country filters."),
    },
    "demographic.country": {
        "formula": _("Share of the selected metric by country."),
        "how_to_read": _("All countries with data in the period are shown."),
    },
    "demographic.region": {
        "formula": _("Share of the selected metric by UNICEF region."),
        "how_to_read": _("An intermediate view between the global cards and the country chart."),
    },
    "completion.kpi_reconciled": {
        "formula": _("Sum delivered USD or payment count for fully and partially delivered payments."),
        "how_to_read": _("Partially delivered payments are counted once here."),
    },
    "completion.kpi_pending": {
        "formula": _("Sum entitlement USD or payment count for Sent to FSP, Sent to Payment Gateway and Pending."),
        "how_to_read": _("Matches Outstanding on the Financial overview."),
    },
    "completion.kpi_unsuccessful": {
        "formula": _("Partial remainder (entitlement − delivered) + Unsuccessful + Not delivered."),
        "how_to_read": _("In Payments count mode, counts failed and not-delivered records only."),
    },
    "completion.kpi_rate": {
        "formula": _("Reconciled ÷ (Reconciled + Pending Reconciliation + Unsuccessful delivery)."),
        "how_to_read": _("Completion-feed rate, separate from the financial delivery success rate."),
    },
    "completion.timeline": {
        "formula": _("Show Reconciled, Pending Reconciliation and Unsuccessful delivery by month."),
        "how_to_read": _("Green is Reconciled, amber is Pending Reconciliation and red is Unsuccessful delivery."),
    },
    "completion.country": {
        "formula": _("Show Reconciled, Pending Reconciliation and Unsuccessful delivery by country."),
        "how_to_read": _("Absolute values is the default; percentages show the split within each country."),
    },
    "completion.rates": {
        "formula": _(
            "Reconciliation rate = Reconciled ÷ (Reconciled + Pending Reconciliation + Unsuccessful delivery). "
            "Delivery success = paid ÷ (paid + outstanding)."
        ),
        "how_to_read": _("The dashed 80% line is a reference guide, not a threshold."),
    },
    "completion.verification": {
        "formula": _(
            "Selected = sample size; verified = received; pending = sample − responded; "
            "discrepancies = not received + received with issues."
        ),
        "how_to_read": _("Completion rate = verified ÷ selected. The panel appears when verification plans exist."),
    },
    "grievance.kpi_total": {
        "formula": _("Sum ticket_count for the active ticket source and filters."),
        "how_to_read": _("System flags are excluded by default; use the ticket-source toggle to include them."),
    },
    "grievance.timeline": {
        "formula": _("Count open/active and closed/resolved tickets by created date."),
        "how_to_read": _("Closed covers Closed and Resolved; Open & Active covers the remaining workflow statuses."),
    },
    "grievance.status": {
        "formula": _("Count tickets by status for the active source and period."),
        "how_to_read": _("The doughnut is replaced by resolution time when resolution rows exist."),
    },
    "grievance.resolution": {
        "formula": _("Average days from ticket creation to last update for closed tickets, grouped by category."),
        "how_to_read": _("updated_at is the closure proxy; tickets without both timestamps are excluded."),
    },
    "grievance.priority": {
        "formula": _("Count tickets by priority value."),
        "how_to_read": _("Priority is optional in HOPE; missing values appear as Not Set."),
    },
    "grievance.category": {
        "formula": _("Count tickets by category."),
        "how_to_read": _("Top 10 categories are shown. Not specified means the category was blank."),
    },
    "grievance.subcategory": {
        "formula": _("Count tickets by subcategory for categories that define one."),
        "how_to_read": _(
            "Payment Verification, feedback, referral, system-flagging and beneficiary categories have no subcategory."
        ),
    },
    "grievance.country": {
        "formula": _("Stack closed/resolved and open/active tickets by country."),
        "how_to_read": _("Uses the same ticket base as the grievance timeline."),
    },
    "risk.kpi_total": {
        "formula": _("Count indicators with weighted status Caution, Warning or Critical under the active filters."),
        "how_to_read": _("This counts indicators, not affected people, payments or plans."),
    },
    "risk.kpi_critical": {
        "formula": _("Count indicators whose weighted status is Critical under the active filters."),
        "how_to_read": _("Critical indicator count, not the sum of affected records."),
    },
    "risk.status_guide": {
        "formula": _("Indicator-specific bands; count bands below 30; No data when the denominator is zero."),
        "how_to_read": _("Normal means a positive denominator with zero issues; No data means no usable denominator."),
    },
    "risk.modules": {
        "formula": _("Count indicators by weighted status in each module."),
        "how_to_read": _("Click a module to narrow the operational cards; percentages are of indicators, not records."),
    },
    "risk.timeline": {
        "formula": _("Count distinct flagged risk codes by date for the active filters."),
        "how_to_read": _("Shows when flags were reported, not when the underlying issue began."),
    },
    "risk.indicators": {
        "formula": _(
            "One row per risk code × country × programme; sum numerator and denominator, recalculate "
            "the weighted percentage and status, and show threshold and recommended action."
        ),
        "how_to_read": _("Respects the active country, programme, category and module filters."),
    },
    "risk.cards": {
        "formula": _(
            "Sum numerator and denominator by risk code; recalculate weighted percentage and status; group by module."
        ),
        "how_to_read": _("Select a module in Risk distribution by module to focus the cards."),
    },
    "completion.payee_type": {
        "formula": _("Filter by programme cohort: STANDARD = Household, SOCIAL = Social Worker."),
        "how_to_read": _("The cohort filter applies to reconciliation, verification and delivery-success views."),
    },
    "grievance.payee_type": {
        "formula": _(
            "SOCIAL if any linked programme is social; otherwise STANDARD if any linked "
            "programme is household; otherwise UNSPECIFIED."
        ),
        "how_to_read": _("Each ticket is assigned to one cohort only, so totals across cohorts add up to All."),
    },
    "demographic.age_gender": {
        "formula": _(
            "Sum female and male age-band household counters, using KAB values when available "
            "and legacy composition otherwise."
        ),
        "how_to_read": _(
            "Counts may not sum to total individuals where composition is missing. This is "
            "period reach and respects the country and Payee Type filters."
        ),
    },
}
