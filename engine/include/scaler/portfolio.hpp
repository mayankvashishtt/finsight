#ifndef SCALER_PORTFOLIO_HPP
#define SCALER_PORTFOLIO_HPP

/// @file portfolio.hpp
/// @brief Portfolio state tracker: positions, cash, snapshots, and risk limits.

#include "finsight/types.hpp"

#include <string>
#include <unordered_map>
#include <vector>

namespace finsight {

/// Tracks all portfolio state across a simulation run.
///
/// Responsibilities:
///   - Apply trades to update cash and positions.
///   - Enforce per-asset allocation limits (max_position_pct).
///   - Compute total portfolio value given current market prices.
///   - Record periodic snapshots for equity-curve analysis.
class Portfolio {
public:
    /// @param initial_cash      Starting cash balance.
    /// @param max_position_pct  Maximum fraction of total portfolio value
    ///                          that may be held in a single asset.
    explicit Portfolio(double initial_cash, double max_position_pct = 0.20);

    // -----------------------------------------------------------------
    // Trade processing
    // -----------------------------------------------------------------

    /// Apply a filled trade to update cash and the position book.
    ///
    /// For BUY trades, cash decreases by trade.cost and the position grows.
    /// For SELL trades, cash increases (cost is negative outflow) and the
    /// position shrinks.  If the position reaches zero it is removed.
    void process_trade(const Trade& trade);

    // -----------------------------------------------------------------
    // Valuation
    // -----------------------------------------------------------------

    /// Compute the total portfolio value (cash + mark-to-market positions).
    ///
    /// @param current_prices  Map of symbol -> current price.
    /// @return Total portfolio value.
    [[nodiscard]] double get_value(
        const std::unordered_map<std::string, double>& current_prices) const;

    /// Build a snapshot of the current portfolio state.
    ///
    /// @param current_prices  Map of symbol -> current price.
    /// @return A PortfolioSnapshot with all fields populated.
    [[nodiscard]] PortfolioSnapshot get_snapshot(
        const std::unordered_map<std::string, double>& current_prices) const;

    /// Record a snapshot (appended to the internal history vector).
    /// @param timestamp       Timestamp for the snapshot.
    /// @param current_prices  Map of symbol -> current price.
    void record_snapshot(std::int64_t timestamp,
                         const std::unordered_map<std::string, double>& current_prices);

    // -----------------------------------------------------------------
    // Accessors
    // -----------------------------------------------------------------

    /// Full trade history in execution order.
    [[nodiscard]] const std::vector<Trade>& get_trade_history() const noexcept;

    /// All recorded snapshots in chronological order.
    [[nodiscard]] const std::vector<PortfolioSnapshot>& get_history() const noexcept;

    /// Current open positions.
    [[nodiscard]] const std::unordered_map<std::string, Position>& get_positions() const noexcept;

    /// Current cash balance.
    [[nodiscard]] double get_cash() const noexcept;

    // -----------------------------------------------------------------
    // Risk limit queries
    // -----------------------------------------------------------------

    /// Check whether a proposed BUY of `quantity` units of `symbol` at `price`
    /// would violate the max-position-pct constraint.
    ///
    /// @param symbol          Asset identifier.
    /// @param quantity        Proposed unsigned quantity.
    /// @param price           Current / expected fill price.
    /// @param current_prices  Map of symbol -> current price (for total value).
    /// @return true if the trade is within limits, false otherwise.
    [[nodiscard]] bool check_position_limit(
        const std::string& symbol,
        double quantity,
        double price,
        const std::unordered_map<std::string, double>& current_prices) const;

private:
    double                                       cash_;
    double                                       max_position_pct_;
    std::unordered_map<std::string, Position>    positions_;
    std::vector<Trade>                           trade_history_;
    std::vector<PortfolioSnapshot>               snapshot_history_;
};

}  // namespace finsight

#endif  // SCALER_PORTFOLIO_HPP
