#include "CPathProblem.h"
#include "utils/logger/CExperimentLogger.h"

#include <string>
#include <utility>

CPathProblem::CPathProblem(CPathGraph graph, int startNode, int endNode)
    : m_Graph(std::move(graph)), m_Start_Node(startNode), m_End_Node(endNode) {
        if (!m_Graph.HasNode(m_Start_Node) || !m_Graph.HasNode(m_End_Node) || m_Start_Node == m_End_Node) {
            throw std::runtime_error("Invalid start or end node index");
        }
        SEncodingSection pathSection {
            {SEncodingDescriptor{0.0f, static_cast<float>(m_Graph.GetNodesCount() - 1)}},
            EEncodingType::PATH
        };
        m_ProblemEncoding = SProblemEncoding{2, {pathSection}, {}};

        for (std::size_t node = 0; node < m_Graph.GetNodesCount(); ++node) {
            for (const SPathEdge& edge : m_Graph.GetEdgesFrom(static_cast<int>(node))) {
                m_MaxDistance += edge.m_Distance;
                m_MaxRisk += edge.m_Risk;
            }
        }
        if (m_MaxDistance <= 0.0 || m_MaxRisk <= 0.0) {
            throw std::runtime_error("Graph must have positive total distance and risk");
        }
    }

    bool CPathProblem::IsValidPath(const std::vector<int>&path) const {
        if (path.size() < 2) return false;
        if (path.front() != m_Start_Node || path.back() != m_End_Node) return false;

        std::vector<bool> visited(m_Graph.GetNodesCount(), false);
        for (std::size_t i = 0; i < path.size(); ++i) {
            if (!m_Graph.HasNode(path[i])) return false;
            if (visited[path[i]]) return false;

            if (i > 0 && m_Graph.FindEdge(path[i - 1], path[i]) == nullptr) return false;

            visited[path[i]] = true;
        }
        return true;
    }

    void CPathProblem::Evaluate(AIndividual& individual) {
        const std::vector<int>& path = individual.m_Genotype.m_IntGenotype;

        individual.m_isValid = IsValidPath(path);
        if (!individual.m_isValid) {
            individual.m_Evaluation = {static_cast<float>(2.0 * m_MaxDistance), static_cast<float>(2.0 * m_MaxRisk)};
            individual.m_NormalizedEvaluation = {2.0f, 2.0f};
            return;
        }

        double distance = 0.0;
        double risk = 0.0;

        for (std::size_t i = 1; i < path.size(); ++i) {
            const SPathEdge* edge = m_Graph.FindEdge(path[i - 1], path[i]);
            distance += edge->m_Distance;
            risk += edge->m_Risk;
        }

        individual.m_Evaluation = {static_cast<float>(distance), static_cast<float>(risk)};
        individual.m_NormalizedEvaluation = {static_cast<float>(distance / m_MaxDistance), static_cast<float>(risk / m_MaxRisk)};
    }
    void CPathProblem::LogSolution(AIndividual& individual) {
        std::string line;
        for (int node : individual.m_Genotype.m_IntGenotype) {
            if (!line.empty()) line += ";";
            line += std::to_string(node);
        }
        CExperimentLogger::AddLine(line.c_str());
    }