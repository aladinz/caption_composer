// Caption Composer - Web Interface JavaScript

// Get DOM elements
const tickerInput = document.getElementById('tickerInput');
const analyzeBtn = document.getElementById('analyzeBtn');
const accountSizeInput = document.getElementById('accountSize');
const riskPercentInput = document.getElementById('riskPercent');
const buyingPowerInput = document.getElementById('buyingPower');
const minRewardRiskInput = document.getElementById('minRewardRisk');
const maxEntryAtrInput = document.getElementById('maxEntryAtr');
const loading = document.getElementById('loading');
const error = document.getElementById('error');
const errorMessage = document.getElementById('errorMessage');
const results = document.getElementById('results');

// Add event listeners
analyzeBtn.addEventListener('click', analyzeTicker);
tickerInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        analyzeTicker();
    }
});

// Main function to analyze ticker
async function analyzeTicker() {
    const ticker = tickerInput.value.trim().toUpperCase();
    
    // Validate input
    if (!ticker) {
        showError('Please enter a ticker symbol');
        return;
    }
    
    if (ticker.length > 10) {
        showError('Ticker symbol too long (max 10 characters)');
        return;
    }
    
    // Show loading, hide error and results
    loading.classList.remove('hidden');
    error.classList.add('hidden');
    results.classList.add('hidden');
    
    try {
        // Fetch data from API
        const accountSize = encodeURIComponent(accountSizeInput.value || '100000');
        const riskPercent = encodeURIComponent(riskPercentInput.value || '1');
        const buyingPower = encodeURIComponent(buyingPowerInput.value || accountSizeInput.value || '100000');
        const minRewardRisk = encodeURIComponent(minRewardRiskInput.value || '2');
        const maxEntryAtr = encodeURIComponent(maxEntryAtrInput.value || '1.25');
        const response = await fetch(
            `/api/caption/${ticker}?account_size=${accountSize}&risk_percent=${riskPercent}` +
            `&buying_power=${buyingPower}&min_reward_risk=${minRewardRisk}&max_entry_atr=${maxEntryAtr}`
        );
        const data = await response.json();
        
        // Hide loading
        loading.classList.add('hidden');
        
        // Check for errors
        if (!response.ok || data.error) {
            showError(data.message || 'Failed to fetch data');
            return;
        }
        
        // Display results
        displayResults(data);
        
    } catch (err) {
        loading.classList.add('hidden');
        showError('Network error. Please check your connection and try again.');
        console.error('Error:', err);
    }
}

