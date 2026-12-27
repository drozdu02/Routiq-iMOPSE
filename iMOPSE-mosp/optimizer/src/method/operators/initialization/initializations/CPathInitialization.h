#pragma once

#include "../AInitialization.h"
#include "problem/problems/PATH/CPathProblem.h"

class CPathInitialization : public AInitialization
{   
    public:
        explicit CPathInitialization(const CPathProblem& problem) : m_Problem(problem) {}

        SMOIndividual* CreateMOIndividual(SProblemEncoding& encoding) override;
        SSOIndividual* CreateSOIndividual(SProblemEncoding&) override {
            throw NotSupported();
        }

        SSOIndividual* CreateSOIndividual(SProblemEncoding&, SGenotype&) override {
            throw NotSupported();
        }

        SSOIndividual* CreateNeighborSolution(SProblemEncoding&, const SSOIndividual&) override {
            throw NotSupported();
        }
        SParticle* CreateParticle(SProblemEncoding&) override {
            throw NotSupported();
        }
    private:
        static std::runtime_error NotSupported() {
            return std::runtime_error("This initialization operator does not support this operation.");
        }
        std::vector<int> CreateRandomPath() const;
        const CPathProblem& m_Problem;

};