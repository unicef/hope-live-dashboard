document.addEventListener('DOMContentLoaded', function () {
    const timeFilterContainer = document.getElementById('time-filter-container');
    if (!timeFilterContainer) return;

    const severityLabels = {
        critical: gettext('Critical'),
        warning: gettext('Warning'),
        caution: gettext('Caution'),
        normal: gettext('Normal'),
        no_data: gettext('No data')
    };
    const trendLabels = {
        up: gettext('Increasing'),
        down: gettext('Decreasing'),
        neutral: gettext('Neutral')
    };

    function spriteIcon(name, className = 'h-4 w-4') {
        return `<svg class="${className}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><use href="#icon-${name}"></use></svg>`;
    }

    const moduleMeta = {
        payment: {
            label: gettext('Payment Operations'),
            subtitle: gettext('Payment, Reconciliation & Verification bottlenecks'),
            icon: spriteIcon('banknote'),
            badgeBg: 'bg-unicef-green text-white'
        },
        payments: {
            label: gettext('Payment Operations'),
            subtitle: gettext('Payment, Reconciliation & Verification bottlenecks'),
            icon: spriteIcon('banknote'),
            badgeBg: 'bg-unicef-green text-white'
        },
        registration: {
            label: gettext('Registration & Population'),
            subtitle: gettext('KYC, Identity documents & Geographic verification'),
            icon: spriteIcon('users'),
            badgeBg: 'bg-unicef-blue text-black'
        },
        deduplication: {
            label: gettext('Deduplication & Adjudication'),
            subtitle: gettext('Biometric, Needs-Adjudication & Cross-channel duplicate issues'),
            icon: spriteIcon('search'),
            badgeBg: 'bg-unicef-blue-dark text-white'
        },
        verification: {
            label: gettext('Payment Verification'),
            subtitle: gettext('PVP execution, overdue tickets & high failure rates'),
            icon: spriteIcon('shield-check'),
            badgeBg: 'bg-unicef-orange text-black'
        },
        grievance: {
            label: gettext('Grievances & Safeguarding'),
            subtitle: gettext('Sensitive complaints, zero-reporting & FSP concentrations'),
            icon: spriteIcon('mail'),
            badgeBg: 'bg-unicef-red text-white'
        },
        grievances: {
            label: gettext('Grievances & Safeguarding'),
            subtitle: gettext('Sensitive complaints, zero-reporting & FSP concentrations'),
            icon: spriteIcon('mail'),
            badgeBg: 'bg-unicef-red text-white'
        },
        targeting: {
            label: gettext('Targeting & Eligibility'),
            subtitle: gettext('Vulnerability criteria & payment readiness anomalies'),
            icon: spriteIcon('map-pin'),
            badgeBg: 'bg-unicef-yellow text-black'
        },
        'payment operations': {
            label: gettext('Payment Operations'),
            subtitle: gettext('Fund commitments, needs adjudication and payment readiness'),
            icon: spriteIcon('banknote'),
            badgeBg: 'bg-unicef-green text-white'
        },
        'payment reconciliation': {
            label: gettext('Payment Reconciliation'),
            subtitle: gettext('Unreconciled amounts and reconciliation performance'),
            icon: spriteIcon('chart-no-axes-column'),
            badgeBg: 'bg-unicef-blue-dark text-white'
        },
        'payment verification': {
            label: gettext('Payment Verification'),
            subtitle: gettext('Verification coverage and overdue tickets'),
            icon: spriteIcon('shield-check'),
            badgeBg: 'bg-unicef-orange text-black'
        },
        'registration & population': {
            label: gettext('Registration & Population'),
            subtitle: gettext('Minimum identity data completeness'),
            icon: spriteIcon('users'),
            badgeBg: 'bg-unicef-blue text-black'
        },
        'grievances & safeguarding': {
            label: gettext('Grievances & Safeguarding'),
            subtitle: gettext('Grievance reporting and safeguarding signals'),
            icon: spriteIcon('mail'),
            badgeBg: 'bg-unicef-red text-white'
        }
    };

    let currentCategory = 'all';
    let currentProgram = 'all';
    let currentCountry = 'all';
    let selectedModule = null;

    let ndx = crossfilter([]);

    const dateDimension = ndx.dimension(d => d.date);
    const moduleDimension = ndx.dimension(d => d.module);
    const countryDimension = ndx.dimension(d => d.country_slug);
    const categoryDimension = ndx.dimension(d => d.category || '');
    const programDimension = ndx.dimension(d => d.program_name || '');

    // Risk display data is derived from the records that pass the current filters.
    // A crossfilter reducer is not used for this: its `remove` path cannot refresh
    // labels, so switching country left the previous country's programme/severity/
    // percentage on screen while only the counts were correct.
    const definitionsEl = document.getElementById('risk-definitions');
    const riskDefinitions = definitionsEl ? JSON.parse(definitionsEl.textContent || '[]') : [];
    const FLAGGED_STATUSES = new Set(['critical', 'warning', 'caution']);
    const STATUS_RANK = { critical: 4, warning: 3, caution: 2, normal: 1, no_data: 0 };

    const riskLoadingState = document.getElementById('risk-loading-state');
    const riskLoadingSpinner = document.getElementById('risk-loading-spinner');
    const riskLoadingText = document.getElementById('risk-loading-text');
    const riskLoadingRetry = document.getElementById('risk-loading-retry');

    function setRiskLoadingState(state) {
        if (!riskLoadingState) return;
        const isLoading = state === 'loading';
        const isError = state === 'error';
        riskLoadingState.classList.toggle('hidden', state === 'ready');
        if (riskLoadingSpinner) riskLoadingSpinner.classList.toggle('hidden', !isLoading);
        if (riskLoadingRetry) riskLoadingRetry.classList.toggle('hidden', !isError);
        if (riskLoadingText) {
            riskLoadingText.textContent = isError
                ? gettext('Unable to load risk data. Please try again.')
                : gettext('Loading risk data…');
        }
    }

    function countSeverity(count) {
        if (count <= 0) return 'normal';
        if (count <= 2) return 'caution';
        if (count <= 5) return 'warning';
        return 'critical';
    }

    function thresholdSeverity(pct, risk) {
        const critical = risk.critical_threshold === null || risk.critical_threshold === undefined ? null : Number(risk.critical_threshold);
        const warning = risk.warning_threshold === null || risk.warning_threshold === undefined ? null : Number(risk.warning_threshold);
        const caution = risk.caution_threshold === null || risk.caution_threshold === undefined ? null : Number(risk.caution_threshold);
        if (critical !== null && pct > critical) return 'critical';
        if (warning !== null && pct > warning) return 'warning';
        if (caution !== null && pct > caution) return 'caution';
        return 'normal';
    }

    function computeRiskMetrics(risk) {
        const mode = risk.severity_mode || 'percentage';
        const numerator = Number(risk.numerator) || 0;
        const denominator = Number(risk.denominator) || 0;
        risk.severity_mode = mode;
        if (mode === 'count') {
            risk.weightedPercentage = null;
            risk.smallSample = false;
            risk.severity = countSeverity(Number(risk.issue_count) || 0);
            return risk;
        }
        const pct = denominator > 0 ? (numerator / denominator) * 100 : null;
        risk.weightedPercentage = pct;
        risk.smallSample = mode === 'percentage' && denominator > 0 && denominator < 30;
        if (pct === null) {
            // Backwards compatibility for rows synced before the denominator
            // fields existed: keep the latest row's percentage/severity.
            if (risk.latest_percentage !== null && risk.latest_percentage !== undefined) {
                risk.weightedPercentage = Number(risk.latest_percentage);
                risk.severity = risk.latest_severity || thresholdSeverity(risk.weightedPercentage, risk);
            } else if (risk.latest_severity) {
                risk.weightedPercentage = null;
                risk.severity = risk.latest_severity;
            } else {
                risk.severity = 'no_data';
            }
        } else if (risk.smallSample) {
            risk.severity = countSeverity(numerator);
        } else {
            risk.severity = thresholdSeverity(pct, risk);
        }
        return risk;
    }

    function recordTime(value) {
        if (value instanceof Date) return value.getTime();
        return Date.parse(value) || 0;
    }

    function applyLatestMetadata(target, record) {
        const value = recordTime(record.date);
        if (value >= target.dateValue) {
            target.dateValue = value;
            target.risk_name = record.risk_name;
            target.module = record.module;
            target.register_risk_id = record.register_risk_id;
            target.unit_label = record.unit_label;
            target.description = record.description;
            target.action = record.action;
            target.threshold_info = record.threshold_info;
            target.caution_threshold = record.caution_threshold;
            target.warning_threshold = record.warning_threshold;
            target.critical_threshold = record.critical_threshold;
            target.severity_mode = record.severity_mode;
            target.latest_percentage = record.percentage;
            target.latest_severity = record.severity;
        }
    }

    function mergeRecord(target, record, extra = {}) {
        target.issue_count += Number(record.issue_count) || 0;
        target.amount_usd += Number(record.amount_usd) || 0;
        target.numerator += Number(record.numerator) || 0;
        target.denominator += Number(record.denominator) || 0;
        applyLatestMetadata(target, record);
        const time = recordTime(record.date);
        if (!target.byDate.has(time)) {
            target.byDate.set(time, { issue_count: 0, numerator: 0, denominator: 0 });
        }
        const bucket = target.byDate.get(time);
        bucket.issue_count += Number(record.issue_count) || 0;
        bucket.numerator += Number(record.numerator) || 0;
        bucket.denominator += Number(record.denominator) || 0;
        Object.assign(target, extra);
        return target;
    }

    function trendFor(target) {
        const dates = Array.from(target.byDate.keys()).sort((a, b) => a - b);
        if (dates.length < 2) return 'neutral';
        const current = target.byDate.get(dates[dates.length - 1]);
        const previous = target.byDate.get(dates[dates.length - 2]);
        const value = bucket => {
            if (target.severity_mode === 'count') return bucket.issue_count;
            return bucket.denominator > 0 ? (bucket.numerator / bucket.denominator) * 100 : null;
        };
        const a = value(previous);
        const b = value(current);
        if (a === null || b === null) return 'neutral';
        if (b > a + 0.01) return 'up';
        if (b < a - 0.01) return 'down';
        return 'neutral';
    }

    function collectFilteredRisks() {
        const byRisk = new Map();
        const byRow = new Map();
        const records = ndx.allFiltered();
        const risksWithValidDenominator = new Set(
            records
                .filter(record => record.severity_mode === 'count' || Number(record.denominator) > 0)
                .map(record => record.risk_code)
        );

        records.forEach(record => {
            if (!record.risk_code) return;
            // Old rows synced before numerator/denominator existed must not
            // inflate a ratio when a valid denominator row exists for the code.
            if (
                record.severity_mode !== 'count'
                && Number(record.denominator) <= 0
                && risksWithValidDenominator.has(record.risk_code)
            ) {
                return;
            }

            let risk = byRisk.get(record.risk_code);
            if (!risk) {
                risk = {
                    risk_code: record.risk_code,
                    issue_count: 0,
                    amount_usd: 0,
                    numerator: 0,
                    denominator: 0,
                    dateValue: -1,
                    byDate: new Map()
                };
                byRisk.set(record.risk_code, risk);
            }
            mergeRecord(risk, record);

            const rowKey = JSON.stringify([record.risk_code, record.country_slug, record.program_name]);
            let row = byRow.get(rowKey);
            if (!row) {
                row = {
                    risk_code: record.risk_code,
                    country: record.country_slug,
                    program_name: record.program_name,
                    issue_count: 0,
                    amount_usd: 0,
                    numerator: 0,
                    denominator: 0,
                    dateValue: -1,
                    byDate: new Map()
                };
                byRow.set(rowKey, row);
            }
            mergeRecord(row, record);
        });

        const finish = item => {
            item.trend = trendFor(item);
            computeRiskMetrics(item);
            delete item.byDate;
            delete item.dateValue;
            return item;
        };

        return {
            byRisk: Array.from(byRisk.values()).map(finish),
            byRow: Array.from(byRow.values()).map(finish)
        };
    }

    function collectStatuses() {
        if (riskDefinitions.length === 0) {
            // Test databases and pre-definition deployments do not have the
            // definitions JSON; fall back to the filtered risk rows.
            return collectFilteredRisks().byRisk;
        }
        const byRisk = new Map(collectFilteredRisks().byRisk.map(item => [item.risk_code, item]));
        const definitions = riskDefinitions.filter(definition => {
            if (currentCategory !== 'all' && definition.category !== currentCategory) return false;
            if (selectedModule && (definition.module || '').toLowerCase() !== selectedModule) return false;
            return true;
        });
        return definitions.map(definition => {
            const existing = byRisk.get(definition.risk_code);
            if (existing) return existing;
            return computeRiskMetrics({
                risk_code: definition.risk_code,
                register_risk_id: definition.register_risk_id,
                risk_name: definition.name,
                module: definition.module,
                category: definition.category,
                description: definition.description,
                action: definition.action,
                threshold_info: definition.threshold,
                unit_label: definition.entity || '',
                issue_count: 0,
                amount_usd: 0,
                numerator: 0,
                denominator: 0,
                severity_mode: 'percentage',
                byDate: new Map(),
                trend: 'neutral'
            });
        });
    }

    // Initialize Timeline ECharts
    const timelineElement = document.getElementById('time-focus-chart');
    const timelineChart = timelineElement ? echarts.init(timelineElement, 'macarons') : null;

    window.addEventListener('resize', function () {
        if (timelineChart) timelineChart.resize();
    });

    function formatCount(val) {
        return d3.format(',')(val || 0);
    }

    function formatMoney(val) {
        return '$' + d3.format(',.0f')(val || 0);
    }

    function formatPercent(value) {
        return value === null || value === undefined ? '—' : `${d3.format(',.1f')(value)}%`;
    }

    function updateKPIs() {
        const statuses = collectStatuses();
        const flagged = statuses.filter(item => FLAGGED_STATUSES.has(item.severity));
        const totalEl = document.getElementById('total-issues');
        const critEl = document.getElementById('total-critical');
        if (totalEl) totalEl.textContent = formatCount(flagged.length);
        if (critEl) critEl.textContent = formatCount(statuses.filter(item => item.severity === 'critical').length);
    }

    function renderRagDistribution() {
        const bar = document.getElementById('rag-distribution-bar');
        const legend = document.getElementById('rag-distribution-legend');
        if (!bar || !legend) return;
        const statuses = collectStatuses();
        const counts = { critical: 0, warning: 0, caution: 0, normal: 0, no_data: 0 };
        statuses.forEach(item => {
            const key = counts[item.severity] === undefined ? 'no_data' : item.severity;
            counts[key] += 1;
        });
        const total = statuses.length || 1;
        const totalEl = document.getElementById('rag-total');
        if (totalEl) totalEl.textContent = `${formatCount(statuses.length)} ${gettext('indicators')}`;
        const order = ['critical', 'warning', 'caution', 'normal', 'no_data'];
        const colors = {
            critical: 'bg-unicef-red',
            warning: 'bg-unicef-orange',
            caution: 'bg-unicef-yellow',
            normal: 'bg-unicef-green',
            no_data: 'bg-black/20'
        };
        bar.innerHTML = order
            .filter(key => counts[key] > 0)
            .map(key => `<div class="${colors[key]}" style="width:${(counts[key] / total) * 100}%" title="${severityLabels[key]}: ${counts[key]}"></div>`)
            .join('');
        bar.setAttribute('aria-label', order.map(key => `${severityLabels[key]}: ${counts[key]}`).join(', '));
        legend.innerHTML = order.map(key => `
            <div class="flex items-center justify-between gap-2">
                <span class="flex items-center gap-1.5 font-semibold text-black">
                    <span class="w-2 h-2 rounded-full ${colors[key]}"></span>${severityLabels[key]}
                </span>
                <span class="tabular-nums text-black/70">${counts[key]} <span class="text-black/40">(${((counts[key] / total) * 100).toFixed(0)}%)</span></span>
            </div>`).join('');
    }

    function renderSeverityBadge(sev) {
        const badges = {
            critical: `<span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-bold bg-unicef-red text-white shadow-xs">${severityLabels.critical}</span>`,
            warning: `<span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-bold bg-unicef-orange text-black shadow-xs">${severityLabels.warning}</span>`,
            caution: `<span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-bold bg-unicef-yellow text-black shadow-xs">${severityLabels.caution}</span>`,
            normal: `<span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-bold bg-unicef-green text-white shadow-xs">${severityLabels.normal}</span>`,
            no_data: `<span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-bold bg-black/10 text-black/70 shadow-xs">${severityLabels.no_data}</span>`
        };
        return badges[sev] || `<span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-bold bg-black/10 text-black">${sev}</span>`;
    }

    function renderTrendBadge(trend) {
        if (trend === 'up') {
            return '<span class="inline-flex items-center gap-0.5 text-xs font-bold text-unicef-red" title="' + gettext('Increasing') + '"><span class="text-sm">↗</span> ' + gettext('Up') + '</span>';
        }
        if (trend === 'down') {
            return '<span class="inline-flex items-center gap-0.5 text-xs font-bold text-unicef-green" title="' + gettext('Decreasing') + '"><span class="text-sm">↘</span> ' + gettext('Down') + '</span>';
        }
        return '<span class="inline-flex items-center gap-0.5 text-xs font-semibold text-black/60" title="' + gettext('Neutral') + '"><span class="text-sm">—</span> ' + gettext('Stable') + '</span>';
    }

    function updateModuleBars() {
        const container = document.getElementById('module-distribution-list');
        const countBadge = document.getElementById('modules-monitored-count');
        if (!container) return;

        const statuses = collectStatuses();
        const byModule = {};
        statuses.forEach(item => {
            const key = (item.module || 'other').toLowerCase();
            if (!byModule[key]) byModule[key] = [];
            byModule[key].push(item);
        });
        const modData = Object.entries(byModule)
            .map(([key, items]) => ({ key, items, total: items.length }))
            .sort((a, b) => b.total - a.total);

        if (countBadge) {
            countBadge.textContent = `${modData.length} ${gettext('modules')}`;
        }

        if (modData.length === 0) {
            container.innerHTML = `<div class="text-xs text-black/60 py-3 text-center italic">${gettext('No active module issues')}</div>`;
            return;
        }

        const statusOrder = ['critical', 'warning', 'caution', 'normal', 'no_data'];
        const statusColors = {
            critical: 'bg-unicef-red',
            warning: 'bg-unicef-orange',
            caution: 'bg-unicef-yellow',
            normal: 'bg-unicef-green',
            no_data: 'bg-black/20'
        };

        container.innerHTML = modData.map(d => {
            const meta = moduleMeta[d.key] || {
                label: d.key.charAt(0).toUpperCase() + d.key.slice(1),
                icon: spriteIcon('layers')
            };
            const isSelected = selectedModule === d.key;
            const selectedClass = isSelected
                ? 'ring-2 ring-unicef-blue border-unicef-blue bg-white shadow-sm'
                : 'hover:bg-black/[0.03]';
            const counts = { critical: 0, warning: 0, caution: 0, normal: 0, no_data: 0 };
            d.items.forEach(item => { counts[item.severity] = (counts[item.severity] || 0) + 1; });
            const flagged = d.items.filter(item => FLAGGED_STATUSES.has(item.severity)).length;
            const segments = statusOrder
                .filter(key => counts[key] > 0)
                .map(key => `<div class="${statusColors[key]}" style="width:${(counts[key] / d.total) * 100}%" title="${severityLabels[key]}: ${counts[key]}"></div>`)
                .join('');

            return `
            <div class="p-2.5 rounded-lg cursor-pointer transition-all border border-black/10 ${selectedClass} module-bar-item" data-module="${d.key}">
                <div class="flex items-center justify-between text-xs mb-1.5 gap-2">
                    <div class="flex items-center gap-1.5 font-bold text-black min-w-0">
                        <span class="w-5 h-5 shrink-0 rounded bg-unicef-blue text-white inline-flex items-center justify-center">${meta.icon}</span>
                        <span class="truncate">${meta.label}</span>
                    </div>
                    <div class="text-black/80 font-bold tabular-nums shrink-0">
                        <span>${formatCount(d.total)}</span>
                        <span class="text-xs font-normal text-black/60 ml-1">${gettext('indicators')}</span>
                    </div>
                </div>
                <div class="w-full bg-black/5 rounded-full h-2 overflow-hidden flex">
                    ${segments}
                </div>
                <div class="mt-1 text-[11px] text-black/50">${flagged} ${gettext('flagged')} · ${d.total - flagged} ${gettext('normal or no data')}</div>
            </div>`;
        }).join('');

        container.querySelectorAll('.module-bar-item').forEach(el => {
            el.addEventListener('click', function () {
                const mod = this.dataset.module;
                if (selectedModule === mod) {
                    selectedModule = null;
                    moduleDimension.filterAll();
                } else {
                    selectedModule = mod;
                    moduleDimension.filter(mod);
                }
                updateAll();
            });
        });
    }

    function updateOperationalCards() {
        const container = document.getElementById('operational-modules-container');
        if (!container) return;

        const activeRisks = collectStatuses().filter(item => FLAGGED_STATUSES.has(item.severity));

        if (activeRisks.length === 0) {
            container.innerHTML = `
            <div class="bg-white rounded-lg shadow-sm border border-black/10 p-8 text-center">
                <div class="w-10 h-10 mx-auto mb-2 rounded bg-unicef-green text-white flex items-center justify-center">${spriteIcon('shield-check', 'h-5 w-5')}</div>
                <h4 class="text-sm font-bold text-black">${gettext('No flagged operational risks')}</h4>
                <p class="text-xs text-black/60 mt-1">${gettext('All indicators with data are within normal tolerances for the selected filters. Indicators without data are shown in the status distribution.')}</p>
            </div>`;
            return;
        }

        const byModule = {};
        activeRisks.forEach(risk => {
            const modKey = (risk.module || 'other').toLowerCase();
            if (!byModule[modKey]) byModule[modKey] = [];
            byModule[modKey].push(risk);
        });

        const html = Object.keys(byModule).map(modKey => {
            const meta = moduleMeta[modKey] || {
                label: modKey.toUpperCase(),
                subtitle: gettext('Operational metrics and bottlenecks'),
                icon: spriteIcon('layers'),
                badgeBg: 'bg-unicef-blue text-black'
            };
            const items = byModule[modKey].sort((a, b) => (STATUS_RANK[b.severity] || 0) - (STATUS_RANK[a.severity] || 0));

            const cardsHtml = items.map(v => {
                const unit = v.unit_label || gettext('issues');
                const pct = formatPercent(v.weightedPercentage);
                const denominator = Number(v.denominator) || 0;
                const numerator = Number(v.numerator) || 0;
                let metric;
                if (v.severity_mode === 'count') {
                    metric = `${formatCount(v.issue_count)} <span class="text-xs font-normal text-black/60">${unit}</span>`;
                } else if (v.severity_mode === 'amount' && Number(v.amount_usd) > 0) {
                    metric = `${formatMoney(v.amount_usd)} <span class="text-xs font-normal text-black/60">(${formatCount(v.issue_count)} ${unit}, ${pct})</span>`;
                } else {
                    const denominatorText = denominator > 0 ? formatCount(denominator) : '—';
                    metric = `${pct} <span class="text-xs font-normal text-black/60">(${formatCount(numerator)} / ${denominatorText} ${unit})</span>`;
                }
                const smallSample = v.smallSample
                    ? `<span class="inline-flex items-center rounded bg-black/5 px-1.5 py-0.5 text-[10px] font-bold text-black/60" title="${gettext('Count bands are used when the denominator is below 30')}">${gettext('Small sample')}</span>`
                    : '';
                const action = v.action || v.description || '';
                return `
                <div class="rounded-lg border p-3 border-l-4 transition-all shadow-sm bg-white border-l-4 ${v.severity === 'critical' ? 'border-unicef-red' : v.severity === 'warning' ? 'border-unicef-orange' : 'border-unicef-yellow'} flex flex-col justify-between">
                    <div class="flex items-start justify-between gap-2 mb-1.5">
                        <div class="min-w-0">
                            <h5 class="text-xs font-bold text-black leading-snug truncate" title="${escapeHtml(v.risk_name || v.risk_code)}">${v.register_risk_id ? v.register_risk_id + ' · ' : ''}${escapeHtml(v.risk_name || v.risk_code)}</h5>
                            <div class="mt-1 flex items-center gap-1.5 flex-wrap">${renderSeverityBadge(v.severity)}${smallSample}</div>
                        </div>
                        <div class="flex items-center gap-1 shrink-0">${renderTrendBadge(v.trend)}</div>
                    </div>
                    <div class="text-lg font-bold leading-none mb-2 tabular-nums">${metric}</div>
                    <div class="space-y-1 text-[11px] leading-snug text-black/60">
                        <p class="line-clamp-1" title="${escapeHtml(v.threshold_info || '')}"><span class="font-bold text-black/70">${gettext('Threshold')}:</span> ${escapeHtml(v.threshold_info || '—')}</p>
                        <p class="line-clamp-2" title="${escapeHtml(action)}"><span class="font-bold text-black/70">${gettext('Action')}:</span> ${escapeHtml(action || '—')}</p>
                    </div>
                </div>`;
            }).join('');

            return `
            <div class="bg-white rounded-lg shadow-sm border border-black/10 p-3.5 transition-all">
                <div class="flex flex-wrap items-center justify-between gap-2 pb-2.5 mb-3 border-b border-black/5">
                    <div class="flex items-center gap-2">
                        <span class="w-7 h-7 shrink-0 rounded bg-unicef-blue text-white inline-flex items-center justify-center">${meta.icon}</span>
                        <div>
                            <h4 class="text-sm font-bold uppercase tracking-wider text-black leading-tight">${meta.label}</h4>
                            <p class="text-xs text-black/60">${meta.subtitle}</p>
                        </div>
                    </div>
                    <span class="text-xs font-bold px-2.5 py-0.5 rounded-full ${meta.badgeBg}">
                        ${formatCount(items.length)} ${gettext('indicators')}
                    </span>
                </div>
                <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
                    ${cardsHtml}
                </div>
            </div>`;
        }).join('');

        container.innerHTML = html;
    }

    function updateTopTable() {
        const rows = collectFilteredRisks().byRow
            .filter(v => FLAGGED_STATUSES.has(v.severity))
            .sort((a, b) => (STATUS_RANK[b.severity] || 0) - (STATUS_RANK[a.severity] || 0) || b.issue_count - a.issue_count);

        const tableBody = document.getElementById('risk-top-table');
        if (!tableBody) return;

        tableBody.innerHTML = rows.map(v => {
            const pct = v.severity_mode === 'count' ? '—' : formatPercent(v.weightedPercentage);
            const denominator = Number(v.denominator) || 0;
            const denominatorText = denominator <= 0
                ? '—'
                : v.severity_mode === 'amount'
                    ? formatMoney(denominator)
                    : formatCount(denominator);
            const amount = Number(v.amount_usd) > 0 ? formatMoney(v.amount_usd) : '—';
            const smallSample = v.smallSample
                ? `<span class="ml-1 inline-flex rounded bg-black/5 px-1 py-0.5 text-[10px] font-bold text-black/60" title="${gettext('Count bands are used when the denominator is below 30')}">${gettext('Small sample')}</span>`
                : '';
            const action = v.action || '—';
            return `<tr class="hover:bg-black/[0.03] transition-colors align-top">
                <td class="py-2.5 px-3 font-bold text-black text-xs whitespace-nowrap">${escapeHtml(v.register_risk_id || '—')}</td>
                <td class="py-2.5 px-3 font-semibold text-black text-xs min-w-[220px]">${escapeHtml(v.risk_name || v.risk_code)}</td>
                <td class="py-2.5 px-3 text-black/70 text-xs whitespace-nowrap">${escapeHtml(formatCountry(v.country))}</td>
                <td class="py-2.5 px-3 text-black/70 text-xs">${escapeHtml(v.module || '—')}</td>
                <td class="py-2.5 px-3 text-black/70 text-xs">${escapeHtml(v.program_name || '—')}</td>
                <td class="py-2.5 px-3 text-center">${renderSeverityBadge(v.severity)}</td>
                <td class="py-2.5 px-3 text-center">${renderTrendBadge(v.trend)}</td>
                <td class="py-2.5 px-3 text-right font-semibold text-black/80 text-xs tabular-nums whitespace-nowrap">${pct}${smallSample}</td>
                <td class="py-2.5 px-3 text-right font-semibold text-black/80 text-xs tabular-nums whitespace-nowrap">${formatCount(v.issue_count)}</td>
                <td class="py-2.5 px-3 text-right font-semibold text-black/80 text-xs tabular-nums whitespace-nowrap">${amount}</td>
                <td class="py-2.5 px-3 text-right font-semibold text-black/80 text-xs tabular-nums whitespace-nowrap">${denominatorText}</td>
                <td class="py-2.5 px-3 text-black/60 text-[11px] max-w-[220px]"><span class="line-clamp-2" title="${escapeHtml(v.threshold_info || '')}">${escapeHtml(v.threshold_info || '—')}</span></td>
                <td class="py-2.5 px-3 text-black/60 text-[11px] max-w-[220px]"><span class="line-clamp-2" title="${escapeHtml(action)}">${escapeHtml(action)}</span></td>
            </tr>`;
        }).join('');
    }

    function updateAll() {
        updateKPIs();
        renderRagDistribution();
        updateModuleBars();
        updateOperationalCards();
        updateTopTable();

        // Flagged-indicator timeline: one count per indicator, not a sum of
        // incompatible issue types.
        if (timelineChart) {
            const dayMap = new Map();
            ndx.allFiltered().forEach(record => {
                if (!record.risk_code || !(Number(record.issue_count) > 0)) return;
                const key = d3.timeDay(record.date).getTime();
                if (!dayMap.has(key)) dayMap.set(key, new Set());
                dayMap.get(key).add(record.risk_code);
            });
            const timelineData = Array.from(dayMap.entries())
                .map(([time, codes]) => [time, codes.size])
                .sort((a, b) => a[0] - b[0]);

            timelineChart.setOption({
                tooltip: {
                    trigger: 'axis',
                    formatter: function (params) {
                        const date = new Date(params[0].value[0]);
                        return `${d3.timeFormat('%B %d, %Y')(date)}<br/><b>${formatCount(params[0].value[1])}</b> ${gettext('indicators flagged')}`;
                    }
                },
                toolbox: {
                    show: true,
                    right: 10,
                    top: 0,
                    feature: {
                        saveAsImage: {
                            show: true,
                            title: gettext('Download PNG'),
                            name: 'risk_timeline',
                            pixelRatio: 2,
                            backgroundColor: '#ffffff'
                        }
                    }
                },
                grid: { top: 15, bottom: 25, left: 45, right: 15 },
                xAxis: { type: 'time', axisLabel: { color: 'rgba(0,0,0,0.6)', fontSize: 11, formatter: value => d3.timeFormat('%b %y')(new Date(value)) } },
                yAxis: {
                    type: 'value',
                    axisLabel: { color: 'rgba(0,0,0,0.6)', fontSize: 11 },
                    splitLine: { lineStyle: { type: 'dashed', color: 'rgba(0,0,0,0.08)' } }
                },
                series: [{
                    name: gettext('Indicators'),
                    type: 'bar',
                    data: timelineData,
                    itemStyle: { color: '#00AEEF', borderRadius: [2, 2, 0, 0] },
                    barMaxWidth: 16
                }]
            }, { notMerge: true });
        }
    }

    // --- Load Data ---
    async function loadRange(startDate, endDate) {
        setRiskLoadingState('loading');
        try {
            const from = timeFilter.formatDateStr(startDate);
            const to = timeFilter.formatDateStr(endDate);
            const url = `${window.DASHBOARD_CONFIG.endpoint}?date_from=${from}&date_to=${to}&dashboard=risk`;
            const response = await fetch(url, {
                credentials: 'same-origin',
                headers: {
                    'Accept': 'application/json',
                    'X-Requested-With': 'XMLHttpRequest'
                }
            });

            if (!response.ok) {
                if (response.status === 403) {
                    console.error('Authentication required. Please log in.');
                    setRiskLoadingState('error');
                    return;
                }
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();

            const dateFormat = d3.timeParse('%Y-%m-%d');
            data.forEach(d => {
                d.date = dateFormat(d.date);
                d.issue_count = +d.issue_count;
                d.amount_usd = +d.amount_usd || 0;
                d.numerator = +d.numerator || 0;
                d.denominator = +d.denominator || 0;
                d.caution_threshold = d.caution_threshold === null || d.caution_threshold === undefined ? null : +d.caution_threshold;
                d.warning_threshold = d.warning_threshold === null || d.warning_threshold === undefined ? null : +d.warning_threshold;
                d.critical_threshold = d.critical_threshold === null || d.critical_threshold === undefined ? null : +d.critical_threshold;
                d.severity_mode = d.severity_mode || 'percentage';
                d.action = d.action || '';
                d.register_risk_id = d.register_risk_id || '';
                d.percentage = d.percentage === null || d.percentage === undefined ? null : +d.percentage;
                d.severity = d.severity || 'normal';
                d.trend = d.trend || 'neutral';
                d.module = d.module || '';
                d.program_name = d.program_name || '';
                d.category = d.category || '';
                d.risk_code = d.risk_code || d.dimension_value || '';
                d.description = d.description || '';
                d.unit_label = d.unit_label || '';
            });

            dateDimension.filterAll();
            ndx.remove();
            ndx.add(data);
            if (window.HopeChart && window.HopeChart.setDataAsOf) {
                window.HopeChart.setDataAsOf(data);
            }

            timeFilter.setBuffer(startDate, endDate);
            populateFilters(data);
            updateAll();
            setRiskLoadingState('ready');
        } catch (error) {
            console.error('Error loading risk data:', error);
            setRiskLoadingState('error');
        }
    }

    // --- Time Filter Controller ---
    const timeFilter = new DashboardTimeFilter({
        defaultPreset: 'last_12_months',
        onFilterChange: (startDate, endDate) => {
            if (timeFilter.isWithinBuffer(startDate, endDate)) {
                dateDimension.filterRange([startDate, endDate]);
                updateAll();
            } else {
                loadRange(startDate, endDate);
            }
        }
    });

    if (riskLoadingRetry) {
        riskLoadingRetry.addEventListener('click', () => {
            loadRange(timeFilter.currentRange.start, timeFilter.currentRange.end);
        });
    }

    // --- Category Tabs ---
    const categoryTabs = document.querySelectorAll('.risk-category-tab');
    categoryTabs.forEach(btn => {
        btn.addEventListener('click', function () {
            currentCategory = this.dataset.category;
            categoryTabs.forEach(b => {
                b.classList.remove('bg-unicef-blue-dark', 'text-white', 'border-unicef-blue-dark', 'active-category');
                b.classList.add('bg-black/5', 'text-black/70');
            });
            this.classList.add('bg-unicef-blue-dark', 'text-white', 'border-unicef-blue-dark', 'active-category');
            this.classList.remove('bg-black/5', 'text-black/70');

            if (currentCategory === 'all') {
                categoryDimension.filterAll();
            } else {
                categoryDimension.filter(currentCategory);
            }
            updateAll();
        });
    });

    // --- Country / Programme filters (searchable, single-select) ---
    function escapeHtml(value) {
        return String(value == null ? '' : value)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    function normaliseText(value) {
        return String(value == null ? '' : value)
            .normalize('NFD')
            .replace(/[\u0300-\u036f]/g, '')
            .toLowerCase();
    }

    function formatCountry(slug) {
        return String(slug || '')
            .split('-')
            .filter(Boolean)
            .map(part => part.charAt(0).toUpperCase() + part.slice(1))
            .join(' ');
    }

    function createCombobox(config) {
        const { input, list, clearButton, onSelect } = config;
        if (!input || !list) return null;

        let items = [];
        let visible = [];
        let activeIndex = -1;
        let selectedValue = '';
        let selectedLabel = '';
        let currentQuery = '';
        let expanded = false;

        function syncClearButton() {
            if (clearButton) clearButton.style.display = selectedValue ? 'flex' : 'none';
        }

        function setExpanded(value) {
            expanded = value;
            input.setAttribute('aria-expanded', value ? 'true' : 'false');
            list.classList.toggle('hidden', !value);
        }

        function render(nextQuery) {
            if (nextQuery !== undefined) currentQuery = nextQuery;
            const query = normaliseText(currentQuery);
            visible = items.filter(item => !query || normaliseText(item.label).includes(query));

            if (!visible.length) {
                activeIndex = -1;
                list.innerHTML = `<li class="px-3 py-2 text-black/60" role="presentation">${escapeHtml(gettext('No matching results'))}</li>`;
                input.removeAttribute('aria-activedescendant');
                return;
            }

            if (activeIndex < 0 || activeIndex >= visible.length) activeIndex = 0;
            list.innerHTML = visible.map((item, index) => {
                const isActive = index === activeIndex;
                const isSelected = item.value === selectedValue;
                return `<li id="${list.id}-option-${index}" role="option" data-index="${index}" aria-selected="${isSelected}" title="${escapeHtml(item.label)}" class="cursor-pointer truncate px-3 py-1.5 ${isActive ? 'bg-unicef-blue text-black' : 'text-black/80'} ${isSelected ? 'font-bold' : ''}">${escapeHtml(item.label)}</li>`;
            }).join('');
            input.setAttribute('aria-activedescendant', `${list.id}-option-${activeIndex}`);
        }

        function scrollActiveIntoView() {
            const option = list.querySelector(`[data-index="${activeIndex}"]`);
            if (option && option.scrollIntoView) option.scrollIntoView({ block: 'nearest' });
        }

        function open() {
            if (!items.length) return;
            render('');
            setExpanded(true);
            scrollActiveIntoView();
        }

        function close() {
            setExpanded(false);
            input.value = selectedLabel;
        }

        function select(index) {
            const item = visible[index];
            if (!item) return;
            selectedValue = item.value;
            selectedLabel = item.label;
            input.value = item.label;
            syncClearButton();
            setExpanded(false);
            onSelect(item.value);
        }

        function clear() {
            selectedValue = '';
            selectedLabel = '';
            input.value = '';
            syncClearButton();
            setExpanded(false);
            onSelect('');
        }

        function setItems(nextItems) {
            items = nextItems.slice();
            const match = items.find(item => item.value === selectedValue);
            if (match) {
                selectedLabel = match.label;
            } else {
                selectedValue = '';
                selectedLabel = '';
            }
            input.value = selectedLabel;
            syncClearButton();
        }

        input.addEventListener('focus', open);
        input.addEventListener('input', () => {
            activeIndex = 0;
            render(input.value);
            setExpanded(true);
            scrollActiveIntoView();
        });
        input.addEventListener('keydown', event => {
            if (event.key === 'ArrowDown') {
                event.preventDefault();
                if (!expanded) { open(); return; }
                activeIndex = Math.min(activeIndex + 1, visible.length - 1);
                render();
                scrollActiveIntoView();
            } else if (event.key === 'ArrowUp') {
                event.preventDefault();
                activeIndex = Math.max(activeIndex - 1, 0);
                render();
                scrollActiveIntoView();
            } else if (event.key === 'Enter') {
                if (expanded) { event.preventDefault(); select(activeIndex); }
            } else if (event.key === 'Escape') {
                if (expanded) { event.preventDefault(); close(); }
            } else if (event.key === 'Tab') {
                close();
            }
        });
        list.addEventListener('mousedown', event => {
            event.preventDefault();
            const option = event.target.closest('[data-index]');
            if (option) select(Number(option.dataset.index));
        });
        if (clearButton) {
            clearButton.addEventListener('mousedown', event => event.preventDefault());
            clearButton.addEventListener('click', event => {
                event.preventDefault();
                clear();
            });
        }
        document.addEventListener('mousedown', event => {
            if (expanded && !list.contains(event.target) && event.target !== input) close();
        });

        syncClearButton();
        return { setItems };
    }

    const programCombobox = createCombobox({
        input: document.getElementById('program-filter-input'),
        list: document.getElementById('program-filter-list'),
        clearButton: document.getElementById('program-filter-clear'),
        onSelect: value => {
            currentProgram = value || 'all';
            if (value) programDimension.filter(value);
            else programDimension.filterAll();
            updateAll();
        }
    });

    const countryCombobox = createCombobox({
        input: document.getElementById('country-filter-input'),
        list: document.getElementById('country-filter-list'),
        clearButton: document.getElementById('country-filter-clear'),
        onSelect: value => {
            currentCountry = value || 'all';
            if (value) countryDimension.filter(value);
            else countryDimension.filterAll();
            updateAll();
        }
    });

    function populateFilters(data) {
        const programs = Array.from(new Set(data.map(d => d.program_name).filter(Boolean)))
            .sort((a, b) => a.localeCompare(b));
        const countries = Array.from(new Set(data.map(d => d.country_slug).filter(Boolean)))
            .sort((a, b) => formatCountry(a).localeCompare(formatCountry(b)));

        if (currentProgram !== 'all' && !programs.includes(currentProgram)) {
            currentProgram = 'all';
            programDimension.filterAll();
        }
        if (currentCountry !== 'all' && !countries.includes(currentCountry)) {
            currentCountry = 'all';
            countryDimension.filterAll();
        }

        if (programCombobox) programCombobox.setItems(programs.map(name => ({ value: name, label: name })));
        if (countryCombobox) countryCombobox.setItems(countries.map(slug => ({ value: slug, label: formatCountry(slug) })));
    }

    loadRange(timeFilter.currentRange.start, timeFilter.currentRange.end);
});
