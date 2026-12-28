// A9HeavyTruck.cpp : altı silindirli dizel, ana ve yardımcı kol, havalı fren, su soğutması.
#include "Florida/A9HeavyTruck.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Truck, Log, All);

namespace
{
	double TruckF(double C) { return C * 1.8 + 32.0; }
}

/** Ölçüler modelden (a9_ck.py). Kabul edilen sayılar: kütle 8.200 kg, 164 kW ve 820 Nm sınıfı sıralı altı dizel, on ileri vites (basamak 1,30), arka dingil 4,11; dönemin çekici sınıfından yuvarlaktır, belirli bir araç değildir. */
void AA9HeavyTruck::Fit()
{
	Shoe.Top = 4.8; Shoe.Lag = 0.28;      // havalı fren: basınç 0,28 sn'de kurulur (FMVSS 121 dönemindeki ölçü; sahibin kitabı 7.3)
	R.Base = 4.265; R.Mass = 8200.0; R.Nose = 0.95; R.Tail = 5.75; R.Half = 1.22; R.Eye = FVector(-1.68, 0.42, 2.21); R.Top = 80.0; R.Lock = 34.0; R.Drag = 3.4; R.Grip = 3.9; R.Door = 1.0;
	Kit.Root = TEXT("/Game/Florida/AgirKurtarma/"); Kit.Tag = TEXT("CK"); Kit.Json = TEXT("A9_CK.json");
	Kit.TyreR = 54.25; Kit.Wheel = 15.0; Kit.DialTop = 70.0; Kit.DoorOpen = 68.0; Kit.Tall = 1.20; Kit.Low = 0.42; Kit.ComBack = 0.42; Kit.ComUp = 0.92;
	const double A = FMath::DegreesToRadians(44.0);
	Kit.Column = FVector(-FMath::Cos(A), 0.0, FMath::Sin(A)); Kit.Glass = FVector(1.0, 0.0, 0.47); Kit.Drop = FVector(0.0, 3.0, -40.0);
	Kit.Seat = FVector(-125, -20, 180); Kit.Engine = FVector(5, 0, 130); Kit.Door = FVector(-150, -100, 150);
	Kit.Beam = FVector(82, 90, 121); Kit.Dome = FVector(-150, 0, 252); Kit.Glow = FVector(-122, -38, 186);
	const float At[4] = { 560.f, 1000.f, 1500.f, 2050.f }; for (int32 i = 0; i < 4; ++i) { Kit.LoopAt[i] = At[i]; }
	Kit.Reach = 150.f; Kit.Power = 210000.f;
	const FString F(TEXT("Teker_On")), B(TEXT("Teker_Arka"));
	for (int32 i = 0; i < 2; ++i) { Kit.Tyres.Add({ F, 0.0, i ? 102.0 : -102.0, i, true, i == 1 }); }
	for (const double X : { -362.0, -491.0 }) { for (int32 i = 0; i < 2; ++i) { const double S = i ? 1.0 : -1.0; Kit.Tyres.Add({ B, X, S * 106.0, 2 + i, false, i == 1 }); Kit.Tyres.Add({ B, X, S * 74.5, 2 + i, false, i == 0 }); } }

	RearK = 3.0;
	Box.Top = 10; Box.Start = 3; Box.Final = 4.11; Box.Tyre = 0.5425; Box.J = 2.6; Box.Clutch = 1500.0;
	Box.Ratio[0] = -9.6; for (int32 i = 1; i <= 10; ++i) { Box.Ratio[i] = FMath::Pow(1.30, 10 - i); }
	const double X[10] = { 0, 400, 600, 900, 1200, 1500, 1800, 2100, 2250, 2400 }, Y[10] = { 0, 300, 560, 720, 800, 820, 795, 746, 420, 0 };      // regülatör 2.100'den sonra keser
	for (int32 i = 0; i < 10; ++i) { Box.CurveX[i] = X[i]; Box.CurveY[i] = Y[i]; }
	Box.Idle = 58.0; Box.Bite = 420.0; Box.UpAt = 1250.0; Box.UpGas = 750.0; Box.DownAt = 850.0; Box.DownGas = 380.0; Box.Rub = 52.0; Box.RubV = 0.42; Box.Swap = 0.95;
}

