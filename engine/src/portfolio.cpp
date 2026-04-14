/// @file portfolio.cpp
/// @brief Implementation of the Portfolio state tracker.

#include "finsight/portfolio.hpp"

#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace finsight {

// -------------------------------------------------------------------------
// Construction
// -------------------------------------------------------------------------

Portfolio::Portfolio(double initial_cash, double max_position_pct)
    : cash_{initial_cash}
    , max_position_pct_{max_position_pct}
{
    trade_history_.reserve(1024);
    snapshot_history_.reserve(4096);
}

// -------------------------------------------------------------------------
// Trade processing
// -------------------------------------------------------------------------

void Portfolio::process_trade(const Trade& trade) {
    // Adjust cash: cost is positive for buys (outflow), negative for sells (inflow).
    cash_ -= trade.cost;

    auto it = positions_.find(trade.symbol);

    if (trade.side == OrderSide::BUY) {
        if (it == positions_.end()) {
            // Open a new position.
            Position pos;
            pos.symbol          = trade.symbol;
            pos.quantity         = trade.quantity;
            pos.avg_entry_price  = trade.price;
            pos.unrealized_pnl   = 0.0;
            positions_.emplace(trade.symbol, std::move(pos));
        } else {
            // Add to existing position (update weighted average entry).
            Position& pos       = it->second;
            double old_notional = pos.quantity * pos.avg_entry_price;
            double new_notional = trade.quantity * trade.price;
            pos.quantity        += trade.quantity;
            if (pos.quantity > 0.0) {
                pos.avg_entry_price = (old_notional + new_notional) / pos.quantity;
            }
        }
    } else {
        // SELL
        if (it == positions_.end()) {
            // Opening a short position.
            Position pos;
            pos.symbol          = trade.symbol;
            pos.quantity         = -trade.quantity;
            pos.avg_entry_price  = trade.price;
            pos.unrealized_pnl   = 0.0;
            positions_.emplace(trade.symbol, std::move(pos));
        } else {
            Position& pos = it->second;
            pos.quantity  -= trade.quantity;

            // If position is effectively closed, remove it.
            if (std::abs(pos.quantity) < 1e-12) {
                positions_.erase(it);
            }
            // If flipping from long to short, reset average entry.
            else if (pos.quantity < 0.0 && (pos.quantity + trade.quantity) > 0.0) {
                pos.avg_entry_price = trade.price;
            }
        }
    }

    trade_history_.push_back(trade);
}

// -------------------------------------------------------------------------
// Valuation
// -------------------------------------------------------------------------

double Portfolio::get_value(
    const std::unordered_map<std::string, double>& current_prices) const
{
    double positions_value = 0.0;

    for (const auto& [symbol, pos] : positions_) {
        auto pit = current_prices.find(symbol);
        double price = (pit != current_prices.end()) ? pit->second : pos.avg_entry_price;
        positions_value += pos.quantity * price;
    }

    return cash_ + positions_value;
}

PortfolioSnapshot Portfolio::get_snapshot(
    const std::unordered_map<std::string, double>& current_prices) const
{
    double positions_value = 0.0;

    for (auto& [symbol, pos] : positions_) {
        auto pit = current_prices.find(symbol);
        double price = (pit != current_prices.end()) ? pit->second : pos.avg_entry_price;
        positions_value += pos.quantity * price;
    }

    PortfolioSnapshot snap;
    snap.timestamp       = 0;  // Caller should set this.
    snap.cash            = cash_;
    snap.positions_value = positions_value;
    snap.total_value     = cash_ + positions_value;
    snap.num_positions   = positions_.size();
    return snap;
}

void Portfolio::record_snapshot(
    std::int64_t timestamp,
    const std::unordered_map<std::string, double>& current_prices)
{
    // Also update unrealized P&L on each position while we iterate.
    double positions_value = 0.0;

    for (auto& [symbol, pos] : positions_) {
        auto pit = current_prices.find(symbol);
        double price = (pit != current_prices.end()) ? pit->second : pos.avg_entry_price;
        pos.unrealized_pnl = (price - pos.avg_entry_price) * pos.quantity;
        positions_value += pos.quantity * price;
    }

    PortfolioSnapshot snap;
    snap.timestamp       = timestamp;
    snap.cash            = cash_;
    snap.positions_value = positions_value;
    snap.total_value     = cash_ + positions_value;
    snap.num_positions   = positions_.size();

    snapshot_history_.push_back(snap);
}

// -------------------------------------------------------------------------
// Accessors
// -------------------------------------------------------------------------

const std::vector<Trade>& Portfolio::get_trade_history() const noexcept {
    return trade_history_;
}

const std::vector<PortfolioSnapshot>& Portfolio::get_history() const noexcept {
    return snapshot_history_;
}

const std::unordered_map<std::string, Position>& Portfolio::get_positions() const noexcept {
    return positions_;
}

double Portfolio::get_cash() const noexcept {
    return cash_;
}

// -------------------------------------------------------------------------
// Risk limit queries
// -------------------------------------------------------------------------

bool Portfolio::check_position_limit(
    const std::string& symbol,
    double quantity,
    double price,
    const std::unordered_map<std::string, double>& current_prices) const
{
    double total_value = get_value(current_prices);
    if (total_value <= 0.0) {
        return false;  // Cannot size positions with non-positive portfolio value.
    }

    // Current exposure in this symbol.
    double current_exposure = 0.0;
    auto it = positions_.find(symbol);
    if (it != positions_.end()) {
        auto pit = current_prices.find(symbol);
        double mark_price = (pit != current_prices.end()) ? pit->second : price;
        current_exposure = std::abs(it->second.quantity * mark_price);
    }

    // Proposed additional exposure.
    double proposed_exposure = current_exposure + quantity * price;

    return (proposed_exposure / total_value) <= max_position_pct_;
}

}  // namespace finsight
