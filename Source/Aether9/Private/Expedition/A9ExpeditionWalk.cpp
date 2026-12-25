// A9ExpeditionWalk.cpp : kalkıştan önce rampada yürüyüş. Brifing odası -> yeraltı koridoru -> çıkış tüneli -> güverte -> asansör -> erişim kolu -> beyaz oda -> kapak. İstenirse Enter / A ile geçilir.
// Yer hesabı Tools/a9_ks_mesh.py çerçevesindedir (metre, sağ elli). Unreal'e geçerken Y işaret değiştirir: Out(). Bakış açıları Unreal'indir. Asansör hızı 3,05 m/s: hareketli rampanın asansörleri dakikada 600 ayaktı (NASA, Mobile Launcher).

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Defense/A9Airburst.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Mission/A9FlightLog.h"
#include "Player/AstronautPawn.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Walk, Log, All);

namespace
{
	constexpr double Deck = 28.56, Upper = 124.53, EyeUp = 1.68, CageX = 13.5, CageY = -12.2, LiftSpeed = 3.05;
	const FVector2D ArmU(-0.96623, 0.25769), ArmN(-0.25769, -0.96623), ArmP(15.0, -8.5);      // kol: s ekseni, yan ekseni, başlangıç
	constexpr double HatchS = 16.684, HatchSide = -1.0;
	TAutoConsoleVariable<int32> CVarLastLine(TEXT("a9.SonHat"), 0, TEXT("Rampa yürüyüşünde göktaşı patlaması: 0 kariyerde bir kez (altıncı kalkış), 1 bu yürüyüşte, -1 hiç."));
	// Çıkış tüneli (Tools/a9_tn_mesh.py): ağzı rampadan 330 m ötede, rokete bakar; sabah güneşi (yaw 215, 12 derece) sol önden içeri girer. Yerel eksen: +X çıkış, +Y sol, zemin z = 0.
	const FVector Mouth(57.0, -325.0, 0.12);
	constexpr double MouthYaw = -260.0, HallStart = -57.7, HallEnd = -34.0;
	FVector FromTunnel(const FVector& L) { return Mouth + FRotator(0.0, MouthYaw, 0.0).RotateVector(L); }
	FVector ToTunnel(const FVector& P) { return FRotator(0.0, MouthYaw, 0.0).UnrotateVector(P - Mouth); }
	bool In(const FVector& P, double X0, double X1, double Y0, double Y1) { return P.X >= X0 && P.X <= X1 && P.Y >= Y0 && P.Y <= Y1; }
	// Minibüs ağzın önünde bekler, ön yüzü ve şoför kapısı tünelden çıkana bakar. Kendi ekseni: +X ön, +Y sol, ön teker x = 0.
	const FVector VanAt(15.3, 4.4, 0.02);
	constexpr double VanYaw = 152.0;
	FVector ToVan(const FVector& L) { return FRotator(0.0, VanYaw, 0.0).UnrotateVector(L - VanAt); }
	bool AtVanDoor(const FVector& L) { const FVector V = ToVan(L); return V.X > -1.0 && V.X < 0.15 && V.Y > 1.0 && V.Y < 1.85; }
	const FVector CabinetAt(-49.0, -0.5, 1.45);         // koridorun sağ duvarı, tünel ekseninde
	const FVector AlarmPost(5.0, -20.62, 28.56);       // güverte korkuluğunun önünde
	TAutoConsoleVariable<int32> CVarWalk(TEXT("a9.RampaYuruyus"), 1, TEXT("Seferden önce rampada yürüyüş: 0 kapalı, 1 açık."));
	FVector Out(const FVector& P) { return FVector(P.X, -P.Y, P.Z); }
	FVector2D ToArm(const FVector& P) { const FVector2D D = FVector2D(P.X, P.Y) - ArmP; return FVector2D(FVector2D::DotProduct(D, ArmU), FVector2D::DotProduct(D, ArmN)); }
	bool InCage(const FVector& P) { return In(P, CageX - 0.78, CageX + 0.78, CageY - 0.78, CageY + 0.78); }
	/** Lift: -2 tünelde, -1 aşağıda, 0 yolda, 1 yukarıda. */
	bool Allowed(const FVector& P, int32 Lift)
	{
		if (Lift < -1) { const FVector L = ToTunnel(P); return
			// Brifing odası: masa, koltuk ve dosya dolabı yolu keser; kapıdan geçilir.
			In(L, -58.1, -52.6, -0.85, 1.42) || In(L, -58.1, -53.5, -1.4, -0.8) || In(L, -58.1, -56.55, 1.4, 3.4) || In(L, -53.95, -52.6, 1.4, 3.4) || In(L, -56.6, -55.85, 1.4, 1.95) || In(L, -54.95, -53.9, 1.4, 1.95) || In(L, -53.0, -51.2, 0.86, 1.36) ||
			(In(L, -51.6, -34.7, -0.1, 2.3) && !In(L, -41.5, -39.7, 1.95, 2.4)) || In(L, -34.8, -33.0, 0.86, 1.36) || In(L, -33.2, -0.2, -1.22, 3.62) || In(L, -0.3, 13.0, -1.6, 3.25) || (In(L, 1.0, 23.5, -2.2, 3.9) && !In(ToVan(L), -3.9, 1.0, -1.35, 1.35)); }
		if (InCage(P)) { return true; }
		if (Lift < 0) { return In(P, -9.9, 10.8, -20.5, -18.7) || In(P, -2.9, 3.1, -18.8, -17.5) || In(P, 9.0, 10.8, -20.5, -11.4) || In(P, 10.5, CageX, CageY - 0.8, CageY + 0.8); }
		if (Lift > 0)
		{
			if (In(P, CageX - 0.95, CageX + 0.95, CageY, -9.0)) { return true; }
			const FVector2D A = ToArm(P);
			return (A.X > -0.6 && A.X < 9.7 && FMath::Abs(A.Y) < 0.58) || (A.X > 9.3 && A.X < 10.2 && FMath::Abs(A.Y) < 0.40) || (A.X > 9.8 && A.X < 17.2 && A.Y * HatchSide > -0.95 && A.Y * HatchSide < 1.12);
		}
		return false;
	}
}