FVector2D AA9HeavyTruck::SlotOf(int32 G) const
{
	if (G <= 0) { return FVector2D(9, -11); }
	static const FVector2D Slot[5] = { FVector2D(-9, -11), FVector2D(8, 0), FVector2D(-9, 0), FVector2D(8, 9), FVector2D(-9, 9) };
	return Slot[(FMath::Min(G, 10) - 1) % 5];
}

void AA9HeavyTruck::BeginPlay()
{
	Super::BeginPlay();
	if (!bReady) { return; }
	// Kabin ve kaputun çarpışması: alt kutu beşinci tekerin altında kalır ki dorse üstüne binebilsin.
	CabBox = NewObject<UBoxComponent>(this); CabBox->SetMobility(EComponentMobility::Movable); CabBox->SetCollisionProfileName(TEXT("Vehicle")); CabBox->SetCollisionResponseToAllChannels(ECR_Block);
	const FVector Half(136, 112, 74), Mid(-55, 0, 194);
	CabBox->SetBoxExtent(Half, false); CabBox->SetupAttachment(Body); CabBox->SetRelativeLocation(Skin->GetRelativeLocation() + Mid); CabBox->SetHiddenInGame(true); CabBox->RegisterComponent();
	CabBox->SetMassOverrideInKg(NAME_None, 1.f, true); CabBox->WeldTo(Body);
	TrueMass(R.Mass, FVector(-R.Base * Kit.ComBack, 0.0, Kit.ComUp) * 100.0);

	auto Hand = [this](const TCHAR* N, float Size, const FVector& Off = FVector::ZeroVector) { if (const FVector* V = Pivot.Find(N)) { Kit.Grips.Add({ N, *V + Off, true, Size }); } };
	for (const auto& It : Pivot) { const FString N = It.Key.ToString(); if (N.StartsWith(TEXT("Dugme_")) || N.StartsWith(TEXT("Salter_"))) { Kit.Grips.Add({ N, It.Value, true, 2.9f }); Move.FindOrAdd(It.Key).Rate = 9.f; } }
	Hand(TEXT("Anahtar"), 4.f); Hand(TEXT("Radyo_Ses"), 3.6f); Hand(TEXT("Radyo_Ayar"), 3.6f); Hand(TEXT("Torpido"), 13.f, FVector(0, 0, 9)); Hand(TEXT("Guneslik_L"), 11.f, FVector(3, 0, -4)); Hand(TEXT("Guneslik_R"), 11.f, FVector(3, 0, -4));
	Hand(TEXT("Sinyal_Kolu"), 5.f, FVector(3, 20, 2)); Hand(TEXT("ElFreni"), 8.f, FVector(-3, 0, 26)); Hand(TEXT("Telsiz_El"), 8.f, FVector(-3, 0, -8)); Hand(TEXT("Cam_Kolu_L"), 9.f); Hand(TEXT("Cam_Kolu_R"), 9.f); Hand(TEXT("Kelebek_L"), 9.f, FVector(8, 0, 0)); Hand(TEXT("Kelebek_R"), 9.f, FVector(8, 0, 0));
	Kit.Grips.Add({ TEXT("Kaput_L"), FVector(5, -48, 190), false, 34.f }); Kit.Grips.Add({ TEXT("Kaput_R"), FVector(5, 48, 190), false, 34.f }); Kit.Grips.Add({ TEXT("Kapi_R"), FVector(-165, 98, 150), false, 24.f });
	if (Pivot.Contains(TEXT("Yag_Cubugu"))) { Kit.Grips.Add({ TEXT("Yag_Cubugu"), FVector(11.4, -30.0, 126.0), false, 8.f }); Move.FindOrAdd(TEXT("Yag_Cubugu")).Rate = 1.6f; }
	Move.FindOrAdd(TEXT("Kaput_L")).Rate = 0.7f; Move.FindOrAdd(TEXT("Kaput_R")).Rate = 0.7f; Move.FindOrAdd(TEXT("Telsiz_El")).Rate = 3.f;
	UE_LOG(LogA9Truck, Display, TEXT("[A9] CEKICI hazir: %d tutamak, kutle %.0f kg, agirlik merkezi %s"), Kit.Grips.Num(), Body->GetMass(), *(Skin->GetComponentTransform().InverseTransformPosition(Body->GetCenterOfMass())).ToCompactString());
}

