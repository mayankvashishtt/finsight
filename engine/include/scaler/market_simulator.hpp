#ifndef SCALER_MARKET_SIMULATOR_HPP
#define SCALER_MARKET_SIMULATOR_HPP

/// @file market_simulator.hpp
/// @brief Realistic order-execution simulator with slippage, market impact,
///        and transaction costs.

#include "finsight/types.hpp"

#include <string>
#include <unordered_map>
#include <vector>

namespace finsight {

/// Simulates order execution against historical market data.
///
/// The simulator maintains per-symbol bar series supplied at construction.
/// When `execute_order` is called it:
///   1. Computes realised volatility from the recent bar window.
///   2. Applies slippage proportional to volatility.
///   3. Applies market impact proportional to order size / average volume.
///   4. Adds a proportional transaction fee.
///   5. Records the resulting Trade.
class MarketSimulator {
public:
    /// @param config  Simulation parameters (costs, slippage, impact).
    /// @param bars    Per-symbol market data keyed by symbol string.
    ///                Each vector must be sorted by timestamp ascending.
    MarketSimulator(const SimulationConfig& config,
                    std::unordered_map<std::string, std::vector<MarketData>> bars);

    /// Execute an order at the given bar index.
    ///
    /// @param side        BUY or SELL.
    /// @param symbol      Ticker / asset identifier.
    /// @param quantity    Unsigned number of units to trade.
    /// @param current_bar Zero-based index into the symbol's bar vector.
    /// @return The filled Trade with effective price and total cost.
    /// @throws std::out_of_range if current_bar is beyond available data.
    /// @throws std::invalid_argument if the symbol is unknown.
    Trade execute_order(OrderSide side,
                        const std::string& symbol,
                        double quantity,
                        std::size_t current_bar);

    /// All trades executed so far, in chronological order.
    [[nodiscard]] const std::vector<Trade>& get_order_history() const noexcept;

    /// Read-only access to the bar data for a symbol.
    [[nodiscard]] const std::vector<MarketData>& get_bars(const std::string& symbol) const;

private:
    /// Estimate recent realised volatility (standard deviation of log returns)
    /// using up to `window` bars ending at `current_bar`.
    [[nodiscard]] double estimate_volatility(const std::vector<MarketData>& bars,
                                             std::size_t current_bar,
                                             std::size_t window = 20) const;

    /// Compute the trailing average volume over the last `window` bars.
    [[nodiscard]] double average_volume(const std::vector<MarketData>& bars,
                                        std::size_t current_bar,
                                        std::size_t window = 20) const;

    SimulationConfig                                          config_;
    std::unordered_map<std::string, std::vector<MarketData>>  bars_;
    std::vector<Trade>                                        order_history_;
};

}  // namespace finsight

#endif  // SCALER_MARKET_SIMULATOR_HPP