bool AA9ExpeditionController::UnderRoof() const { return bWalk && LiftSide > 0 && ToArm(WalkAt).X > 9.45; }

float AA9ExpeditionController::InTunnel() const { return bWalk && LiftSide < -1 ? static_cast<float>(ToTunnel(WalkAt).X < HallEnd ? 1.4 : FMath::Clamp(-ToTunnel(WalkAt).X / 12.0, 0.0, 1.0)) : 0.f; }

void AA9ExpeditionController::EnterTunnel()
{
	if (!Tunnel)
	{
		Tunnel = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_TN_Tunel"), Site);
		if (Tunnel) { Tunnel->SetRelativeLocationAndRotation(Out(Mouth) * 100.0, FRotator(0.0, -MouthYaw, 0.0)); }
	}
	if (Tunnel && !Hall[0])
	{
		static const TCHAR* const Names[] = { TEXT("Koridor"), TEXT("Kanat"), TEXT("Akrep"), TEXT("Yelkovan"), TEXT("Saniye") };
		for (int32 i = 0; i < 5; ++i)
		{
			Hall[i] = AddMesh(FString::Printf(TEXT("/Game/Aether9/EarthSide/Meshes/SM_KR_%s"), Names[i]), Tunnel, FTransform::Identity, i < 2);
			if (Hall[i] && i) { Hall[i]->SetRelativeLocation(Out(i == 1 ? FVector(-34.22, 0.566, 0.0) : FVector(-44.6, -0.08, 2.16)) * 100.0); }
		}
		// Rampaya götüren minibüs ağzın önünde bekler: ona varınca ekran kararır, güvertede açılır.
		Yard = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_TN_Saha"), Tunnel);   // Kapı 3 kulübesi, tel örgü, projektör kulesi, oksijen küresi
		Street = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Sokak"), Tunnel);  // kaldırım, telefon kulübesi, bank, varil, sandık, lambalar
		Press = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Basin"), Tunnel);   // geri sayım saati, tribün, film kameraları, içecek otomatı, bisiklet parkı
		CountClock = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Saat"), Tunnel, FTransform::Identity, false);
		CountShown = MAX_int32;
		Motes = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Toz"), Tunnel, FTransform::Identity, false);
		Bike = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Bisiklet"), Tunnel, FTransform(FRotator(0.0, 90.0, 0.0), Out(FVector(16.42, 8.25, 0.0)) * 100.0), false);   // bisiklet parkında
		Van = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_TN_Van"), Tunnel, FTransform(FRotator(0.0, -VanYaw, 0.0), Out(VanAt) * 100.0));
		Grass = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_TN_Cim"), Tunnel, FTransform::Identity, false);
		// Yangın dolabı: sağ duvarda, E ile açılıp kapanır.
		for (int32 i = 0; i < 2; ++i)
		{
			Cabinet[i] = AddMesh(i ? TEXT("/Game/Aether9/EarthSide/Meshes/SM_KR_DolapKapak") : TEXT("/Game/Aether9/EarthSide/Meshes/SM_KR_Dolap"), Tunnel, FTransform::Identity, false);
			if (Cabinet[i]) { Cabinet[i]->SetRelativeLocation(Out(CabinetAt + (i ? FVector(-0.25, 0.20, 0.0) : FVector::ZeroVector)) * 100.0); }
		}
		bCabinet = false; CabinetTurn = 0.f;
		for (int32 i = 0; i < 2; ++i)
		{
			Room[i] = AddMesh(i ? TEXT("/Game/Aether9/EarthSide/Meshes/SM_BR_Kanat") : TEXT("/Game/Aether9/EarthSide/Meshes/SM_BR_Oda"), Tunnel, FTransform::Identity, false);
			if (Room[i] && i) { Room[i]->SetRelativeLocation(Out(FVector(-52.1, 0.566, 0.0)) * 100.0); }
		}
		RoomDoor = 0.f; HallDoor = 0.f; Adapt = 1.f;
	}
	if (!BirdLoop) { BirdLoop = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_TN_Kus")); }
	if (!TunnelHum) { TunnelHum = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_TN_Ugultu")); }
	LiftSide = -2; TunnelOut = -1.f;
	WalkAt = FromTunnel(FVector(HallStart, 0.7, 0.0));
	WalkYaw = static_cast<float>(FRotator::NormalizeAxis(-MouthYaw)); WalkPitch = 2.f;
	WalkSpeed = FVector::ZeroVector;
}

void AA9ExpeditionController::LeaveTunnel()
{
	if (LiftSide >= -1) { return; }
	LiftSide = -1; TunnelOut = -1.f;
	Camera->PostProcessSettings.AutoExposureBias = 0.f;
	if (Tunnel) { Tunnel->DestroyComponent(); Tunnel = nullptr; }
	for (TObjectPtr<UStaticMeshComponent>& C : Cabinet) { if (C) { C->DestroyComponent(); C = nullptr; } }
	for (TObjectPtr<UStaticMeshComponent>& C : Room) { if (C) { C->DestroyComponent(); C = nullptr; } }
	if (Grass) { Grass->DestroyComponent(); Grass = nullptr; }
	if (BirdLoop) { BirdLoop->Stop(); BirdLoop->DestroyComponent(); BirdLoop = nullptr; }
	if (Yard) { Yard->DestroyComponent(); Yard = nullptr; }
	if (Street) { Street->DestroyComponent(); Street = nullptr; }
	if (Press) { Press->DestroyComponent(); Press = nullptr; }
	if (CountClock) { CountClock->DestroyComponent(); CountClock = nullptr; }
	if (Motes) { Motes->DestroyComponent(); Motes = nullptr; }
	if (Bike) { Bike->DestroyComponent(); Bike = nullptr; }
	if (Van) { Van->DestroyComponent(); Van = nullptr; }
	for (TObjectPtr<UStaticMeshComponent>& C : Hall) { if (C) { C->DestroyComponent(); C = nullptr; } }
	if (TunnelHum) { TunnelHum->Stop(); TunnelHum->DestroyComponent(); TunnelHum = nullptr; }
	WalkAt = FVector(-9.2, -19.6, Deck);
	WalkYaw = -48.f; WalkPitch = 34.f;            // güvertede ilk bakış: roket boydan boya
	WalkSpeed = FVector::ZeroVector;
}

void AA9ExpeditionController::UseCabinet()
{
	if (!Cabinet[1]) { return; }
	bCabinet = !bCabinet;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.20f, bCabinet ? 1.75f : 1.45f);
}

void AA9ExpeditionController::TickTunnel(float Dt)
{
	if (LiftSide >= -1) { return; }
	if (TunnelHum) { TunnelHum->SetVolumeMultiplier(FMath::Max(0.30f * InTunnel(), 0.001f)); }
	const double Along = ToTunnel(WalkAt).X;
	// Kuşlar yalnız gündüz öter; kapalı kapının ardında duyulmaz, tünelde uzaktan gelir.
	if (BirdLoop) { const float Out01 = static_cast<float>(FMath::GetMappedRangeValueClamped(FVector2D(-34.0, 1.0), FVector2D(0.04, 1.0), Along)); BirdLoop->SetVolumeMultiplier(FMath::Max(0.34f * (1.f - Dawn) * Out01 * (Along < HallEnd ? HallDoor : 1.f), 0.001f)); }
	// Kapı itince açılır, arkadan kendi kapanır. Oyuncu ancak kanat yeterince açıkken geçer.
	const float Was = HallDoor;
	HallDoor = FMath::Clamp(HallDoor + (Along > -35.9 && Along < -32.6 ? 1.15f : -0.55f) * Dt, 0.f, 1.f);
	if (Was <= 0.f && HallDoor > 0.f) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.34f, 1.25f); }
	if (Was > 0.f && HallDoor <= 0.f) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.42f, 0.70f); }
	if (Hall[1] && Was != HallDoor) { Hall[1]->SetRelativeRotation(FRotator(0.0, 98.0 * FMath::SmoothStep(0.f, 1.f, HallDoor), 0.0)); }
	// Brifing odasının kapısı aynı kurala uyar.
	const float RoomWas = RoomDoor;
	RoomDoor = FMath::Clamp(RoomDoor + (Along > -53.6 && Along < -50.5 ? 1.15f : -0.55f) * Dt, 0.f, 1.f);
	if (RoomWas <= 0.f && RoomDoor > 0.f) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.34f, 1.25f); }
	if (RoomWas > 0.f && RoomDoor <= 0.f) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.42f, 0.70f); }
	if (Room[1] && RoomWas != RoomDoor) { Room[1]->SetRelativeRotation(FRotator(0.0, 98.0 * FMath::SmoothStep(0.f, 1.f, RoomDoor), 0.0)); }
	// Göz karanlığa alışkındır: içeride dışarısı parlak görünür, ağza yaklaşınca yatışır. İç malzemeler Ac'a bölünür, iç parlaklık değişmez.
	const float Deep = static_cast<float>(1.0 - FMath::SmoothStep(-15.0, -0.5, Along));
	Adapt = FMath::FInterpTo(Adapt, Deep, Dt, Deep > Adapt ? 0.6f : 1.1f);
	const float Stops = Adapt * FMath::Lerp(1.25f, 0.45f, Dawn);
	Camera->PostProcessSettings.AutoExposureBias = Stops;
	for (UStaticMeshComponent* C : { Tunnel.Get(), Hall[0].Get(), Hall[1].Get(), Hall[2].Get(), Hall[3].Get(), Hall[4].Get(), Cabinet[0].Get(), Cabinet[1].Get(), Room[0].Get(), Room[1].Get(), Motes.Get() })
	{
		if (C) { C->SetCustomPrimitiveDataFloat(0, FMath::Pow(2.f, Stops)); C->SetCustomPrimitiveDataFloat(1, FMath::Lerp(0.85f, 0.10f, Dawn)); C->SetCustomPrimitiveDataFloat(2, 1.f - Dawn); }
	}
	CabinetTurn = FMath::FInterpTo(CabinetTurn, bCabinet ? 1.f : 0.f, Dt, bCabinet ? 4.2f : 6.f);
	if (Cabinet[1]) { Cabinet[1]->SetRelativeRotation(FRotator(0.0, -118.0 * CabinetTurn, 0.0)); }
	// Duvar saati sabahın saatini gösterir: şafak kalkışı 05:40, gündüz kalkışı 09:20; yürüyüş boyunca ilerler.
	const double Clock12 = (Dawn < 0.5f ? 33600.0 : 20400.0) + WalkTime;
	const double Turn[3] = { Clock12 / 43200.0, FMath::Fmod(Clock12, 3600.0) / 3600.0, FMath::FloorToDouble(FMath::Fmod(Clock12, 60.0)) / 60.0 };
	for (int32 i = 0; i < 3; ++i) { if (Hall[2 + i]) { Hall[2 + i]->SetRelativeRotation(FQuat(FVector::ForwardVector, -Turn[i] * UE_DOUBLE_TWO_PI)); } }
	// Oyuncu minibüsün kapısına kadar yürür, orada biner; yol gösterilmez, güvertede açılır.
	if (TunnelOut < 0.f) { if (AtVanDoor(ToTunnel(WalkAt))) { TunnelOut = 0.f; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.40f, 0.85f); Fade(0.f, 1.f, 0.9f); } return; }
	TunnelOut += Dt;
	if (TunnelOut > 1.1f) { LeaveTunnel(); Fade(1.f, 0.f, 1.2f); UE_LOG(LogA9Walk, Display, TEXT("[A9] RAMPA tünelden güverteye, %.0f sn"), WalkTime); }
}

