#include "CPathInitialization.h"
#include "utils/random/CRandom.h"


SMOIndividual* CPathInitialization::CreateMOIndividual(SProblemEncoding& encoding) {
    const std::size_t indexInPopulation = m_CreatedCount++ % m_PopulationSize;
    SGenotype genotype;
    if (indexInPopulation < PATH_CRITERIA_COUNT) {
        genotype.m_IntGenotype = m_Problem.GetSeed(indexInPopulation);
    } else {
        genotype.m_IntGenotype = CreateRandomPath();    
    }

    std::vector<float> evaluation(encoding.m_objectivesNumber, 0.0f);
    std::vector<float> normalizedEvaluation(encoding.m_objectivesNumber, 0.0f);
    return new SMOIndividual(genotype, evaluation, normalizedEvaluation);
}

std::vector<int> CPathInitialization::CreateRandomPath() const {
    const CPathGraph& graph = m_Problem.GetGraph();

    std::vector<bool> visited(graph.GetNodesCount(), false);
    std::vector<int> path{m_Problem.GetStartNode()};

    visited[m_Problem.GetStartNode()] = true;

    while (path.back() != m_Problem.GetEndNode() && path.size() < m_Problem.GetMaxPathLength()) {
        std::vector<int> neighbors;

        for (const SPathEdge& edge : graph.GetEdgesFrom(path.back())) {
            if (!visited[edge.m_To]) {
                neighbors.push_back(edge.m_To);
            }
        }
        if (neighbors.empty()) {
            break;
        }

        const int next = neighbors[CRandom::GetInt(0, static_cast<int>(neighbors.size()))];
        visited[next] = true;
        path.push_back(next);
    }
    m_Problem.RepairPath(path, CPathProblem::RANDOM_CRITERION);
    return path;
}