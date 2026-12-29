# Implement MACS for the PATH problem

This guide lists the changes that add a multi-objective ant algorithm to the PATH problem. The algorithm is a simplified version of MACS (Barán and Schaerer, 2003). It is not MACS-VRPTW (Gambardella, Taillard, and Agazzi, 1999), which has a similar name. You add one method class, one graph function, one factory entry, and one configuration file.

The class follows the structure of [CACO_TSP](../optimizer/src/method/methods/SO/ACO/TSP-BASED/CACO_TSP.cpp). `CACO_TSP` itself does not change.

The code exists in [CMACS_PATH.cpp](../optimizer/src/method/methods/MO/MACS/CMACS_PATH.cpp). The constructor also rejects a graph that has an edge cost of 0 or less.

## Know the rules before you code

Each edge has four costs, four heuristic values, and one pheromone value. The costs are length, danger, PM2.5, and PM10.

An ant at node `u` chooses the next node `v` with a probability proportional to this value:

```text
pheromone(u,v) * product over k of heuristic_k(u,v) ^ (weight_k * HeuristicWeight)
```

The heuristic compares the cost of the edge with the detour that the edge causes:

```text
detour_k    = cost_k(u,v) + remaining_k(v) - remaining_k(u)
heuristic_k = cost_k(u,v) / (cost_k(u,v) + detour_k)
```

`remaining_k(v)` is the lowest possible cost of criterion `k` from `v` to the destination. The heuristic is 1 when the edge lies on a best route for criterion `k`. It falls towards 0 as the detour grows.

## Map CACO_TSP to the new class

| `CACO_TSP` | `CMACS_PATH` |
|---|---|
| Inherits from `ASOMethod` | Inherits from `AMOMethod` |
| `m_PheromoneMap`, an N×N matrix | `m_Pheromone`, one value per graph edge |
| `m_DistanceMatrix` | `m_RemainingCosts`, one list per criterion |
| `m_GloballyBest` | `m_Archive`, all non-dominated routes |
| `AntMarch` visits every city | `AntMarch` walks from the start to the destination |
| `LeavePheromone` rewards by fitness | `LeavePheromone` rewards the edges of archive routes |
| `GetBestRoute`, `RandomAnts` | Not needed |

Do not copy these parts of `CACO_TSP`:

- `LeavePheromone` gives the best ant no pheromone and gives the worst ant the most.
- `LeavePheromone` divides the deposit by the distance again at every step of the route.
- `RunAnts` keeps the last ant that beats the previous best ant, not the best ant.
- The `switch` in `Reset` has no `break`, so every mode sets the pheromone to 1.

## Add the remaining costs to CPathGraph

Add this public function to [CPathGraph.h](../optimizer/src/problem/problems/PATH/CPathGraph.h). It runs Dijkstra backwards from the destination. A node that cannot reach the destination gets infinity.

```cpp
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
```

## Create the CMACS_PATH class

Create `CMACS_PATH.h` and `CMACS_PATH.cpp` in `optimizer/src/method/methods/MO/MACS/`. CMake finds new source files by itself, but you must run the CMake configuration again.

```cpp
#pragma once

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
	std::vector<int> AntMarch() const;
	double StepValue(int from, std::size_t edgeIndex, const TWeights& weights) const;
	void LeavePheromone();
	void AddToArchive(const std::vector<std::vector<int>>& paths);
	void LogRoutes() const;
	SMOIndividual* CreateIndividual(const std::vector<int>& path);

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
```

Keep `m_Problem` as `CPathProblem*`. `AProblem` has no virtual destructor, so you must not delete the problem through an `AProblem*`.

### Constructor and Reset

1. In the constructor, read the five parameters with `TakeValue`. Throw an exception if a parameter is missing.
2. In the constructor, call `CostsToTarget` once for each criterion and store the results in `m_RemainingCosts`.
3. In `Reset`, delete the archive routes and clear `m_Archive`.
4. In `Reset`, give `m_Pheromone[u]` one value of 1 for each edge in `GetEdgesFrom(u)`.

