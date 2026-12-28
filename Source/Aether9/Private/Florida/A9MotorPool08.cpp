// A9MotorPool08.cpp : bkz. A9MotorPool08.h. Parçaların yeri Content/Data/A9_MP08.json (Tools/blender/a9_mp08.py cik). Eksen: +X ön, +Y sağ, cm, ön dingilin altı sıfır.

#include "Florida/A9MotorPool08.h"
#include "Florida/A9Mirror.h"

#include "Core/Aether9CVars.h"
#include "Florida/A9Ears.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Florida/A9RoadLink.h"
#include "Florida/A9Sky.h"
#include "Florida/A9Walker.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "HAL/IConsoleManager.h"
#include "InputActionValue.h"
#include "Kismet/GameplayStatics.h"
#include "Media/A9MediaSet.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Mp08, Log, All);

AA9MotorPool08::AA9MotorPool08() { Ride = 3; }

/** Kamyonetin takımı. */
void AA9MotorPool08::Fit()
{
	R.Base = 2.92; R.Mass = 1720.0; R.Nose = 0.77; R.Tail = 3.98; R.Half = 0.97; R.Eye = FVector(-1.42, 0.42, 1.41); R.Top = 100.0; R.Lock = 34.0; R.Drag = 1.05; R.Grip = 4.6; R.Door = 1.0;
	Kit.Grips = {
		{ TEXT("Dugme_Far"), FVector(-88, -61, 98.5), true, 3.4f }, { TEXT("Dugme_Silecek"), FVector(-88, -55.5, 98.5), true, 2.8f }, { TEXT("Dugme_Jikle"), FVector(-88, -27.5, 98.5), true, 2.6f }, { TEXT("Dugme_Isik"), FVector(-88, -23.2, 98.5), true, 2.4f },
		{ TEXT("Anahtar"), FVector(-92, -16, 98), true, 4.f }, { TEXT("Radyo_Ses"), FVector(-89, 10.8, 101.6), true, 3.4f }, { TEXT("Radyo_Ayar"), FVector(-89, -9.8, 101.6), true, 3.f },
		{ TEXT("Torpido"), FVector(-87, 48, 106), true, 12.f }, { TEXT("Guneslik_L"), FVector(-93, -38, 158), true, 12.f }, { TEXT("Guneslik_R"), FVector(-93, 38, 158), true, 12.f },
		{ TEXT("Sinyal_Kolu"), FVector(-104, -25, 107), true, 5.f }, { TEXT("ElFreni"), FVector(-124, 13.8, 92), true, 7.f }, { TEXT("Tavan_Lamba"), FVector(-125, 0, 163), true, 7.f },
		{ TEXT("Cam_Kolu_L"), FVector(-97, -80, 88), true, 8.f }, { TEXT("Cam_Kolu_R"), FVector(-97, 80, 88), true, 8.f }, { TEXT("Kelebek_L"), FVector(-97, -77, 138), true, 8.f }, { TEXT("Kelebek_R"), FVector(-97, 77, 138), true, 8.f },
		{ TEXT("Kaput"), FVector(66, 0, 97), false, 42.f }, { TEXT("Arka_Kapak"), FVector(-389, 0, 108), false, 40.f }, { TEXT("Kapi_R"), FVector(-154, 98, 109), false, 22.f }, { TEXT("Torpido"), FVector(-87, 48, 106), false, 14.f },
	};
	for (int32 i = 0; i < 4; ++i) { Kit.Tyres.Add({ TEXT("Teker"), i < 2 ? 0.0 : -R.Base * 100.0, i % 2 ? 80.0 : -80.0, i, i < 2, i % 2 == 1 }); }
}

FVector2D AA9MotorPool08::SlotOf(int32 G) const
{
	static const FVector2D Slot[5] = { FVector2D(9, -11), FVector2D(8, -5), FVector2D(-9, -5), FVector2D(8, 4), FVector2D(-9, 4) };      // geri sol yukarıda, 1-2 solda, 3-4 sağda
	return Slot[FMath::Clamp(G, 0, 4)];
}

/** Ölçüler kendi modelinden: dingil arası 2,92 m, lastik yarıçapı 34,6 cm. Kütle fabrika boş ağırlığına yakın yuvarlak sayıdır (kabul). */
void AA9MotorPool08::Build()
{
	Super::Build();
	if (!bReady) { return; }
	Kit = FA9Kit(); Box = FDrive(); Fit(); Box.bBox = true;
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(Kit.Root + TEXT("SM_") + Kit.Tag + TEXT("_Govde")), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { bReady = false; UE_LOG(LogA9Mp08, Error, TEXT("[A9] EKSIK MODEL: SM_%s_Govde"), *Kit.Tag); return; }
	Skin->SetStaticMesh(M);
	const double Tall = Kit.Tall, Low = Kit.Low;
	const FVector Half((R.Nose + R.Tail) * 0.5, R.Half, (Tall - Low) * 0.5), Mid((R.Nose - R.Tail) * 0.5, 0.0, (Tall + Low) * 0.5);
	Body->SetBoxExtent(Half * 100.0, false);
	Skin->SetRelativeLocation(-Mid * 100.0);
	Eye->SetRelativeLocation((FVector(R.Eye.X, -R.Eye.Y, R.Eye.Z) - Mid) * 100.0);
	Body->SetMassOverrideInKg(NAME_None, static_cast<float>(R.Mass), true);
	Body->SetCenterOfMass(FVector((-R.Base * Kit.ComBack - Mid.X) * 100.0, 0.0, (Kit.ComUp - Mid.Z) * 100.0));      // yüksüz kamyonette ağırlığın yarısından fazlası öndedir
}

UStaticMeshComponent* AA9MotorPool08::P(const TCHAR* Name) const { const TObjectPtr<UStaticMeshComponent>* C = Part.Find(Name); return C ? C->Get() : nullptr; }