void AA9ExpeditionController::BeginWalk(bool bForce)
{
	if (bWalk || Phase != EA9ExPhase::Preflight || (!bForce && (CVarWalk.GetValueOnGameThread() == 0 || TestPilot())) || !WalkParts[0] || !Pilot.IsValid()) { return; }
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	bWalk = true;
	WalkAt = FVector(-9.2, -19.6, Deck);
	WalkYaw = -48.f; WalkPitch = 34.f;            // ilk bakış: roket boydan boya
	WalkSpeed = FVector::ZeroVector;
	WalkTime = WalkStep = WalkStill = 0.f;
	WalkDuck = WalkFall = 0.f;
	if (UA9AirburstSubsystem* Burst = GetWorld()->GetSubsystem<UA9AirburstSubsystem>()) { ShockHandle = Burst->OnShock.AddUObject(this, &AA9ExpeditionController::WalkShock); }
	LiftAt = Deck; LiftV = 0.0; LiftSide = -1; WalkEnd = -1.f;
	EnterTunnel();
	const int32 Force = CVarLastLine.GetValueOnGameThread();
	bClearDawn = Force > 0 || (Force == 0 && !bForce && A9FlightLog::GetStat(TEXT("Launches")) >= 5.f && A9FlightLog::GetStat(TEXT("AirBurst")) < 1.f);
	BurstIn = bClearDawn ? 9.f : -1.f;
	Pilot->DisableInput(PC);
	SetCinematicView(true);
	Camera->SetFieldOfView(78.f);
	AlarmDown = false; AlarmTurn = 0.f; AlarmBack = -1.f;
	for (int32 i = 0; i < 2; ++i)
	{
		UStaticMeshComponent* C = AddMesh(i ? TEXT("/Game/Aether9/Expedition/Meshes/SM_PS_AlarmKol") : TEXT("/Game/Aether9/Expedition/Meshes/SM_PS_Alarm"), Site);
		if (!C) { continue; }
		// Yüzü yürüyüş yoluna bakar; kolun menteşesi kutunun önündedir.
		C->SetRelativeLocationAndRotation(Out(AlarmPost + (i ? FVector(0.0, 0.113, 1.25) : FVector::ZeroVector)) * 100.0, FRotator(0.0, -90.0, 0.0));
		Alarm[i] = C;
	}
	if (!LiftLoop) { LiftLoop = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Asansor")); }
	// Yalnız oyuncunun yakınındaki lambalar gerçek ışık verir; gölge yoktur.
	static const FVector Lamp[] = { FVector(-9.6, -17.9, 31.3), FVector(-0.2, -20.6, 31.3), FVector(8.2, -17.6, 31.3), FVector(0, 0, 0), FVector(14.5, -9.5, 126.9), FVector(9.9, -7.0, 126.7), FVector(3.2, -5.4, 126.6), FVector(0.4, -4.6, 126.6) };
	for (int32 i = 0; i < UE_ARRAY_COUNT(Lamp); ++i)
	{
		UPointLightComponent* L = NewObject<UPointLightComponent>(this);
		L->SetMobility(EComponentMobility::Movable);
		L->SetupAttachment(i == 3 ? static_cast<USceneComponent*>(WalkParts[1].Get()) : static_cast<USceneComponent*>(Site.Get()));
		L->SetRelativeLocation(i == 3 ? FVector(30.0, 30.0, 215.0) : Out(Lamp[i]) * 100.0);
		L->SetIntensityUnits(ELightUnits::Candelas);
		L->SetIntensity(i >= 6 ? 9000.f : (i == 3 ? 30000.f : 90000.f));
		L->SetLightColor(i >= 6 ? FLinearColor(0.92f, 0.97f, 1.f) : FLinearColor(1.f, 0.78f, 0.50f));
		L->SetAttenuationRadius(i >= 6 ? 620.f : 900.f);
		L->SetSourceRadius(6.f);
		L->SetCastShadows(false);
		L->RegisterComponent();
		WalkLights.Add(L);
	}
	{
		// Alarm kutusunun kendi başlığı: levhayı ve kolu her havada, her saatte okutur.
		UPointLightComponent* L = NewObject<UPointLightComponent>(this);
		L->SetMobility(EComponentMobility::Movable);
		L->SetupAttachment(Site.Get());
		L->SetRelativeLocation(Out(AlarmPost + FVector(0.0, 0.30, 1.60)) * 100.0);
		L->SetIntensityUnits(ELightUnits::Candelas);
		L->SetIntensity(2600.f);
		L->SetLightColor(FLinearColor(1.f, 0.78f, 0.50f));
		L->SetAttenuationRadius(130.f);
		L->SetSourceRadius(4.f);
		L->SetCastShadows(false);
		L->RegisterComponent();
		WalkLights.Add(L);
	}
	UE_LOG(LogA9Walk, Display, TEXT("[A9] RAMPA yürüyüşü başladı, hava %s %.2f"), bSnow ? TEXT("kar") : TEXT("yağmur"), Wet);
}

void AA9ExpeditionController::EndWalk()
{
	if (!bWalk) { return; }
	LeaveTunnel();
	bWalk = false;
	if (UA9AirburstSubsystem* Burst = GetWorld()->GetSubsystem<UA9AirburstSubsystem>()) { Burst->OnShock.Remove(ShockHandle); }
	for (UPointLightComponent* L : WalkLights) { if (L) { L->DestroyComponent(); } }
	WalkLights.Reset();
	for (TObjectPtr<UStaticMeshComponent>& C : Alarm) { if (C) { C->DestroyComponent(); C = nullptr; } }
	if (Siren && !AlarmDown) { Siren->Stop(); }
	if (LiftLoop) { LiftLoop->Stop(); LiftLoop->DestroyComponent(); LiftLoop = nullptr; }
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController(); PC && Pilot.IsValid()) { Pilot->EnableInput(PC); }
	SetCinematicView(false);
	Fade(1.f, 0.f, 1.4f);
	UE_LOG(LogA9Walk, Display, TEXT("[A9] RAMPA yürüyüşü bitti: %.0f sn"), WalkTime);
}

