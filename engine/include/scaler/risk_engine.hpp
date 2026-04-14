#ifndef SCALER_RISK_ENGINE_HPP
#define SCALER_RISK_ENGINE_HPP

/// @file risk_engine.hpp
/// @brief High-performance risk analytics computed entirely in C++.
///
/// All functions are stateless and operate on contiguous vectors of doubles
/// so they can be called from Python (via pybind11 / numpy) with minimal
/// overhead.  Annualisation assumes 252 trading days per year.

#include <cstddef>
#include <vector>

namespace finsight {

/// Number of trading days per year, used for annualisation.
inline constexpr double TRADING_DAYS_PER_YEAR = 252.0;

/// Stateless risk-metric calculator.
///
/// Every public method is declared static and [[nodiscard]] so it can be
/// called without constructing an instance and the compiler warns if the
/// result is discarded.
class RiskEngine {
public:
    // -----------------------------------------------------------------
    // Return series helpers
    // -----------------------------------------------------------------

    /// Convert a series of portfolio values (equity curve) into simple
    /// period-over-period returns: r_i = (v_i - v_{i-1}) / v_{i-1}.
    ///
    /// @param values  Equity curve values (must have size >= 2).
    /// @return Vector of length values.size() - 1.
    [[nodiscard]] static std::vector<double> calculate_returns(
        const std::vector<double>& values);

    // -----------------------------------------------------------------
    // Risk metrics
    // -----------------------------------------------------------------

    /// Historical Value at Risk (parametric or percentile).
    ///
    /// Computes the loss threshold such that losses exceed this value with
    /// probability (1 - confidence).  Uses the historical-simulation
    /// (percentile) approach on the supplied returns.
    ///
    /// @param returns     Daily return series.
    /// @param confidence  Confidence level in (0, 1), default 0.95.
    /// @return VaR as a positive number representing loss magnitude.
    [[nodiscard]] static double calculate_var(
        const std::vector<double>& returns,
        double confidence = 0.95);

    /// Conditional Value at Risk (Expected Shortfall).
    ///
    /// Mean of all returns that fall at or below the VaR threshold.
    /// Returned as a positive number.
    ///
    /// @param returns     Daily return series.
    /// @param confidence  Confidence level in (0, 1), default 0.95.
    [[nodiscard]] static double calculate_cvar(
        const std::vector<double>& returns,
        double confidence = 0.95);

    /// Maximum drawdown ratio from peak to trough.
    ///
    /// @param values  Equity curve (absolute values, not returns).
    /// @return Drawdown as a positive fraction in [0, 1].
    [[nodiscard]] static double calculate_max_drawdown(
        const std::vector<double>& values);

    /// Annualised Sharpe ratio.
    ///
    /// sharpe = (mean(r) - rf_daily) / std(r) * sqrt(252)
    ///
    /// @param returns         Daily return series.
    /// @param risk_free_rate  Annual risk-free rate (e.g. 0.04 for 4 %).
    [[nodiscard]] static double calculate_sharpe(
        const std::vector<double>& returns,
        double risk_free_rate = 0.0);

    /// Annualised Sortino ratio (penalises downside volatility only).
    ///
    /// sortino = (mean(r) - rf_daily) / downside_std * sqrt(252)
    ///
    /// @param returns         Daily return series.
    /// @param risk_free_rate  Annual risk-free rate.
    [[nodiscard]] static double calculate_sortino(
        const std::vector<double>& returns,
        double risk_free_rate = 0.0);

    /// Calmar ratio = annualised return / max drawdown.
    ///
    /// @param returns  Daily return series.
    /// @param max_dd   Max drawdown (positive fraction).  If <= 0, returns 0.
    [[nodiscard]] static double calculate_calmar(
        const std::vector<double>& returns,
        double max_dd);

    /// Annualised volatility = std(r) * sqrt(252).
    ///
    /// @param returns  Daily return series.
    [[nodiscard]] static double calculate_volatility(
        const std::vector<double>& returns);

    /// Beta relative to a benchmark.
    ///
    /// beta = cov(r, b) / var(b)
    ///
    /// @param returns            Strategy daily returns.
    /// @param benchmark_returns  Benchmark daily returns (same length).
    [[nodiscard]] static double calculate_beta(
        const std::vector<double>& returns,
        const std::vector<double>& benchmark_returns);

    /// Jensen's alpha (annualised).
    ///
    /// alpha = annualised_strategy_return
    ///       - (rf + beta * (annualised_benchmark_return - rf))
    ///
    /// @param returns            Strategy daily returns.
    /// @param benchmark_returns  Benchmark daily returns (same length).
    /// @param risk_free_rate     Annual risk-free rate.
    [[nodiscard]] static double calculate_alpha(
        const std::vector<double>& returns,
        const std::vector<double>& benchmark_returns,
        double risk_free_rate = 0.0);

private:
    // Internal statistical helpers.
    [[nodiscard]] static double mean(const std::vector<double>& v);
    [[nodiscard]] static double variance(const std::vector<double>& v, double m);
    [[nodiscard]] static double covariance(const std::vector<double>& a,
                                           const std::vector<double>& b,
                                           double mean_a, double mean_b);
};

}  // namespace finsight

#endif  // SCALER_RISK_ENGINE_HPP
