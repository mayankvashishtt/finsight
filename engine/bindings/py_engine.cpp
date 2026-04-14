/// @file py_engine.cpp
/// @brief pybind11 bindings for the finsight simulation engine.
///
/// Produces a Python extension module named `finsight_engine` that exposes
/// all core types, the market simulator, portfolio tracker, and risk engine.

#include <pybind11/pybind11.h>
#include <pybind11/stl.h>           // automatic std::vector / std::unordered_map conversion
#include <pybind11/numpy.h>         // numpy array support

#include "finsight/types.hpp"
#include "finsight/market_simulator.hpp"
#include "finsight/portfolio.hpp"
#include "finsight/risk_engine.hpp"

namespace py = pybind11;

// ---------------------------------------------------------------------------
// Utility: convert a numpy array (double) to std::vector<double>.
// ---------------------------------------------------------------------------
static std::vector<double> numpy_to_vec(const py::array_t<double>& arr) {
    auto buf = arr.unchecked<1>();
    std::vector<double> out(static_cast<std::size_t>(buf.shape(0)));
    for (py::ssize_t i = 0; i < buf.shape(0); ++i) {
        out[static_cast<std::size_t>(i)] = buf(i);
    }
    return out;
}

// ---------------------------------------------------------------------------
// Utility: convert std::vector<double> to a numpy array.
// ---------------------------------------------------------------------------
static py::array_t<double> vec_to_numpy(const std::vector<double>& v) {
    auto result = py::array_t<double>(static_cast<py::ssize_t>(v.size()));
    auto buf = result.mutable_unchecked<1>();
    for (py::ssize_t i = 0; i < static_cast<py::ssize_t>(v.size()); ++i) {
        buf(i) = v[static_cast<std::size_t>(i)];
    }
    return result;
}

// ===========================================================================
// Module definition
// ===========================================================================

