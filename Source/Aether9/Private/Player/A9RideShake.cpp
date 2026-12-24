// A9RideShake.cpp
//
// Dayanak: Saturn V'te en sert sarsıntı ses hızı ile en yüksek dinamik basınç arasındadır; birinci kademenin sonunda boyuna yaylanma yaklaşık 5 Hz'dir (Apollo 6'da belirgin).
// Titreşimde okuma güçlüğü: baş ve göz birlikte titrer, görüntü ağ tabakada kayar. Sırtüstü oturuşta 4 G bayıltmaz; bu yüzden olağan kalkışta bilinç kaybı YOKTUR.
// Sadeleştirme: genlikler ölçülmüş değil, seçilmiştir (Hypothesis). Frekanslar 15 Hz'in altında tutulur: 50 kare/sn'de daha hızlısı gürültüye döner.

#include "Player/A9RideShake.h"

#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInstanceDynamic.h"

float UA9RideShake::Lamps = 1.f;

namespace
{
	TAutoConsoleVariable<int32> CVarRide(TEXT("a9.Sarsinti"), 100, TEXT("Kalkış ve dönüşte görüntü sarsıntısı (%), 0 = kapalı."));
	TAutoConsoleVariable<int32> CVarEyes(TEXT("a9.GozBulanik"), 1, TEXT("Titreşimde bulanık görme: 0 kapalı, 1 açık. Bilinç kaybı her durumda çalışır."));
	FAutoConsoleCommandWithWorld CmdOut(TEXT("a9.Bayil"), TEXT("Test: savrulma ve bilinç kaybı."), FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
	{
		if (UA9RideShake* R = World ? UA9RideShake::Get(World->GetFirstPlayerController()) : nullptr) { R->Tumble(); }
	}));
	float Wave(float X) { return FMath::Clamp(FMath::PerlinNoise1D(X) * 2.f, -1.f, 1.f); }
}

UA9RideShake* UA9RideShake::Get(APlayerController* PC)
{
	APlayerCameraManager* M = PC ? PC->PlayerCameraManager : nullptr;
	if (!M) { return nullptr; }
	if (UCameraModifier* Old = M->FindCameraModifierByClass(StaticClass())) { return Cast<UA9RideShake>(Old); }
	return Cast<UA9RideShake>(M->AddNewCameraModifier(StaticClass()));
}

void UA9RideShake::Drive(float InRumble, float InBuffet, float InPogo, float InWhip, float InG)
{
	Rumble = FMath::Clamp(InRumble, 0.f, 1.f);
	Buffet = FMath::Clamp(InBuffet, 0.f, 1.2f);
	Pogo = FMath::Clamp(InPogo, 0.f, 1.f);
	Whip = FMath::Clamp(InWhip, 0.f, 1.f);
	Load = FMath::Clamp(InG, 0.f, 12.f);
	Idle = 0.f;
}

void UA9RideShake::Strain(float G, float Dt)
{
	if (OutFor > 0.f) { return; }
	Tired = FMath::Clamp(Tired + (G > 9.f ? (G - 9.f) / 22.f : -0.10f) * Dt, 0.f, 1.f);
	if (Tired >= 1.f) { OutFor = 6.f; UE_LOG(LogTemp, Display, TEXT("[A9] BILINC: kayip, %.1f G"), G); }
}

float UA9RideShake::GetAwake() const { return 1.f - Dark; }

