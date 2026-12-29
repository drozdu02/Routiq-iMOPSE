#include "CMACS_PATH.h"

#include <algorithm>
#include <cmath>
#include <limits>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include "method/methods/MO/utils/archive/ArchiveUtils.h"
#include "utils/logger/CExperimentLogger.h"
#include "utils/random/CRandom.h"

namespace
{
    template <typename T>
    void TakeRequired(SConfigMap* configMap, const std::string& key, T& value)
    {
        if (!configMap->TakeValue(key, value)) {
            throw std::runtime_error("MACS: missing parameter " + key);
        }
    }
}

CMACS_PATH::CMACS_PATH(CPathProblem* problem, SConfigMap* configMap)
    : m_Problem(problem)
{
    TakeRequired(configMap, "PopulationSize", m_PopulationSize);
    TakeRequired(configMap, "GenerationLimit", m_GenerationLimit);
    TakeRequired(configMap, "HeuristicWeight", m_HeuristicWeight);
    TakeRequired(configMap, "EvaporationRate", m_EvaporationRate);
    TakeRequired(configMap, "MinPheromone", m_MinPheromone);

    const CPathGraph& graph = m_Problem->GetGraph();
    for (std::size_t node = 0; node < graph.GetNodesCount(); ++node) {
        for (const SPathEdge& edge : graph.GetEdgesFrom(static_cast<int>(node))) {
            for (float cost : edge.m_Costs) {
                if (cost <= 0.0f) throw std::runtime_error("MACS: edge costs must be positive");
            }
        }
    }
    for (std::size_t k = 0; k < PATH_CRITERIA_COUNT; ++k) {
        m_RemainingCosts[k] = graph.CostsToTarget(m_Problem->GetEndNode(), k);
    }
}

CMACS_PATH::~CMACS_PATH()
{
    for (SMOIndividual* individual : m_Archive) {
        delete individual;
    }
    delete m_Problem;
}

void CMACS_PATH::RunOptimization()
{
    Reset();

    std::vector<std::vector<int>> paths;
    for (std::size_t k = 0; k < PATH_CRITERIA_COUNT; ++k) {
        paths.push_back(m_Problem->GetSeed(k));
    }
    AddToArchive(paths);

    for (int generation = 0; generation < m_GenerationLimit; ++generation) {
        paths.clear();
        for (int ant = 0; ant < m_PopulationSize; ++ant) {
            paths.push_back(AntMarch());
        }
        AddToArchive(paths);
        LeavePheromone();
    }

    LogParetoFront(m_Archive);
    LogRoutes();
}

void CMACS_PATH::Reset()
{
    for (SMOIndividual* individual : m_Archive) {
        delete individual;
    }
    m_Archive.clear();

    const CPathGraph& graph = m_Problem->GetGraph();
    m_Pheromone.resize(graph.GetNodesCount());
    for (std::size_t node = 0; node < m_Pheromone.size(); ++node) {
        m_Pheromone[node].assign(graph.GetEdgesFrom(static_cast<int>(node)).size(), 1.0f);
    }
}

CMACS_PATH::TWeights CMACS_PATH::DrawWeights() const
{
    // Three uniform shares that sum to 1: length, danger, air pollution
    std::array<double, 3> shares{};
    double sum = 0.0;
    for (double& share : shares) {
        share = -std::log(CRandom::GetFloat(std::numeric_limits<float>::min(), 1.0f));
        sum += share;
    }

    // PM2.5 and PM10 lead to almost the same routes, so they split one share
    TWeights weights{};
    weights[LENTH] = shares[0] / sum;
    weights[DANGER] = shares[1] / sum;
    weights[PM25] = shares[2] / sum / 2.0;
    weights[PM10] = shares[2] / sum / 2.0;
    return weights;
}

double CMACS_PATH::StepValue(int from, std::size_t edgeIndex, const TWeights& weights) const
{
    const SPathEdge& edge = m_Problem->GetGraph().GetEdgesFrom(from)[edgeIndex];
    double value = m_Pheromone[from][edgeIndex];
    for (std::size_t k = 0; k < PATH_CRITERIA_COUNT; ++k) {
        const double cost = edge.m_Costs[k];
        const double detour = std::max(0.0, cost + m_RemainingCosts[k][edge.m_To] - m_RemainingCosts[k][from]);
        value *= std::pow(cost / (cost + detour), weights[k] * m_HeuristicWeight);
    }
    return value;
}

