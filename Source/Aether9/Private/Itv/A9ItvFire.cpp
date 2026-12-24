// A9ItvFire.cpp
// Mars gemisinde elektrik arızası: yaşam destek rafının fan motoru. Rastgele değildir: yatağın ömrü üssün saatiyle dolar.
// Neden: yatak sıkışır, motor çok akım çeker, sargı ısınır. Belirti: vantilatör sesi değişir, ark ve duman, kapının üstündeki lambalar.
// Çözüm: 1) gücü kes, 2) alev varsa CO2 tüpü, 3) yeni fanı tak. Güç kesilmeden söndürülen alev yeniden tutuşur; gerçek kural budur.
// Yerçekimi yokken duman yükselmez, kaynağın çevresinde top gibi büyür ve zayıf hava akımıyla sürüklenir; alev küre biçimindedir.

#include "Itv/A9ItvOrbit.h"

#include "Camera/CameraActor.h"
#include "Components/StaticMeshComponent.h"
#include "Core/Aether9CVars.h"
#include "Engine/StaticMesh.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Talk/A9ShipTalk.h"
#include "UI/A9Tablet.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Fire, Log, All);

namespace
{
	constexpr double RoomAt = -480.0;            // cm: odanın sıfırı (A9ItvOrbit.cpp, RoomX)
	constexpr double FanLife = 620.0;            // üs saati; gemi çalıştıkça (tahmin, REALISM_REGISTER)
	constexpr float CatchFire = 45.f;            // güç kesilmezse alev alana kadar, s
	const FVector FanAt(-648.0, 122.0, 34.0);    // rafın önündeki ızgara, oda ekseni, cm
	const FVector BottleAt(-440.0, 214.0, 6.0);
	constexpr int32 Clouds = 14;
	enum EStage : uint8 { Fine, Smoking, Burning, Dead };
}

UStaticMeshComponent* AA9ItvOrbit::Sheet(const TCHAR* Material, TObjectPtr<UMaterialInstanceDynamic>& Out)
{
	UStaticMeshComponent* C = Put(TEXT("/Engine/BasicShapes/Plane"), Root, FTransform::Identity);
	C->SetCastShadow(false);
	C->SetVisibility(false);
	const FString Path = FString::Printf(TEXT("/Game/Aether9/Immersion/Materials/%s.%s"), Material, Material);
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet)) { C->SetMaterial(0, M); Out = C->CreateDynamicMaterialInstance(0); }
	else { UE_LOG(LogA9Fire, Error, TEXT("[A9] EKSIK VARLIK: %s"), Material); }
	return C;
}

