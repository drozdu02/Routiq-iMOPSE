#pragma once

#include <cstddef>
#include <vector>
#include <stdexcept>

struct SPathEdge
{
    int m_To;
    float m_Distance;
    float m_Risk;
};

class CPathGraph
{
public:
    explicit CPathGraph(std::size_t nodesCount) : m_Adjacency(nodesCount) {}

    void AddEdge(int from, int to, float distance, float risk) {
        if (!HasNode(from) || !HasNode(to)) throw std::runtime_error("Invalid node index");
        if (FindEdge(from, to) != nullptr) throw std::runtime_error("Even edge");

        m_Adjacency[from].push_back({to, distance, risk});
    }

    void AddTwoWayEdge(int a, int b, float distance, float risk) {
        AddEdge(a, b, distance, risk);
        AddEdge(b, a, distance, risk);
    }

    const SPathEdge* FindEdge(int from, int to) const {
        for (const SPathEdge& edge : m_Adjacency[from])
        {
            if (edge.m_To == to) return &edge;
        }
        return nullptr;
    }

    bool HasNode(int node) const {
        return node >= 0 && static_cast<std::size_t>(node) < m_Adjacency.size();
    }

    const std::vector<SPathEdge>& GetEdgesFrom(int node) const {
        return m_Adjacency[node];
    }
    std::size_t GetNodesCount() const {
        return m_Adjacency.size();
    }

private:
    std::vector<std::vector<SPathEdge>> m_Adjacency;
};