void AA9MotorPool08::Parts()
{
	FString Text; TSharedPtr<FJsonObject> J;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data") / Kit.Json)) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), J) || !J) { UE_LOG(LogA9Mp08, Error, TEXT("[A9] EKSIK: Data/A9_MP08.json")); return; }
	auto Make = [this](const FString& N, USceneComponent* On, const FVector& At)
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(Kit.Root + TEXT("SM_") + Kit.Tag + TEXT("_") + N), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Mp08, Error, TEXT("[A9] EKSIK MODEL: SM_MP_%s"), *N); }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetupAttachment(On); C->SetRelativeLocation(At); C->RegisterComponent();
		return C;
	};
	TArray<TPair<FString, TSharedPtr<FJsonObject>>> Late;
	auto Read = [](const TSharedPtr<FJsonObject>& O) { const TArray<TSharedPtr<FJsonValue>>& A = O->GetArrayField(TEXT("pv")); return FVector(A[0]->AsNumber(), A[1]->AsNumber(), A[2]->AsNumber()); };
	for (int32 Pass = 0; Pass < 2; ++Pass)
	{
		for (const auto& It : J->Values)
		{
			const FString N(It.Key); if (N == TEXT("_")) { continue; }
			const TSharedPtr<FJsonObject> O = It.Value->AsObject(); const FString Up = O->GetStringField(TEXT("ust"));
			if (Up.IsEmpty() || (Up == TEXT("Govde")) != (Pass == 0)) { continue; }
			const FVector V = Read(O);
			UStaticMeshComponent* On = Pass == 0 ? Skin.Get() : P(*Up); if (!On) { continue; }
			UStaticMeshComponent* C = Make(N, On, Pass == 0 ? V : V - Pivot.FindRef(*Up));
			C->SetCustomPrimitiveDataFloat(0, static_cast<float>(V.Z));
			Pivot.Add(*N, V); Part.Add(*N, C);
		}
	}
	for (const TCHAR* N : { TEXT("Motor"), TEXT("Alt"), TEXT("Kabin"), TEXT("Pervane"), TEXT("Krank") }) { if (UStaticMeshComponent* C = P(N)) { C->SetCullDistance(N[0] == 'A' ? 2500.f : 3500.f); C->SetCastShadow(N[0] == 'A' || N[0] == 'K'); } }
	// aynalar: içeride dikiz aynası (kamyonet), dışarıda iki yan. Yerler Blender betiğinden (a9_mp08.py, a9_ck.py)
	if (Kit.Tag == TEXT("MP")) { UA9Mirror::Fix(this, Skin, FVector(-90.4, 0, 152.2), FVector2D(10.7, 2.1), false, Eye, 1.8f); }
	for (const double Sd : { -1.0, 1.0 }) { if (Kit.Tag == TEXT("CK")) { UA9Mirror::Fix(this, Skin, FVector(-106.3, Sd * 116.5, 227.5), FVector2D(6.7, 18.6), false, Eye, 1.7f); } else { UA9Mirror::Fix(this, Skin, FVector(-101.7, Sd * 109.7, 125.7), FVector2D(6.1, 6.1), true, Eye, 1.9f); } }
	for (int32 i = 0; i < Kit.Tyres.Num(); ++i)
	{
		const FVector At(Kit.Tyres[i].X, Kit.Tyres[i].Y, Kit.TyreR);
		UStaticMeshComponent* W = Make(Kit.Tyres[i].Mesh, Skin, At); W->SetCustomPrimitiveDataFloat(0, static_cast<float>(Kit.TyreR)); Tyre.Add(W);
		if (i < 2 && Kit.Tag == TEXT("MP")) { UStaticMeshComponent* D = Make(TEXT("Kampana"), Skin, At + FVector(0, i % 2 ? -9.0 : 9.0, 0)); if (!(i % 2)) { D->SetRelativeRotation(FRotator(0, 0, 0)); } Part.Add(i ? TEXT("Kampana_R") : TEXT("Kampana_L"), D); }
	}
	for (int32 i = 0; i < 2; ++i)
	{
		USpotLightComponent* L = NewObject<USpotLightComponent>(this);
		L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(Skin); L->SetRelativeLocationAndRotation(FVector(Kit.Beam.X, i ? Kit.Beam.Y : -Kit.Beam.Y, Kit.Beam.Z), FRotator(-3.2, i ? 1.5 : -1.5, 0));
		L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(0.f); L->SetAttenuationRadius(13000.f); L->SetInnerConeAngle(9.f); L->SetOuterConeAngle(31.f); L->SetLightColor(FLinearColor(1.f, .84f, .60f)); L->SetCastShadows(false); L->RegisterComponent(); L->SetVisibility(false); Beam.Add(L);
	}
	auto Bulb = [this](const FVector& At, float Far, const FLinearColor& C) { UPointLightComponent* L = NewObject<UPointLightComponent>(this); L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(Skin); L->SetRelativeLocation(At); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(0.f); L->SetAttenuationRadius(Far); L->SetLightColor(C); L->SetCastShadows(false); L->RegisterComponent(); L->SetVisibility(false); return L; };
	Dome = Bulb(Kit.Dome, 230.f, FLinearColor(1.f, .80f, .52f)); Glow = Bulb(Kit.Glow, 70.f, FLinearColor(1.f, .86f, .55f));
	auto Set = [this](const TCHAR* N, float Rate) { Move.Add(N).Rate = Rate; };
	Set(TEXT("Kapi_L"), 1.7f); Set(TEXT("Kapi_R"), 1.7f); Set(TEXT("Kaput"), 0.8f); Set(TEXT("Arka_Kapak"), 1.5f); Set(TEXT("Torpido"), 2.6f); Set(TEXT("Guneslik_L"), 2.4f); Set(TEXT("Guneslik_R"), 2.4f); Set(TEXT("YanCam_L"), 0.33f); Set(TEXT("YanCam_R"), 0.33f); Set(TEXT("Kelebek_L"), 1.6f); Set(TEXT("Kelebek_R"), 1.6f);
	Set(TEXT("Dugme_Far"), 9.f); Set(TEXT("Dugme_Silecek"), 9.f); Set(TEXT("Dugme_Jikle"), 9.f); Set(TEXT("Dugme_Isik"), 9.f); Set(TEXT("Radyo_Ses"), 9.f); Set(TEXT("Anahtar"), 7.f); Set(TEXT("ElFreni"), 5.f); Set(TEXT("Kapi_Ac_L"), 8.f);
	Move[TEXT("ElFreni")].At = Move[TEXT("ElFreni")].To = 1.f; Move[TEXT("Anahtar")].At = Move[TEXT("Anahtar")].To = 0.f;
	UE_LOG(LogA9Mp08, Display, TEXT("[A9] %s kuruldu: %d parca, %d teker"), *Kit.Tag, Part.Num(), Tyre.Num());
}

void AA9MotorPool08::BeginPlay()
{
	Super::BeginPlay();
	if (bReady) { Parts(); Pose(0.f); }
}

/** Harita değişince araç yeniden kurulur; radyo kaldığı istasyonda sürer. */
static int32 GRadioWas = 0, GHeadWas = 0; static double GDialWas = 1060.0;

void AA9MotorPool08::Rolling()
{
	bKey = true; Move[TEXT("Anahtar")].To = 1.f; bHandPull = false; Move[TEXT("ElFreni")].To = 0.f; Move[TEXT("Kapi_L")].To = 0.f; bManual = false; WantGear = Box.Start;
	if (GRadioWas && Move.Contains(TEXT("Radyo_Ses"))) { RadioStep = GRadioWas; Tune(0); if (Radio) { Radio->Heat(); } }      // yolda çalan radyo susmaz
	if (GHeadWas) { Head = GHeadWas; Move[TEXT("Dugme_Far")].To = 1.f; }      // farlar da yanık kalır
}

