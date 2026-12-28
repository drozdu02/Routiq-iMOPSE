#pragma once

#include "CPathGraph.h"
#include "problem/AProblem.h"
#include <array>
#include <cstddef>
#include <vector>

class CPathProblem : public AProblem
{
    public:
        static constexpr int RANDOM_CRITERION = -1;
        CPathProblem(CPathGraph graph, int startNode, int endNode);

        SProblemEncoding& GetProblemEncoding() override { return m_ProblemEncoding;}

        void Evaluate(AIndividual& individual) override;
        void LogSolution(AIndividual& individual) override;
        void LogAdditionalData() override {}

        bool IsValidPath(const std::vector<int>& path) const;

        bool RepairPath(std::vector<int>& path, int criterionMode) const;
        static void RemoveLoops(std::vector<int>& path);
        static std::size_t ResolveCriterion(int criterionMode);

        const CPathGraph& GetGraph() const { return m_Graph; }
        int GetStartNode() const { return m_Start_Node; }
        int GetEndNode() const { return m_End_Node; }
        std::size_t GetMaxPathLength() const { return m_MaxPathLength; }
        const std::vector<int>& GetSeed(std::size_t criterion) const { return m_Seeds[criterion]; }
    
    private:
        static constexpr int MAX_REPAIR_ATTEMPTS = 10;
        CPathGraph m_Graph;
        int m_Start_Node;
        int m_End_Node;
        SProblemEncoding m_ProblemEncoding;

        std::array<double, PATH_CRITERIA_COUNT> m_MaxCosts{};
        std::array<std::vector<int>, PATH_CRITERIA_COUNT> m_Seeds{};
        std::size_t m_MaxPathLength = 0;
};