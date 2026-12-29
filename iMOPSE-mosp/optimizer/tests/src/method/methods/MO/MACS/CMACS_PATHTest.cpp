#include <catch2/catch_test_macros.hpp>
#include <cmath>
#include <filesystem>
#include <set>
#include <string>
#include <vector>
#include "method/methods/MO/MACS/CMACS_PATH.h"
#include "utils/logger/CExperimentLogger.h"
#include "utils/random/CRandom.h"

namespace
{
    // Three non-dominated routes from 0 to 3: via 1 (short), via 2 (safe), via 4 (compromise, not a seed).
    // Via 5 is dominated. Node 6 only leads back to 0. Node 7 cannot reach 3.
    CPathGraph CreateGraph()
    {
        CPathGraph graph(8);
        const auto addRoute = [&graph](int via, const TPathCosts& costs) {
            graph.AddEdge(0, via, costs);
            graph.AddEdge(via, 3, costs);
        };
        addRoute(1, {1.0f, 4.0f, 2.0f, 2.0f});
        addRoute(2, {4.0f, 1.0f, 2.5f, 2.5f});
        addRoute(4, {2.0f, 2.0f, 3.0f, 3.0f});
        addRoute(5, {5.0f, 5.0f, 5.0f, 5.0f});
        graph.AddEdge(0, 6, {1.0f, 1.0f, 1.0f, 1.0f});
        graph.AddEdge(6, 0, {1.0f, 1.0f, 1.0f, 1.0f});
        graph.AddEdge(0, 7, {1.0f, 1.0f, 1.0f, 1.0f});
        return graph;
    }

    SConfigMap CreateConfig()
    {
        SConfigMap config;
        config.AddLine("PopulationSize", "20");
        config.AddLine("GenerationLimit", "20");
        config.AddLine("HeuristicWeight", "5");
        config.AddLine("EvaporationRate", "0.1");
        config.AddLine("MinPheromone", "0.01");
        return config;
    }
}

TEST_CASE("CostsToTarget follows edge directions", "[PATH]")
{
    const std::vector<double> costs = CreateGraph().CostsToTarget(3, LENTH);

    REQUIRE(costs[3] == 0.0);
    REQUIRE(costs[1] == 1.0);
    REQUIRE(costs[0] == 2.0);
    REQUIRE(costs[6] == 3.0);
    REQUIRE(std::isinf(costs[7]));
}

TEST_CASE("MACS finds exactly the non-dominated routes", "[MACS]")
{
    std::string outputDir = (std::filesystem::temp_directory_path() / "imopse_macs_test").string();
    CExperimentLogger::m_OutputDirPath = outputDir.data();
    CExperimentLogger::CreateOutputDataPrefix();
    CRandom::SetSeed(42);

    SConfigMap config = CreateConfig();
    CMACS_PATH macs(new CPathProblem(CreateGraph(), 0, 3), &config);

    // The second run checks that nothing leaks from the first one
    for (int run = 0; run < 2; ++run) {
        macs.RunOptimization();

        std::set<std::vector<int>> routes;
        for (const SMOIndividual* individual : macs.GetArchive()) {
            REQUIRE(individual->m_isValid);
            routes.insert(individual->m_Genotype.m_IntGenotype);
        }
        REQUIRE(macs.GetArchive().size() == 3);
        REQUIRE(routes == std::set<std::vector<int>>{{0, 1, 3}, {0, 2, 3}, {0, 4, 3}});
        macs.Reset();
        REQUIRE(macs.GetArchive().empty());
    }
}

TEST_CASE("MACS rejects a missing parameter", "[MACS]")
{
    SConfigMap config;
    CPathProblem* problem = new CPathProblem(CreateGraph(), 0, 3);
    REQUIRE_THROWS(CMACS_PATH(problem, &config));
    delete problem;
}
