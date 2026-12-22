#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>

namespace {

double parse_non_negative(const char* raw, const std::string& name, double maximum) {
    std::size_t consumed = 0;
    double value = 0.0;
    try {
        value = std::stod(raw, &consumed);
    } catch (const std::exception&) {
        throw std::invalid_argument(name + " must be numeric");
    }
    if (consumed != std::string(raw).size() || !std::isfinite(value) || value < 0.0 || value > maximum) {
        throw std::invalid_argument(name + " must be finite and between 0 and " + std::to_string(maximum));
    }
    return value;
}

std::string category_for(double score) {
    if (score >= 85.0) return "Excellent";
    if (score >= 70.0) return "Good";
    if (score >= 50.0) return "Fair";
    if (score >= 30.0) return "Poor";
    return "Critical";
}

void print_usage(const char* program) {
    std::cerr << "Usage: " << program
              << " [roughness_0_to_10 potholes_per_km crack_severity_0_to_10 drainage_severity_0_to_10]\n";
}

}  // namespace

int main(int argc, char* argv[]) {
    if (argc == 2 && std::string(argv[1]) == "--help") {
        print_usage(argv[0]);
        return 0;
    }
    if (argc != 1 && argc != 5) {
        print_usage(argv[0]);
        return 2;
    }

    try {
        // With no arguments, run the documented sample values.
        const double roughness = argc == 5 ? parse_non_negative(argv[1], "roughness", 10.0) : 3.0;
        const double potholes = argc == 5 ? parse_non_negative(argv[2], "potholes_per_km", std::numeric_limits<double>::max()) : 2.0;
        const double cracks = argc == 5 ? parse_non_negative(argv[3], "crack_severity", 10.0) : 2.0;
        const double drainage = argc == 5 ? parse_non_negative(argv[4], "drainage_severity", 10.0) : 1.0;

        const double risk = 0.40 * std::min(roughness / 10.0, 1.0)
                          + 0.25 * std::min(potholes / 20.0, 1.0)
                          + 0.20 * std::min(cracks / 10.0, 1.0)
                          + 0.15 * std::min(drainage / 10.0, 1.0);
        const double score = std::round((1.0 - risk) * 10000.0) / 100.0;
        std::cout << std::fixed << std::setprecision(2)
                  << "Condition score: " << score << " / 100\n"
                  << "Category: " << category_for(score) << "\n";
        return 0;
    } catch (const std::invalid_argument& error) {
        std::cerr << "error: " << error.what() << '\n';
        return 2;
    }
}
