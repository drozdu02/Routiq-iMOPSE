#pragma once

#include "CPathGraph.h"
#include "problem/AProblem.h"

class CPathProblem : public AProblem
{
    public:
        CPathProblem(CPathGraph& graph, int startNode, int endNode);

        SProblemEncoding& GetProblemEncoding() override { return m_ProblemEncoding;}

        void Evaluate(AIndividual& individual) override;
        void LogSolution(AIndividual& individual) override;
        void LogAdditionalData() override;

        bool IsValidPath(const std::vector<int>& path) const;

        const CPathGraph& GetGraph() const { return m_Graph; }
        int GetStartNode() const { return m_Start_Node; }
        int GetEndNode() const { return m_End_Node; }
    
    private:
        CPathGraph& m_Graph;
        int m_Start_Node;
        int m_End_Node;
        SProblemEncoding m_ProblemEncoding;

        double m_MaxDistance = 0.0;
        double m_MaxRisk = 0.0;
}