// A9BaseScreens.cpp
// Yaşam modülünün monitörleri (sahibin tasarımı, Tools/a9_alet11_mesh.py). Hiçbiri süs görüntü oynatmaz:
// üçlü banka: Meridian'ın yörüngesi, telsizin gücü, kenetlenme nişanı; tavan radarı: üssün araçları ve insanlar; küçük monitör: hava kilidinin kamerası.

#include "Moonbase/A9BaseSite.h"

#include "Components/SceneCaptureComponent2D.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureRenderTarget2D.h"
#include "EngineUtils.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "HAL/IConsoleManager.h"
#include "Living/A9LunarMemory.h"
#include "Living/A9LunarRover.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Moonbase/A9CrewMember.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Screens, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarCamera(TEXT("a9.KapiKamerasi"), 1, TEXT("Hava kilidi kamerası: 0 = kapalı, 1 = yaşam modülündeyken saniyede bir kare."));
	constexpr double RadarRange = 9000.0;          // cm
	constexpr float CameraEvery = 1.f;
	/** Ay yörüngesi, 100 km: 2 pi sqrt(a^3 / mu), a = 1837,4 km, mu = 4902,8 km^3/s^2. */
	constexpr double OrbitHours = 1.963;
}

void AA9BaseSite::TickScreens(float Dt)
{
	constexpr int32 H = static_cast<int32>(EA9Building::Habitat);
	const FA9BaseRecord& B = Rec();
	if (B.Buildings[H].Unpacked < 1.f || !Who.IsValid()) { return; }
	const FTransform Home = Place(H);
	const FTransform Bank = FTransform(FRotator(0.0, 38.2, 0.0), FVector(318.0, 250.0, 115.0)) * Home;
	const FTransform Hang = FTransform(FRotator(0.0, -38.0, 0.0), FVector(236.0, -186.0, 362.0)) * Home;
	const FTransform Desk = FTransform(FRotator(0.0, -90.0, 0.0), FVector(44.0, -388.0, 125.0)) * Home;
	if (Glass.Num() == 0)
	{
		auto Own = [this](const TCHAR* N) { return FaultPart(*FString::Printf(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_%s.SM_AL_%s"), N, N)); };
		Own(TEXT("Uclu"))->SetWorldTransform(Bank);
		Own(TEXT("Radar"))->SetWorldTransform(Hang);
		Own(TEXT("Kamera"))->SetWorldTransform(Desk);
		struct FTube { const FTransform* On; FVector At; FVector2D Size; int32 Mode; FLinearColor Tint; };
		// Yerler Tools/a9_alet11_doku.py'deki cam kutularıyla aynıdır (yüzün pikseli -> cm).
		const FTube Tubes[5] = {
			{ &Bank, FVector(-10.15, -33.6, 25.75), FVector2D(22.4, 20.1), 0, FLinearColor(1.f, 0.58f, 0.18f) },
			{ &Bank, FVector(-10.15, -3.0, 26.0), FVector2D(24.4, 20.8), 1, FLinearColor(0.30f, 1.f, 0.48f) },
			{ &Bank, FVector(-10.15, 31.2, 26.15), FVector2D(27.2, 21.1), 2, FLinearColor(0.86f, 0.92f, 0.78f) },
			{ &Hang, FVector(-13.2, -5.89, -75.15), FVector2D(23.0, 23.0), 3, FLinearColor(1.f, 0.66f, 0.28f) },
			{ &Desk, FVector(-19.15, -0.49, 22.7), FVector2D(31.1, 24.7), 4, FLinearColor::White } };
		for (const FTube& T : Tubes)
		{
			UStaticMeshComponent* C = Own(TEXT("Cam"));
			C->SetWorldTransform(FTransform(FRotator::ZeroRotator, T.At, FVector(T.Mode == 3 ? 6.0 : 14.0, T.Size.X, T.Size.Y)) * *T.On);
			C->SetCastShadow(false);
			UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(0);
			Glass.Add(D);
			if (!D) { continue; }
			D->SetScalarParameterValue(TEXT("Tip"), static_cast<float>(T.Mode));
			D->SetScalarParameterValue(TEXT("En"), static_cast<float>(T.Size.X / T.Size.Y));
			D->SetVectorParameterValue(TEXT("Renk"), T.Tint);
			// 100 km yukarıdaki yörünge, Ay'ın yarıçapıyla ölçekli.
			if (T.Mode == 0) { D->SetVectorParameterValue(TEXT("Yol"), FLinearColor(0.55f, 0.55f * 1837.4f / 1737.4f, 0.f)); }
			if (T.Mode == 2) { D->SetVectorParameterValue(TEXT("Yol"), FLinearColor(0.f, 0.f, 0.f)); }
		}
		UE_LOG(LogA9Screens, Display, TEXT("[A9] Yaşam modülünün monitörleri kuruldu"));
	}
	const FVector Me = Who->GetActorLocation();
	const bool bPower = A9Base::PowerMade(B) > 0.f || B.BatteryKwh > 1.f, bNear = FVector::Dist2D(Me, Home.GetLocation()) < 900.0 || ViewHold > 0.f;
	TubeHeat = FMath::FInterpTo(TubeHeat, bPower ? 1.f : 0.f, Dt, 1.2f);
	if (!bNear) { return; }
	for (UMaterialInstanceDynamic* D : Glass) { if (D) { D->SetScalarParameterValue(TEXT("Acik"), TubeHeat); } }
	if (Glass[0]) { Glass[0]->SetScalarParameterValue(TEXT("Nu"), static_cast<float>(FMath::Frac(B.Hours / OrbitHours) * UE_DOUBLE_TWO_PI)); }
	const bool bRadio = A9Base::Running(B, EA9Building::Comms) && !B.Buildings[static_cast<int32>(EA9Building::Comms)].Fault;
	if (Glass[1]) { Glass[1]->SetScalarParameterValue(TEXT("Ses"), bRadio ? 0.85f : 0.07f); }
	if (UMaterialInstanceDynamic* D = Glass[3])
	{
		// Yankılar: oyuncu, araba, iniş aracı, robotlar, mürettebat. Yukarısı yapının kapısının yönü.
		TArray<TPair<FVector, float>> Echo;
		Echo.Emplace(Me, 0.8f);
		for (TActorIterator<AA9LunarRover> It(GetWorld()); It && Echo.Num() < 2; ++It) { Echo.Emplace(It->GetActorLocation(), 1.1f); }
		Echo.Emplace(Lander, 1.3f);
		if (bBots) { Echo.Emplace(Printer.P, 1.f); Echo.Emplace(Digger.P, 1.f); Echo.Emplace(Carrier.P, 0.9f); }
		for (int32 k = 0; k < 3 && Echo.Num() < 8; ++k) { if (Crew[k].Man) { Echo.Emplace(Crew[k].Man->GetActorLocation(), 0.6f); } }
		for (int32 k = 0; k < 8; ++k)
		{
			FLinearColor V(0.f, 0.f, 0.f);
			if (Echo.IsValidIndex(k))
			{
				const FVector L = Home.InverseTransformPosition(Echo[k].Key) / RadarRange;
				if (L.Size2D() < 0.98) { V = FLinearColor(static_cast<float>(L.Y), static_cast<float>(L.X), Echo[k].Value); }
			}
			D->SetVectorParameterValue(FName(*FString::Printf(TEXT("N%d"), k)), V);
		}
	}
	// Kapı kamerası: küçük ve seyrek; yalnız içerideyken çalışır.
	if (CVarCamera.GetValueOnGameThread() == 0) { return; }
	if (!DoorEye)
	{
		DoorView = NewObject<UTextureRenderTarget2D>(this);
		DoorView->bAutoGenerateMips = true;      // en küçük kat ortalama ışıktır: monitör pozlamayı ondan yapar
		DoorView->InitCustomFormat(192, 144, PF_FloatRGBA, true);
		DoorView->UpdateResourceImmediate(true);
		DoorEye = NewObject<USceneCaptureComponent2D>(this);
		DoorEye->SetupAttachment(Root);
		DoorEye->bCaptureEveryFrame = false;
		DoorEye->bCaptureOnMovement = false;
		DoorEye->CaptureSource = ESceneCaptureSource::SCS_SceneColorHDRNoAlpha;
		DoorEye->FOVAngle = 92.f;
		DoorEye->TextureTarget = DoorView;
		DoorEye->ShowFlags.SetMotionBlur(false);
		DoorEye->ShowFlags.SetBloom(false);
		DoorEye->ShowFlags.SetAmbientOcclusion(false);
		DoorEye->ShowFlags.SetScreenSpaceReflections(false);
		DoorEye->ShowFlags.SetLensFlares(false);
		DoorEye->ShowFlags.SetTemporalAA(false);
		DoorEye->ShowFlags.SetVolumetricFog(false);
		DoorEye->RegisterComponent();
		const double D = A9Base::Buildings()[H].DoorM * 100.0;
		const FVector From = Home.TransformPosition(FVector(D + 150.0, -150.0, 268.0));
		DoorEye->SetWorldLocationAndRotation(From, (Home.TransformPosition(FVector(D + 20.0, 20.0, 110.0)) - From).Rotation());
		if (Glass[4]) { Glass[4]->SetTextureParameterValue(TEXT("Goruntu"), DoorView); }
	}
	if ((DoorWait -= Dt) <= 0.f) { DoorWait = CameraEvery; DoorEye->CaptureSceneDeferred(); }
}
