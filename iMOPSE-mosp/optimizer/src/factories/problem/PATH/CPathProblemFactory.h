#pragma once

#include "problem/problems/PATH/CPathProblem.h"

class CPathProblemFactory {
    public:
        static CPathProblem* CreatePathProblem(const char* problemDefinitionPath);
};