bool AA9HeavyTruck::Work(const FString& N)
{
	auto Flip = [this](const FString& K) { FMove& M = Move.FindOrAdd(*K); M.To = M.To > 0.5f ? 0.f : 1.f; return M.To > 0.5f; };
	const FVector At = Pivot.FindRef(*N);
	if (N == TEXT("Kaput_L") || N == TEXT("Kaput_R")) { if (Flip(N)) { Say(TEXT("KaputAc"), 0.8f, 0.92f, At); } }
	else if (N == TEXT("Yag_Cubugu")) { if (const FMove* H = Move.Find(TEXT("Kaput_L")); !H || H->At < 0.8f) { return false; } const bool b = Flip(N); Say(TEXT("Tik"), 0.4f, b ? 1.5f : 1.2f, FVector(11.4, -30.0, 126.0)); }      // kaput kapalıyken el uzanmaz
	else if (N == TEXT("Dugme_Gaz")) { bFastIdle = Flip(N); Say(TEXT("Dugme"), 0.5f, 0.8f, At); }
	else if (N == TEXT("Dugme_Isitici")) { bHeater = Flip(N); Say(TEXT("Dugme"), 0.5f, 0.95f, At); }
	else if (N == TEXT("Dugme_Pano")) { bPanel = Flip(N); Say(TEXT("Dugme"), 0.5f, 1.1f, At); }
	else if (N.StartsWith(TEXT("Salter_")) || N == TEXT("Dugme_Tepe")) { Flip(N); Say(TEXT("Tik"), 0.55f, 0.9f, At); }
	else if (N == TEXT("Anahtar") && bSeized) { Say(TEXT("Bogul"), 0.8f, 0.8f, Kit.Engine); }      // marş döner, motor tutmaz
	else if (N == TEXT("Telsiz_El")) { const bool b = Flip(N); Say(b ? TEXT("TelsizAc") : TEXT("TelsizKapa"), 0.5f, 1.f, At); }
	else { return Super::Work(N); }
	UE_LOG(LogA9Truck, Display, TEXT("[A9] CK el: %s"), *N);
	return true;
}

void AA9HeavyTruck::Seize(bool b)
{
	bSeized = b; if (b && bKey) { bKey = false; Move[TEXT("Anahtar")].To = 0.f; Say(TEXT("Dur"), 1.f, 0.8f, Kit.Engine); }
	UE_LOG(LogA9Truck, Display, TEXT("[A9] CK motor %s, su %.1f C"), b ? TEXT("durdu") : TEXT("saglam"), Water);
}

void AA9HeavyTruck::Pose(float Dt)
{
	Super::Pose(Dt);
	auto At = [this](const TCHAR* N) { const FMove* M = Move.Find(N); return M ? FMath::SmoothStep(0.f, 1.f, M->At) : 0.f; };
	auto Tilt = [](double D) { return FQuat(FVector::XAxisVector, FMath::DegreesToRadians(D)); };
	Turn_(TEXT("Kaput_L"), Tilt(-76.0 * At(TEXT("Kaput_L")))); Turn_(TEXT("Kaput_R"), Tilt(76.0 * At(TEXT("Kaput_R"))));
	for (const TCHAR* N : { TEXT("Dugme_Gaz"), TEXT("Dugme_Tepe"), TEXT("Dugme_Pano"), TEXT("Dugme_Isitici") }) { Turn_(N, FQuat::Identity, FVector(-1.6 * At(N), 0, 0)); }
	for (const TCHAR* N : { TEXT("Salter_Kemer"), TEXT("Salter_Klaket"), TEXT("Salter_Sis"), TEXT("Salter_Hava"), TEXT("Salter_Diferansiyel") }) { Turn_(N, FRotator(-22.0 + 44.0 * At(N), 0, 0).Quaternion()); }
	// Pervane kayışla döner: devrin 1,1 katı; motor durunca kayışın sürtünmesiyle yavaşlar. Hızlı dönerken göz kanatları seçemez, adım kare başına sınırlanır ki geriye dönüyormuş gibi görünmesin.
	FanV = FMath::FInterpTo(FanV, SeenRpm.load() > 300.0 ? static_cast<float>(SeenRpm.load() * 0.1152) : 0.f, Dt, SeenRpm.load() > 300.0 ? 6.f : 1.3f); FanA = FMath::Fmod(FanA + FMath::Min(FanV * Dt, 0.62f), UE_TWO_PI); Turn_(TEXT("Pervane"), FQuat(FVector::XAxisVector, FanA));
	Turn_(TEXT("Yag_Cubugu"), FRotator(0, 0, -9.0 * At(TEXT("Yag_Cubugu"))).Quaternion(), FVector(0, -5.0, 47.0) * At(TEXT("Yag_Cubugu")));
	if (UStaticMeshComponent* Y = Part.FindRef(TEXT("Yarik"))) { Y->SetVisibility(Leak > 1.0 || bSeized); }
	Turn_(TEXT("Telsiz_El"), FRotator(0, 0, 0).Quaternion(), FVector(-9, -13, -26) * At(TEXT("Telsiz_El")));
	Turn_(TEXT("Vites_Yardimci"), FRotator(9.0 * Aux, 0, 0).Quaternion());
	static const TCHAR* const Dial[4] = { TEXT("Ibre_Devir"), TEXT("Ibre_Hava"), TEXT("Ibre_Sanz"), TEXT("Ibre_Dife") };
	for (int32 i = 0; i < 4; ++i) { Turn_(Dial[i], FQuat(-FVector::XAxisVector, FMath::DegreesToRadians(Own[i]))); }
}