void AA9MotorPool08::Say(const TCHAR* Name, float Volume, float Pitch, const FVector& At) const
{
	// Aynı ses iki kez üst üste gelmesin: üç çekim (ad, ad_2, ad_3) ve küçük perde oynaması (sahibin ses dersi, 28 Aralık 02:30).
	auto Take = [&](const FString& Root) -> USoundBase*
	{
		TArray<USoundBase*, TInlineAllocator<3>> All;
		for (int32 i = 0; i < 3; ++i) { USoundBase* X = LoadObject<USoundBase>(nullptr, *(Root + Name + (i ? FString::Printf(TEXT("_%d"), i + 1) : FString())), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!X) { break; } All.Add(X); }
		return All.Num() ? All[FMath::RandHelper(All.Num())] : nullptr;
	};
	USoundBase* S = Take(Kit.Root + TEXT("Ses/SW_") + Kit.Tag + TEXT("_"));
	if (!S && Kit.Tag != TEXT("MP")) { S = Take(TEXT("/Game/Florida/Kamyonet/Ses/SW_MP_")); }      // kapı, düğme, kol: ortak ses
	Pitch *= FMath::FRandRange(0.965f, 1.035f);
	if (!S) { UE_LOG(LogA9Mp08, Warning, TEXT("[A9] EKSIK SES SW_MP_%s"), Name); return; }
	static USoundAttenuation* Near = nullptr;
	if (!Near) { Near = NewObject<USoundAttenuation>(GetTransientPackage()); Near->AddToRoot(); Near->Attenuation.AttenuationShapeExtents = FVector(160.0); Near->Attenuation.FalloffDistance = 4200.f; Near->Attenuation.bAttenuateWithLPF = true; }
	const FVector Here = Skin->GetComponentTransform().TransformPosition(At);
	const float Loud = FCString::Strstr(Name, TEXT("Korna")) ? 1.f : FCString::Strstr(Name, TEXT("Kapa")) || FCString::Strstr(Name, TEXT("Mars")) || FCString::Strstr(Name, TEXT("HavaFren")) ? 0.6f : FCString::Strstr(Name, TEXT("Catirti")) || FCString::Strstr(Name, TEXT("Zincir")) ? 0.45f : 0.f;
	if (UA9Ears* E = UA9Ears::Get(this)) { E->Strike(S, Here, Volume, Pitch, Loud * Volume); return; }
	UGameplayStatics::PlaySoundAtLocation(this, S, Here, FRotator::ZeroRotator, Volume, Pitch, 0.f, Near);
}

