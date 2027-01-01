// MSVC refuses a local variable named after a class member, g++ says nothing by default. This file only has to compile.
#pragma GCC diagnostic error "-Wshadow"
#include "HappyMart.h"
#include "Rules/Buddy.h"
#include "Rules/Campaign.h"
#include "Rules/Director.h"
#include "Rules/Disaster.h"
#include "Rules/Memory.h"
#include "Rules/Mode.h"
#include "Rules/Scares.h"
#include "Rules/Script.h"
int main() {}