bool UA9RideShake::ModifyCamera(float DeltaTime, FMinimalViewInfo& POV)
{
	const float Dt = FMath::Min(DeltaTime, 0.05f);
	T += Dt;
	// Süren kalmazsa (görev bitti, menü) kendiliğinden durulur.
	Idle += Dt;
	if (Idle > 0.3f) { Rumble = Buffet = Pogo = Whip = 0.f; Load = FMath::FInterpTo(Load, 1.f, Dt, 2.f); }
	auto Ease = [Dt](float& Now, float Want) { Now = FMath::FInterpTo(Now, Want, Dt, Want > Now ? 2.6f : 1.8f); };
	Ease(SeenRumble, Rumble); Ease(SeenBuffet, Buffet); Ease(SeenPogo, Pogo); Ease(SeenWhip, Whip);

	// Baş: koltuğa bastıran G'ye bağlı yay. İtki kesilince öne savrulur, geri gelince sırta çarpar.
	const float Rest = -0.55f * FMath::Clamp(Load - 1.f, -1.f, 8.f);
	HeadV += ((Rest - Head) * 78.f - HeadV * 6.2f) * Dt;
	Head = FMath::Clamp(Head + HeadV * Dt, -7.f, 5.f);

	const float K = FMath::Clamp(CVarRide.GetValueOnGameThread(), 0, 100) * 0.01f;
	const float R = SeenRumble, B = SeenBuffet, P = SeenPogo, W = SeenWhip, Beat = FMath::Sin(T * UE_TWO_PI * 5.3f);
	if (Spin > 0.f) { Spin = FMath::Max(Spin - Dt / 7.f, 0.f); if (Spin < 0.62f && OutFor <= 0.f && Tired < 1.f) { Tired = 1.f; OutFor = 6.f; } }
	const FVector Shift(Head + P * 1.35f * Beat,
		B * 1.7f * Wave(T * 6.7f) + R * 0.34f * Wave(T * 12.6f + 9.f) + W * 1.9f * FMath::Sin(T * UE_TWO_PI * 1.1f) * (0.6f + 0.4f * Wave(T * 0.9f)),
		B * 2.1f * Wave(T * 7.9f + 31.f) + R * 0.46f * Wave(T * 13.8f + 5.f) + P * 0.35f * Beat);
	const FRotator Turn(B * 1.25f * Wave(T * 6.1f + 60.f) + R * 0.26f * Wave(T * 13.1f + 77.f) + P * 0.38f * Beat,
		B * 0.80f * Wave(T * 5.2f + 12.f) + W * 0.55f * Wave(T * 1.7f + 3.f) + R * 0.14f * Wave(T * 11.7f),
		B * 1.60f * Wave(T * 3.9f + 44.f) + W * 1.10f * Wave(T * 1.3f + 21.f) + Spin * 26.f * FMath::Sin(T * 2.3f));
	const FQuat Q = POV.Rotation.Quaternion();
	POV.Location += Q.RotateVector(Shift * K);
	POV.Rotation = (Q * (Turn * K).Quaternion()).Rotator();

	// Lambalar: seyrek, düzensiz kararmalar (saniyede en çok üç; ışığa duyarlılık sınırı).
	const float Loose = FMath::Clamp(B * 0.95f + P * 0.55f + R * 0.25f - 0.25f, 0.f, 1.f);
	DipIn -= Dt;
	if (DipIn <= 0.f) { DipIn = FMath::FRandRange(0.36f, 1.9f); if (FMath::FRand() < Loose) { Dip = FMath::FRandRange(0.4f, 1.f) * FMath::Min(Loose * 1.4f, 1.f); } }
	Dip = FMath::Max(Dip - Dt * 7.f, 0.f);
	Lamps = 1.f - 0.62f * FMath::Min(Dip, 1.f);

	// Bilinç: tünel, sonra karanlık; dönüş yavaştır.
	if (OutFor > 0.f) { OutFor -= Dt; if (OutFor <= 0.f) { Tired = 0.55f; UE_LOG(LogTemp, Display, TEXT("[A9] BILINC: geri geldi")); } }
	Dark = FMath::FInterpConstantTo(Dark, OutFor > 0.f ? 1.f : FMath::Max(FMath::SmoothStep(0.25f, 1.f, Tired) * 0.85f, Spin > 0.f ? (1.f - Spin) * 1.6f : 0.f), Dt, OutFor > 0.f ? 0.9f : 0.30f);
	Dark = FMath::Min(Dark, 1.f);

	const float Blur = (CVarEyes.GetValueOnGameThread() > 0 ? FMath::Clamp(B * 0.85f + P * 0.55f + R * 0.16f - 0.08f, 0.f, 1.f) * (0.62f + 0.38f * Wave(T * 1.6f)) : 0.f) * K;
	if (Blur > 0.01f || Dark > 0.005f)
	{
		if (!EyeMID && !bLooked)
		{
			bLooked = true;
			if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Expedition/Materials/M_EX_Goz.M_EX_Goz"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { EyeMID = UMaterialInstanceDynamic::Create(M, this); }
			else { UE_LOG(LogTemp, Warning, TEXT("[A9] M_EX_Goz yok: bulanık görme kapalı")); }
		}
		if (EyeMID && CameraOwner)
		{
			EyeMID->SetScalarParameterValue(TEXT("Bulan"), FMath::Max(Blur, Dark * 0.8f));
			EyeMID->SetScalarParameterValue(TEXT("Kara"), Dark);
			EyeMID->SetScalarParameterValue(TEXT("Yon"), 0.5f + 0.5f * Wave(T * 2.7f));
			FPostProcessSettings PP;
			PP.AddBlendable(EyeMID, 1.f);
			CameraOwner->AddCachedPPBlend(PP, 1.f);
		}
	}
	return false;
}
