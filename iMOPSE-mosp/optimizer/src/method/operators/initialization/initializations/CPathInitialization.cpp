#include "CPathInitialization.h"
#include "utils/random/CRandom.h"


SMOIndividual* CPathInitialization::CreateMOIndividual(SProblemEncoding& encoding) {
    SGenotype genotype;
    genotype.m_IntGenotype = CreateRandomPath();

    std::vector<float> evaluation(encoding.m_objectivesNumber, 0.0f);
    std::vector<float> normalizedEvaluation(encoding.m_objectivesNumber, 0.0f);
    return new SMOIndividual(genotype, evaluation, normalizedEvaluation);
}

std::vector<int> CPathInitialization::CreateRandomPath() const {
    const CPathGraph& graph = m_Problem.GetGraph();

    std::vector<bool> visited(graph.GetNodesCount(), false);
    std::vector<int> path{m_Problem.GetStartNode()};

    visited[m_Problem.GetStartNode()] = true;

    while (!path.empty() && path.back() != m_Problem.GetEndNode()) {
        std::vector<int> neighbors;

        for (const SPathEdge& edge : graph.GetEdgesFrom(path.back())) {
            if (!visited[edge.m_To]) {
                neighbors.push_back(edge.m_To);
            }
        }
        if (neighbors.empty()) {
            path.pop_back();
            continue;
        }

        const int next = neighbors[CRandom::GetInt(0, static_cast<int>(neighbors.size()))];
        visited[next] = true;
        path.push_back(next);
    }
    if (path.empty()) {
        throw std::runtime_error("Failed to create a valid path from start to end node.");
    }
    return path;
}