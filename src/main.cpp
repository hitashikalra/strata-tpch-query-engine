#include <algorithm>
#include <cstddef>
#include <exception>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <thread>
#include <type_traits>
#include <unordered_map>
#include <vector>

namespace {
using Row = std::vector<std::string>;

struct LineItemColumns {
    std::vector<int> part_key;
    std::vector<double> quantity, extended_price, discount, tax;
    std::vector<std::string> return_flag, line_status, ship_date;
    [[nodiscard]] std::size_t size() const noexcept { return part_key.size(); }
    void reserve(std::size_t n) {
        part_key.reserve(n); quantity.reserve(n); extended_price.reserve(n);
        discount.reserve(n); tax.reserve(n); return_flag.reserve(n);
        line_status.reserve(n); ship_date.reserve(n);
    }
};

struct Part { int part_key{}; std::string type; };

Row parse_pipe_line(const std::string& line) {
    Row row;
    std::stringstream stream(line);
    std::string field;
    while (std::getline(stream, field, '|')) row.push_back(field);
    if (!row.empty() && row.back().empty()) row.pop_back();
    return row;
}
template <typename T>
T parse_number(const std::string& value, const std::string& column) {
    try {
        if constexpr (std::is_same_v<T, int>) return std::stoi(value);
        else return std::stod(value);
    } catch (const std::exception&) {
        throw std::runtime_error("invalid numeric value in " + column + ": " + value);
    }
}

LineItemColumns load_lineitems(const std::filesystem::path& file) {
    std::ifstream input(file);
    if (!input) throw std::runtime_error("cannot open data file: " + file.string());
    LineItemColumns columns;
    std::string line;
    std::size_t line_number = 0;
    while (std::getline(input, line)) {
        ++line_number;
        if (line.empty()) continue;
        const auto r = parse_pipe_line(line);
        if (r.size() < 13) throw std::runtime_error("lineitem row " + std::to_string(line_number) + " has fewer than 13 columns");
        columns.part_key.push_back(parse_number<int>(r[1], "l_partkey"));
        columns.quantity.push_back(parse_number<double>(r[4], "l_quantity"));
        columns.extended_price.push_back(parse_number<double>(r[5], "l_extendedprice"));
        columns.discount.push_back(parse_number<double>(r[6], "l_discount"));
        columns.tax.push_back(parse_number<double>(r[7], "l_tax"));
        columns.return_flag.push_back(r[8]);
        columns.line_status.push_back(r[9]);
        columns.ship_date.push_back(r[10]);
    }
    return columns;
}

std::vector<Part> load_parts(const std::filesystem::path& file) {
    std::ifstream input(file);
    if (!input) throw std::runtime_error("cannot open data file: " + file.string());
    std::vector<Part> parts;
    std::string line;
    std::size_t line_number = 0;
    while (std::getline(input, line)) {
        ++line_number;
        if (line.empty()) continue;
        const auto r = parse_pipe_line(line);
        if (r.size() < 5) throw std::runtime_error("part row " + std::to_string(line_number) + " has fewer than 5 columns");
        parts.push_back({parse_number<int>(r[0], "p_partkey"), r[4]});
    }
    return parts;
}

struct Q1Group {
    double quantity = 0, base_price = 0, discounted_price = 0, charge = 0, discount = 0;
    std::size_t count = 0;
};

void run_q1(const LineItemColumns& x) {
    std::map<std::pair<std::string, std::string>, Q1Group> groups;
    for (std::size_t i = 0; i < x.size(); ++i) {
        if (x.ship_date[i] > "1998-09-02") continue;
        auto& g = groups[{x.return_flag[i], x.line_status[i]}];
        const double discounted = x.extended_price[i] * (1.0 - x.discount[i]);
        g.quantity += x.quantity[i]; g.base_price += x.extended_price[i];
        g.discounted_price += discounted; g.charge += discounted * (1.0 + x.tax[i]);
        g.discount += x.discount[i]; ++g.count;
    }
    std::cout << std::setprecision(15)
              << "returnflag|linestatus|sum_qty|sum_base_price|sum_disc_price|sum_charge|avg_qty|avg_price|avg_discount|count_order\n";
    for (const auto& [key, g] : groups) {
        const double n = static_cast<double>(g.count);
        std::cout << key.first << '|' << key.second << '|' << g.quantity << '|'
                  << g.base_price << '|' << g.discounted_price << '|' << g.charge << '|'
                  << g.quantity / n << '|' << g.base_price / n << '|' << g.discount / n
                  << '|' << g.count << '\n';
    }
}

void run_q6(const LineItemColumns& x, unsigned threads) {
    const unsigned workers = std::max(1U, std::min(threads,
        static_cast<unsigned>(std::max<std::size_t>(1, x.size()))));
    std::vector<double> partial(workers, 0.0);
    std::vector<std::thread> pool;
    for (unsigned t = 0; t < workers; ++t) {
        pool.emplace_back([&, t] {
            const std::size_t begin = x.size() * t / workers;
            const std::size_t end = x.size() * (t + 1) / workers;
            double sum = 0;
            for (std::size_t i = begin; i < end; ++i) {
                if (x.ship_date[i] >= "1994-01-01" && x.ship_date[i] < "1995-01-01" &&
                    x.discount[i] >= 0.05 && x.discount[i] <= 0.07 && x.quantity[i] < 24.0)
                    sum += x.extended_price[i] * x.discount[i];
            }
            partial[t] = sum;
        });
    }
    for (auto& worker : pool) worker.join();
    std::cout << std::setprecision(15) << "revenue\n"
              << std::accumulate(partial.begin(), partial.end(), 0.0) << '\n';
}

void run_q14(const LineItemColumns& x, const std::vector<Part>& parts) {
    std::unordered_map<int, bool> promo;
    promo.reserve(parts.size());
    for (const auto& p : parts) promo[p.part_key] = p.type.rfind("PROMO", 0) == 0;
    double promo_revenue = 0, total_revenue = 0;
    for (std::size_t i = 0; i < x.size(); ++i) {
        if (x.ship_date[i] < "1995-09-01" || x.ship_date[i] >= "1995-10-01") continue;
        const double revenue = x.extended_price[i] * (1.0 - x.discount[i]);
        total_revenue += revenue;
        const auto it = promo.find(x.part_key[i]);
        if (it != promo.end() && it->second) promo_revenue += revenue;
    }
    const double percentage = total_revenue == 0 ? 0 : 100.0 * promo_revenue / total_revenue;
    std::cout << std::setprecision(15) << "promo_revenue_percentage\n" << percentage << '\n';
}

void usage(std::ostream& out) {
    out << "Strata TPC-H query engine\n"
        << "Usage: strata --query Q1|Q6|Q14 --data-dir PATH [--threads N]\n"
        << "       strata --help | --version\n"
        << "Expected files: lineitem.tbl (all queries), part.tbl (Q14)\n";
}
} // namespace