UAudioComponent* AA9MotorPool08::Keep(const TCHAR* Name, const FVector& At)
{
	if (TObjectPtr<UAudioComponent>* C = Loops.Find(Name)) { return *C; }
	USoundBase* S = LoadObject<USoundBase>(nullptr, *(Kit.Root + TEXT("Ses/SW_") + Kit.Tag + TEXT("_") + Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!S && Kit.Tag != TEXT("MP")) { S = LoadObject<USoundBase>(nullptr, *(FString(TEXT("/Game/Florida/Kamyonet/Ses/SW_MP_")) + Name), nullptr, LOAD_NoWarn | LOAD_Quiet); }
	if (!S) { UE_LOG(LogA9Mp08, Warning, TEXT("[A9] EKSIK SES %s"), Name); Loops.Add(Name, nullptr); return nullptr; }
	UAudioComponent* C = NewObject<UAudioComponent>(this); C->SetSound(S); C->SetupAttachment(Skin); C->SetRelativeLocation(At);
	C->bAllowSpatialization = true; C->bOverrideAttenuation = true; C->AttenuationOverrides.AttenuationShapeExtents = FVector(220.0); C->AttenuationOverrides.FalloffDistance = 9000.f; C->AttenuationOverrides.bAttenuateWithLPF = true;
	C->RegisterComponent(); C->SetVolumeMultiplier(0.001f); C->Play(); Loops.Add(Name, C); return C;
}

/** Araç radyosu: üssün kendi alıcısıdır (UA9MediaSet), yayınlar dünyanın saatiyle akar. Way 1: sıradaki istasyon. Kontak kapalıyken susar. */
void AA9MotorPool08::Tune(int32 Way)
{
	bRadio = RadioStep > 0; if (FMove* M = Move.Find(TEXT("Radyo_Ses"))) { M->To = RadioStep / 3.f; }
	if (!Radio)
	{
		if (!bRadio) { return; }
		const FA9Grip* G = Kit.Grips.FindByPredicate([](const FA9Grip& X) { return X.Name == FString(TEXT("Radyo_Ses")); }); const FVector Knob = G ? G->At : FVector(-90, 10, 100);
		Radio = NewObject<UA9MediaSet>(this); Radio->SetupAttachment(Skin); Radio->SetRelativeLocation(FVector(Knob.X, Kit.Tag == TEXT("MP") ? 0.5 : Knob.Y, Knob.Z)); Radio->RegisterComponent(); Radio->Build(false, false, GDialWas, 0, 1.f); Radio->PutInCab();
		if (Kit.Tag == TEXT("MP"))
		{
			// Kadranın ibresi ve küçük lambası: cam 11 cm geniş, 1,8 cm yüksek.
			DialNeedle = NewObject<UStaticMeshComponent>(this); DialNeedle->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/EarthSide/Meshes/SM_MD_Ibre.SM_MD_Ibre"))); DialNeedle->SetCollisionEnabled(ECollisionEnabled::NoCollision); DialNeedle->SetCastShadow(false);
			DialNeedle->SetupAttachment(Skin); DialNeedle->SetRelativeScale3D(FVector(1.0, 0.8, 0.48)); DialNeedle->SetRelativeRotation(FRotator(0, 180, 0)); DialNeedle->SetCachedMaxDrawDistance(400.f); DialNeedle->RegisterComponent();
			DialLamp = NewObject<UPointLightComponent>(this); DialLamp->SetMobility(EComponentMobility::Movable); DialLamp->SetupAttachment(Skin); DialLamp->SetRelativeLocation(FVector(-91.5, 0.5, 105.5)); DialLamp->SetIntensityUnits(ELightUnits::Candelas); DialLamp->SetIntensity(0.f); DialLamp->SetAttenuationRadius(24.f); DialLamp->SetLightColor(FLinearColor(1.f, .74f, .38f)); DialLamp->SetCastShadows(false); DialLamp->RegisterComponent();
		}
	}
	Radio->SetVol(RadioStep == 1 ? 6 : RadioStep == 2 ? 8 : 10);      // ilk kademe de yolda motorun üstünde duyulmalı (my3 filminde 4 duyulmadı)
	if (Way && Radio->IsOn()) { Radio->Slide(); }
	if (Radio->IsOn() != RadioOn()) { Radio->SetOn(RadioOn()); }
	GRadioWas = RadioStep;
	UE_LOG(LogA9Mp08, Display, TEXT("[A9] ARAC RADYOSU: kademe %d, %s"), RadioStep, *Radio->State());
}

/** Kabindeki radyo: devrin paraziti, marşın akü çökmesi, kulağın içeride ya da dışarıda oluşu, yayının uzaklıkla zayıflaması. */
void AA9MotorPool08::RadioTick(float Dt)
{
	if (!Radio) { return; }
	if (Radio->IsOn() != RadioOn()) { Tune(0); }
	Cranking = FMath::Max(Cranking - Dt, 0.f); GDialWas = Radio->Dial();
	const float Hole = FMath::Max3(Move[TEXT("YanCam_L")].At, Move[TEXT("YanCam_R")].At, FMath::Max(Move[TEXT("Kapi_L")].At, Move[TEXT("Kapi_R")].At));
	// AM yayını gündüz yalnız yer dalgasıyla gelir, gece gökten de döner ve uzağa gider (D katmanı söner); yolun ortasında iki şehre de uzaksın.
	const AA9Sky* Sky = AA9Sky::Get(GetWorld()); const float Night = Sky ? FMath::Clamp(static_cast<float>(1.0 - (Sky->SunHeight() + 2.0) / 10.0), 0.f, 1.f) : 0.f;
	const float Reach_ = FMath::Lerp(UA9RoadLink::AirReach(this), 1.f, Night * 0.65f);
	Radio->Cab(static_cast<float>(SeenRpm.load()), Cranking > 0.f ? 1.f : 0.f, Driver ? 20000.f : FMath::Lerp(620.f, 5200.f, FMath::Clamp(Hole, 0.f, 1.f)), Driver ? 1.f : FMath::Lerp(0.42f, 0.8f, FMath::Clamp(Hole, 0.f, 1.f)), Reach_);
	const FVector2D Band = A9Media::Range(0);
	if (UStaticMeshComponent* C = P(TEXT("Radyo_Ayar"))) { C->SetRelativeRotation(FRotator(0.0, 0.0, 1500.0 * (Radio->Dial() - Band.X) / (Band.Y - Band.X))); }      // ayar düğmesi ibreyle döner
	if (DialNeedle) { DialNeedle->SetRelativeLocation(FVector(-87.75, FMath::Lerp(-4.4, 5.4, FMath::Clamp((Radio->Dial() - Band.X) / (Band.Y - Band.X), 0.0, 1.0)), 101.7)); }
	if (DialLamp) { const float W = Radio->Glow() * (Cranking > 0.f ? 0.25f : 1.f); DialLamp->SetVisibility(W > 0.02f); DialLamp->SetIntensity(9.f * W); }
}

void AA9MotorPool08::Turn_(const TCHAR* Name, const FQuat& Q, const FVector& Shift)
{
	UStaticMeshComponent* C = P(Name); if (!C) { return; }
	const FString N(Name); const bool bL = N.EndsWith(TEXT("_L")), bDoor = N.StartsWith(TEXT("YanCam_")) || N.StartsWith(TEXT("Kelebek_")) || N.StartsWith(TEXT("Kapi_Ac_")) || N.StartsWith(TEXT("Cam_Kolu_")) || N.StartsWith(TEXT("Kilit_"));
	const FVector Base_ = Pivot.FindRef(Name) - (bDoor ? Pivot.FindRef(bL ? TEXT("Kapi_L") : TEXT("Kapi_R")) : FVector::ZeroVector);
	C->SetRelativeLocationAndRotation(Base_ + Shift, Q);
}

void AA9MotorPool08::Lit(const TCHAR* Name, float Power) { if (UStaticMeshComponent* C = P(Name)) { C->SetCustomPrimitiveDataFloat(1, Power); } }

/** Bütün parçaların o anki duruşu. */
void AA9MotorPool08::Pose(float Dt)
{
	for (auto& It : Move)
	{
		FMove& M = It.Value; if (M.At == M.To) { continue; }
		const float Was = M.At; M.At = FMath::FInterpConstantTo(M.At, M.To, Dt, M.Rate);
		if (M.At == M.To && Was != M.At)
		{
			const FString N = It.Key.ToString(); const FVector At = Pivot.FindRef(It.Key);
			if (N.StartsWith(TEXT("Kapi_")) && N.Len() == 6 && M.To == 0.f) { Say(TEXT("KapiKapa"), 0.9f, 1.f, At); }
			else if (N == TEXT("Kaput") && M.To == 0.f) { Say(TEXT("KaputKapa"), 0.9f, 1.f, At); }
			else if (N == TEXT("Arka_Kapak")) { Say(TEXT("KapakVur"), 0.8f, M.To > 0.5f ? 0.92f : 1.06f, At); }
		}
	}
	auto At = [this](const TCHAR* N) { const FMove* M = Move.Find(N); return M ? FMath::SmoothStep(0.f, 1.f, M->At) : 0.f; };
	auto Yaw = [](double D) { return FQuat(FVector::ZAxisVector, FMath::DegreesToRadians(D)); };
	auto Pitch = [](double D) { return FRotator(D, 0.0, 0.0).Quaternion(); };
	auto Roll_ = [](double D) { return FQuat(FVector::XAxisVector, FMath::DegreesToRadians(D)); };
	Turn_(TEXT("Kapi_L"), Yaw(Kit.DoorOpen * At(TEXT("Kapi_L")))); Turn_(TEXT("Kapi_R"), Yaw(-Kit.DoorOpen * At(TEXT("Kapi_R"))));
	Turn_(TEXT("Kaput"), Pitch(47.0 * At(TEXT("Kaput")))); Turn_(TEXT("Arka_Kapak"), Pitch(87.0 * At(TEXT("Arka_Kapak"))));
	Turn_(TEXT("Torpido"), Pitch(68.0 * At(TEXT("Torpido")))); Turn_(TEXT("Guneslik_L"), Pitch(72.0 * At(TEXT("Guneslik_L")))); Turn_(TEXT("Guneslik_R"), Pitch(72.0 * At(TEXT("Guneslik_R"))));
	for (int32 i = 0; i < 2; ++i)
	{
		const TCHAR* G = i ? TEXT("YanCam_R") : TEXT("YanCam_L"); const FMove* M = Move.Find(G); const float A = M ? M->At : 0.f; const double S = i ? 1.0 : -1.0;
		Turn_(G, FQuat::Identity, FVector(0.0, S * Kit.Drop.Y * A, Kit.Drop.Z * A)); Turn_(i ? TEXT("Cam_Kolu_R") : TEXT("Cam_Kolu_L"), FQuat(FVector::YAxisVector, UE_TWO_PI * 3.5 * A * S));
		Turn_(i ? TEXT("Kelebek_R") : TEXT("Kelebek_L"), Yaw(S * -62.0 * At(i ? TEXT("Kelebek_R") : TEXT("Kelebek_L"))));
	}
	Turn_(TEXT("Kapi_Ac_L"), FQuat(FVector::YAxisVector, -0.55 * At(TEXT("Kapi_Ac_L"))));
	for (const TCHAR* N : { TEXT("Dugme_Far"), TEXT("Dugme_Silecek"), TEXT("Dugme_Jikle"), TEXT("Dugme_Isik") }) { Turn_(N, FQuat::Identity, FVector(-1.5 * At(N), 0, 0)); }
	Turn_(TEXT("Radyo_Ses"), Roll_(-120.0 * At(TEXT("Radyo_Ses")))); Turn_(TEXT("Anahtar"), Roll_(-52.0 * At(TEXT("Anahtar")))); Turn_(TEXT("ElFreni"), Pitch(-26.0 + 26.0 * At(TEXT("ElFreni"))));
	// Silecekler: camın normali çevresinde, eklemli kol gibi ikisi aynı anda.
	const FVector Glass = Kit.Glass.GetSafeNormal(); const double W = 0.5 - 0.5 * FMath::Cos(Wipe * UE_TWO_PI);
	Turn_(TEXT("Silecek_L"), FQuat(Glass, FMath::DegreesToRadians(84.0 * W))); Turn_(TEXT("Silecek_R"), FQuat(Glass, FMath::DegreesToRadians(84.0 * W)));
	Turn_(TEXT("Direksiyon"), FQuat(Kit.Column, SeenSteer.load() * Kit.Wheel)); Turn_(TEXT("Sinyal_Kolu"), FQuat(Kit.Column, FMath::DegreesToRadians(9.0 * Signal)));
	Turn_(TEXT("Pedal_Debriyaj"), Pitch(15.0 * Pedal[0])); Turn_(TEXT("Pedal_Fren"), Pitch(11.0 * Pedal[1])); Turn_(TEXT("Pedal_Gaz"), Pitch(-13.0 * Pedal[2]));
	Turn_(TEXT("Vites_Kolu"), FRotator(-Stick_.X, 0.0, Stick_.Y).Quaternion());
	static const TCHAR* const Dial[5] = { TEXT("Ibre_Hiz"), TEXT("Ibre_Yakit"), TEXT("Ibre_Isi"), TEXT("Ibre_Yag"), TEXT("Ibre_Amper") };
	for (int32 i = 0; i < 5; ++i) { Turn_(Dial[i], FQuat(-FVector::XAxisVector, FMath::DegreesToRadians(NeedleNow[i]))); }
	Turn_(TEXT("Pervane"), FQuat(FVector::XAxisVector, Fan)); Turn_(TEXT("Krank"), FQuat(FVector::XAxisVector, Fan * 0.8));
	// Tekerler: zemini gören yay ne kadar ezildiyse o kadar yukarıda.
	const double V = SeenV.load();
	for (int32 i = 0; i < 4; ++i)
	{
		const float To = FMath::Clamp(SeenPress[i].load() - 0.09f, -0.12f, 0.11f) * 100.f;
		Ride_[i] = FMath::FInterpTo(Ride_[i], To, Dt, 26.f); Roll[i] = FMath::Fmod(Roll[i] + static_cast<float>(V * Dt / (Kit.TyreR * 0.01)), UE_TWO_PI);
	}
	for (int32 i = 0; i < Tyre.Num() && i < Kit.Tyres.Num(); ++i)
	{
		const FA9Tyre& K = Kit.Tyres[i]; const FVector C(K.X, K.Y, Kit.TyreR + Ride_[K.Foot]);
		const FQuat S = Yaw(K.bSteer ? FMath::RadiansToDegrees(SeenSteer.load()) : 0.0);
		Tyre[i]->SetRelativeLocationAndRotation(C, S * FQuat(FVector::YAxisVector, Roll[K.Foot]) * Yaw(K.bFlip ? 180.0 : 0.0));
		if (i < 2)
		{
			if (UStaticMeshComponent* D = P(i ? TEXT("Kampana_R") : TEXT("Kampana_L"))) { D->SetRelativeLocationAndRotation(C + S.RotateVector(FVector(0, i ? -9.0 : 9.0, 0)), S * Yaw(i ? 180.0 : 0.0)); }
			Turn_(i ? TEXT("On_Salincak_R") : TEXT("On_Salincak_L"), Roll_((i ? 1.0 : -1.0) * FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(Ride_[i] / 40.0, -0.5, 0.5)))));
		}
	}
}