PYBIND11_MODULE(finsight_engine, m) {
    m.doc() = "Scaler high-performance simulation engine";

    // -----------------------------------------------------------------------
    // OrderSide enum
    // -----------------------------------------------------------------------
    py::enum_<finsight::OrderSide>(m, "OrderSide")
        .value("BUY",  finsight::OrderSide::BUY)
        .value("SELL", finsight::OrderSide::SELL)
        .export_values();

    // -----------------------------------------------------------------------
    // MarketData
    // -----------------------------------------------------------------------
    py::class_<finsight::MarketData>(m, "MarketData")
        .def(py::init<>())
        .def(py::init([](std::int64_t ts, double o, double h, double l, double c, double v) {
            finsight::MarketData md;
            md.timestamp = ts; md.open = o; md.high = h; md.low = l; md.close = c; md.volume = v;
            return md;
        }), py::arg("timestamp"), py::arg("open"), py::arg("high"),
            py::arg("low"), py::arg("close"), py::arg("volume"))
        .def_readwrite("timestamp", &finsight::MarketData::timestamp)
        .def_readwrite("open",      &finsight::MarketData::open)
        .def_readwrite("high",      &finsight::MarketData::high)
        .def_readwrite("low",       &finsight::MarketData::low)
        .def_readwrite("close",     &finsight::MarketData::close)
        .def_readwrite("volume",    &finsight::MarketData::volume)
        .def("__repr__", [](const finsight::MarketData& md) {
            return "<MarketData ts=" + std::to_string(md.timestamp)
                 + " O=" + std::to_string(md.open)
                 + " H=" + std::to_string(md.high)
                 + " L=" + std::to_string(md.low)
                 + " C=" + std::to_string(md.close)
                 + " V=" + std::to_string(md.volume) + ">";
        });

    // -----------------------------------------------------------------------
    // SimulationConfig
    // -----------------------------------------------------------------------
    py::class_<finsight::SimulationConfig>(m, "SimulationConfig")
        .def(py::init<>())
        .def(py::init([](double cash, double tc, double sl, double mi, double mp) {
            finsight::SimulationConfig cfg;
            cfg.initial_cash = cash;
            cfg.transaction_cost_pct = tc;
            cfg.slippage_pct = sl;
            cfg.market_impact_pct = mi;
            cfg.max_position_pct = mp;
            return cfg;
        }), py::arg("initial_cash") = 1'000'000.0,
            py::arg("transaction_cost_pct") = 0.001,
            py::arg("slippage_pct") = 0.0005,
            py::arg("market_impact_pct") = 0.001,
            py::arg("max_position_pct") = 0.20)
        .def_readwrite("initial_cash",         &finsight::SimulationConfig::initial_cash)
        .def_readwrite("transaction_cost_pct",  &finsight::SimulationConfig::transaction_cost_pct)
        .def_readwrite("slippage_pct",          &finsight::SimulationConfig::slippage_pct)
        .def_readwrite("market_impact_pct",     &finsight::SimulationConfig::market_impact_pct)
        .def_readwrite("max_position_pct",      &finsight::SimulationConfig::max_position_pct)
        .def("__repr__", [](const finsight::SimulationConfig& c) {
            return "<SimulationConfig cash=" + std::to_string(c.initial_cash)
                 + " tc=" + std::to_string(c.transaction_cost_pct)
                 + " slip=" + std::to_string(c.slippage_pct)
                 + " impact=" + std::to_string(c.market_impact_pct)
                 + " max_pos=" + std::to_string(c.max_position_pct) + ">";
        });

    // -----------------------------------------------------------------------
    // Trade
    // -----------------------------------------------------------------------
    py::class_<finsight::Trade>(m, "Trade")
        .def(py::init<>())
        .def_readwrite("timestamp", &finsight::Trade::timestamp)
        .def_readwrite("symbol",    &finsight::Trade::symbol)
        .def_readwrite("side",      &finsight::Trade::side)
        .def_readwrite("quantity",  &finsight::Trade::quantity)
        .def_readwrite("price",     &finsight::Trade::price)
        .def_readwrite("cost",      &finsight::Trade::cost)
        .def("__repr__", [](const finsight::Trade& t) {
            std::string side_str = (t.side == finsight::OrderSide::BUY) ? "BUY" : "SELL";
            return "<Trade " + side_str + " " + t.symbol
                 + " qty=" + std::to_string(t.quantity)
                 + " px=" + std::to_string(t.price)
                 + " cost=" + std::to_string(t.cost) + ">";
        });

    // -----------------------------------------------------------------------
    // Position
    // -----------------------------------------------------------------------
    py::class_<finsight::Position>(m, "Position")
        .def(py::init<>())
        .def_readwrite("symbol",          &finsight::Position::symbol)
        .def_readwrite("quantity",        &finsight::Position::quantity)
        .def_readwrite("avg_entry_price", &finsight::Position::avg_entry_price)
        .def_readwrite("unrealized_pnl",  &finsight::Position::unrealized_pnl)
        .def("__repr__", [](const finsight::Position& p) {
            return "<Position " + p.symbol
                 + " qty=" + std::to_string(p.quantity)
                 + " avg_px=" + std::to_string(p.avg_entry_price)
                 + " upnl=" + std::to_string(p.unrealized_pnl) + ">";
        });

    // -----------------------------------------------------------------------
    // PortfolioSnapshot
    // -----------------------------------------------------------------------
    py::class_<finsight::PortfolioSnapshot>(m, "PortfolioSnapshot")
        .def(py::init<>())
        .def_readwrite("timestamp",       &finsight::PortfolioSnapshot::timestamp)
        .def_readwrite("cash",            &finsight::PortfolioSnapshot::cash)
        .def_readwrite("total_value",     &finsight::PortfolioSnapshot::total_value)
        .def_readwrite("positions_value", &finsight::PortfolioSnapshot::positions_value)
        .def_readwrite("num_positions",   &finsight::PortfolioSnapshot::num_positions)
        .def("__repr__", [](const finsight::PortfolioSnapshot& s) {
            return "<PortfolioSnapshot ts=" + std::to_string(s.timestamp)
                 + " cash=" + std::to_string(s.cash)
                 + " total=" + std::to_string(s.total_value)
                 + " pos_val=" + std::to_string(s.positions_value)
                 + " #pos=" + std::to_string(s.num_positions) + ">";
        });

    // -----------------------------------------------------------------------
    // MarketSimulator
    // -----------------------------------------------------------------------
    py::class_<finsight::MarketSimulator>(m, "MarketSimulator")
        .def(py::init<const finsight::SimulationConfig&,
                      std::unordered_map<std::string, std::vector<finsight::MarketData>>>(),
             py::arg("config"), py::arg("bars"),
             "Construct a MarketSimulator with the given config and per-symbol bar data.")
        .def("execute_order", &finsight::MarketSimulator::execute_order,
             py::arg("side"), py::arg("symbol"), py::arg("quantity"), py::arg("current_bar"),
             "Execute an order and return the resulting Trade.")
        .def("get_order_history", &finsight::MarketSimulator::get_order_history,
             py::return_value_policy::reference_internal,
             "Return all executed trades.")
        .def("get_bars", &finsight::MarketSimulator::get_bars,
             py::arg("symbol"), py::return_value_policy::reference_internal,
             "Return bar data for a symbol.")
        .def("__repr__", [](const finsight::MarketSimulator& ms) {
            return "<MarketSimulator trades=" + std::to_string(ms.get_order_history().size()) + ">";
        });

    // -----------------------------------------------------------------------
    // Portfolio
    // -----------------------------------------------------------------------
    py::class_<finsight::Portfolio>(m, "Portfolio")
        .def(py::init<double, double>(),
             py::arg("initial_cash"), py::arg("max_position_pct") = 0.20,
             "Construct a Portfolio with starting cash and position limit.")
        .def("process_trade", &finsight::Portfolio::process_trade,
             py::arg("trade"),
             "Apply a trade to update cash and positions.")
        .def("get_value", &finsight::Portfolio::get_value,
             py::arg("current_prices"),
             "Compute total portfolio value given current market prices.")
        .def("get_snapshot", &finsight::Portfolio::get_snapshot,
             py::arg("current_prices"),
             "Build a snapshot of the current portfolio state.")
        .def("record_snapshot", &finsight::Portfolio::record_snapshot,
             py::arg("timestamp"), py::arg("current_prices"),
             "Record a timestamped snapshot to the internal history.")
        .def("get_trade_history", &finsight::Portfolio::get_trade_history,
             py::return_value_policy::reference_internal,
             "Return all processed trades.")
        .def("get_history", &finsight::Portfolio::get_history,
             py::return_value_policy::reference_internal,
             "Return all recorded portfolio snapshots.")
        .def("get_positions", &finsight::Portfolio::get_positions,
             py::return_value_policy::reference_internal,
             "Return current open positions.")
        .def("get_cash", &finsight::Portfolio::get_cash,
             "Return current cash balance.")
        .def("check_position_limit", &finsight::Portfolio::check_position_limit,
             py::arg("symbol"), py::arg("quantity"), py::arg("price"),
             py::arg("current_prices"),
             "Check if a proposed trade would violate the position limit.")
        .def("__repr__", [](const finsight::Portfolio& p) {
            return "<Portfolio cash=" + std::to_string(p.get_cash())
                 + " positions=" + std::to_string(p.get_positions().size())
                 + " snapshots=" + std::to_string(p.get_history().size()) + ">";
        });

    // -----------------------------------------------------------------------
    // RiskEngine  — static methods exposed as module-level functions AND
    //               as class static methods for ergonomic Python usage.
    // -----------------------------------------------------------------------
    py::class_<finsight::RiskEngine>(m, "RiskEngine")
        .def_static("calculate_returns", [](const py::array_t<double>& values) {
            return vec_to_numpy(finsight::RiskEngine::calculate_returns(numpy_to_vec(values)));
        }, py::arg("values"),
           "Convert equity curve to simple returns (numpy in, numpy out).")
        .def_static("calculate_var", [](const py::array_t<double>& returns, double conf) {
            return finsight::RiskEngine::calculate_var(numpy_to_vec(returns), conf);
        }, py::arg("returns"), py::arg("confidence") = 0.95,
           "Historical Value at Risk.")
        .def_static("calculate_cvar", [](const py::array_t<double>& returns, double conf) {
            return finsight::RiskEngine::calculate_cvar(numpy_to_vec(returns), conf);
        }, py::arg("returns"), py::arg("confidence") = 0.95,
           "Conditional Value at Risk (Expected Shortfall).")
        .def_static("calculate_max_drawdown", [](const py::array_t<double>& values) {
            return finsight::RiskEngine::calculate_max_drawdown(numpy_to_vec(values));
        }, py::arg("values"),
           "Maximum drawdown from equity curve.")
        .def_static("calculate_sharpe", [](const py::array_t<double>& returns, double rf) {
            return finsight::RiskEngine::calculate_sharpe(numpy_to_vec(returns), rf);
        }, py::arg("returns"), py::arg("risk_free_rate") = 0.0,
           "Annualised Sharpe ratio.")
        .def_static("calculate_sortino", [](const py::array_t<double>& returns, double rf) {
            return finsight::RiskEngine::calculate_sortino(numpy_to_vec(returns), rf);
        }, py::arg("returns"), py::arg("risk_free_rate") = 0.0,
           "Annualised Sortino ratio.")
        .def_static("calculate_calmar", [](const py::array_t<double>& returns, double max_dd) {
            return finsight::RiskEngine::calculate_calmar(numpy_to_vec(returns), max_dd);
        }, py::arg("returns"), py::arg("max_dd"),
           "Calmar ratio (annualised return / max drawdown).")
        .def_static("calculate_volatility", [](const py::array_t<double>& returns) {
            return finsight::RiskEngine::calculate_volatility(numpy_to_vec(returns));
        }, py::arg("returns"),
           "Annualised volatility.")
        .def_static("calculate_beta", [](const py::array_t<double>& returns,
                                          const py::array_t<double>& benchmark) {
            return finsight::RiskEngine::calculate_beta(numpy_to_vec(returns),
                                                      numpy_to_vec(benchmark));
        }, py::arg("returns"), py::arg("benchmark_returns"),
           "Beta relative to a benchmark.")
        .def_static("calculate_alpha", [](const py::array_t<double>& returns,
                                           const py::array_t<double>& benchmark,
                                           double rf) {
            return finsight::RiskEngine::calculate_alpha(numpy_to_vec(returns),
                                                       numpy_to_vec(benchmark), rf);
        }, py::arg("returns"), py::arg("benchmark_returns"), py::arg("risk_free_rate") = 0.0,
           "Jensen's alpha (annualised).");

    // Also expose risk functions at module level for convenience.
    m.def("calculate_returns", [](const py::array_t<double>& values) {
        return vec_to_numpy(finsight::RiskEngine::calculate_returns(numpy_to_vec(values)));
    }, py::arg("values"), "Convert equity curve to simple returns.");

    m.def("calculate_var", [](const py::array_t<double>& returns, double conf) {
        return finsight::RiskEngine::calculate_var(numpy_to_vec(returns), conf);
    }, py::arg("returns"), py::arg("confidence") = 0.95, "Historical VaR.");

    m.def("calculate_cvar", [](const py::array_t<double>& returns, double conf) {
        return finsight::RiskEngine::calculate_cvar(numpy_to_vec(returns), conf);
    }, py::arg("returns"), py::arg("confidence") = 0.95, "Conditional VaR.");

    m.def("calculate_max_drawdown", [](const py::array_t<double>& values) {
        return finsight::RiskEngine::calculate_max_drawdown(numpy_to_vec(values));
    }, py::arg("values"), "Maximum drawdown.");

    m.def("calculate_sharpe", [](const py::array_t<double>& returns, double rf) {
        return finsight::RiskEngine::calculate_sharpe(numpy_to_vec(returns), rf);
    }, py::arg("returns"), py::arg("risk_free_rate") = 0.0, "Annualised Sharpe ratio.");

    m.def("calculate_sortino", [](const py::array_t<double>& returns, double rf) {
        return finsight::RiskEngine::calculate_sortino(numpy_to_vec(returns), rf);
    }, py::arg("returns"), py::arg("risk_free_rate") = 0.0, "Annualised Sortino ratio.");

    m.def("calculate_calmar", [](const py::array_t<double>& returns, double max_dd) {
        return finsight::RiskEngine::calculate_calmar(numpy_to_vec(returns), max_dd);
    }, py::arg("returns"), py::arg("max_dd"), "Calmar ratio.");

    m.def("calculate_volatility", [](const py::array_t<double>& returns) {
        return finsight::RiskEngine::calculate_volatility(numpy_to_vec(returns));
    }, py::arg("returns"), "Annualised volatility.");

    m.def("calculate_beta", [](const py::array_t<double>& returns,
                                const py::array_t<double>& benchmark) {
        return finsight::RiskEngine::calculate_beta(numpy_to_vec(returns),
                                                  numpy_to_vec(benchmark));
    }, py::arg("returns"), py::arg("benchmark_returns"), "Beta.");

    m.def("calculate_alpha", [](const py::array_t<double>& returns,
                                 const py::array_t<double>& benchmark, double rf) {
        return finsight::RiskEngine::calculate_alpha(numpy_to_vec(returns),
                                                   numpy_to_vec(benchmark), rf);
    }, py::arg("returns"), py::arg("benchmark_returns"), py::arg("risk_free_rate") = 0.0,
       "Jensen's alpha.");
}