// Display results
function displayResults(data) {
    // Market Data
    document.getElementById('ticker').textContent = data.ticker || 'N/A';
    document.getElementById('price').textContent = formatPrice(data.price);
    document.getElementById('rsi').textContent = formatNumber(data.rsi);
    document.getElementById('motif').textContent = `${data.emoji} ${data.motif} (${data.archetype})`;
    document.getElementById('dataProvenance').textContent =
        `Source: ${data.data_source || 'Unknown'} | Daily bar date: ${data.market_data_as_of || 'Unknown'} | Retrieved: ${data.fetched_at || 'Unknown'}`;
    const dataWarning = document.getElementById('dataWarning');
    dataWarning.textContent = 'Warning: market data is stale, simulated, or of unknown age. Do not rely on its signals.';
    dataWarning.classList.toggle('hidden', data.stale_data === false);
    
    // Analyst Consensus
    const rating = document.getElementById('rating');
    rating.textContent = formatRating(data.consensus_rating);
    rating.className = 'value rating ' + (data.consensus_rating || 'hold').toLowerCase().replace(' ', '_');
    
    document.getElementById('target').textContent = formatPriceTarget(data.price, data.target_price);
    document.getElementById('numAnalysts').textContent = data.num_analysts || '0';
    
    // Earnings Calendar
    document.getElementById('earningsDate').textContent = data.earnings_date || 'Not available';
    document.getElementById('daysToEarnings').textContent = 
        data.days_to_earnings !== null && data.days_to_earnings !== undefined 
        ? `${data.days_to_earnings} days` 
        : 'N/A';
    
    // Swing trade plans
    const unifiedForLevels = data.unified_decision?.status || '⚪ UNAVAILABLE';
    document.getElementById('levelsStatusLabel').textContent = unifiedForLevels;
    applyUnifiedStatus(document.getElementById('levelsStatusLabel'), unifiedForLevels);
    document.getElementById('levelsStatusReason').textContent =
        data.levels_reason || 'Strategic levels are held until a fresh bullish or bearish setup is confirmed.';
    const confirmationStatus = data.confirmation_status || {};
    const confirmationDetail = document.getElementById('confirmationDetail');
    if (confirmationStatus.previous_rsi !== undefined && confirmationStatus.previous_rsi !== null) {
        confirmationDetail.textContent =
            `Previous RSI: ${confirmationStatus.previous_rsi.toFixed(2)} | Current RSI: ${confirmationStatus.current_rsi !== null ? confirmationStatus.current_rsi.toFixed(2) : 'Unavailable'}`;
    } else if (confirmationStatus.reason) {
        confirmationDetail.textContent = confirmationStatus.reason;
    } else {
        confirmationDetail.textContent = 'Waiting for completed-bar confirmation.';
    }
    const preliminaryPlans = data.preliminary_plans || {};
    const fillTradePlan = (side, plan) => {
        const prefix = side === 'long' ? 'long' : 'short';
        const planStatus = document.getElementById(`${prefix}PlanStatus`);
        const setup = confirmationStatus.setup || {};
        const matchingDirection = side === 'long' ? 'long' : 'short';
        const candidates = setup.direction === matchingDirection
            ? (side === 'long'
                ? (confirmationStatus.long_candidates || [])
                : (confirmationStatus.short_candidates || []))
            : [];
        const strongest = candidates[0];
        const hasLevels = strongest && plan && plan.entry && plan.exit && plan.stop_loss;
        if (setup.direction && setup.direction !== matchingDirection) {
            planStatus.textContent = 'NOT APPLICABLE';
            planStatus.className = 'plan-status plan-status-reject';
        } else if (strongest && !strongest.confirmed) {
            planStatus.textContent = hasLevels
                ? 'WAIT — PRELIMINARY'
                : 'WAIT — CONFIRMATION PENDING';
            planStatus.className = 'plan-status plan-status-watch';
        } else if (plan && plan.status === 'AVOID') {
            planStatus.textContent = 'AVOID';
            planStatus.className = 'plan-status plan-status-reject';
        } else if (plan && plan.status === 'WAIT') {
            if (strongest?.confirmed) {
                planStatus.textContent = 'WAIT — PRELIMINARY';
            } else {
                planStatus.textContent = 'WAIT — CONFIRMATION PENDING';
            }
            planStatus.className = 'plan-status plan-status-watch';
        } else if (!strongest) {
            planStatus.textContent = 'NOT CREDIBLE';
            planStatus.className = 'plan-status plan-status-reject';
        } else if (!strongest.confirmed) {
            if (hasLevels) {
                planStatus.textContent = 'WAIT — PRELIMINARY';
                planStatus.className = 'plan-status plan-status-watch';
            } else {
                planStatus.textContent = 'WAIT — CONFIRMATION PENDING';
                planStatus.className = 'plan-status plan-status-watch';
            }
        } else if (hasLevels) {
            planStatus.textContent = 'EXECUTION CANDIDATE';
            planStatus.className = 'plan-status plan-status-watch';
        } else {
            planStatus.textContent = 'NOT CREDIBLE';
            planStatus.className = 'plan-status plan-status-reject';
        }
        document.getElementById(`${prefix}Entry`).textContent = hasLevels ? formatPrice(plan.entry) : 'Unavailable';
        document.getElementById(`${prefix}Target`).textContent = hasLevels ? formatPrice(plan.exit) : 'Unavailable';
        document.getElementById(`${prefix}Stop`).textContent = hasLevels ? formatPrice(plan.stop_loss) : 'Unavailable';
        document.getElementById(`${prefix}RR`).textContent =
            hasLevels && plan.reward_to_risk != null ? `${plan.reward_to_risk.toFixed(2)}:1` : 'Unavailable';
        document.getElementById(`${prefix}Position`).textContent =
            plan && plan.status === 'AVOID'
                ? 'No position — trade avoided'
                : hasLevels
                    ? `${plan.position_shares || 0} shares (${formatPrice(plan.position_value)})`
                    : 'Unavailable';
        document.getElementById(`${prefix}Holding`).textContent =
            hasLevels ? (plan.expected_holding_period || 'Unavailable') : 'Unavailable';
        if (setup.direction && setup.direction !== matchingDirection) {
            document.getElementById(`${prefix}Confirmation`).textContent =
                `No ${side} confirmation applies to the active ${setup.direction === 'long' ? 'bullish' : 'bearish'} setup.`;
            document.getElementById(`${prefix}Rejection`).textContent =
                `Not applicable: ${side} plan excluded from a ${setup.direction === 'long' ? 'bullish' : 'bearish'} setup.`;
        } else {
            document.getElementById(`${prefix}Confirmation`).textContent =
                strongest ? strongest.confirmation : `No credible ${side} setup or confirmation requirement identified.`;
            document.getElementById(`${prefix}Rejection`).textContent =
                plan && plan.status !== 'WAIT' && plan.reason && plan.reason !== 'Realistic technical plan validated'
                    ? `Rejected: ${plan.reason}`
                    : '';
        }
    };
    fillTradePlan('long', preliminaryPlans.long);
    fillTradePlan('short', preliminaryPlans.short);
    const levelsStatus = document.getElementById('levelsStatus');
    levelsStatus.classList.remove('status-active', 'status-pending', 'status-avoided');
    if (data.technical_confirmation === 'bullish' || data.technical_confirmation === 'bearish') {
        levelsStatus.classList.add('status-active');
    } else if (data.stale_data) {
        levelsStatus.classList.add('status-avoided');
    } else {
        levelsStatus.classList.add('status-pending');
    }
    const readiness = data.trade_readiness || {};
    const unified = data.unified_decision || {};
    const unifiedStatus = unified.status || '⚪ UNAVAILABLE';
    applyUnifiedStatus(document.getElementById('readinessStatus'), unifiedStatus);
    document.getElementById('readinessScore').textContent =
        readiness.score === undefined ? 'N/A' : `${readiness.score.toFixed(1)} / 100`;
    document.getElementById('readinessGrade').textContent = readiness.grade || 'D';
    document.getElementById('setupType').textContent =
        (readiness.setup_type || 'none').replace('_', ' ');
    document.getElementById('readinessStatus').textContent = unifiedStatus;

    const breakdownContainer = document.getElementById('readinessBreakdown');
    breakdownContainer.innerHTML = '';
    const breakdown = readiness.breakdown || {};
    const weights = readiness.weights || {};
    Object.keys(weights).forEach(key => {
        const row = document.createElement('div');
        row.className = 'readiness-row';
        const label = key.replace(/_/g, ' ').replace(/\b\w/g, letter => letter.toUpperCase());
        row.textContent = `${label}: ${(breakdown[key] || 0).toFixed(1)} / ${weights[key].toFixed(1)}`;
        breakdownContainer.appendChild(row);
    });

    const passed = readiness.safeguards_passed || [];
    const failed = readiness.safeguards_failed || [];
    document.getElementById('readinessSafeguards').textContent =
        `Passed: ${passed.length ? passed.join('; ') : 'none'} | Failed: ${failed.length ? failed.join('; ') : 'none'}`;

    const decision = data.ceremonial_decision_card || {};
    const decisionStatus = decision.unified_status || data.unified_decision?.status || '🟠 WAIT';
    const decisionElement = document.getElementById('decisionValue');
    decisionElement.textContent = decisionStatus;
    applyUnifiedStatus(decisionElement, decisionStatus);
    document.getElementById('decisionSetup').textContent = decision.setup_type || 'No confirmed setup';
    document.getElementById('decisionGrade').textContent = decision.trade_grade || 'D';
    document.getElementById('decisionScore').textContent =
        decision.readiness_score === undefined ? 'N/A' : `${decision.readiness_score.toFixed(1)} / 100`;
    document.getElementById('decisionMarket').textContent =
        `Regime: ${decision.market_regime || 'Unavailable'} | Technical trend: ${decision.technical_trend || 'Unavailable'} | Multi-timeframe: ${decision.multi_timeframe || 'Unavailable'}`;
    document.getElementById('decisionPosture').textContent =
        decision.strategic_posture || 'Preserve capital and await confirmation.';
    document.getElementById('decisionConfirmation').textContent =
        decision.required_confirmation || 'No explicit confirmation is available.';
    document.getElementById('decisionRisks').textContent =
        (decision.primary_risks || ['No quantified risks available']).join(' ');
    document.getElementById('decisionWisdom').textContent =
        decision.strategic_wisdom || 'Let discipline precede action.';
    document.getElementById('decisionPoem').textContent =
        decision.poetic_echo || 'Listen before acting.';
    document.getElementById('disciplineCheck').textContent =
        `Discipline Check: ${decision.discipline_check || 'Have I honored my stop and invalidation conditions?'}`;
    document.getElementById('decisionValue').dataset.decision = decision.decision || 'WAIT';

    const engines = data.engine_outputs || {};
    const quantitative = engines.quantitative || {};
    const quantSafeguards = quantitative.safeguards || {};
    document.getElementById('quantitativeEngine').textContent =
        `Authority: Quantitative | Readiness: ${quantSafeguards.ready ? 'Ready' : 'Blocked'} | Failed safeguards: ${quantSafeguards.failed && quantSafeguards.failed.length ? quantSafeguards.failed.join('; ') : 'none'}`;

    const ai = engines.ai_interpretation || {};
    document.getElementById('aiOpportunities').textContent =
        `Opportunities: ${(ai.opportunities || ['Unavailable']).join(' ')}`;
    document.getElementById('aiRisks').textContent =
        `Risks: ${(ai.risks || ['Unavailable']).join(' ')}`;
    document.getElementById('aiConflicts').textContent =
        `Conflicting signals: ${(ai.conflicts || ['Unavailable']).join(' ')}`;

    const ceremonial = engines.ceremonial || {};
    document.getElementById('ceremonialEngine').textContent =
        `${ceremonial.emoji || ''} ${ceremonial.motif || 'Unknown'} — ${ceremonial.archetype || 'observer'} | ${ceremonial.wisdom || 'Patience before action.'}`;

    // Advanced intelligence
    const regime = data.market_regime || {};
    const regimeValue = regime.regime || 'Unavailable';
    const regimeElement = document.getElementById('regime');
    regimeElement.textContent = regimeValue;
    applyStateClass(regimeElement, regimeValue);
    document.getElementById('regimeComponents').innerHTML =
        `<span>SPY: ${semanticLabel(regime.SPY)}</span> <span class="muted-divider">|</span> ` +
        `<span>QQQ: ${semanticLabel(regime.QQQ)}</span> <span class="muted-divider">|</span> ` +
        `<span>VIX: ${semanticLabel(regime.VIX)}${regime.vix ? ` (${escapeHtml(regime.vix.toFixed(2))})` : ''}</span>`;

    const mtf = data.multi_timeframe || {};
    const mtfValue = mtf.alignment || 'Unavailable';
    const mtfElement = document.getElementById('mtfAlignment');
    mtfElement.textContent = mtfValue;
    applyStateClass(mtfElement, mtfValue);
    const timeframes = mtf.timeframes || {};
    document.getElementById('mtfTimeframes').innerHTML =
        `Weekly: ${semanticLabel(timeframes.Weekly)} <span class="muted-divider">|</span> ` +
        `Daily: ${semanticLabel(timeframes.Daily)} <span class="muted-divider">|</span> ` +
        `4H: ${semanticLabel(timeframes['4H'])} <span class="muted-divider">|</span> ` +
        `1H: ${semanticLabel(timeframes['1H'])}`;

    const structure = data.market_structure || {};
    const trendValue = structure.trend || 'Unavailable';
    const trendElement = document.getElementById('structureTrend');
    trendElement.textContent = trendValue;
    applyStateClass(trendElement, trendValue);
    const structureValue = structure.structure || 'Unavailable';
    const structureElement = document.getElementById('structureState');
    structureElement.textContent = structureValue;
    applyStateClass(structureElement, structureValue);
    document.getElementById('trendLevels').textContent =
        `20 EMA: ${formatPrice(structure.ema20)} | 50 SMA: ${formatPrice(structure.sma50)} | 200 SMA: ${formatPrice(structure.sma200)}`;

    const momentum = data.momentum || {};
    document.getElementById('momentumDetails').innerHTML =
        `RSI: <strong>${escapeHtml(formatNumber(momentum.rsi))}</strong> ` +
        `(${semanticLabel(momentum.rsi_direction)}) <span class="muted-divider">|</span> ` +
        `MACD: ${semanticLabel(momentum.macd)} <span class="muted-divider">|</span> ` +
        `Reversal: ${semanticLabel(momentum.reversal_confirmation || 'None')}`;

    const volume = data.volume_intelligence || {};
    document.getElementById('volumeDetails').innerHTML =
        `Relative volume: <strong>${volume.relative_volume === null || volume.relative_volume === undefined ? '—' : `${volume.relative_volume.toFixed(2)}x`}</strong> ` +
        `(${semanticLabel(volume.status)}) <span class="muted-divider">|</span> ` +
        `${semanticLabel(volume.pressure)}`;

    const sector = data.sector_strength || {};
    document.getElementById('sectorDetails').innerHTML =
        sector.status === 'Unavailable'
        ? '<span class="state-unavailable">Relative performance unavailable</span>'
        : `${semanticLabel(sector.status)} <span class="muted-divider">|</span> ` +
          `20D ticker: <strong>${escapeHtml(formatPercent(sector.ticker_20d))}</strong> <span class="muted-divider">|</span> ` +
          `20D SPY: <strong>${escapeHtml(formatPercent(sector.spy_20d))}</strong> <span class="muted-divider">|</span> ` +
          `Relative: <strong>${escapeHtml(formatPercent(sector.relative))}</strong>`;

    document.getElementById('supportResistance').innerHTML =
        `Support: <strong class="state-bearish">${escapeHtml(formatPrice(structure.support))}</strong> <span class="muted-divider">|</span> ` +
        `Resistance: <strong class="state-bullish">${escapeHtml(formatPrice(structure.resistance))}</strong> <span class="muted-divider">|</span> ` +
        `Swing Low: ${escapeHtml(formatPrice(structure.swing_low))} <span class="muted-divider">|</span> ` +
        `Swing High: ${escapeHtml(formatPrice(structure.swing_high))}`;

    const earningsRisk = data.earnings_risk || {};
    document.getElementById('earningsRisk').innerHTML =
        `${semanticLabel(earningsRisk.risk)} <span class="muted-divider">|</span> 30-day holding window` +
        `${earningsRisk.date ? ` <span class="muted-divider">|</span> Earnings: ${escapeHtml(earningsRisk.date)}` : ''}`;
    
    // Market Outlook
    const unifiedForDisplay = data.unified_decision?.status || '⚪ UNAVAILABLE';
    const sentimentElement = document.getElementById('sentiment');
    sentimentElement.textContent = unifiedForDisplay;
    applyUnifiedStatus(sentimentElement, unifiedForDisplay);
    document.getElementById('trend').textContent = data.trend || 'N/A';
    const actionElement = document.getElementById('action');
    actionElement.textContent = unifiedForDisplay;
    applyUnifiedStatus(actionElement, unifiedForDisplay);
    document.getElementById('outlook').textContent = data.outlook_description || 'N/A';
    document.getElementById('aiInsights').textContent = data.ai_insights || 'Analyzing market conditions...';

    // News Summary
    if (data.news_summary) {
        document.getElementById('newsSentiment').textContent = data.news_summary.sentiment || 'N/A';
        document.getElementById('newsSummary').textContent = data.news_summary.summary || 'No recent news';

        // Display headlines if available
        const headlinesContainer = document.getElementById('newsHeadlines');
        headlinesContainer.innerHTML = '';

        if (data.news_summary.headlines && data.news_summary.headlines.length > 0) {
            const headlinesList = document.createElement('ul');
            headlinesList.className = 'headlines-list';

            // Show top 3 headlines
            data.news_summary.headlines.slice(0, 3).forEach(headline => {
                const li = document.createElement('li');
                if (headline.link && /^https?:\/\//i.test(headline.link)) {
                    const a = document.createElement('a');
                    a.href = headline.link;
                    a.target = '_blank';
                    a.rel = 'noopener noreferrer';
                    a.textContent = headline.title;
                    a.className = 'headline-link';
                    li.appendChild(a);
                } else {
                    li.textContent = headline.title;
                }

                if (headline.publisher) {
                    const publisher = document.createElement('span');
                    publisher.className = 'publisher';
                    publisher.textContent = ` - ${headline.publisher}`;
                    li.appendChild(publisher);
                }
                const published = document.createElement('span');
                published.className = 'publisher';
                const date = headline.timestamp
                    ? new Date(typeof headline.timestamp === 'number' ? headline.timestamp * 1000 : headline.timestamp)
                    : null;
                if (!date || Number.isNaN(date.getTime()) || date.getTime() > Date.now()) {
                    published.textContent = ' · Publication time unknown';
                } else {
                    const stale = Date.now() - date.getTime() > 7 * 24 * 60 * 60 * 1000;
                    published.textContent = ` · ${date.toISOString()}${stale ? ' (possibly stale)' : ''}`;
                }
                li.appendChild(published);

                headlinesList.appendChild(li);
            });

            headlinesContainer.appendChild(headlinesList);
        } else {
            document.getElementById('newsSentiment').textContent = 'Unavailable';
            document.getElementById('newsSummary').textContent = 'News data unavailable';
            document.getElementById('newsHeadlines').innerHTML = '';
        }
    }

    document.getElementById('forecastTone').textContent = data.forecast_tone || 'N/A';
    
    // Poetic Caption
    document.getElementById('captionEmoji').textContent = data.emoji || '🎭';
    document.getElementById('caption').textContent = data.caption_echo || 'No caption available';
    
    // Show results
    results.classList.remove('hidden');
    
    // Surface the swing trade analysis immediately after a successful lookup
    const swingPlans = document.getElementById('swingTradePlansCard');
    if (swingPlans) {
        swingPlans.scrollIntoView({ behavior: 'smooth', block: 'start' });
    } else {
        results.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
}

// Show error message
function showError(message) {
    errorMessage.textContent = message;
    error.classList.remove('hidden');
    results.classList.add('hidden');
}

// Formatting functions
function escapeHtml(value) {
    return String(value)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

function applyUnifiedStatus(element, status) {
    element.classList.remove('unified-long', 'unified-short', 'unified-watch',
        'unified-wait', 'unified-avoid', 'unified-unavailable');
    if (status.includes('LONG READY')) element.classList.add('unified-long');
    else if (status.includes('SHORT READY')) element.classList.add('unified-short');
    else if (status.includes('WATCH')) element.classList.add('unified-watch');
    else if (status.includes('WAIT')) element.classList.add('unified-wait');
    else if (status.includes('AVOID')) element.classList.add('unified-avoid');
    else element.classList.add('unified-unavailable');
}

function applyStateClass(element, value) {
    element.classList.remove('state-bullish', 'state-bearish', 'state-neutral', 'state-unavailable');
    const normalized = String(value || '').toLowerCase();
    if (/bullish|uptrend|outperform|buying|rising|aligned bullish|high/.test(normalized)) {
        element.classList.add('state-bullish');
    } else if (/bearish|downtrend|underperform|selling|falling|aligned bearish|breakdown|^low$|negative/.test(normalized)) {
        element.classList.add('state-bearish');
    } else if (/neutral|mixed|range|balanced|elevated|unknown|normal|none/.test(normalized)) {
        element.classList.add('state-neutral');
    } else {
        element.classList.add('state-unavailable');
    }
}

function semanticLabel(value) {
    const safeValue = escapeHtml(value || 'Unavailable');
    const normalized = String(value || '').toLowerCase();
    let state = 'state-unavailable';
    if (/bullish|uptrend|outperform|buying|rising|aligned bullish|high|positive/.test(normalized)) {
        state = 'state-bullish';
    } else if (/bearish|downtrend|underperform|selling|falling|aligned bearish|breakdown|^low$|negative/.test(normalized)) {
        state = 'state-bearish';
    } else if (/neutral|mixed|range|balanced|elevated|unknown|normal|none/.test(normalized)) {
        state = 'state-neutral';
    }
    return `<strong class="${state}">${safeValue}</strong>`;
}

function formatLevel(value, type) {
    if (value === null || value === undefined || isNaN(value)) {
        return 'Pending';
    }
    return type === 'percent' ? formatPercent(value) : formatPrice(value);
}

function formatPrice(price) {
    if (price === null || price === undefined || isNaN(price)) {
        return 'N/A';
    }
    return '$' + parseFloat(price).toFixed(2);
}

function formatPriceTarget(currentPrice, targetPrice) {
    if (targetPrice === null || targetPrice === undefined || isNaN(targetPrice)) {
        return 'N/A';
    }
    
    const target = parseFloat(targetPrice);
    const current = parseFloat(currentPrice);
    
    if (isNaN(current) || current === 0) {
        return '$' + target.toFixed(2);
    }
    
    const change = ((target - current) / current) * 100;
    const sign = change >= 0 ? '+' : '';
    
    return `$${target.toFixed(2)} (${sign}${change.toFixed(1)}%)`;
}

function formatNumber(num) {
    if (num === null || num === undefined || isNaN(num)) {
        return 'N/A';
    }
    return parseFloat(num).toFixed(2);
}

function formatPercent(num) {
    if (num === null || num === undefined || isNaN(num)) {
        return 'N/A';
    }
    return parseFloat(num).toFixed(2) + '%';
}

function formatRating(rating) {
    if (!rating) {
        return 'N/A';
    }
    
    // Convert snake_case to Title Case with spaces
    return rating
        .split('_')
        .map(word => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
        .join(' ');
}

// Auto-focus on input when page loads
window.addEventListener('load', () => {
    tickerInput.focus();
});