void AA9ItvOrbit::BuildFire()
{
	if (Cloud.Num()) { return; }
	const FVector Room(RoomAt, 0, 0);
	for (int32 k = 0; k < Clouds; ++k) { TObjectPtr<UMaterialInstanceDynamic> D; Cloud.Add(Sheet(TEXT("M_TZ_Duman"), D)); CloudMat.Add(D); }
	Arc = Sheet(TEXT("M_TZ_Ark"), ArcMat);
	Flame = Sheet(TEXT("M_TZ_Alev"), FlameMat);
	auto Own = [this, &Room](const TCHAR* N, const FVector& P, double Turn)
	{
		UStaticMeshComponent* C = Put(*FString::Printf(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_%s"), N), Root, FTransform(FRotator(0.0, Turn, 0.0), P + Room));
		C->SetCastShadow(false);
		C->SetLightingChannels(false, true, false);
		return C;
	};
	for (int32 k = 0; k < 2; ++k)
	{
		UStaticMeshComponent* L = Own(TEXT("Uyari"), FVector(-703.0, k ? 13.0 : -13.0, 112.0), 180.0);
		FireLamp[k] = L->CreateDynamicMaterialInstance(0);
		if (FireLamp[k]) { FireLamp[k]->SetScalarParameterValue(TEXT("Hangi"), k ? 7.f : 5.f); FireLamp[k]->SetScalarParameterValue(TEXT("Guc"), 1.f); }
	}
	Bottle = Own(TEXT("Tup9"), BottleAt - FVector(0, 0, 30.0), 90.0);
	if (UMaterialInstanceDynamic* D = Bottle->CreateDynamicMaterialInstance(0)) { D->SetScalarParameterValue(TEXT("Guc"), 1.f); }
	FA9ItvRecord& I = A9LunarMemory::Get().Base.Itv;
	if (I.FanSince <= 0.0) { I.FanSince = A9LunarMemory::Get().Base.Hours; }
}

void AA9ItvOrbit::TestFire()
{
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	B.Itv.FanSince = B.Hours - FanLife - 1.0;
	B.Itv.FanStage = Fine;
	B.Parts = FMath::Max(B.Parts, 2.f);
	InsideFor = 30.f;
}

int32 AA9ItvOrbit::FireJob() const
{
	const uint8 S = A9LunarMemory::Get().Base.Itv.FanStage;
	if (S == Fine || !bInside || InQuarters()) { return 0; }
	const bool bFan = FVector::Dist(HeadP, FanAt) < 150.0, bShelf = FVector::Dist(HeadP, BottleAt) < 150.0;
	if (bShelf && !bCarry && (S == Burning || bCarryBack)) { return 2; }
	if (!bFan) { return 0; }
	if (!bPowerCut) { return 1; }
	if (S == Burning) { return bCarry ? 3 : 0; }
	return S == Dead ? 4 : 0;
}

void AA9ItvOrbit::Announce(const TCHAR* Id) const { if (UA9ShipTalkSubsystem* L = GetWorld()->GetSubsystem<UA9ShipTalkSubsystem>()) { L->Call(Id); } }

bool AA9ItvOrbit::FireUse()
{
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	switch (FireJob())
	{
	case 1:
		bPowerCut = true;
		Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterBirak"), 0.6f);
		if (B.Itv.FanStage == Smoking) { B.Itv.FanStage = Dead; }
		UE_LOG(LogA9Fire, Display, TEXT("[A9] Fan gücü kesildi, evre %d, %.0f s"), B.Itv.FanStage, StageFor);
		return true;
	case 2: bCarry = true; Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_KapakAc"), 0.5f); return true;
	case 3: SprayLeft = 3.2f; Sound(TEXT("/Game/Aether9/EarthReturn/Audio/SW_ER_RCS"), 0.5f, 0.8f); return true;
	case 4:
		if (B.Parts < 1.f) { Say(TEXT("No spare fan on board"), TEXT("Order parts from Earth"), 6.f); return true; }
		if (FitLeft <= 0.f) { FitLeft = 4.f; Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_KapakAc"), 0.5f); }
		return true;
	default: return false;
	}
}

FString AA9ItvOrbit::FirePrompt() const
{
	switch (FireJob())
	{
	case 1: return TEXT("E: Cut the power to the fan");
	case 2: return TEXT("E: Take the extinguisher");
	case 3: return TEXT("E: Spray");
	case 4: return FitLeft > 0.f ? TEXT("Fitting the spare fan") : TEXT("E: Fit the spare fan");
	default: break;
	}
	// Kolayda bir sonraki adımı söyler; diğerlerinde lambaya ve gözüne güvenirsin.
	const uint8 S = A9LunarMemory::Get().Base.Itv.FanStage;
	if (S == Fine || InQuarters() || !Aether9CVars::IsEasyMode()) { return FString(); }
	if (!bPowerCut) { return TEXT("Smoke at the life support rack: go there and cut the power"); }
	if (S == Burning) { return bCarry ? TEXT("Take the extinguisher to the fire") : TEXT("The extinguisher hangs between the windows"); }
	return TEXT("Fit a spare fan at the life support rack");
}

void AA9ItvOrbit::TickFire(float Dt)
{
	BuildFire();
	FA9BaseRecord& B = A9LunarMemory::Get().Base;
	FA9ItvRecord& I = B.Itv;
	InsideFor += Dt;
	StageFor += Dt;
	const uint8 Was = I.FanStage;
	if (UA9ShipTalkSubsystem* L = GetWorld()->GetSubsystem<UA9ShipTalkSubsystem>()) { L->SetAlarm(Was == Smoking || Was == Burning); }
	if (I.FanStage == Fine && InsideFor > 25.f && !InQuarters() && Passing == 0 && B.Hours - I.FanSince > FanLife)
	{
		I.FanStage = Smoking;
		bPowerCut = false;
		StageFor = 0.f;
		UA9TabletSubsystem::Heard(this, TEXT("NOTE"), TEXT("ITV-01: a fan bearing in the life support rack is stuck. The motor is too hot"));
	}
	else if (I.FanStage == Smoking && StageFor > CatchFire) { I.FanStage = Burning; }
	// Oyuncu hiçbir şey yapmazsa mürettebat söndürür; gemi kaybolmaz, ama iki parça gider.
	else if (I.FanStage == Burning && StageFor > 150.f) { I.FanStage = Dead; bPowerCut = true; B.Parts = FMath::Max(0.f, B.Parts - 1.f); UA9TabletSubsystem::Heard(this, TEXT("NOTE"), TEXT("ITV-01: the crew put out the fire. One spare part was lost")); }
	if (I.FanStage != Was) { StageFor = 0.f; if (I.FanStage != Fine) { Announce(I.FanStage == Smoking ? TEXT("alarm_smoke") : I.FanStage == Burning ? TEXT("alarm_fire") : TEXT("alarm_out")); } UE_LOG(LogA9Fire, Display, TEXT("[A9] Fan evresi %d -> %d"), Was, I.FanStage); if (I.FanStage != Dead) { Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_UyariTonu"), 0.55f); } }

	const bool bLive = !bPowerCut && (I.FanStage == Smoking || I.FanStage == Burning);
	SmokeOut = FMath::FInterpConstantTo(SmokeOut, bLive ? 1.f : (I.FanStage == Burning ? 0.7f : 0.f), Dt, bLive ? 0.045f : 0.028f);
	const FTransform Room = FTransform(FVector(RoomAt, 0, 0)) * GetActorTransform();
	const FVector Cam = Eye->GetActorLocation();
	auto Face = [&](UStaticMeshComponent* C, const FVector& P, double Size)
	{
		const FVector W = Room.TransformPosition(P);
		C->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZX((Cam - W).GetSafeNormal(), FVector::UpVector).ToQuat(), W, FVector(Size * 0.01)));
	};
	for (int32 k = 0; k < Cloud.Num(); ++k)
	{
		const bool bShow = SmokeOut > 0.01f;
		Cloud[k]->SetVisibility(bShow);
		if (!bShow || !CloudMat[k]) { continue; }
		// Bulut parçaları her yöne eşit açılır; hava akımı yavaşça arkaya çeker.
		const float Age = FMath::Frac(Clock * 0.021f + k * 0.0714f + 0.37f * (k % 3));
		const double A = k * 2.39996, Z = 1.0 - 2.0 * (k + 0.5) / Clouds, R = FMath::Sqrt(1.0 - Z * Z);
		const double Far = (12.0 + 62.0 * FMath::Pow(Age, 0.6f)) * (0.35 + 0.65 * SmokeOut);
		const FVector P = FanAt + FVector(FMath::Abs(FMath::Cos(A) * R) * 0.9, FMath::Sin(A) * R, Z) * Far + FVector(18.0, -14.0, 3.0) * Age;
		Face(Cloud[k], P, 26.0 + 86.0 * Age);
		CloudMat[k]->SetScalarParameterValue(TEXT("Goz"), static_cast<float>(k % 4));
		CloudMat[k]->SetScalarParameterValue(TEXT("Don"), k * 1.7f + Clock * (k & 1 ? 0.05f : -0.04f));
		CloudMat[k]->SetScalarParameterValue(TEXT("Guc"), SmokeOut * 0.85f * FMath::SmoothStep(0.f, 0.12f, Age) * (1.f - FMath::SmoothStep(0.55f, 1.f, Age)));
	}
	// 28 voltluk ark birkaç santimetredir: resim küçültülür, kısa kısa çakar.
	ArcLeft -= Dt;
	if (bLive && ArcLeft < -ArcGap) { ArcLeft = FMath::FRandRange(0.05f, 0.14f); ArcGap = FMath::FRandRange(0.12f, 1.5f); ArcCell = FMath::RandRange(0, 3); ArcTurn = FMath::FRandRange(0.f, 6.28f); Sound(TEXT("/Game/Aether9/Radio/SW_RD_Parazit"), 0.10f, 1.7f); }
	const bool bArc = bLive && ArcLeft > 0.f;
	Arc->SetVisibility(bArc);
	if (bArc && ArcMat)
	{
		Face(Arc, FanAt + FVector(4.0, 0.0, 0.0), 13.0);
		ArcMat->SetScalarParameterValue(TEXT("Goz"), static_cast<float>(ArcCell));
		ArcMat->SetScalarParameterValue(TEXT("Don"), ArcTurn);
		ArcMat->SetScalarParameterValue(TEXT("Guc"), 9.f * FMath::FRandRange(0.6f, 1.f));
	}
	FireUp = FMath::FInterpConstantTo(FireUp, I.FanStage == Burning && SprayLeft <= 0.f ? 1.f : 0.f, Dt, I.FanStage == Burning && SprayLeft <= 0.f ? 0.25f : 0.5f);
	Flame->SetVisibility(FireUp > 0.01f);
	if (FlameMat && FireUp > 0.01f) { Face(Flame, FanAt + FVector(9.0, 0.0, 0.0), 14.0 + 30.0 * FireUp); FlameMat->SetScalarParameterValue(TEXT("Guc"), 2.2f * FireUp * (0.86f + 0.14f * FMath::Sin(Clock * 9.f))); }

	const float Blink = FMath::Frac(Clock * 0.9f) < 0.55f ? 1.f : 0.05f;
	if (FireLamp[0]) { FireLamp[0]->SetScalarParameterValue(TEXT("Yanik"), I.FanStage != Fine ? 1.f : 0.f); }
	if (FireLamp[1]) { FireLamp[1]->SetScalarParameterValue(TEXT("Yanik"), I.FanStage == Burning ? Blink : 0.f); }

	if (SprayLeft > 0.f)
	{
		SprayLeft -= Dt;
		HeadV += FVector(9.0, -3.0, 0.0) * Dt;           // püskürtmenin tepkisi seni geri iter
		if (SprayLeft <= 0.f)
		{
			if (bPowerCut) { I.FanStage = Dead; StageFor = 0.f; bCarry = false; Announce(TEXT("alarm_out")); UE_LOG(LogA9Fire, Display, TEXT("[A9] Alev söndü")); }
			A9LunarMemory::Save();
		}
	}
	// Tüp elde: görüşün sağ altında, omuz hizasında.
	if (bCarry)
	{
		const FRotator Look = Eye->GetActorRotation();
		Bottle->SetWorldTransform(FTransform(Look + FRotator(0.0, SprayLeft > 0.f ? 176.0 : 168.0, 6.0), Cam + Look.RotateVector(FVector(46.0, 25.0, -62.0)), FVector(0.86)));
	}
	else if (CrewFights) { Bottle->SetWorldTransform(CrewBottle); }      // mühendis kendisi aldı
	else { Bottle->SetRelativeTransform(FTransform(FRotator(0.0, 90.0, 0.0), BottleAt - FVector(0, 0, 30.0) + FVector(RoomAt, 0, 0))); }
	if (FitLeft > 0.f)
	{
		FitLeft -= Dt;
		if (FitLeft <= 0.f)
		{
			B.Parts = FMath::Max(0.f, B.Parts - 1.f);
			I.FanStage = Fine;
			I.FanSince = B.Hours;
			bPowerCut = false;
			StageFor = 0.f;
			Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.6f);
			A9LunarMemory::Save();
			UE_LOG(LogA9Fire, Display, TEXT("[A9] Yeni fan takıldı, parça %.1f"), B.Parts);
		}
	}
}
