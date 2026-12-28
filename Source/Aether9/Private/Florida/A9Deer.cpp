// A9Deer.cpp : bkz. A9Deer.h. Model Tools/blender/a9_geyik.py; duruş malzemededir (Faz, Guc, Boyun, Kuyruk).
#include "Florida/A9Deer.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Florida/A9Ears.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Deer, Log, All);

AA9Deer::AA9Deer()
{
	PrimaryActorTick.bCanEverTick = true;
	Skin = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Post")); RootComponent = Skin; Skin->SetMobility(EComponentMobility::Movable); Skin->SetCollisionEnabled(ECollisionEnabled::NoCollision); Skin->SetCastShadow(true);
}

double AA9Deer::Floor(const FVector& P) const
{
	FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Geyik), false, this);
	return GetWorld()->LineTraceSingleByChannel(H, FVector(P.X, P.Y, P.Z + 250.0), FVector(P.X, P.Y, P.Z - 500.0), ECC_WorldStatic, Q) ? H.ImpactPoint.Z : P.Z;
}

void AA9Deer::Place(const FVector& From, const FVector& Road, const FVector& To, float Size, float Late)
{
	UStaticMesh* S = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Florida/Doga/Hayvan/SM_GY_Geyik"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!S) { UE_LOG(LogA9Deer, Error, TEXT("[A9] EKSIK MODEL: SM_GY_Geyik")); }
	Skin->SetStaticMesh(S); Tall = Size; SetActorScale3D(FVector(Size)); A = From; M = Road; B = To; Wait = Late; const double Yaw = FMath::RadiansToDegrees(FMath::Atan2(Road.Y - From.Y, Road.X - From.X));
	SetActorLocationAndRotation(FVector(From.X, From.Y, Floor(From)), FRotator(0.0, Yaw + 70.0, 0.0)); Go(EA9Deer::Graze);
}

void AA9Deer::Go(EA9Deer To)
{
	static const TCHAR* const N[] = { TEXT("otluyor"), TEXT("dinliyor"), TEXT("geciyor"), TEXT("dondu"), TEXT("kaciyor"), TEXT("gitti") };
	What = To; In = 0.f; UE_LOG(LogA9Deer, Display, TEXT("[A9] GEYIK %s %s, arac %.0f m, %.1f m/s"), Tall < 0.9f ? TEXT("genc") : TEXT("anne"), N[static_cast<int32>(To)], FVector::Dist2D(Car, GetActorLocation()) * 0.01, CarV);
	if (To == EA9Deer::Gone) { SetActorHiddenInGame(true); SetActorTickEnabled(false); }
}

void AA9Deer::Hear(const FVector& Nose, double Pace, float Horn)
{
	Car = Nose; CarV = FMath::Max(Pace, 0.0); const double Far = FVector::Dist2D(Nose, M) * 0.01;
	if (Horn < 0.6f && Far < 170.0 && !Moved() && !bHorn) { bHorn = true; }
}