FString AA9ExpeditionController::WalkDebug(const FString& Command, float A, float B, float C)
{
	if (Command == TEXT("yuru")) { BeginWalk(true); }
	else if (Command == TEXT("dolap")) { UseCabinet(); }
	else if (Command == TEXT("tunel")) { if (bWalk) { EnterTunnel(); WalkAt = FromTunnel(FVector(A, B, 0.0)); } }
	else if (Command == TEXT("yer")) { LeaveTunnel(); WalkAt.X = A; WalkAt.Y = B; if (C > 0.f) { LiftAt = WalkAt.Z = C > 60.f ? Upper : Deck; LiftSide = C > 60.f ? 1 : -1; LiftV = 0.0; } }
	else if (Command == TEXT("comel")) { WalkDuck = 1.f; WalkFall = -A; }
	else if (Command == TEXT("bak")) { WalkYaw = A; WalkPitch = B; }
	else if (Command == TEXT("alarm")) { PullAlarm(); }
	const FVector2D Q = ToArm(WalkAt);
	return FString::Printf(TEXT("RAMPA %d yer %.2f %.2f %.2f, kol %.2f %.2f, asansör %.1f (%d), izinli %d"), bWalk ? 1 : 0, WalkAt.X, WalkAt.Y, WalkAt.Z, Q.X, Q.Y, LiftAt, LiftSide, Allowed(WalkAt, LiftSide) ? 1 : 0);
}