void AA9MotorPool08::Lamps(float Dt)
{
	const AA9Sky* Sky = AA9Sky::Get(GetWorld()); const float Night = Sky ? FMath::Clamp(static_cast<float>(1.0 - (Sky->SunHeight() + 2.0) / 10.0), 0.f, 1.f) : 0.f;
	const bool bOn = Head > 0; const float F = bOn ? 1.f : 0.f;
	Lit(TEXT("Far_Cam_L"), F); Lit(TEXT("Far_Cam_R"), F);
	for (USpotLightComponent* L : Beam) { if (L->IsVisible() != bOn) { L->SetVisibility(bOn); } if (bOn) { L->SetIntensity(Kit.Power * FMath::Pow(140.f, Night)); } }      // oyunun gece pozlaması (12,3 EV) gerçek karanlığa uymuş gözden 2^12 kat dardır; 30 bin kandelalık gerçek far aynı oranda büyütülür, yoksa yol karanlık kalır (28 Aralık, fa1)
	const bool bBrake = Pedal[1] > 0.1f;
	if (Signal) { Blink += Dt / 0.70f; if (Blink >= 1.f) { Blink -= 1.f; } } else { Blink = 0.f; }
	const bool bFlash = Signal && Blink < 0.5f;
	if (bFlash != bTick) { bTick = bFlash; if (Signal && Driver) { Say(TEXT("Sinyal"), 0.35f, bFlash ? 1.f : 0.88f, FVector(-85, -40, 95)); } }
	for (int32 i = 0; i < 2; ++i)
	{
		const bool bMine = Signal == (i ? 1 : -1); const float Rear = bMine ? (bFlash ? 1.f : 0.f) : (bBrake ? 1.f : bOn ? 0.28f : 0.f);
		Lit(i ? TEXT("Stop_R") : TEXT("Stop_L"), Rear); Lit(i ? TEXT("Sinyal_R") : TEXT("Sinyal_L"), bMine && bFlash ? 1.f : bOn ? 0.10f : 0.f); Lit(i ? TEXT("Geri_Cam_R") : TEXT("Geri_Cam_L"), Driver && SeenGear.load() == 0 ? 0.8f : 0.f);
	}
	Lit(TEXT("Kabin"), bOn ? FMath::Lerp(0.15f, 0.07f, Night) : 0.f);
	const bool bDoor = Move[TEXT("Kapi_L")].At > 0.05f || Move[TEXT("Kapi_R")].At > 0.05f, bLamp = bDome || bDoor;
	Dome->SetVisibility(bLamp); if (bLamp) { Dome->SetIntensity(2600.f); }
	Glow->SetVisibility(bOn && Night > 0.05f); Glow->SetIntensity(14.f * Night);      // 260 kandela gece kadranları bembeyaz yakıyordu (28 Aralık, rd1)
}

void AA9MotorPool08::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!bReady || !Part.Num()) { return; }
	const double Rpm = SeenRpm.load();
	{
		FScopeLock L(&Gate); Order.bManual = bManual; Order.Shift = WantGear; Order.bFoot = bFoot; Order.bKey = bKey; Order.Clutch = Aether9CVars::IsEasyMode() || !bManual ? 0.f : 1.f;
		if (Driver) { Order.bHand = Order.bHand || bHandPull; }
	}
	if (ComeIn >= 0.f && (ComeIn -= Dt) < 0.f)
	{
		ComeIn = -1.f;
		if (AA9Walker* W = Coming.Get(); W && FVector::Dist2D(W->GetActorLocation(), Skin->GetComponentTransform().TransformPosition(FVector(Kit.Door.X, Kit.Door.Y, 0))) < 260.0) { Super::Enter(W); if (Driver) { bKey = true; Move[TEXT("Anahtar")].To = 1.f; bHandPull = false; Move[TEXT("ElFreni")].To = 0.f; bManual = false; WantGear = Box.Start; Say(TEXT("Koltuk"), 0.5f); Say(TEXT("Mars"), 0.9f, 1.f, Kit.Engine); Cranking = 0.75f; } }
		Coming.Reset(); Move[TEXT("Kapi_L")].To = 0.f;
	}
	const bool bIn = Driver != nullptr;
	Pedal[0] = FMath::FInterpTo(Pedal[0], bIn ? static_cast<float>(SeenClutch.load()) : 0.f, Dt, 18.f);
	const bool bBrake = bIn && ((Gas < -0.05f && (SeenV.load() > 0.3 || (bManual && WantGear != 0))) || (Gas > 0.05f && SeenV.load() < -0.3 && !bManual));
	Pedal[1] = FMath::FInterpTo(Pedal[1], bBrake ? FMath::Abs(Gas) : 0.f, Dt, 14.f); Pedal[2] = FMath::FInterpTo(Pedal[2], bIn && !bBrake ? FMath::Abs(Gas) : 0.f, Dt, 14.f);
	if (WipeSpeed || Wipe > 0.001f) { const float Was = Wipe; Wipe += Dt * (WipeSpeed == 2 ? 0.95f : 0.62f); if (Wipe >= 1.f) { Wipe = WipeSpeed ? Wipe - 1.f : 0.f; } if (Driver && ((Was < 0.02f && Wipe >= 0.02f) || (Was < 0.5f && Wipe >= 0.5f))) { Say(TEXT("Silecek"), 0.35f, FMath::FRandRange(0.96f, 1.04f), FVector(-50, 0, 125)); } }
	Fan = FMath::Fmod(Fan + static_cast<float>(Rpm / 9.55 * Dt), UE_TWO_PI);
	// Sinyal kolu, dönüş bitince kendi düşer: direksiyondaki tırnak.
	if (Signal) { const double S = SeenSteer.load() * Signal; SignalFrom = FMath::Max(SignalFrom, S); if (SignalFrom > 0.16 && S < 0.05) { Signal = 0; SignalFrom = 0.0; Say(TEXT("Tik"), 0.4f, 0.9f, FVector(-100, -42, 103)); } }
	if (!bIn) { for (int32 i = 0; i < 5; ++i) { NeedleNow[i] = FMath::FInterpTo(NeedleNow[i], i ? -60.f : -135.f, Dt, 4.f); } Warm = FMath::Max(Warm - Dt / 900.f, 0.f); }
	Lamps(Dt); Pose(Dt);
	RadioTick(Dt);
	if (!bIn && Loops.Num()) { for (auto& It : Loops) { if (It.Value) { It.Value->SetVolumeMultiplier(0.001f); } } }
}