`CProgram` calls `Reset` after each run, not before it. Call `Reset` at the start of `RunOptimization`, as `CACO_TSP` does.

### DrawWeights

1. Draw three random shares that sum to 1, for length, danger, and air pollution. To draw them, take `-log(x)` of three random numbers from 0 to 1, then divide each result by their sum. Exclude `x = 0`.
2. Split the air pollution share equally between PM2.5 and PM10.

PM2.5 and PM10 lead to almost the same routes. Four independent weights would give air pollution about half of the influence.

### StepValue

```cpp
double CMACS_PATH::StepValue(int from, std::size_t edgeIndex, const TWeights& weights) const
{
	const SPathEdge& edge = m_Problem->GetGraph().GetEdgesFrom(from)[edgeIndex];
	double value = m_Pheromone[from][edgeIndex];
	for (std::size_t k = 0; k < PATH_CRITERIA_COUNT; ++k) {
		const double cost = edge.m_Costs[k];
		const double detour = std::max(0.0, cost + m_RemainingCosts[k][edge.m_To] - m_RemainingCosts[k][from]);
		value *= std::pow(cost / (cost + detour), weights[k] * m_HeuristicWeight);
	}
	return value;
}
```

This code needs edge costs above 0. The 15:30 Wrocław file meets this condition for all four criteria.

### AntMarch

1. Draw the weights of the ant.
2. Start the route at `GetStartNode()`.
3. Collect the neighbors that the ant has not visited and that can reach the destination.
4. Choose one neighbor at random in proportion to its `StepValue`.
5. Repeat steps 3 and 4 until the ant reaches `GetEndNode()`, has no neighbors left, or has `GetMaxPathLength()` nodes.
6. If the ant did not reach the destination, call `RepairPath(path, CPathProblem::RANDOM_CRITERION)`.

Write the random choice in step 4 yourself, with one call to `CRandom::GetFloat`. Do not use `CRandom::GetWeightedInt`. It sorts a copy of the weights and returns an index into the sorted copy, so it selects the wrong neighbor.

### LeavePheromone

Every edge loses pheromone, down to `MinPheromone`. Then each edge that occurs in an archive route gains a fixed amount, once per generation. Pheromone therefore stays between `MinPheromone` and 1.

```cpp
void CMACS_PATH::LeavePheromone()
{
	for (std::vector<float>& edges : m_Pheromone) {
		for (float& pheromone : edges) {
			pheromone = std::max(m_MinPheromone, (1.0f - m_EvaporationRate) * pheromone);
		}
	}

	std::set<std::pair<int, int>> archiveEdges;
	for (const SMOIndividual* individual : m_Archive) {
		const std::vector<int>& path = individual->m_Genotype.m_IntGenotype;
		for (std::size_t i = 1; i < path.size(); ++i) {
			archiveEdges.insert({path[i - 1], path[i]});
		}
	}

	for (const auto& [from, to] : archiveEdges) {
		const std::vector<SPathEdge>& edges = m_Problem->GetGraph().GetEdgesFrom(from);
		for (std::size_t e = 0; e < edges.size(); ++e) {
			if (edges[e].m_To == to) m_Pheromone[from][e] += m_EvaporationRate;
		}
	}
}
```

### RunOptimization

1. Call `Reset`.
2. Evaluate the four seed routes from `GetSeed` and add them to the archive.
3. For each generation, send `PopulationSize` ants and evaluate their routes.
4. Pass the routes to `ArchiveUtils::CopyToArchiveWithFiltering`. This function stores copies, so delete your own individuals after the call.
5. Call `LeavePheromone`.
6. After the last generation, call `LogParetoFront(m_Archive)` and `LogRoutes()`.

`LogParetoFront` writes the four costs of each route to `results.csv`. `LogRoutes` writes the node numbers to `solutions.csv` through `CExperimentLogger::LogSolution`. Use one line per route, in the same order as `results.csv`. The inherited `LogSolutions` does not work here because it reads `m_FloatGenotype`, and PATH uses `m_IntGenotype`.

## Register the method