std::vector<int> CMACS_PATH::AntMarch() const
{
    const CPathGraph& graph = m_Problem->GetGraph();
    const TWeights weights = DrawWeights();

    std::vector<int> path{m_Problem->GetStartNode()};
    std::vector<bool> visited(graph.GetNodesCount(), false);
    visited[path.back()] = true;

    std::vector<std::pair<int, double>> candidates;
    while (path.back() != m_Problem->GetEndNode() && path.size() < m_Problem->GetMaxPathLength()) {
        const int current = path.back();
        const std::vector<SPathEdge>& edges = graph.GetEdgesFrom(current);

        candidates.clear();
        double sum = 0.0;
        for (std::size_t i = 0; i < edges.size(); ++i) {
            const int next = edges[i].m_To;
            if (visited[next] || std::isinf(m_RemainingCosts[LENTH][next])) continue;
            const double value = StepValue(current, i, weights);
            candidates.push_back({next, value});
            sum += value;
        }
        if (candidates.empty()) break;

        // Roulette wheel selection
        double draw = CRandom::GetFloat(0.0f, 1.0f) * sum;
        int chosen = candidates.back().first;
        for (const auto& [node, value] : candidates) {
            if (draw < value) {
                chosen = node;
                break;
            }
            draw -= value;
        }
        path.push_back(chosen);
        visited[chosen] = true;
    }

    if (path.back() != m_Problem->GetEndNode()) {
        m_Problem->RepairPath(path, CPathProblem::RANDOM_CRITERION);
    }
    return path;
}

void CMACS_PATH::LeavePheromone()
{
    for (std::vector<float>& edges : m_Pheromone) {
        for (float& pheromone : edges) {
            pheromone = std::max(m_MinPheromone, (1.0f - m_EvaporationRate) * pheromone);
        }
    }

    std::set<std::pair<int, int>> archiveEdges;
    for (const SMOIndividual* individual : m_Archive) {
        const std::vector<int>& path = individual->m_Genotype.m_IntGenotype;
        for (std::size_t i = 1; i < path.size(); ++i) {
            archiveEdges.insert({path[i - 1], path[i]});
        }
    }

    for (const auto& [from, to] : archiveEdges) {
        const std::vector<SPathEdge>& edges = m_Problem->GetGraph().GetEdgesFrom(from);
        for (std::size_t e = 0; e < edges.size(); ++e) {
            if (edges[e].m_To == to) m_Pheromone[from][e] += m_EvaporationRate;
        }
    }
}

void CMACS_PATH::AddToArchive(const std::vector<std::vector<int>>& paths)
{
    std::vector<SMOIndividual*> individuals;
    for (const std::vector<int>& path : paths) {
        individuals.push_back(CreateIndividual(path));
    }
    ArchiveUtils::CopyToArchiveWithFiltering(individuals, m_Archive);
    for (SMOIndividual* individual : individuals) {
        delete individual;
    }
}

void CMACS_PATH::LogRoutes() const
{
    std::ostringstream oss;
    for (const SMOIndividual* individual : m_Archive) {
        const std::vector<int>& path = individual->m_Genotype.m_IntGenotype;
        for (std::size_t i = 0; i < path.size(); ++i) {
            if (i > 0) oss << ";";
            oss << path[i];
        }
        oss << "\n";
    }
    CExperimentLogger::LogSolution(oss.str().c_str());
}

SMOIndividual* CMACS_PATH::CreateIndividual(const std::vector<int>& path) const
{
    SGenotype genotype;
    genotype.m_IntGenotype = path;
    std::vector<float> evaluation;
    std::vector<float> normalizedEvaluation;
    auto* individual = new SMOIndividual(genotype, evaluation, normalizedEvaluation);
    m_Problem->Evaluate(*individual);
    return individual;
}
