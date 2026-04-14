#ifndef SCALER_TYPES_HPP
#define SCALER_TYPES_HPP

/// @file types.hpp
/// @brief Core value types for the Scaler simulation engine.
///
/// All structs here are plain-old-data (POD-like) value types designed for
/// cache-friendly storage in contiguous containers.  They are deliberately
/// kept trivially copyable so they can be bulk-transferred between C++ and
/// Python without marshalling overhead.

#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

namespace finsight {

// -------------------------------------------------------------------------
// Enumerations
// -------------------------------------------------------------------------

/// Direction of an order or trade.
enum class OrderSide : std::uint8_t {
    BUY  = 0,
    SELL = 1,
};

// -------------------------------------------------------------------------
// Market data
// -------------------------------------------------------------------------

/// A single OHLCV bar for one symbol on one time step.
struct MarketData {
    std::int64_t timestamp = 0;   ///< Unix epoch seconds (or bar index).
    double       open      = 0.0;
    double       high      = 0.0;
    double       low       = 0.0;
    double       close     = 0.0;
    double       volume    = 0.0;
};

// -------------------------------------------------------------------------
// Simulation configuration
// -------------------------------------------------------------------------

/// Knobs that control execution realism and risk limits.
struct SimulationConfig {
    double initial_cash          = 1'000'000.0;  ///< Starting cash balance.
    double transaction_cost_pct  = 0.001;         ///< Fee as fraction of notional (0.1 %).
    double slippage_pct          = 0.0005;        ///< Base slippage fraction (scaled by volatility).
    double market_impact_pct     = 0.001;         ///< Impact fraction (scaled by size / avg volume).
    double max_position_pct      = 0.20;          ///< Max fraction of portfolio in one asset.
};

// -------------------------------------------------------------------------
// Trade
// -------------------------------------------------------------------------

/// A completed (filled) trade.
struct Trade {
    std::int64_t timestamp = 0;
    std::string  symbol;
    OrderSide    side      = OrderSide::BUY;
    double       quantity  = 0.0;   ///< Unsigned quantity filled.
    double       price     = 0.0;   ///< Effective fill price after slippage & impact.
    double       cost      = 0.0;   ///< Total cost including fees (positive = cash outflow).
};

// -------------------------------------------------------------------------
// Position
// -------------------------------------------------------------------------

/// A current holding in a single asset.
struct Position {
    std::string symbol;
    double      quantity        = 0.0;   ///< Signed: positive = long, negative = short.
    double      avg_entry_price = 0.0;   ///< Volume-weighted average entry price.
    double      unrealized_pnl  = 0.0;   ///< Mark-to-market P&L vs. avg entry.
};

// -------------------------------------------------------------------------
// Portfolio snapshot
// -------------------------------------------------------------------------

/// Point-in-time view of the portfolio, recorded each simulation step.
struct PortfolioSnapshot {
    std::int64_t timestamp       = 0;
    double       cash            = 0.0;
    double       total_value     = 0.0;   ///< cash + positions_value
    double       positions_value = 0.0;   ///< Sum of mark-to-market position values.
    std::size_t  num_positions   = 0;     ///< Number of open positions.
};

}  // namespace finsight

#endif  // SCALER_TYPES_HPP
