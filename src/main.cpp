#include <iostream>
#include <string_view>

namespace {

void print_usage(std::ostream& output) {
    output << "Strata query engine\\n"
           << "Usage: strata [--help] [--version]\\n\\n"
           << "Options:\\n"
           << "  --help       Show this help message\\n"
           << "  --version    Show the program version\\n";
}

}  // namespace

int main(int argc, char* argv[]) {
    if (argc == 1 || std::string_view{argv[1]} == "--help" ||
        std::string_view{argv[1]} == "-h") {
        print_usage(std::cout);
        return 0;
    }

    if (std::string_view{argv[1]} == "--version") {
        std::cout << "strata 0.1.0\\n";
        return 0;
    }

    std::cerr << "Unknown argument: " << argv[1] << '\\n';
    print_usage(std::cerr);
    return 2;
}
