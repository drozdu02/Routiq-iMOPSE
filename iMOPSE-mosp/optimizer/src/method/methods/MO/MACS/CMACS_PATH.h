#pragma once

#include <array>
#include <cstddef>
#include <vector>
#include "method/configMap/SConfigMap.h"
#include "method/methods/MO/AMOMethod.h"
#include "problem/problems/PATH/CPathProblem.h"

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

    CPathProblem* m_Problem;
    std::array<std::vector<double>, PATH_CRITERIA_COUNT> m_RemainingCosts;
    std::vector<std::vector<float>> m_Pheromone;
    std::vector<SMOIndividual*> m_Archive;

    int m_PopulationSize = 0;
    int m_GenerationLimit = 0;
    float m_HeuristicWeight = 0.0f;
    float m_EvaporationRate = 0.0f;
    float m_MinPheromone = 0.0f;
};
