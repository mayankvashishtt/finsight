/// @file market_simulator.cpp
/// @brief Implementation of the MarketSimulator execution model.

#include "finsight/market_simulator.hpp"

#include <algorithm>
#include <cmath>
#include <numeric>
#include <stdexcept>

namespace finsight {

// -------------------------------------------------------------------------
// Construction
// -------------------------------------------------------------------------

MarketSimulator::MarketSimulator(
    const SimulationConfig& config,
    std::unordered_map<std::string, std::vector<MarketData>> bars)
    : config_{config}
    , bars_{std::move(bars)}
{
    order_history_.reserve(1024);  // Avoid early re-allocations.
}

// -------------------------------------------------------------------------
// Order execution
// -------------------------------------------------------------------------

Trade MarketSimulator::execute_order(OrderSide side,
                                     const std::string& symbol,
                                     double quantity,
                                     std::size_t current_bar)
{
    // --- Validate inputs ------------------------------------------------
    auto it = bars_.find(symbol);
    if (it == bars_.end()) {
        throw std::invalid_argument(
            "MarketSimulator::execute_order: unknown symbol '" + symbol + "'");
    }

    const auto& sym_bars = it->second;
    if (current_bar >= sym_bars.size()) {
        throw std::out_of_range(
            "MarketSimulator::execute_order: current_bar ("
            + std::to_string(current_bar) + ") >= bar count ("
            + std::to_string(sym_bars.size()) + ") for symbol '" + symbol + "'");
    }

    const MarketData& bar = sym_bars[current_bar];

    // --- Base fill price ------------------------------------------------
    // Use the bar's close as the reference price.
    double base_price = bar.close;

    // --- Slippage -------------------------------------------------------
    // Slippage scales with recent realised volatility.
    double vol      = estimate_volatility(sym_bars, current_bar);
    double slippage = config_.slippage_pct * vol * base_price;

    // Buys slip up, sells slip down.
    double slipped_price = (side == OrderSide::BUY)
                               ? base_price + slippage
                               : base_price - slippage;

    // --- Market impact --------------------------------------------------
    // Impact is proportional to order size relative to average volume.
    double avg_vol = average_volume(sym_bars, current_bar);
    double impact  = 0.0;
    if (avg_vol > 0.0) {
        impact = config_.market_impact_pct * (quantity / avg_vol) * slipped_price;
    }

    double impacted_price = (side == OrderSide::BUY)
                                ? slipped_price + impact
                                : slipped_price - impact;

    // Ensure price cannot go negative.
    impacted_price = std::max(impacted_price, 0.0);

    // --- Notional & fees ------------------------------------------------
    double notional        = impacted_price * quantity;
    double transaction_fee = config_.transaction_cost_pct * notional;

    // Total cost: for a BUY this is cash outflow (positive), for a SELL it
    // is the net cash received (negative outflow, i.e., inflow).
    double total_cost = 0.0;
    if (side == OrderSide::BUY) {
        total_cost = notional + transaction_fee;   // Cash decreases.
    } else {
        total_cost = -(notional - transaction_fee); // Cash increases (stored as negative cost).
    }

    // --- Build trade record ---------------------------------------------
    Trade trade;
    trade.timestamp = bar.timestamp;
    trade.symbol    = symbol;
    trade.side      = side;
    trade.quantity  = quantity;
    trade.price     = impacted_price;
    trade.cost      = total_cost;

    order_history_.push_back(trade);
    return trade;
}

// -------------------------------------------------------------------------
// Accessors
// -------------------------------------------------------------------------

const std::vector<Trade>& MarketSimulator::get_order_history() const noexcept {
    return order_history_;
}

const std::vector<MarketData>& MarketSimulator::get_bars(const std::string& symbol) const {
    auto it = bars_.find(symbol);
    if (it == bars_.end()) {
        throw std::invalid_argument(
            "MarketSimulator::get_bars: unknown symbol '" + symbol + "'");
    }
    return it->second;
}

// -------------------------------------------------------------------------
// Internal helpers
// -------------------------------------------------------------------------

double MarketSimulator::estimate_volatility(const std::vector<MarketData>& bars,
                                            std::size_t current_bar,
                                            std::size_t window) const
{
    // Need at least 2 bars to compute a single log return.
    if (current_bar < 1) {
        return 0.01;  // Default small volatility if insufficient history.
    }

    std::size_t start = (current_bar >= window) ? current_bar - window : 0;
    std::size_t n     = current_bar - start;

    if (n < 2) {
        return 0.01;
    }

    // Collect log returns.
    std::vector<double> log_returns;
    log_returns.reserve(n);
    for (std::size_t i = start + 1; i <= current_bar; ++i) {
        double prev_close = bars[i - 1].close;
        double curr_close = bars[i].close;
        if (prev_close > 0.0) {
            log_returns.push_back(std::log(curr_close / prev_close));
        }
    }

    if (log_returns.size() < 2) {
        return 0.01;
    }

    // Standard deviation of log returns.
    double sum  = std::accumulate(log_returns.begin(), log_returns.end(), 0.0);
    double mean = sum / static_cast<double>(log_returns.size());

    double sq_sum = 0.0;
    for (double r : log_returns) {
        double diff = r - mean;
        sq_sum += diff * diff;
    }

    double var = sq_sum / static_cast<double>(log_returns.size() - 1);
    return std::sqrt(var);
}

double MarketSimulator::average_volume(const std::vector<MarketData>& bars,
                                       std::size_t current_bar,
                                       std::size_t window) const
{
    if (current_bar == 0) {
        return bars[0].volume;
    }

    std::size_t start = (current_bar >= window) ? current_bar - window : 0;
    std::size_t count = current_bar - start + 1;

    double total = 0.0;
    for (std::size_t i = start; i <= current_bar; ++i) {
        total += bars[i].volume;
    }

    return (count > 0) ? total / static_cast<double>(count) : 1.0;
}

}  // namespace finsight