void AA9HeavyTruck::Tick(float Dt)
{
	if (bReady && Part.Num())
	{
		if (bSeized && bKey) { bKey = false; Move[TEXT("Anahtar")].To = 0.f; }
		const double Rpm = SeenRpm.load(), V = FMath::Abs(SeenV.load()); const bool bOn = Rpm > 300.0;
		Box.Idle = bFastIdle ? 98.0 : 58.0; Box.Start = Mate ? 1 : 3;
		// Hava: kompresör motorla döner, 120'de keser, 100'de yeniden basar; her fren bırakışı havayı dışarı verir.
		if (bOn && bPump) { Air += 0.62 * Rpm / 2100.0 * Dt; if (Air >= 120.0) { Air = 120.0; bPump = false; Say(TEXT("HavaKes"), 0.55f, 1.f, FVector(-150, 60, 80)); } }
		if (Air < 100.0) { bPump = true; }
		if (Air > 70.0) { Air -= 0.004 * Dt; }
		const float Foot = Pedal[1];
		if (Foot > Held) { Air -= (Foot - Held) * 2.2; Held = Foot; } else if (Foot < Held - 0.25f || (Foot < 0.02f && Held > 0.05f)) { Say(TEXT("HavaFren"), 0.25f + 0.45f * Held, FMath::FRandRange(0.95f, 1.05f), FVector(-420, 0, 80)); Held = Foot; }
		if (bHandPull != bWasHand) { bWasHand = bHandPull; Air -= 3.0; Say(TEXT("HavaPark"), 0.7f, 1.f, FVector(-380, 0, 80)); }
		Air = FMath::Clamp(Air, 0.0, 125.0);
		if (Air < 40.0 && Driver) { bHandPull = true; Move[TEXT("ElFreni")].To = 1.f; }      // yaylı fren kendi tutar
		// Su: şaft gücüne yakın ısı suya geçer (yaklaşık üçte bir kuralı); radyatör termostattan sonra, su ve hava kadar soğutur.
		const double Shaft = bOn ? FMath::Min(Rpm / 9.549 * 800.0, 164000.0) * FMath::Clamp(static_cast<double>(Load), 0.0, 1.0) + 9000.0 * Rpm / 1000.0 : 0.0;
		Coolant = FMath::Max(Coolant - Leak * Dt / 240.0, 0.0);
		const double Open = FMath::Clamp((Water - 77.0) / 11.0, 0.0, 1.0), Wind = 0.35 + 0.65 * FMath::Clamp((bOn ? Rpm / 2100.0 : 0.0) * 0.75 + V / 25.0, 0.0, 1.0);
		const double Lost = (2600.0 * Open * Wind * FMath::Square(Coolant) + 45.0 + (bHeater && bOn ? 130.0 * Coolant : 0.0)) * (Water - Outside);
		Water = FMath::Clamp(Water + (0.85 * Shaft - Lost) / (550000.0 + 190000.0 * Coolant) * Dt, Outside, 135.0);
		Oil = FMath::FInterpTo(Oil, static_cast<float>(Outside + (bOn ? 18.0 + V * 1.9 : 0.0)), Dt, 0.006f);
	}
	Super::Tick(Dt); Horned += Dt;
	if (!bReady || !Part.Num()) { return; }
	// Duran motorun egzozu soğurken büzülür ve tık eder: sıcakken sık, soğudukça seyrek.
	if (SeenRpm.load() < 100.0 && Water > 60.0 && (Cooling -= Dt) <= 0.f) { Cooling = FMath::FRandRange(0.5f, 1.6f) * FMath::GetMappedRangeValueClamped(FVector2f(60.f, 100.f), FVector2f(6.f, 1.f), static_cast<float>(Water)); Say(TEXT("Sogu"), FMath::FRandRange(0.10f, 0.30f), FMath::FRandRange(0.85f, 1.15f), FVector(10, 40, 100)); }
	const bool bWarn = bKey && Driver && (Air < 60.0 || TruckF(Water) > 210.0);
	Lit(TEXT("Uyari"), bWarn ? 1.f : 0.f);
	if (bPanel) { Lit(TEXT("Kabin"), 1.f); }
	const FMove* Mark = Move.Find(TEXT("Dugme_Tepe")); Lit(TEXT("Govde"), Head || (Mark && Mark->To > 0.5f) ? 1.f : 0.f);
	if (!Driver) { Own[0] = FMath::FInterpTo(Own[0], -135.f, Dt, 4.f); }
}