void AA9ExpeditionController::PullAlarm()
{
	if (AlarmDown) { return; }
	AlarmDown = true;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.55f, 1.5f);
	UA9AirburstSubsystem* Burst = GetWorld()->GetSubsystem<UA9AirburstSubsystem>();
	const bool bReal = Burst && Burst->IsWaiting();
	const double Left = bReal ? Burst->ShockIn() : 0.0;
	if (!Siren)
	{
		// Siren rampanın dışındaki kulededir: uzaktan, bir yönden gelir.
		Siren = NewObject<UAudioComponent>(this);
		Siren->SetupAttachment(Site);
		Siren->SetSound(LoadObject<USoundBase>(nullptr, TEXT("/Game/Aether9/Expedition/Audio/SW_PS_Siren.SW_PS_Siren"), nullptr, LOAD_NoWarn | LOAD_Quiet));
		Siren->bAllowSpatialization = true;
		Siren->bOverrideAttenuation = true;
		Siren->AttenuationOverrides.bAttenuate = false;
		Siren->AttenuationOverrides.bSpatialize = true;
		Siren->bAutoActivate = false;
		Siren->SetRelativeLocation(Out(FVector(-60.0, -75.0, 40.0)) * 100.0);
		Siren->RegisterComponent();
	}
	Siren->SetVolumeMultiplier(0.55f);
	Siren->Play();
	if (bReal)
	{
		// Camlardan uzaklaşmak zaman ister: yirmi saniyeden azı herkese yetmez.
		Burst->SetEnd(Left >= 20.0 ? TEXT("PS_Safe") : TEXT("PS_Late"));
		A9FlightLog::AddStat(Left >= 20.0 ? TEXT("AlarmInTime") : TEXT("AlarmLate"));
	}
	else { AlarmBack = 4.f; Say(TEXT("PS_False")); }
	UE_LOG(LogA9Walk, Display, TEXT("[A9] RAMPA alarm: %s, dalgaya %.0f s"), bReal ? TEXT("gerçek") : TEXT("boş"), Left);
}

