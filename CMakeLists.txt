cmake_minimum_required(VERSION 3.20)

project(RACE_Road_Condition_Assessment_and_Navigation_Engine VERSION 1.0.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_executable(race-score main.cpp)
if(MSVC)
    target_compile_options(race-score PRIVATE /W4 /permissive-)
else()
    target_compile_options(race-score PRIVATE -Wall -Wextra -Wpedantic)
endif()

enable_testing()
add_test(NAME cpp_score_smoke COMMAND race-score 3 2 2 1)
add_test(NAME cpp_score_rejects_invalid_input COMMAND race-score -1 2 2 1)
set_tests_properties(cpp_score_rejects_invalid_input PROPERTIES WILL_FAIL TRUE)
