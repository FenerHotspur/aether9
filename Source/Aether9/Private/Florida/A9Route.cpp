// A9Route.cpp : bkz. A9Route.h.

#include "Florida/A9Route.h"

#include "Components/SplineComponent.h"

AA9Route::AA9Route()
{
	PrimaryActorTick.bCanEverTick = false;
	Line = CreateDefaultSubobject<USplineComponent>(TEXT("Cizgi")); RootComponent = Line;
	Line->SetMobility(EComponentMobility::Static);
}

void AA9Route::SetLine(const TArray<FVector>& Points)
{
	Line->SetSplinePoints(Points, ESplineCoordinateSpace::World, false);
	for (int32 I = 0; I < Points.Num(); ++I) { Line->SetSplinePointType(I, ESplinePointType::Linear, false); }
	Line->UpdateSpline();
}