void AA9HeavyTruck::Cabin(float Dt)
{
	Super::Cabin(Dt);
	const double Rpm = SeenRpm.load(), F = TruckF(Water); const int32 G = SeenGear.load(), Now = G > 5 ? 1 : 0;
	if (Now != AuxWas) { AuxWas = Now; Say(TEXT("Yardimci"), 0.5f, 1.f, FVector(-137, 8, 150)); }
	Aux = FMath::FInterpTo(Aux, Now ? -1.f : 1.f, Dt, 11.f);
	auto Third = [](double T) { return static_cast<float>(-60.0 + 120.0 * FMath::Clamp((T - 100.0) / 200.0, -0.02, 1.02)); };
	const float To[4] = { static_cast<float>(-135.0 + 270.0 * Rpm / 3000.0), static_cast<float>(-60.0 + Air), bKey ? Third(TruckF(Oil + 6.0)) : -60.f, bKey ? Third(TruckF(Oil)) : -60.f }, Rate[4] = { 9.f, 5.f, 2.f, 2.f };
	for (int32 i = 0; i < 4; ++i) { Own[i] = FMath::FInterpTo(Own[i], To[i], Dt, Rate[i]); }
	NeedleNow[2] = !bKey ? NeedleNow[2] : static_cast<float>(FMath::Clamp(F < 180.0 ? -60.0 + 60.0 * (F - 100.0) / 80.0 : 60.0 * (F - 180.0) / 70.0, -62.0, 63.0));
}

/** Ağır çekicinin kendi parçaları: fren havası, suyun ısısı, beşinci tekerin yükü. */
void AA9HeavyTruck::Feels(A9Haptic::FTelemetry& T)
{
	T.Brake = Pedal[1]; T.Air = static_cast<float>(FMath::Clamp(Air / 100.0, 0.0, 1.0)); T.Heat = static_cast<float>(FMath::Clamp((Water - 82.0) / 20.0, 0.0, 1.0)); T.Strain = FMath::Clamp(FMath::Abs(TugNow) / 95.f, 0.f, 1.5f);
	if (T.Brake > 0.02f) { T.Gas = 0.f; }
}

void AA9HeavyTruck::Sound(float Dt)
{
	Super::Sound(Dt);
	// Kabin, sarsıntının değişimiyle zangırdar: çukur, sert fren, vites tekmesi. Rastgele çalmaz.
	const FVector Now = Body->GetPhysicsLinearVelocityAtPoint(Eye->GetComponentLocation()) * 0.01, A = (Now - WasV) / FMath::Max(Dt, 0.004f); const float Jerk = static_cast<float>((A - WasA).Size()); WasV = Now; WasA = FMath::Lerp(WasA, A, 0.35);
	Shake = FMath::Max(Shake - Dt * 14.f, Jerk); Quiet -= Dt;
	if (Shake > 3.2f && Quiet <= 0.f && Since > 1.5f) { Quiet = FMath::FRandRange(0.09f, 0.22f); Say(TEXT("Zangir"), FMath::Clamp((Shake - 2.6f) * 0.045f, 0.04f, 0.45f), 1.f, FVector(-100, FMath::FRandRange(-70.f, 70.f), FMath::FRandRange(150.f, 215.f))); Shake *= 0.4f; }
	if (UAudioComponent* C = Keep(TEXT("Zil"), FVector(-108, -40, 180))) { C->SetVolumeMultiplier(bKey && Air < 60.0 ? 0.30f : 0.001f); }      // düşük hava zili
	if (UAudioComponent* C = Keep(TEXT("Isitici"), FVector(-105, 20, 150))) { C->SetVolumeMultiplier(bKey && bHeater ? 0.22f : 0.001f); }
	Machine(Dt);
	const float Rpm = static_cast<float>(SeenRpm.load());
	if (UAudioComponent* C = Keep(TEXT("FanHava"), FVector(50, 0, 136))) { C->SetVolumeMultiplier(FMath::Max(0.34f * FMath::Square(FMath::Clamp(Rpm / 2100.f, 0.f, 1.2f)), 0.001f)); C->SetPitchMultiplier(FMath::Clamp(Rpm / 1500.f, 0.35f, 1.6f)); }
}