void AA9ExpeditionController::WalkShock(const FVector& Way, double KPa)
{
	if (!bWalk) { return; }
	// Dalganın arkasındaki rüzgâr: u = 5 dp / (7 p0) x ses hızı; 5 kPa'da yaklaşık 12 m/s.
	const double Wind = 5.0 * KPa / (7.0 * 101.3) * 340.0;
	const bool bShelter = UnderRoof() || InCage(WalkAt), bLow = WalkDuck > 0.6f;
	if (!bShelter) { WalkSpeed += Out(Way) * Wind * (bLow ? 0.03 : 0.20); }
	if (!bShelter && !bLow && Wind > 6.0) { WalkFall = 3.6f; }
	UE_LOG(LogA9Walk, Display, TEXT("[A9] RAMPA dalga: rüzgâr %.0f m/s, %s"), Wind, bShelter ? TEXT("korunaklı") : (bLow ? TEXT("çömelmiş, ayakta kaldı") : TEXT("düştü")));
}

void AA9ExpeditionController::TickWalk(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	WalkTime += Dt;
	if (WalkEnd >= 0.f) { WalkEnd += Dt; if (WalkEnd > 0.75f) { EndWalk(); } return; }
	const bool bFree = !IsMenuUp();
	if (BurstIn > 0.f && bFree && LiftSide > -2)
	{
		BurstIn -= Dt;
		if (BurstIn <= 0.f)
		{
			UA9AirburstSubsystem* Burst = GetWorld()->GetSubsystem<UA9AirburstSubsystem>();
			if (Burst && Burst->Begin(4.0, 24.0, 35.0)) { Burst->SetEnd(TEXT("PS_Hurt")); A9FlightLog::AddStat(TEXT("AirBurst")); }
		}
	}
	auto Hit = [&](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (bFree && PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Held = [&](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (bFree && PC->IsInputKeyDown(K)) { return true; } } return false; };
	auto Axis = [&](const FKey& K) { const float V = bFree ? PC->GetInputAnalogKeyState(K) : 0.f; return FMath::Abs(V) > 0.12f ? V : 0.f; };
	auto Leave = [&]() { WalkEnd = 0.f; Fade(0.f, 1.f, 0.7f); };
	if (WalkTime > 0.8f && (ProceedPressed() || Hit({ EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_Special_Right }))) { Leave(); return; }

	float MX = 0.f, MY = 0.f;
	if (bFree) { PC->GetInputMouseDelta(MX, MY); }
	WalkYaw = FRotator::NormalizeAxis(WalkYaw + MX * 1.4f + Axis(EKeys::Gamepad_RightX) * 95.f * Dt);
	WalkPitch = FMath::Clamp(WalkPitch + MY * 1.4f + Axis(EKeys::Gamepad_RightY) * 70.f * Dt, -75.f, 86.f);
	const float Ahead = FMath::Clamp((Held({ EKeys::W, EKeys::Up }) ? 1.f : 0.f) - (Held({ EKeys::S, EKeys::Down }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_LeftY), -1.f, 1.f);
	const float Side = FMath::Clamp((Held({ EKeys::D, EKeys::Right }) ? 1.f : 0.f) - (Held({ EKeys::A, EKeys::Left }) ? 1.f : 0.f) + Axis(EKeys::Gamepad_LeftX), -1.f, 1.f);
	// Çömelme: C ya da B basılı tutulur. Düşen birkaç saniyede kalkar. (WalkFall < 0: sınamada çömelik tutar.)
	WalkFall = WalkFall > 0.f ? FMath::Max(WalkFall - Dt, 0.f) : FMath::Min(WalkFall + Dt, 0.f);
	const bool bDown = WalkFall != 0.f || Held({ EKeys::C, EKeys::LeftControl, EKeys::Gamepad_FaceButton_Right });
	WalkDuck = FMath::FInterpTo(WalkDuck, bDown ? 1.f : 0.f, Dt, WalkFall > 0.f ? 9.f : 4.5f);
	// Giysiyle yürüyüş: ağır kalkar, ağır durur. 1 g.
	const FVector Want = FRotator(0.f, WalkYaw, 0.f).RotateVector(FVector(Ahead, Side, 0.f)).GetClampedToMaxSize(1.0) * (WalkFall > 0.f ? 0.0 : 1.75 * (1.0 - 0.65 * WalkDuck));
	WalkSpeed = FMath::Lerp(WalkSpeed, Out(Want), 1.0 - FMath::Exp(-Dt * 5.0));
	const FVector Was = WalkAt;
	const bool bMoving = LiftSide == 0;
	auto Try = [&](const FVector& N) { const double Gate = LiftSide < -1 ? ToTunnel(N).X : 0.0; const bool bShut = (HallDoor < 0.6f && Gate > -34.85 && Gate < -33.35) || (RoomDoor < 0.6f && Gate > -52.75 && Gate < -51.25); if (bMoving ? InCage(N) : Allowed(N, LiftSide) && !bShut) { WalkAt = N; return true; } return false; };
	const FVector Go = WalkSpeed * Dt;
	if (!Try(WalkAt + Go) && !Try(WalkAt + FVector(Go.X, 0, 0)) && !Try(WalkAt + FVector(0, Go.Y, 0))) { WalkSpeed = FVector::ZeroVector; }

	if (LiftSide < -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left }))
	{
		const FVector To = FromTunnel(CabinetAt) - WalkAt;
		if (To.Size2D() < 1.6 && FVector::DotProduct(Out(To).GetSafeNormal2D(), FRotator(0.f, WalkYaw, 0.f).Vector()) > 0.6) { UseCabinet(); }
	}
	// Alarm kolu: önünde durup bakınca E ya da X.
	if (LiftSide == -1 && Hit({ EKeys::E, EKeys::Gamepad_FaceButton_Left }) && FVector::Dist2D(WalkAt, AlarmPost) < 1.7)
	{
		const FVector To = Out(AlarmPost - WalkAt).GetSafeNormal2D();
		if (FVector::DotProduct(To, FRotator(0.f, WalkYaw, 0.f).Vector()) > 0.6) { PullAlarm(); }
	}
	if (AlarmBack > 0.f) { AlarmBack -= Dt; if (AlarmBack <= 0.f) { AlarmDown = false; if (Siren) { Siren->FadeOut(3.f, 0.f); } } }
	AlarmTurn = FMath::FInterpConstantTo(AlarmTurn, AlarmDown ? 130.f : 0.f, Dt, AlarmDown ? 520.f : 90.f);
	if (Alarm[1]) { Alarm[1]->SetRelativeRotation(FQuat(FRotator(0.0, -90.0, 0.0)) * FQuat(FRotator(155.0 - AlarmTurn, 0.0, 0.0))); }

	TickTunnel(Dt);
	// Asansör: içeride bir an durunca kendiliğinden kalkar.
	if (LiftSide == -1)
	{
		WalkStill = InCage(WalkAt) ? WalkStill + Dt : 0.f;
		if (WalkStill > 1.1f) { LiftSide = 0; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.7f); }
	}
	else if (LiftSide == 0)
	{
		const double Left = Upper - LiftAt;
		LiftV = FMath::Min3(LiftV + 0.9 * Dt, LiftSpeed, FMath::Sqrt(FMath::Max(2.0 * 0.8 * Left, 0.0)) + 0.05);
		LiftAt = FMath::Min(LiftAt + LiftV * Dt, Upper);
		if (LiftAt >= Upper - 0.002) { LiftAt = Upper; LiftV = 0.0; LiftSide = 1; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kafes"), 0.6f, 0.92f); }
	}
	if (LiftLoop) { LiftLoop->SetVolumeMultiplier(FMath::Max(0.55f * static_cast<float>(LiftV / LiftSpeed), 0.001f)); LiftLoop->SetPitchMultiplier(0.72f + 0.28f * static_cast<float>(LiftV / LiftSpeed)); }
	WalkAt.Z = LiftSide < -1 ? Mouth.Z : (LiftSide < 0 ? Deck : LiftAt);
	if (WalkParts[1]) { WalkParts[1]->SetRelativeLocation(Out(FVector(CageX, CageY, LiftAt - 0.06)) * 100.0); }

	const double Moved = FVector::Dist2D(WalkAt, Was);
	WalkStep += static_cast<float>(Moved);
	if (WalkStep > 0.74f) { WalkStep = 0.f; const int32 K = FMath::RandRange(1, 4); PlayOne(LiftSide < -1 ? *FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_TN_Adim_%d"), K) : *FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Izgara_%d"), K), 0.42f, FMath::FRandRange(0.86f, 1.06f)); }

	const FVector2D Spot = ToArm(WalkAt);
	if (LiftSide > 0 && FMath::Abs(Spot.X - HatchS) < 0.62 && Spot.Y * HatchSide > 0.92) { Leave(); return; }

	// Göz: adımla iner kalkar, asansörde halat titrer.
	const float Bob = FMath::Sin(WalkStep / 0.74f * UE_PI) * 0.022f * FMath::Min(static_cast<float>(WalkSpeed.Size2D()) / 1.5f, 1.f), Hum = static_cast<float>(LiftV / LiftSpeed);
	const FVector Eye = WalkAt + FVector(0.006 * Hum * FMath::PerlinNoise1D(Clock * 5.f), 0.006 * Hum * FMath::PerlinNoise1D(Clock * 6.f + 9.f), EyeUp - (WalkFall > 0.f ? 1.25 : 0.78) * WalkDuck + Bob + 0.007 * Hum * FMath::PerlinNoise1D(Clock * 9.f + 4.f));
	Camera->SetWorldLocationAndRotation(Site->GetComponentLocation() + Out(Eye) * 100.0, FRotator(WalkPitch, WalkYaw, 0.25f * Hum * FMath::PerlinNoise1D(Clock * 3.f)));
	Camera->SetFieldOfView(78.f);
}