In [CMethodFactory.cpp](../optimizer/src/factories/method/CMethodFactory.cpp), add this block before the call to `CInitializationFactory::Create`. MACS does not use an initialization, crossover, or mutation operator.

```cpp
if (methodName == "MACS")
{
	auto* pathProblem = dynamic_cast<CPathProblem*>(problem);
	if (pathProblem == nullptr) {
		throw std::runtime_error("MACS supports only the PATH problem");
	}
	return new CMACS_PATH(pathProblem, configMap);
}
```

`dynamic_cast` compiles because `AProblem` has virtual functions.

Create `configurations/methods/MACS/MACS_PATH.cfg`:

```text
MethodName MACS
PopulationSize 50
GenerationLimit 100
HeuristicWeight 5
EvaporationRate 0.1
MinPheromone 0.01
```

## Test the implementation

1. Test `CostsToTarget` on a small directed graph that has a one-way edge and an unreachable node.
2. Test `CMACS_PATH` on a small graph with a known set of non-dominated routes. Compare the set with `GetArchive()`.
3. Build `imopse`, then run it from the `iMOPSE-mosp` directory. Replace `<build>` with your build directory.

```bash
<build>/imopse configurations/methods/MACS/MACS_PATH.cfg PATH configurations/problems/MOSP/wroclaw_mosp_network_weekly_2026-11-27_15_30.mosp out 1 42
```

The work is complete when all these statements are true:

- `IsValidPath` accepts every route in the archive.
- No route in the archive dominates another route.
- No route costs less than the seed of the same criterion. The seed lengths are 115, 152, 153, and 154 nodes.
- Two runs with the same seed number write identical files.
- A run with three repetitions finishes, and each repetition starts with an empty archive.

A Python prototype of these rules ran on the same file with 100 generations of 50 ants. The table shows two random seeds for each `HeuristicWeight`.

| `HeuristicWeight` | Ants that arrived without repair | Routes in the archive |
|---|---|---|
| 5 | 97%, 97% | 113, 120 |
| 10 | 99%, 99% | 109, 93 |
| 20 | 100%, 100% | 75, 66 |

The prototype discarded the ants that did not arrive, and the C++ version repairs them. Expect similar numbers, not equal numbers.

The C++ version ran five times on the same file, with seed numbers 42 to 46. An `EvaporationRate` of 0 keeps all pheromone at 1, so that setting shows the result without pheromone.

| `EvaporationRate` | Ants that arrived without repair | Routes in the archive |
|---|---|---|
| 0.1 | 97.7% | 113 to 119 |
| 0 | 80.2% | 65 to 78 |

## Differences from the published MACS

Name these differences when you describe the algorithm in the project report:

- The published MACS has three objectives, but only two of them have a heuristic. This version has four criteria, and each one has a heuristic.
- In the published MACS, ant `k` of `m` ants uses the fixed weights `k/m` and `1 - k/m`. This version draws random weights for each ant, because one number cannot spread weights over four criteria.
- The heuristic uses the remaining cost to the destination. Ghoseiri and Nadjari (2010) use a similar idea for shortest paths.
- Each rewarded edge gains a fixed amount once per generation. This rule comes from the m-ACO3 variant of Alaya et al. (2007). The published MACS updates the edges once for each archive solution, and the amount is `EvaporationRate` divided by the product of two objective values.
- Every edge loses pheromone after each generation. In the published MACS, the update after each generation changes only the edges of archive routes.
- This version has no greedy choice and no pheromone update during the walk.
- This version has no pheromone restart. The published MACS resets all pheromone when the average objective values of the archive improve, and it skips the reward in that generation.
- The published MACS uses 10 ants, `β = 1`, and `ρ = 0.1`. This version uses 50 ants and a `HeuristicWeight` of 5, because its heuristic is different.

These statements about the published MACS come from a draft copy of Barán and Schaerer (2003). The draft says that an ant explores with probability `q0 = 0.9`. Ant Colony System uses `q0` for the opposite, the greedy choice. Check the final paper before you add the greedy choice.

The authors write that the method extends to other objectives and other problems, with one heuristic for each objective and one shared pheromone matrix. `CMACS_PATH` is such an extension.