void AA9HeavyTruck::Run_(const TCHAR* Name, const FVector& At, float Volume, float Pitch)
{
	UAudioComponent* C = Keep(Name, At); if (!C) { return; }
	const bool bHush = Volume < 0.004f; bool& bWas = Hushed.FindOrAdd(FName(Name), false); if (bWas != bHush) { bWas = bHush; C->SetPaused(bHush); }      // susan ses kanal tutmaz
	if (!bHush) { C->SetVolumeMultiplier(Volume); C->SetPitchMultiplier(FMath::Clamp(Pitch, 0.25f, 2.5f)); }
}

/** Makinenin sesi: her parça kendi işini yaparken duyulur, hiçbiri rastgele çalmaz (SES_DERSI.md 11-12). Perdeler dişli ve mil devrinden gelir. */
void AA9HeavyTruck::Machine(float Dt)
{
	const float Rpm = static_cast<float>(SeenRpm.load()), V = static_cast<float>(FMath::Abs(SeenV.load())), Foot = Pedal[1], On = FMath::Clamp((Rpm - 250.f) / 250.f, 0.f, 1.f); const int32 G = SeenGear.load();
	const float Clutch = static_cast<float>(SeenClutch.load()), Wheel_ = static_cast<float>(SeenSteer.load()), Ratio = static_cast<float>(FMath::Abs(Box.Ratio[FMath::Clamp(G, 0, Box.Top)]));
	// Dönenler. Giriş mili kavrama ayrılınca yavaşlar: dişli sesi motorla değil, milin kendisiyle ötüşür.
	const float Shaft = Clutch > 0.6f ? V / static_cast<float>(Box.Tyre) * Ratio * static_cast<float>(Box.Final) * 9.55f : Rpm;
	Run_(TEXT("Disli"), FVector(-90, 0, 45), (G == Box.Top ? 0.05f : 0.20f) * On * FMath::Clamp(V / 3.f, 0.f, 1.f) * (0.55f + 0.45f * Load), Shaft / 1800.f);
	Run_(TEXT("Difer"), FVector(-426, 0, 55), 0.20f * FMath::Clamp((V - 2.f) / 10.f, 0.f, 1.f) * (0.5f + 0.5f * Load), V / 10.f);
	Run_(TEXT("Emis"), FVector(20, 95, 170), 0.42f * On * Load * FMath::Clamp(Rpm / 1900.f, 0.f, 1.1f), Rpm / 1500.f);
	Run_(TEXT("Kompres"), FVector(5, -40, 105), bPump ? 0.20f * On : 0.f, Rpm / 1500.f);
	const float Turning_ = FMath::Abs(Wheel_ - SteerWas) / FMath::Max(Dt, 0.004f); SteerWas = Wheel_; Lean = FMath::FInterpTo(Lean, FMath::Clamp(Turning_ * 1.6f + (FMath::Abs(Wheel_) > FMath::DegreesToRadians(R.Lock) * 0.96f ? 0.7f : 0.f), 0.f, 1.f), Dt, 7.f);
	Run_(TEXT("Pompa"), FVector(30, -55, 90), (0.03f + 0.22f * Lean) * On, Rpm / 1500.f * (1.f - 0.05f * Lean));
	Run_(TEXT("CamTitre"), FVector(-118, -92, 175), 0.30f * On * FMath::Exp(-FMath::Square((Rpm - 590.f) / 90.f)) + 0.10f * On * FMath::Exp(-FMath::Square((Rpm - 1180.f) / 60.f)), Rpm / 560.f);      // cam kendi titreşiminde öter
	Run_(TEXT("FrenSur"), FVector(-380, 0, 50), 0.34f * Foot * FMath::Clamp(V / 5.f, 0.f, 1.f), 0.6f + V / 25.f);
	Run_(TEXT("LastikSur"), FVector(-426, 100, 10), 0.40f * FMath::Clamp((FMath::Abs(Wheel_) - 0.22f) / 0.3f, 0.f, 1.f) * FMath::Clamp(V / 1.2f, 0.f, 1.f) * FMath::Clamp((9.f - V) / 5.f, 0.f, 1.f), 0.8f + V / 20.f);
	// Pedallar ve hava.
	if (Foot > FootWas + 0.10f) { if (FootWas < 0.05f && BlowIn <= 0.f) { BlowIn = 0.35f; Say(TEXT("HavaBas"), 0.30f, 1.f, FVector(-112, 10, 60)); } FootWas = Foot; } else if (Foot < FootWas) { FootWas = Foot; } BlowIn -= Dt;
	if ((Clutch > 0.5f) != (ClutchWas > 0.5f)) { Say(TEXT("Debriyaj"), Clutch > 0.5f ? 0.28f : 0.36f, Clutch > 0.5f ? 1.08f : 0.94f, FVector(-108, -48, 60)); } ClutchWas = Clutch;
	// Aktarma boşluğu: çekişten sürüklenmeye geçince dişlerin arası karşı yana vurur; küçük viteste daha sert.
	const int32 Side = Clutch > 0.5f || G == 0 ? 0 : Load > 0.18f ? 1 : V > 1.2f && Load < 0.05f ? -1 : Torque;
	if (Side != 0 && Torque != 0 && Side != Torque && V > 0.4f) { Say(TEXT("Bosluk"), FMath::Clamp(0.10f + 0.05f * Ratio, 0.10f, 0.45f), 1.f, FVector(-240, 0, 55)); } if (Side != 0) { Torque = Side; }
	// Beşinci teker: dorse çekerken öne, frende arkadan dayanır; yük çene ile pim arasında vurur.
	Surge = FMath::FInterpTo(Surge, FVector::DotProduct(WasA, Skin->GetForwardVector()), Dt, 9.f);
	const int32 Way = Surge > 0.45 ? 1 : Surge < -0.55 ? -1 : Thrust;
	if (Mate && Way != Thrust && Thrust != 0) { Say(TEXT("Boyun"), FMath::Clamp(0.22f + 0.16f * static_cast<float>(FMath::Abs(Surge)), 0.2f, 0.75f), 1.f, FVector(-420, 0, 125)); } Thrust = Way;
	// Makaslar: gövde yaylarının üstünde ne kadar gezindiyse yapraklar o kadar sürtünür.
	const FRotator Q = Skin->GetComponentRotation(); const float Now = static_cast<float>(Q.Roll * 1.3 + Q.Pitch); SlipIn -= Dt; Crept += FMath::Min(FMath::Abs(Now - Squash), 1.f); Squash = Now;
	if (Crept > 1.7f && SlipIn <= 0.f) { Say(TEXT("Yay"), FMath::Clamp(0.14f + 0.05f * Crept, 0.14f, 0.38f), 1.f, FVector(FMath::RandBool() ? -426.f : 0.f, FMath::RandBool() ? 60.f : -60.f, 60)); Crept = 0.f; SlipIn = 0.8f; }
	// Durmanın son metresinde kampana öter; pedal bırakılana kadar bir kez.
	if (V > 3.f || Foot < 0.05f) { bSqueal = V > 3.f; } else if (bSqueal && Foot > 0.15f && V < 1.4f && V > 0.2f) { bSqueal = false; Say(TEXT("FrenCiyak"), 0.10f + 0.22f * Foot, FMath::FRandRange(0.92f, 1.06f), FVector(-426, 90, 50)); }
}

void AA9HeavyTruck::OnHorn()
{
	Horned = 0.f;
	if (Air < 30.0) { Say(TEXT("HavaFren"), 0.4f, 1.2f, FVector(-90, 30, 275)); return; }
	Say(TEXT("HavaliKorna"), 1.f, 1.f, FVector(-90, 30, 275)); Air -= 1.6;
}

FString AA9HeavyTruck::Report() const { return Super::Report() + FString::Printf(TEXT(" | hava %.1f psi su %.1f C sogutucu %.2f kutle %.0f"), Air, Water, Coolant, Body->GetMass()); }
