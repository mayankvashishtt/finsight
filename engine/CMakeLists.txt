cmake_minimum_required(VERSION 3.16)
project(finsight_engine
    VERSION   0.1.0
    LANGUAGES CXX
    DESCRIPTION "FinSight high-performance financial simulation engine"
)

# ---------------------------------------------------------------------------
# Global compiler settings
# ---------------------------------------------------------------------------
set(CMAKE_CXX_STANDARD          17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS        OFF)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

# Recommended warning flags for production code.
if(CMAKE_CXX_COMPILER_ID MATCHES "Clang|GNU")
    add_compile_options(-Wall -Wextra -Wpedantic -Wshadow -Wconversion -Wsign-conversion)
endif()

# Release-mode optimisations by default.
if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
endif()

# ---------------------------------------------------------------------------
# Dependencies
# ---------------------------------------------------------------------------
find_package(pybind11 REQUIRED)

# ---------------------------------------------------------------------------
# Core static library (reusable without Python)
# ---------------------------------------------------------------------------
add_library(finsight_core STATIC
    src/market_simulator.cpp
    src/portfolio.cpp
    src/risk_engine.cpp
)

target_include_directories(finsight_core
    PUBLIC
        $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
        $<INSTALL_INTERFACE:include>
)

target_compile_features(finsight_core PUBLIC cxx_std_17)

# ---------------------------------------------------------------------------
# Python extension module
# ---------------------------------------------------------------------------
pybind11_add_module(finsight_engine
    bindings/py_engine.cpp
)

target_link_libraries(finsight_engine PRIVATE finsight_core)

# ---------------------------------------------------------------------------
# Install rules (optional — useful for pip install / scikit-build)
# ---------------------------------------------------------------------------
install(TARGETS finsight_engine
    LIBRARY DESTINATION .
)
