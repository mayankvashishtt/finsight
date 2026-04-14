/// @file risk_engine.cpp
/// @brief Implementation of stateless risk analytics.

#include "finsight/risk_engine.hpp"

#include <algorithm>
#include <cmath>
#include <numeric>
#include <stdexcept>

namespace finsight {

// =========================================================================
// Internal statistical helpers
// =========================================================================

double RiskEngine::mean(const std::vector<double>& v) {
    if (v.empty()) return 0.0;
    double sum = std::accumulate(v.begin(), v.end(), 0.0);
    return sum / static_cast<double>(v.size());
}

double RiskEngine::variance(const std::vector<double>& v, double m) {
    if (v.size() < 2) return 0.0;
    double sq_sum = 0.0;
    for (double x : v) {
        double d = x - m;
        sq_sum += d * d;
    }
    // Sample variance (Bessel's correction).
    return sq_sum / static_cast<double>(v.size() - 1);
}

double RiskEngine::covariance(const std::vector<double>& a,
                              const std::vector<double>& b,
                              double mean_a, double mean_b) {
    if (a.size() != b.size() || a.size() < 2) return 0.0;
    double sum = 0.0;
    for (std::size_t i = 0; i < a.size(); ++i) {
        sum += (a[i] - mean_a) * (b[i] - mean_b);
    }
    return sum / static_cast<double>(a.size() - 1);
}

// =========================================================================
// Return series
// =========================================================================

std::vector<double> RiskEngine::calculate_returns(const std::vector<double>& values) {
    if (values.size() < 2) {
        return {};
    }

    std::vector<double> returns;
    returns.reserve(values.size() - 1);

    for (std::size_t i = 1; i < values.size(); ++i) {
        double prev = values[i - 1];
        if (std::abs(prev) < 1e-15) {
            returns.push_back(0.0);
        } else {
            returns.push_back((values[i] - prev) / prev);
        }
    }

    return returns;
}

// =========================================================================
// Value at Risk (historical simulation / percentile)
// =========================================================================

double RiskEngine::calculate_var(const std::vector<double>& returns,
                                 double confidence) {
    if (returns.empty()) return 0.0;

    // Sort a copy ascending.
    std::vector<double> sorted(returns);
    std::sort(sorted.begin(), sorted.end());

    // The VaR threshold is at the (1 - confidence) percentile.
    double idx_f = (1.0 - confidence) * static_cast<double>(sorted.size() - 1);
    auto   idx   = static_cast<std::size_t>(std::floor(idx_f));
    double frac  = idx_f - static_cast<double>(idx);

    // Linear interpolation between adjacent sorted values.
    double var_val = sorted[idx];
    if (idx + 1 < sorted.size()) {
        var_val = sorted[idx] * (1.0 - frac) + sorted[idx + 1] * frac;
    }

    // Return as positive loss magnitude.
    return -var_val;
}

// =========================================================================
// Conditional Value at Risk (Expected Shortfall)
// =========================================================================

double RiskEngine::calculate_cvar(const std::vector<double>& returns,
                                  double confidence) {
    if (returns.empty()) return 0.0;

    std::vector<double> sorted(returns);
    std::sort(sorted.begin(), sorted.end());

    // Number of observations in the tail.
    std::size_t cutoff = static_cast<std::size_t>(
        std::ceil((1.0 - confidence) * static_cast<double>(sorted.size())));
    if (cutoff == 0) cutoff = 1;

    double tail_sum = 0.0;
    for (std::size_t i = 0; i < cutoff; ++i) {
        tail_sum += sorted[i];
    }

    return -(tail_sum / static_cast<double>(cutoff));
}

// =========================================================================
// Maximum drawdown
// =========================================================================

double RiskEngine::calculate_max_drawdown(const std::vector<double>& values) {
    if (values.size() < 2) return 0.0;

    double peak     = values[0];
    double max_dd   = 0.0;

    for (std::size_t i = 1; i < values.size(); ++i) {
        if (values[i] > peak) {
            peak = values[i];
        }
        if (peak > 0.0) {
            double dd = (peak - values[i]) / peak;
            if (dd > max_dd) {
                max_dd = dd;
            }
        }
    }

    return max_dd;
}

// =========================================================================
// Sharpe ratio (annualised)
// =========================================================================

double RiskEngine::calculate_sharpe(const std::vector<double>& returns,
                                    double risk_free_rate) {
    if (returns.size() < 2) return 0.0;

    double rf_daily = risk_free_rate / TRADING_DAYS_PER_YEAR;
    double m        = mean(returns);
    double var_val  = variance(returns, m);
    double std_dev  = std::sqrt(var_val);

    if (std_dev < 1e-15) return 0.0;

    return ((m - rf_daily) / std_dev) * std::sqrt(TRADING_DAYS_PER_YEAR);
}

// =========================================================================
// Sortino ratio (annualised)
// =========================================================================

double RiskEngine::calculate_sortino(const std::vector<double>& returns,
                                     double risk_free_rate) {
    if (returns.size() < 2) return 0.0;

    double rf_daily = risk_free_rate / TRADING_DAYS_PER_YEAR;
    double m        = mean(returns);

    // Downside deviation: std dev of min(r - rf_daily, 0).
    double sq_sum = 0.0;
    std::size_t count = 0;
    for (double r : returns) {
        double excess = r - rf_daily;
        if (excess < 0.0) {
            sq_sum += excess * excess;
        }
        ++count;
    }

    if (count == 0) return 0.0;

    double downside_var = sq_sum / static_cast<double>(count);
    double downside_std = std::sqrt(downside_var);

    if (downside_std < 1e-15) return 0.0;

    return ((m - rf_daily) / downside_std) * std::sqrt(TRADING_DAYS_PER_YEAR);
}

// =========================================================================
// Calmar ratio
// =========================================================================

double RiskEngine::calculate_calmar(const std::vector<double>& returns,
                                    double max_dd) {
    if (returns.empty() || max_dd <= 0.0) return 0.0;

    double m = mean(returns);
    double annualised_return = m * TRADING_DAYS_PER_YEAR;

    return annualised_return / max_dd;
}

// =========================================================================
// Annualised volatility
// =========================================================================

double RiskEngine::calculate_volatility(const std::vector<double>& returns) {
    if (returns.size() < 2) return 0.0;

    double m       = mean(returns);
    double var_val = variance(returns, m);

    return std::sqrt(var_val) * std::sqrt(TRADING_DAYS_PER_YEAR);
}

// =========================================================================
// Beta
// =========================================================================

double RiskEngine::calculate_beta(const std::vector<double>& returns,
                                  const std::vector<double>& benchmark_returns) {
    if (returns.size() != benchmark_returns.size() || returns.size() < 2) {
        return 0.0;
    }

    double m_r = mean(returns);
    double m_b = mean(benchmark_returns);

    double cov = covariance(returns, benchmark_returns, m_r, m_b);
    double var_b = variance(benchmark_returns, m_b);

    if (std::abs(var_b) < 1e-15) return 0.0;

    return cov / var_b;
}

// =========================================================================
// Jensen's alpha (annualised)
// =========================================================================

double RiskEngine::calculate_alpha(const std::vector<double>& returns,
                                   const std::vector<double>& benchmark_returns,
                                   double risk_free_rate) {
    if (returns.size() != benchmark_returns.size() || returns.size() < 2) {
        return 0.0;
    }

    double beta_val = calculate_beta(returns, benchmark_returns);

    double m_r = mean(returns);
    double m_b = mean(benchmark_returns);

    // Annualise daily means.
    double ann_strategy  = m_r * TRADING_DAYS_PER_YEAR;
    double ann_benchmark = m_b * TRADING_DAYS_PER_YEAR;

    // Jensen's alpha.
    return ann_strategy - (risk_free_rate + beta_val * (ann_benchmark - risk_free_rate));
}

}  // namespace finsight