/** Göstergeler, vites kolu, kavrama sesi. */
void AA9MotorPool08::Cabin(float Dt)
{
	const double V = FMath::Abs(SeenV.load()), Rpm = SeenRpm.load(); const int32 G = SeenGear.load(); const bool bOn = Rpm > 250.0;
	const bool bMid = SeenClutch.load() > 0.85 && V < 0.2 && FMath::Abs(Gas) < 0.05f && !bManual;
	Stick_ = FMath::Vector2DInterpTo(Stick_, bMid ? FVector2D(0, 0) : SlotOf(G), Dt, 13.f);
	if (G != WasGear) { WasGear = G; Say(TEXT("Vites"), 0.55f, FMath::FRandRange(0.95f, 1.05f), FVector(-104, 0, 80)); }
	if (const int32 N = SeenGrind.load(); N != Ground) { Ground = N; Say(TEXT("Catirti"), 0.6f, 1.f, FVector(-90, 0, 55)); }
	if (const int32 N = SeenStall.load(); N != Stalled) { Stalled = N; Say(TEXT("Bogul"), 0.8f, 1.f, Kit.Engine); bKey = false; Move[TEXT("Anahtar")].To = 0.f; UE_LOG(LogA9Mp08, Display, TEXT("[A9] MP08 motor boguldu")); }
	if (bKey && bOn) { Warm = FMath::Min(Warm + Dt / 260.f, 0.5f); }
	const float To[5] = { static_cast<float>(-135.0 + 270.0 * FMath::Min(V * 2.23694 / Kit.DialTop, 1.0)), bKey ? 8.f : -60.f, -60.f + 120.f * Warm, bKey ? -60.f + static_cast<float>(FMath::Clamp(Rpm / 2200.0, 0.0, 1.0) * 74.0) + (bOn ? 22.f : 0.f) : -60.f, !bKey ? -60.f : bOn ? 14.f - (Head ? 8.f : 0.f) : -14.f };
	const float Rate[5] = { 7.f, 1.6f, 1.2f, 3.5f, 5.f };
	for (int32 i = 0; i < 5; ++i) { NeedleNow[i] = FMath::FInterpTo(NeedleNow[i], To[i], Dt, Rate[i]); }
	if (bOn && V > 2.0) { NeedleNow[0] += FMath::Sin(GetWorld()->GetTimeSeconds() * 31.f) * 0.10f; }      // kablolu hız göstergesi hafif titrer
}

/** Motor dört devir kaydının karışımıdır; kabinde boğuk, camlar açılınca parlak. */
void AA9MotorPool08::Sound(float Dt)
{
	for (UAudioComponent* C : Motor) { if (C) { C->SetVolumeMultiplier(0.001f); } }      // eski aracın motoru susar
	const float Rpm = static_cast<float>(SeenRpm.load()); Load = FMath::FInterpTo(Load, FMath::Abs(Gas), Dt, 9.f);
	const float Open = FMath::Max3(Move[TEXT("YanCam_L")].At, Move[TEXT("YanCam_R")].At, FMath::Max(Move[TEXT("Kapi_L")].At, Move[TEXT("Kaput")].At));
	Walls(Dt); CabOpen = FMath::Lerp(0.25f, 1.f, FMath::Clamp(Open, 0.f, 1.f));
	int32 K = 0; while (K < 2 && Rpm > Kit.LoopAt[K + 1]) { ++K; }
	const float Mix = FMath::Clamp((Rpm - Kit.LoopAt[K]) / (Kit.LoopAt[K + 1] - Kit.LoopAt[K]), 0.f, 1.f), On = FMath::Clamp((Rpm - 180.f) / 300.f, 0.f, 1.f);
	for (int32 i = 0; i < 4; ++i)
	{
		UAudioComponent* C = Keep(*FString::Printf(TEXT("Motor_%d"), i), Kit.Engine); if (!C) { continue; }
		const float S = i == K ? 1.f - Mix : i == K + 1 ? Mix : 0.f;
		C->SetPitchMultiplier(FMath::Clamp(Rpm / Kit.LoopAt[i], 0.2f, 3.f)); C->SetVolumeMultiplier(FMath::Max(On * FMath::Sqrt(S) * (0.40f + 0.45f * Load), 0.001f)); C->SetLowPassFilterEnabled(true); C->SetLowPassFilterFrequency(FMath::Lerp(950.f + 1300.f * Load, 9000.f, Open) * (1.f + 0.6f * NearWall)); C->SetVolumeMultiplier(C->VolumeMultiplier * (1.f + 0.28f * NearWall));
	}
	const float V = static_cast<float>(FMath::Abs(SeenV.load())), Fast = FMath::Clamp(V / 24.f, 0.f, 1.f);
	// Lastik: üç hız kaydı geçişir, perde kaydırılmaz. Gövdeden gelen uğultu hep, havadan gelen ses cam açılınca duyulur (28 Aralık 13:49: "o cızırtı gerçekçi değil").
	const float On3 = V * 3.6f / 30.f - 1.f, Hum = FMath::Clamp(V / 8.f, 0.f, 1.f) * (bRollOff ? 0.f : 1.f) * (1.f - 0.6f * Dirt);
	for (int32 i = 0; i < 3; ++i)
	{
		const float S = FMath::Sqrt(FMath::Clamp(1.f - FMath::Abs(FMath::Clamp(On3, 0.f, 2.f) - i), 0.f, 1.f)), Pit = FMath::Clamp(0.94f + 0.06f * V / 16.f, 0.94f, 1.06f);
		if (UAudioComponent* C = Keep(*FString::Printf(TEXT("YolG_%d"), i), FVector(-150, 0, 20))) { C->SetVolumeMultiplier(FMath::Max(S * Hum * 0.55f, 0.001f)); C->SetPitchMultiplier(Pit); }
		if (UAudioComponent* C = Keep(*FString::Printf(TEXT("YolH_%d"), i), FVector(-60, -95, 10))) { C->SetVolumeMultiplier(FMath::Max(S * Hum * FMath::Lerp(0.10f, 0.62f, Open), 0.001f)); C->SetPitchMultiplier(Pit); C->SetLowPassFilterEnabled(true); C->SetLowPassFilterFrequency(FMath::Lerp(520.f, 7000.f, Open)); }
	}
	if (UAudioComponent* C = Keep(TEXT("Ruzgar"), FVector(-110, -80, 140))) { C->SetVolumeMultiplier(FMath::Max(FMath::Square(Fast) * (0.12f + 0.8f * Open), 0.001f)); }
	if (UAudioComponent* C = Kit.Tag == TEXT("MP") ? Keep(TEXT("Disli"), FVector(-90, 0, 45)) : nullptr) { const int32 G = SeenGear.load(); C->SetVolumeMultiplier(FMath::Max((G == Box.Top ? 0.03f : 0.16f) * On * FMath::Clamp(V / 6.f, 0.f, 1.f), 0.001f)); C->SetPitchMultiplier(FMath::Clamp(Rpm / 1800.f, 0.3f, 2.4f)); }
	if (UAudioComponent* C = Keep(TEXT("CamKolu"), FVector(-97, -80, 90))) { const FMove &A = Move[TEXT("YanCam_L")], &B = Move[TEXT("YanCam_R")]; C->SetVolumeMultiplier(A.At != A.To || B.At != B.To ? 0.5f : 0.001f); }
}

