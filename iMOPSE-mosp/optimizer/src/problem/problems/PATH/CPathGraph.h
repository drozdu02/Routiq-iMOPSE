#pragma once

#include <cstddef>
#include <vector>
#include <stdexcept>
#include <algorithm>
#include <array>
#include <cstddef>
#include <functional>
#include <limits>
#include <queue>
#include <stdexcept>
#include <utility>

enum EPathCriterion : std::size_t {
    LENTH = 0,
    DANGER = 1,
    PM25 = 2,
    PM10 = 3,
};

constexpr std::size_t PATH_CRITERIA_COUNT = 4;
using TPathCosts = std::array<float, PATH_CRITERIA_COUNT>;

struct SPathEdge
{
    int m_To;
    TPathCosts m_Costs;
};

class CPathGraph
{
public:
    explicit CPathGraph(std::size_t nodesCount) : m_Adjacency(nodesCount) {}

    void AddEdge(int from, int to, const TPathCosts& costs) {
        if (!HasNode(from) || !HasNode(to)) throw std::runtime_error("Invalid node index");
        if (FindEdge(from, to) != nullptr) throw std::runtime_error("Even edge");

        m_Adjacency[from].push_back({to, costs});
    }

   void AddOrMergeEdge(int from, int to, const TPathCosts& costs, const TPathCosts& weights) {
        if (!HasNode(from) || !HasNode(to)) throw std::runtime_error("Invalid node index");
        for (SPathEdge& edge : m_Adjacency[from]) {
            if (edge.m_To == to) {
                if (WeightedSum(costs, weights) < WeightedSum(edge.m_Costs, weights)) {
                    edge.m_Costs = costs;
                }
                return;
            }
        }
        m_Adjacency[from].push_back({to, costs});

   }


    const SPathEdge* FindEdge(int from, int to) const {
        for (const SPathEdge& edge : m_Adjacency[from])
        {
            if (edge.m_To == to) return &edge;
        }
        return nullptr;
    }

    std::vector<int> ShortestPath(int from, int to, std::size_t criterion) const {
        const double infinity = std::numeric_limits<double>::infinity();
        std::vector<double> dist(m_Adjacency.size(), infinity);
        std::vector<int> prev(m_Adjacency.size(), -1);

        using TQueueItem = std::pair<double, int>;
        std::priority_queue<TQueueItem, std::vector<TQueueItem>, std::greater<TQueueItem>> queue;

        dist[from] = 0.0;
        queue.push({0.0, from});

        while (!queue.empty()) {
            const auto [currentDist, currentNode] = queue.top();
            queue.pop();

            if (currentNode == to) break;
            if (currentDist > dist[currentNode]) continue;

            for (const SPathEdge& edge : m_Adjacency[currentNode]) {
                const double newDist = currentDist + edge.m_Costs[criterion];
                if (newDist < dist[edge.m_To]) {
                    dist[edge.m_To] = newDist;
                    prev[edge.m_To] = currentNode;
                    queue.push({newDist, edge.m_To});
                }
            }
        }
        if (from != to && prev[to] == -1) return {}; 

        std::vector<int> path;
        for (int node = to; node != -1; node = prev[node]) {
            path.push_back(node);
            if (node == from) break;
        }
        std::reverse(path.begin(), path.end());
        return path;
    }

    // Lowest cost from every node to target. Infinity marks nodes that cannot reach it.
    std::vector<double> CostsToTarget(int target, std::size_t criterion) const {
        std::vector<std::vector<std::pair<int, float>>> incoming(m_Adjacency.size());
        for (std::size_t from = 0; from < m_Adjacency.size(); ++from) {
            for (const SPathEdge& edge : m_Adjacency[from]) {
                incoming[edge.m_To].push_back({static_cast<int>(from), edge.m_Costs[criterion]});
            }
        }

        std::vector<double> costs(m_Adjacency.size(), std::numeric_limits<double>::infinity());
        using TQueueItem = std::pair<double, int>;
        std::priority_queue<TQueueItem, std::vector<TQueueItem>, std::greater<TQueueItem>> queue;
        costs[target] = 0.0;
        queue.push({0.0, target});

        while (!queue.empty()) {
            const auto [cost, node] = queue.top();
            queue.pop();
            if (cost > costs[node]) continue;
            for (const auto& [from, edgeCost] : incoming[node]) {
                if (cost + edgeCost < costs[from]) {
                    costs[from] = cost + edgeCost;
                    queue.push({costs[from], from});
                }
            }
        }
        return costs;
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
    static double WeightedSum(const TPathCosts& costs, const TPathCosts& weights) {
        double sum = 0.0;
        for (std::size_t i = 0; i < PATH_CRITERIA_COUNT; ++i) {
            sum += costs[i] * weights[i];
        }
        return sum;
    }
    std::vector<std::vector<SPathEdge>> m_Adjacency;
};