int main(int argc, char* argv[]) {
    try {
        std::string query;
        std::filesystem::path data_dir = "data";
        unsigned threads = std::max(1U, std::thread::hardware_concurrency());
        for (int i = 1; i < argc; ++i) {
            const std::string_view arg(argv[i]);
            if (arg == "--help" || arg == "-h") { usage(std::cout); return 0; }
            if (arg == "--version") { std::cout << "strata 0.2.0\n"; return 0; }
            if ((arg == "--query" || arg == "--data-dir" || arg == "--threads") && i + 1 < argc) {
                const std::string value = argv[++i];
                if (arg == "--query") query = value;
                else if (arg == "--data-dir") data_dir = value;
                else threads = static_cast<unsigned>(std::max(1, std::stoi(value)));
            } else throw std::runtime_error("unknown or incomplete argument: " + std::string(arg));
        }
        if (query.empty()) throw std::runtime_error("--query is required");
        const auto lineitems = load_lineitems(data_dir / "lineitem.tbl");
        if (query == "Q1") run_q1(lineitems);
        else if (query == "Q6") run_q6(lineitems, threads);
        else if (query == "Q14") run_q14(lineitems, load_parts(data_dir / "part.tbl"));
        else throw std::runtime_error("supported queries are Q1, Q6, and Q14");
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << '\n';
        return 2;
    }
    return 0;
}
