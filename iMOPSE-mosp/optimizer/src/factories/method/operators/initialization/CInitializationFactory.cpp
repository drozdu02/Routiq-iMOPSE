
#include <stdexcept>
#include <cstring>
#include "CInitializationFactory.h"
#include "method/operators/initialization/initializations/CInitialization.h"
#include "method/operators/initialization/initializations/CECVRPTWInitialization.h"
#include "method/operators/initialization/initializations/CPathInitialization.h"

AInitialization *CInitializationFactory::Create(SConfigMap* configMap, AProblem* problem)
{
    std::string initializationName;

    if (!configMap->TakeValue("InitializationName", initializationName)) {
        return new CInitialization();
    }

    if (strcmp(initializationName.c_str(), "ECVRPTW") == 0)
        return new CECVRPTWInitialization(dynamic_cast<CECVRPTW&>(*problem));

    if (initializationName == "PATH") {
        std::string populationSize;
        if (!configMap->TakeValue("PopulationSize", populationSize)) {
            throw std::runtime_error("PATH initialization requires PopulationSize");
        }
        configMap->AddLine("PopulationSize", populationSize);
        return new CPathInitialization(dynamic_cast<CPathProblem&>(*problem), std::stoul(populationSize));
    }

    throw std::runtime_error("Initialization name: " + std::string(initializationName) + " not supported");
}