void AA9MotorPool08::OnHorn() { Say(TEXT("Korna"), 1.f, 1.f, FVector(55, 0, 60)); }

void AA9MotorPool08::OnGearUp() { if (!bManual) { bManual = true; WantGear = FMath::Clamp(SeenGear.load(), 0, Box.Top); } WantGear = FMath::Min(WantGear + 1, Box.Top); }
void AA9MotorPool08::OnGearDown() { if (!bManual) { bManual = true; WantGear = FMath::Clamp(SeenGear.load(), 0, Box.Top); } WantGear = FMath::Max(WantGear - 1, 0); }
void AA9MotorPool08::OnClutch(const FInputActionValue& V) { bFoot = V.Get<bool>(); }

/** Bakılan yere en yakın tutamak. */
FString AA9MotorPool08::Nearest(const FVector& From, const FVector& Dir, bool bInside, float Reach) const
{
	const FTransform T = Skin->GetComponentTransform(); const FVector A = T.InverseTransformPosition(From), D = T.InverseTransformVectorNoScale(Dir).GetSafeNormal();
	FString Best; double Good = 1.0;
	for (const FA9Grip& G : Kit.Grips)
	{
		if (G.bIn != bInside) { continue; }
		const FVector To = G.At - A; const double Far = FVector::DotProduct(To, D); if (Far < 5.0 || Far > Reach) { continue; }
		const double Off = (To - D * Far).Size() / G.Size; if (Off < Good) { Good = Off; Best = G.Name; }
	}
	return Best;
}

bool AA9MotorPool08::Work(const FString& N)
{
	auto Flip = [this](const TCHAR* K) { FMove& M = Move[K]; M.To = M.To > 0.5f ? 0.f : 1.f; return M.To > 0.5f; };
	const FVector Seat = Kit.Seat;
	if (N == TEXT("Dugme_Far")) { Head = Head ? 0 : 1; GHeadWas = Head; Flip(TEXT("Dugme_Far")); Say(TEXT("Dugme"), 0.6f, 1.f, Seat); }
	else if (N == TEXT("Dugme_Silecek")) { WipeSpeed = (WipeSpeed + 1) % 3; Move[TEXT("Dugme_Silecek")].To = WipeSpeed * 0.5f; Say(TEXT("Dugme"), 0.5f, 1.1f, Seat); }
	else if (N == TEXT("Dugme_Jikle")) { Flip(TEXT("Dugme_Jikle")); Say(TEXT("Dugme"), 0.5f, 0.85f, Seat); }
	else if (N == TEXT("Dugme_Isik") || N == TEXT("Tavan_Lamba")) { bDome = !bDome; Move[TEXT("Dugme_Isik")].To = bDome; Say(TEXT("Tik"), 0.5f, 1.f, Seat); }
	else if (N == TEXT("Anahtar")) { bKey = !bKey; Move[TEXT("Anahtar")].To = bKey; Say(bKey ? TEXT("Mars") : TEXT("Dur"), 0.9f, 1.f, Kit.Engine); if (bKey) { Cranking = 0.75f; } }
	else if (N == TEXT("Radyo_Ses")) { RadioStep = (RadioStep + 1) % 4; Say(TEXT("Tik"), RadioStep < 2 ? 0.5f : 0.22f, RadioStep < 2 ? 1.1f : 1.5f, Seat); Tune(0); }      // aç kısık, orta, yüksek, kapat
	else if (N == TEXT("Radyo_Ayar")) { Say(TEXT("Tik"), 0.3f, 1.3f, Seat); Tune(1); }
	else if (N == TEXT("Torpido")) { const bool b = Flip(TEXT("Torpido")); Say(b ? TEXT("TorpidoAc") : TEXT("TorpidoKapa"), 0.6f, 1.f, FVector(-87, 48, 105)); }
	else if (N.StartsWith(TEXT("Guneslik_")) || N.StartsWith(TEXT("Kelebek_"))) { Flip(*N); Say(TEXT("Gicir"), 0.35f, 1.f, Pivot.FindRef(*N)); }
	else if (N.StartsWith(TEXT("Cam_Kolu_"))) { Flip(N.EndsWith(TEXT("L")) ? TEXT("YanCam_L") : TEXT("YanCam_R")); }
	else if (N == TEXT("Sinyal_Kolu")) { Signal = Signal == 0 ? -1 : Signal == -1 ? 1 : 0; SignalFrom = 0.0; Blink = 0.f; Say(TEXT("Tik"), 0.5f, 1.f, Seat); }
	else if (N == TEXT("ElFreni")) { bHandPull = Flip(TEXT("ElFreni")); if (!bHandPull) { FScopeLock L(&Gate); Order.bHand = false; } Say(bHandPull ? TEXT("ElFrenCek") : TEXT("ElFrenBirak"), 0.7f, 1.f, FVector(-120, 14, 75)); }
	else if (N == TEXT("Kaput")) { const bool b = Flip(TEXT("Kaput")); if (b) { Say(TEXT("KaputAc"), 0.8f, 1.f, FVector(60, 0, 100)); } }
	else if (N == TEXT("Arka_Kapak")) { Flip(TEXT("Arka_Kapak")); Say(TEXT("Zincir"), 0.6f, 1.f, FVector(-385, 0, 90)); }
	else if (N == TEXT("Kapi_R") || N == TEXT("Kapi_L")) { if (Flip(*N)) { Say(TEXT("KapiAc"), 0.8f, 1.f, Pivot.FindRef(*N)); } }
	else { return false; }
	UE_LOG(LogA9Mp08, Display, TEXT("[A9] %s el: %s"), *Kit.Tag, *N);
	return true;
}

bool AA9MotorPool08::Grab()
{
	const FString N = Nearest(Eye->GetComponentLocation(), Eye->GetForwardVector(), true, Kit.Reach);
	return !N.IsEmpty() && Work(N);
}

bool AA9MotorPool08::Touch(AA9Walker* Who, const FVector& From, const FVector& Dir)
{
	const FString N = Nearest(From, Dir, false, 260.f);
	if (N == TEXT("Torpido") && Move[TEXT("Kapi_R")].At < 0.5f) { return false; }
	return !N.IsEmpty() && Work(N);
}

void AA9MotorPool08::Enter(AA9Walker* Who)
{
	if (!Who || !bReady || Driver || ComeIn >= 0.f) { return; }
	Coming = Who; ComeIn = 0.70f; Move[TEXT("Kapi_L")].To = 1.f; Say(TEXT("KapiAc"), 0.85f, 1.f, Kit.Door);
}

