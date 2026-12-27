#include "CPathProblem.h"
#include "utils/logger/CExperimentLogger.h"
#include "utils/random/CRandom.h"

#include <string>
#include <utility>
#include <unordered_map>
#include <algorithm>

CPathProblem::CPathProblem(CPathGraph graph, int startNode, int endNode)
    : m_Graph(std::move(graph)), m_Start_Node(startNode), m_End_Node(endNode) {
        if (!m_Graph.HasNode(m_Start_Node) || !m_Graph.HasNode(m_End_Node) || m_Start_Node == m_End_Node) {
            throw std::runtime_error("Invalid start or end node index");
        }
        
        for (std::size_t node = 0; node < m_Graph.GetNodesCount(); ++node){
            for (const SPathEdge& edge : m_Graph.GetEdgesFrom(static_cast<int>(node))) {
                for (std::size_t c = 0; c < PATH_CRITERIA_COUNT; ++c) {
                    m_MaxCosts[c] += edge.m_Costs[c];
                }
            }
        }

        for (double maxCost : m_MaxCosts) {
            if (maxCost <= 0.0) {
                throw std::runtime_error("Invalid graph: max cost for a criterion is non-positive");
            }
        }
        std::size_t longestSeed = 0;

        for (std::size_t c = 0; c < PATH_CRITERIA_COUNT; ++c) {
            m_Seeds[c] = m_Graph.ShortestPath(m_Start_Node, m_End_Node, c);
            if (m_Seeds[c].empty()) {
                throw std::runtime_error("No path exists between start and end nodes for criterion " + std::to_string(c));
            }
            longestSeed = std::max(longestSeed, m_Seeds[c].size());
            m_MaxPathLength = static_cast<std::size_t>(1.5 * static_cast<double>(longestSeed));

            SEncodingSection pathSection {
                {SEncodingDescriptor{0.0f, static_cast<int>(m_Graph.GetNodesCount() - 1)}},
                EEncodingType::PATH
            };
        };
        m_ProblemEncoding = SProblemEncoding{static_cast<int>(PATH_CRITERIA_COUNT), {pathSection}};
    }

    bool CPathProblem::IsValidPath(const std::vector<int>&path) const {
        if (path.size() < 2 || path.size() > m_MaxPathLength) return false;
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

    std::size_t CPathProblem::ResolveCriterion(int criterionMode) {
        if (criterionMode == RANDOM_CRITERION) {
            return static_cast<std::size_t>(CRandom::GetInt(0, static_cast<int>(PATH_CRITERIA_COUNT)));
        }
        return static_cast<std::size_t>(criterionMode);
    }

    void CPathProblem::RemoveLoops(std::vector<int>& path) {
        std::unordered_map<int, std::size_t> position;
        std::vector<int> result;
        result.reserve(path.size());

        for (int node : path) {
            const auto it = position.find(node);
            if (it != position.end()) {
                for (std::size_t i = it->second + 1; i < result.size(); ++i) {
                    position.erase(result[i]);
                }
                result.resize(it->second + 1);
            }else {
                position[node] = result.size();
                result.push_back(node);
            }
        }
        path.swap(result);
    }

    bool CPathProblem::RepairPath(std::vector<int>& path, int criterionMode) const {
        if (path.empty() || path.front() != m_Start_Node) return false;

        RemoveLoops(path);
        if (path.back() == m_End_Node) {
            return path.size() <= m_MaxPathLength;
        }

        for (int attempt = 0; attempt < MAX_REPAIR_ATTEMPTS; ++attempt) {
            const std::size_t half = std::max<std::size_t>(1, path.size() / 2);
            const std::size_t cut = static_cast<std::size_t>(CRandom::GetInt(0, static_cast<int>(half)));
            const std::vector<int> suffix = m_Graph.ShortestPath(path[cut], m_End_Node, ResolveCriterion(criterionMode));
            if (suffix.empty()) continue;

            std::vector<int> candidate(path.begin(), path.begin() + static_cast<std::ptrdiff_t>(cut));
            candidate.insert(candidate.end(), suffix.begin(), suffix.end());
            RemoveLoops(candidate);

            if (candidate.size() <= m_MaxPathLength) {
                path.swap(candidate);
                return true;
            }
        }
        path = m_Seeds[ResolveCriterion(criterionMode)];
        return true;
    }

    void CPathProblem::Evaluate(AIndividual& individual) {
        const std::vector<int>& path = individual.m_Genotype.m_IntGenotype;

        individual.m_isValid = IsValidPath(path);

        if (!individual.m_isValid) {
            individual.m_Evaluation.assign(PATH_CRITERIA_COUNT, 0.0f);
            individual.m_NormalizedEvaluation.assign(PATH_CRITERIA_COUNT, 2.0f);
            for (std::size_t c = 0; c < PATH_CRITERIA_COUNT; ++c) {
                individual.m_Evaluation[c] = static_cast<float>(2.0 * m_MaxCosts[c]);
            }
            return;
        }
        std::array<double, PATH_CRITERIA_COUNT> totals{};
        for (std::size_t i = 1; i < path.size(); ++i) {
            const SPathEdge* edge = m_Graph.FindEdge(path[i - 1], path[i]);
            for (std::size_t c = 0; c < PATH_CRITERIA_COUNT; ++c) {
                totals[c] += edge->m_Costs[c];
            }
        }

        individual.m_Evaluation.assign(PATH_CRITERIA_COUNT, 0.0f);
        individual.m_NormalizedEvaluation.assign(PATH_CRITERIA_COUNT, 0.0f);
        for (std::size_t c = 0; c < PATH_CRITERIA_COUNT; ++c) {
            individual.m_Evaluation[c] = static_cast<float>(totals[c]);
            individual.m_NormalizedEvaluation[c] = static_cast<float>(totals[c] / m_MaxCosts[c]);
        }
    }
    void CPathProblem::LogSolution(AIndividual& individual) {
        std::string line;
        for (int node : individual.m_Genotype.m_IntGenotype) {
            if (!line.empty()) line += ";";
            line += std::to_string(node);
        }
        CExperimentLogger::AddLine(line.c_str());
    }