void AA9Deer::Tick(float Dt)
{
	Super::Tick(Dt); In += Dt;
	const double Far = FVector::Dist2D(Car, M) * 0.01; const FVector Here = GetActorLocation(); FVector Want = FVector::ZeroVector; double Fast = 0.0;
	switch (What)
	{
	case EA9Deer::Graze:
		// Otlarken başını arada kaldırıp bakar; motoru 95 m'den duyar.
		NeckTo = FMath::Fmod(In, 9.f) > 6.6f ? 0.05f : -1.35f + 0.08f * FMath::Sin(In * 2.1f); if (Far < 95.0 || bHorn) { Go(EA9Deer::Listen); } break;
	case EA9Deer::Listen:
	{
		NeckTo = 0.12f; Tail = FMath::FInterpTo(Tail, 0.7f, Dt, 3.f);
		const bool bLed = !Lead.IsValid() || Lead->Moved(); const double Room = CarV * 2.5 + 9.0;      // sürücünün görüp durabileceği uzaklık: tepki 1 sn, 0,45 g fren
		if (bLed && ((bHorn && In > 0.35f) || (!Lead.IsValid() && Far < Room) || (Lead.IsValid() && Lead->InWay() == false && Lead->In > Wait))) { Go(EA9Deer::Cross); }
		break;
	}
	case EA9Deer::Cross:
	{
		Want = M; Fast = bHorn ? 11.0 : 7.5; NeckTo = 0.10f; const double Left = FVector::Dist2D(Here, M) * 0.01;
		if (Left < 0.7) { if (bHorn || bFroze) { Go(EA9Deer::Away); } else { bFroze = true; Go(EA9Deer::Freeze); } }
		break;
	}
	case EA9Deer::Freeze:      // farın ya da kornanın önünde donar: gerçek geyik de öyle yapar; araç 13 m'ye gelirse beklemez
		NeckTo = 0.16f; if (In > 1.5f + (CarV < 1.0 ? 1.2f : 0.f) || FVector::Dist2D(Car, Here) < 1300.0 + CarV * 60.0 || bHorn) { Go(EA9Deer::Away); } break;
	case EA9Deer::Away:
		Want = B; Fast = 13.0; NeckTo = 0.08f; if (FVector::Dist2D(Here, B) < 150.0) { Go(EA9Deer::Gone); return; } break;
	default: return;
	}
	// Son güvence: araç üstüne gelirse sıçrar; hiçbir koşulda altında kalmaz.
	if (InWay() && FVector::Dist2D(Car, Here) < 700.0 && CarV > 0.5) { Go(EA9Deer::Away); Speed = FMath::Max(Speed, 9.0); }
	Speed = FMath::FInterpConstantTo(Speed, Fast, static_cast<double>(Dt), Fast > Speed ? 13.0 : 16.0);
	FRotator F = GetActorRotation();
	if (!Want.IsZero()) { const FVector D = (Want - Here).GetSafeNormal2D(); F.Yaw = FMath::RInterpTo(FRotator(0, F.Yaw, 0), D.Rotation(), Dt, 5.f + 0.6f * static_cast<float>(Speed)).Yaw; }
	else if (What != EA9Deer::Graze)      // başı ve gövdesi araca döner
	{
		const double To = (Car - Here).Rotation().Yaw; F.Yaw = FMath::RInterpTo(FRotator(0, F.Yaw, 0), FRotator(0, To, 0), Dt, 1.6f).Yaw;
	}
	const FVector Next = Here + FRotator(0, F.Yaw, 0).Vector() * Speed * 100.0 * Dt; const double Ground = Floor(FVector(Next.X, Next.Y, Here.Z - Hop)); High = High == 0.0 ? Ground : FMath::FInterpTo(High, Ground, static_cast<double>(Dt), 14.0);
	// Adım boyu hızla uzar (yürüyüş 1,1 m, dörtnal 5 m); dörtnalda gövde havada kalır.
	const double Stride = FMath::GetMappedRangeValueClamped(FVector2D(0.8, 12.0), FVector2D(1.1, 5.0), Speed); Phase = FMath::Frac(Phase + static_cast<float>(Speed / Stride * Dt)); Power = FMath::FInterpTo(Power, static_cast<float>(FMath::Clamp(Speed / 8.0, 0.0, 1.0)), Dt, 9.f);
	Hop = 34.0 * Power * Power * FMath::Max(0.0, FMath::Sin(2.0 * UE_PI * (Phase + 0.12))) * Tall; F.Pitch = 7.0 * Power * FMath::Cos(2.0 * UE_PI * (Phase + 0.12));
	SetActorLocationAndRotation(FVector(Next.X, Next.Y, High + Hop), F);
	Neck = FMath::FInterpTo(Neck, NeckTo, Dt, 3.2f); Tail = FMath::FInterpTo(Tail, InWay() || What == EA9Deer::Away ? 2.2f : What == EA9Deer::Listen ? 0.7f : 0.12f * FMath::Max(0.f, FMath::Sin(In * 9.f) - 0.6f), Dt, 7.f);      // kaçarken beyaz bayrak kalkar
	Skin->SetCustomPrimitiveDataFloat(0, Phase); Skin->SetCustomPrimitiveDataFloat(1, Power); Skin->SetCustomPrimitiveDataFloat(2, Neck); Skin->SetCustomPrimitiveDataFloat(3, Tail);
	// Toynak: her inişte bir vuruş; asfaltta tok ve tıkırtılı.
	StepIn -= Dt; if (Speed > 1.5 && Hop < 3.0 && StepIn <= 0.f)
	{
		StepIn = 0.11f; if (UA9Ears* E = UA9Ears::Get(this)) { if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Florida/Doga/Ses/SW_GY_Toynak_%d"), FMath::RandRange(1, 5)), nullptr, LOAD_NoWarn | LOAD_Quiet)) { E->Strike(S, GetActorLocation(), 0.45f, FMath::FRandRange(0.92f, 1.08f)); } }
	}
}

FString AA9Deer::State() const { return FString::Printf(TEXT("GEYIK hal %d yer %.1f %.1f hiz %.1f"), static_cast<int32>(What), GetActorLocation().X * 0.01, GetActorLocation().Y * 0.01, Speed); }