bool AA9MotorPool08::Leave()
{
	if (Driver && FMath::Abs(SeenV.load()) > 1.0) { return false; }
	Move[TEXT("Kapi_L")].To = 1.f; Move[TEXT("Kapi_L")].At = FMath::Max(Move[TEXT("Kapi_L")].At, 0.6f); Move[TEXT("Kapi_Ac_L")].At = 1.f; Move[TEXT("Kapi_Ac_L")].To = 0.f;
	if (!Super::Leave()) { Move[TEXT("Kapi_L")].To = 0.f; return false; }
	Say(TEXT("KapiAc"), 0.8f, 1.f, Kit.Door); Say(TEXT("Dur"), 0.8f, 1.f, Kit.Engine); bHandPull = true; Move[TEXT("ElFreni")].To = 1.f; Move[TEXT("Anahtar")].To = 0.f; bKey = true; bFoot = false; Signal = 0; WipeSpeed = 0; ComeIn = 0.9f; Coming.Reset();      // inince kapı kendi kapanır
	return true;
}

FString AA9MotorPool08::Report() const
{
	FString S = Super::Report() + FString::Printf(TEXT(" | parca %d kavrama %.2f elle %d istek %d far %d silecek %d sinyal %d elfren %d anahtar %d"), Part.Num(), SeenClutch.load(), bManual ? 1 : 0, WantGear, Head, WipeSpeed, Signal, bHandPull ? 1 : 0, bKey ? 1 : 0);
	for (const auto& It : Move) { if (It.Value.At > 0.01f) { S += FString::Printf(TEXT(" %s=%.2f"), *It.Key.ToString(), It.Value.At); } }
	return S;
}

void AA9MotorPool08::TryOut(const TArray<FString>& A, UWorld* W, const TCHAR* Tag)
{
	if (!W || !A.Num()) { return; }
	for (TActorIterator<AA9MotorPool08> It(W); It; ++It)
	{
		if (It->KitTag() != Tag) { continue; }
		if (A[0] == TEXT("zemin"))      // her tekerin altında ne var: yüzeyin adı ve yüksekliği, tekerin altı
		{
			for (UStaticMeshComponent* C : It->Tyre)
			{
				const FVector At = C->GetComponentLocation(); FHitResult Hit; FCollisionQueryParams Q(NAME_None, true, *It);
				W->LineTraceSingleByChannel(Hit, At + FVector(0, 0, 30), At - FVector(0, 0, 200), ECC_Visibility, Q);
				FString Under; { FCollisionQueryParams Q2 = Q; FHitResult H2 = Hit; for (int32 k = 0; k < 3 && H2.GetComponent(); ++k) { Q2.AddIgnoredComponent(H2.GetComponent()); H2 = FHitResult(); if (W->LineTraceSingleByChannel(H2, At + FVector(0, 0, 30), At - FVector(0, 0, 200), ECC_Visibility, Q2)) { Under += FString::Printf(TEXT(" altta %.1f %s gorunur %d"), H2.ImpactPoint.Z, *GetNameSafe(H2.GetComponent()), H2.GetComponent()->IsVisible() ? 1 : 0); } } }
				UE_LOG(LogA9Mp08, Display, TEXT("[A9] ZEMIN%s gorunur %d | %s teker alti %.1f yuzey %.1f cm: %s / %s"), *Under, Hit.GetComponent() && Hit.GetComponent()->IsVisible() ? 1 : 0, Tag, At.Z - It->Kit.TyreR, Hit.ImpactPoint.Z, *GetNameSafe(Hit.GetComponent()), Hit.GetComponent() && Cast<UStaticMeshComponent>(Hit.GetComponent()) ? *GetNameSafe(Cast<UStaticMeshComponent>(Hit.GetComponent())->GetStaticMesh()) : TEXT("-"));
			}
			return;
		}
		if (A[0] == TEXT("durum")) { UE_LOG(LogA9Mp08, Display, TEXT("[A9] %s"), *It->Report()); UE_LOG(LogA9Mp08, Display, TEXT("[A9] %s"), *It->RoadNote(false)); }
		else if (A[0] == TEXT("yolsus")) { UE_LOG(LogA9Mp08, Display, TEXT("[A9] %s"), *It->RoadNote(true)); }
		else if (A[0] == TEXT("bak") && A.Num() > 6)      // oyuncuyu aracın yanına, gözü verilen yere koyar (araç ekseni, cm)
		{
			// Deneme kamerası: oyuncu yerinden oynamaz, yalnız bakış aracın eksenindeki noktaya geçer; "bak son" oyuncuya döner.
			APlayerController* PC = W->GetFirstPlayerController(); if (!PC) { return; }
			static TWeakObjectPtr<ACameraActor> Eye; if (!Eye.IsValid()) { Eye = W->SpawnActor<ACameraActor>(); if (Eye.IsValid()) { Eye->GetCameraComponent()->SetConstraintAspectRatio(false); } } if (!Eye.IsValid()) { return; }
			const FTransform T = It->Skin->GetComponentTransform(); const FVector E = T.TransformPosition(FVector(FCString::Atod(*A[1]), FCString::Atod(*A[2]), FCString::Atod(*A[3]))), H = T.TransformPosition(FVector(FCString::Atod(*A[4]), FCString::Atod(*A[5]), FCString::Atod(*A[6])));
			Eye->SetActorLocationAndRotation(E, (H - E).Rotation()); Eye->GetCameraComponent()->SetFieldOfView(A.Num() > 7 ? FCString::Atof(*A[7]) : 70.f); PC->SetViewTargetWithBlend(Eye.Get(), 0.f);
		}
		else if (A[0] == TEXT("bak")) { if (APlayerController* PC = W->GetFirstPlayerController()) { PC->SetViewTargetWithBlend(PC->GetPawn(), 0.f); } }
		else if (A[0] == TEXT("koy") && A.Num() > 3)      // deneme yeri: x y yön (m, derece); yer ışınla bulunur
		{
			const FVector At(FCString::Atod(*A[1]) * 100., FCString::Atod(*A[2]) * 100., 0.); FHitResult Hit; FCollisionQueryParams Q(NAME_None, false, *It);
			if (W->LineTraceSingleByChannel(Hit, At + FVector(0, 0, 350), At - FVector(0, 0, 1500), ECC_Visibility, Q)) { It->SetActorLocationAndRotation(Hit.ImpactPoint + FVector(0, 0, 120), FRotator(0., FCString::Atod(*A[3]), 0.), false, nullptr, ETeleportType::ResetPhysics); }
		}
		else if (!It->Work(A[0])) { UE_LOG(LogA9Mp08, Warning, TEXT("[A9] MP08 boyle parca yok: %s"), *A[0]); }
		return;
	}
	UE_LOG(LogA9Mp08, Warning, TEXT("[A9] %s haritada yok"), Tag);
}
static FAutoConsoleCommandWithWorldAndArgs GMp08(TEXT("a9.Mp08"), TEXT("Motor Pool 08 denemesi: a9.Mp08 <parca> | durum | koy x y yon | bak x y z hx hy hz [aci]"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W) { AA9MotorPool08::TryOut(A, W, TEXT("MP")); }));
static FAutoConsoleCommandWithWorldAndArgs GTractor(TEXT("a9.Cekici"), TEXT("Agir cekici denemesi: a9.Mp08 ile ayni soz dizimi"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W) { AA9MotorPool08::TryOut(A, W, TEXT("CK")); }));
