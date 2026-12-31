cmake_minimum_required(VERSION 3.20)
project(strata_tpch_query_engine VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_executable(strata src/main.cpp)
target_compile_features(strata PRIVATE cxx_std_20)

if(MSVC)
    target_compile_options(strata PRIVATE /W4 /permissive-)
else()
    target_compile_options(strata PRIVATE -Wall -Wextra -Wpedantic -Wconversion)
endif()

enable_testing()
add_test(NAME strata_help COMMAND strata --help)
set_tests_properties(strata_help PROPERTIES PASS_REGULAR_EXPRESSION "Strata query engine")
add_test(NAME strata_version COMMAND strata --version)
set_tests_properties(strata_version PROPERTIES PASS_REGULAR_EXPRESSION "0.1.0")
