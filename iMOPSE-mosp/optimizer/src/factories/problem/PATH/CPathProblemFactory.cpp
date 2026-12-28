#include "factories/problem/MOSP/CMOSPFactory.h"
#include "CPathProblemFactory.h"
#include <algorithm>
#include <array>
#include <memory>
#include <stdexcept>
#include <string>

CPathProblem* CPathProblemFactory::CreatePathProblem(const char* problemDefinitionPath) {
    std::unique_ptr<CMOSPTemplate> mospTemplate(CMOSPFactory::ReadCMOSPTemplate(problemDefinitionPath));

    const std::array<std::string, PATH_CRITERIA_COUNT> criteriaNames = {
        "length_m",
        "danger_cost",
        "pm25_dose_ug",
        "pm10_dose_ug"
    };
    const std::vector<std::string>& fileCriteria = mospTemplate->GetCriteriaNames();
    std::array<std::size_t, PATH_CRITERIA_COUNT> columns{};
    for (std::size_t i = 0; i < PATH_CRITERIA_COUNT; ++i) {
        const auto it = std::find(fileCriteria.begin(), fileCriteria.end(), criteriaNames[i]);
        if (it == fileCriteria.end()) {
            throw std::runtime_error("Missing required criterion in .mosp CRITERIA header: " + criteriaNames[i]);
        }
        columns[i] = static_cast<std::size_t>(it - fileCriteria.begin());
    }

    const std::vector<SMOSPEdge>& edges = mospTemplate->GetEdges();
    TPathCosts totals{};
    for (const SMOSPEdge& edge : edges) {
        for (std::size_t i = 0; i < PATH_CRITERIA_COUNT; ++i) {
            totals[i] += static_cast<float>(edge.costs.at(columns[i]));
        }
    }
    TPathCosts weights{};
    for (std::size_t i = 0; i < PATH_CRITERIA_COUNT; ++i) {
        weights[i] = totals[i] > 0.0f ? 1.0f / totals[i] : 0.0f;
    }
    CPathGraph graph(mospTemplate->GetNodesCount());
    for (const SMOSPEdge& edge : edges) {
        if (edge.u == edge.v) continue;
        TPathCosts costs{};
        for (std::size_t i = 0; i < PATH_CRITERIA_COUNT; ++i) {
            costs[i] = static_cast<float>(edge.costs.at(columns[i]));
        }
        graph.AddOrMergeEdge(static_cast<int>(edge.u), static_cast<int>(edge.v), costs, weights);
    }
    const int startNode = static_cast<int>(mospTemplate->GetOriginNodeIdx());
    const int endNode = static_cast<int>(mospTemplate->GetDestinationNodeIdx());
    return new CPathProblem(std::move(graph), startNode, endNode);
}
