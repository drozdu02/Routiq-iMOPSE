#pragma once

#include <array>
#include <cstddef>
#include <vector>
#include "method/configMap/SConfigMap.h"
#include "method/methods/MO/AMOMethod.h"
#include "problem/problems/PATH/CPathProblem.h"

// Simplified MACS (Baran and Schaerer, 2003) for the PATH problem.
// See docs/implement-macs-for-path.md for the differences from the published algorithm.
class CMACS_PATH : public AMOMethod
{
public:
    CMACS_PATH(CPathProblem* problem, SConfigMap* configMap);
    ~CMACS_PATH() override;

    void RunOptimization() override;
    void Reset() override;

    const std::vector<SMOIndividual*>& GetArchive() const { return m_Archive; }

private:
    using TWeights = std::array<double, PATH_CRITERIA_COUNT>;

    TWeights DrawWeights() const;
    double StepValue(int from, std::size_t edgeIndex, const TWeights& weights) const;
    std::vector<int> AntMarch() const;
    void LeavePheromone();
    void AddToArchive(const std::vector<std::vector<int>>& paths);
    void LogRoutes() const;
    SMOIndividual* CreateIndividual(const std::vector<int>& path) const;

    // Not an AProblem*: AProblem has no virtual destructor, and this class deletes the problem.
    CPathProblem* m_Problem;
    std::array<std::vector<double>, PATH_CRITERIA_COUNT> m_RemainingCosts;
    // m_Pheromone[node][i] belongs to edge i of GetEdgesFrom(node)
    std::vector<std::vector<float>> m_Pheromone;
    std::vector<SMOIndividual*> m_Archive;

    int m_PopulationSize = 0;
    int m_GenerationLimit = 0;
    float m_HeuristicWeight = 0.0f;
    float m_EvaporationRate = 0.0f;
    float m_MinPheromone = 0.0f;
};
