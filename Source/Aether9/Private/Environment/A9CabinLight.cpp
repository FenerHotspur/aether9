// A9CabinLight.cpp

#include "Environment/A9CabinLight.h"

#include "Async/Async.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/LightComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Player/A9RideShake.h"
#include "Environment/A9CabinSubsystem.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Math/Float16.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9CabinLight, Log, All);

namespace
{
	TAutoConsoleVariable<float> CVarCabinLight(TEXT("a9.KokpitIsik"), 1.f, TEXT("Kokpitte önceden hesaplanmış seken ışık: 0 = yok, 1 = fiziksel, 2 = iki kat."));

	TAutoConsoleVariable<float> CVarFill(TEXT("a9.KokpitDolgu"), 0.40f, TEXT("Seken ışık açıkken haritanın sabit dolgu ışıklarının payı: 1 = eski düz aydınlık."));

	TAutoConsoleVariable<int32> CVarFold(TEXT("a9.KokpitDolguGom"), 1, TEXT("Kokpitin yerel dolgu ışıkları: 1 = ışık haritasında, 0 = ayrı ışık geçişleri."));

	/** Yönün sekizyüzlü haritadaki yeri, 0..1 (Tools/isik/gi.c ile aynı). */
	FVector2f Octa(const FVector3f& D)
	{
		const float S = FMath::Abs(D.X) + FMath::Abs(D.Y) + FMath::Abs(D.Z);
		float A = D.X / S, B = D.Y / S;
		if (D.Z < 0.f) { const float C = (1.f - FMath::Abs(B)) * (A >= 0.f ? 1.f : -1.f), E = (1.f - FMath::Abs(A)) * (B >= 0.f ? 1.f : -1.f); A = C; B = E; }
		return FVector2f(A * 0.5f + 0.5f, B * 0.5f + 0.5f);
	}
	/** Hücrenin yönü ve katı açısı. */
	FVector3f OctaCell(int32 U, int32 V, int32 N, float& Solid)
	{
		const float A = (U + 0.5f) / N * 2.f - 1.f, B = (V + 0.5f) / N * 2.f - 1.f, Z = 1.f - FMath::Abs(A) - FMath::Abs(B);
		const FVector3f D(Z < 0.f ? (1.f - FMath::Abs(B)) * FMath::Sign(A) : A, Z < 0.f ? (1.f - FMath::Abs(A)) * FMath::Sign(B) : B, Z);
		const float L = D.Size();
		Solid = FMath::Square(2.f / N) / (L * L * L);
		return D / L;
	}
}

bool UA9CabinLight::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}
TStatId UA9CabinLight::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9CabinLight, STATGROUP_Tickables); }

void UA9CabinLight::Deinitialize()
{
	if (Job.IsValid()) { Job.Wait(); }
	Super::Deinitialize();
}

bool UA9CabinLight::Build()
{
	bFailed = true;
	TArray<uint8> Raw;
	UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/_Project/Cockpit/Isik/M_A9_KokpitIsik.M_A9_KokpitIsik"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Mat || !FFileHelper::LoadFileToArray(Raw, *(FPaths::ProjectContentDir() / TEXT("Data/A9_KokpitIsik.bin")), FILEREAD_Silent) || Raw.Num() < 44 || FMemory::Memcmp(Raw.GetData(), "A9GI", 4) != 0)
	{
		UE_LOG(LogA9CabinLight, Warning, TEXT("[A9] Kokpit seken ışığı yok: malzeme=%d veri=%d bayt"), Mat ? 1 : 0, Raw.Num());
		return false;
	}
	TSharedRef<FTable, ESPMode::ThreadSafe> T = MakeShared<FTable, ESPMode::ThreadSafe>();
	int32 Head[4];
	FMemory::Memcpy(Head, Raw.GetData() + 4, 16);
	T->X = Head[0]; T->Y = Head[1]; T->Z = Head[2]; T->Dirs = Head[3];
	FMemory::Memcpy(&T->Low, Raw.GetData() + 20, 12);
	FMemory::Memcpy(&T->High, Raw.GetData() + 32, 12);
	const int64 Count = int64(T->X) * T->Y * T->Z * T->Dirs * T->Dirs * 4 * 2;
	if (T->X != 18 || T->Y != 18 || T->Z != 14 || T->Dirs < 4 || T->Dirs > 32 || Raw.Num() != 44 + Count * 2) { UE_LOG(LogA9CabinLight, Warning, TEXT("[A9] Kokpit ışık verisi bozuk")); return false; }
	// Dosyada nokta nokta durur; oyunda yön yön okunur. Yönü başa al: harmanlama ardışık bellekten geçer.
	T->Data.SetNumUninitialized(static_cast<int32>(Count));
	const FFloat16* In = reinterpret_cast<const FFloat16*>(Raw.GetData() + 44);
	const int32 Cells = T->Dirs * T->Dirs, Points = T->X * T->Y * T->Z;
	for (int32 s = 0; s < 2; ++s) { for (int32 k = 0; k < Points; ++k) { for (int32 q = 0; q < Cells; ++q) { FMemory::Memcpy(&T->Data[((int64(s) * Cells + q) * Points + k) * 4], In + ((int64(s) * Points + k) * Cells + q) * 4, 8); } } }
	Table = T;
	Now.SetNumZeroed(T->X * T->Y * T->Z);
	Goal = Now;
	Texture = UTexture2D::CreateTransient(T->X * T->Z, T->Y, PF_FloatRGBA, TEXT("T_A9_KokpitIsinim"));
	Texture->SRGB = false;
	Texture->Filter = TF_Bilinear;
	Texture->AddressX = TA_Clamp;
	Texture->AddressY = TA_Clamp;
	Texture->NeverStream = true;
	Texture->UpdateResource();
	MID = UMaterialInstanceDynamic::Create(Mat, this);
	MID->SetTextureParameterValue(TEXT("Isinim"), Texture);
	MID->SetVectorParameterValue(TEXT("Alt"), FLinearColor(T->Low.X, T->Low.Y, T->Low.Z));
	MID->SetVectorParameterValue(TEXT("Ust"), FLinearColor(T->High.X, T->High.Y, T->High.Z));
	FActorSpawnParameters SP;
	SP.ObjectFlags |= RF_Transient;
	Volume = GetWorld()->SpawnActor<APostProcessVolume>(APostProcessVolume::StaticClass(), FTransform::Identity, SP);
	if (!Volume) { return false; }
	Volume->bUnbound = true;
	Volume->BlendWeight = 1.f;
	Volume->bEnabled = false;
	Volume->Settings.AddBlendable(MID, 1.f);
	bFailed = false;
	UE_LOG(LogA9CabinLight, Display, TEXT("[A9] Kokpit seken ışığı hazır: %d nokta, %d yön, %.1f MB"), Now.Num(), T->Dirs * T->Dirs, Raw.Num() / 1048576.0);
	return true;
}

void UA9CabinLight::Fill(float Scale)
{
	if (Fills.Num() == 0)
	{
		for (TActorIterator<AActor> It(GetWorld()); It; ++It)
		{
			ULightComponent* L = nullptr;
			if (const ADirectionalLight* D = Cast<ADirectionalLight>(*It)) { L = D->GetLightComponent(); if (L && L->Intensity > 5000.f) { L = nullptr; } }      // güneş değil, zayıf dolgu
			else if (It->ActorHasTag(TEXT("A9_Demo_Isik"))) { L = It->FindComponentByClass<UPointLightComponent>(); }
			if (L && L->Mobility != EComponentMobility::Static && L->Intensity > 0.f) { Fills.Emplace(L, L->Intensity); }
		}
		UE_LOG(LogA9CabinLight, Display, TEXT("[A9] Kokpit dolgu ışığı: %d"), Fills.Num());
		if (Fills.Num() == 0) { Fills.Emplace(nullptr, 0.f); }
	}
	if (FMath::IsNearlyEqual(Scale, FillNow, 0.001f)) { return; }
	for (TPair<TWeakObjectPtr<ULightComponent>, float>& L : Fills)
	{
		if (!L.Key.IsValid()) { continue; }
		// Başka bir sistem değiştirdiyse onun değeri esas alınır.
		if (!FMath::IsNearlyEqual(L.Key->Intensity, L.Value * FillNow, FMath::Max(0.5f, L.Value * 0.01f))) { L.Value = L.Key->Intensity / FMath::Max(FillNow, 0.05f); }
		L.Key->SetIntensity(L.Value * Scale);
	}
	FillNow = Scale;
}

void UA9CabinLight::FoldFills(bool bFold, const FTransform& Frame)
{
	if (bFold != bFolded)
	{
		if (bFold)
		{
			Folded.Reset();
			for (const TPair<TWeakObjectPtr<ULightComponent>, float>& L : Fills)
			{
				UPointLightComponent* P = Cast<UPointLightComponent>(L.Key.Get());
				if (P && P->IsVisible() && P->Mobility == EComponentMobility::Movable && !P->CastShadows) { Folded.Add(P); }
			}
			UE_LOG(LogA9CabinLight, Display, TEXT("[A9] Haritaya yazılan dolgu ışığı: %d"), Folded.Num());
		}
		for (const TWeakObjectPtr<UPointLightComponent>& P : Folded) { if (P.IsValid()) { P->SetVisibility(!bFold); } }
		bFolded = bFold;
		FoldSum = -1.f;
		bStill = false;
		if (!bFold) { FillTerm.Reset(); }
	}
	if (!bFold || Folded.Num() == 0) { return; }
	// Işıkların şiddeti (güç kesilmesi, ayar) değişince yeniden yazılır; yerleri kokpitte sabittir.
	float Sum = 0.f;
	for (int32 i = 0; i < Folded.Num(); ++i) { if (Folded[i].IsValid()) { Sum += Folded[i]->Intensity * (1.f + 0.37f * i); } }
	if (FMath::IsNearlyEqual(Sum, FoldSum, FMath::Max(0.05f, Sum * 0.004f))) { return; }
	FoldSum = Sum;
	bStill = false;
	const int32 X = Table->X, Y = Table->Y, Z = Table->Z;
	FillTerm.Init(FVector4f(0.f, 0.f, 0.f, 0.f), X * Y * Z);
	for (const TWeakObjectPtr<UPointLightComponent>& P : Folded)
	{
		if (!P.IsValid()) { continue; }
		// ComputeLightBrightness ters kare ışıkta kandela x cm karesi verir: uzaklığın karesine bölününce lüks olur.
		const FVector3f At(Frame.InverseTransformPosition(P->GetComponentLocation()));
		const float Power = P->ComputeLightBrightness(), Reach = P->AttenuationRadius;
		for (int32 k = 0; k < Z; ++k) { for (int32 j = 0; j < Y; ++j) { for (int32 i = 0; i < X; ++i)
		{
			const FVector3f C = Table->Low + (Table->High - Table->Low) * FVector3f(i / (X - 1.f), j / (Y - 1.f), k / (Z - 1.f));
			const FVector3f D = At - C;
			const float R2 = D.SizeSquared(), Edge = FMath::Square(FMath::Max(0.f, 1.f - FMath::Square(R2 / (Reach * Reach))));
			// Izgara 11 cm: ışığın dibindeki tepe değer yumuşatılır.
			const float Lux = Power / FMath::Max(R2, 420.f) * Edge;
			const FVector3f V = D.GetSafeNormal() * Lux;
			FillTerm[(k * Y + j) * X + i] += FVector4f(Lux, V.X, V.Y, V.Z);      // toplam, sonra yön
		} } }
	}
}

void UA9CabinLight::Upload()
{
	const int32 X = Table->X, Y = Table->Y, Z = Table->Z, W = X * Z;
	FFloat16Color* Out = new FFloat16Color[W * Y];
	for (int32 k = 0; k < Z; ++k) { for (int32 j = 0; j < Y; ++j) { for (int32 i = 0; i < X; ++i)
	{
		const int32 Q = (k * Y + j) * X + i;
		const FVector4f V = FillTerm.IsValidIndex(Q) ? Now[Q] + FillTerm[Q] : Now[Q];      // yönlü üç bileşen + toplam
		Out[j * W + k * X + i] = FFloat16Color(FLinearColor(V.Y, V.Z, V.W, V.X));
	} } }
	FUpdateTextureRegion2D* Region = new FUpdateTextureRegion2D(0, 0, 0, 0, W, Y);
	Texture->UpdateTextureRegions(0, 1, Region, W * sizeof(FFloat16Color), sizeof(FFloat16Color), reinterpret_cast<uint8*>(Out),
		[](uint8* Data, const FUpdateTextureRegion2D* R) { delete[] reinterpret_cast<FFloat16Color*>(Data); delete R; });
}

void UA9CabinLight::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	const APlayerController* PC = GetWorld()->HasBegunPlay() ? GetWorld()->GetFirstPlayerController() : nullptr;
	const UA9CabinSubsystem* Cabin = GetWorld()->GetSubsystem<UA9CabinSubsystem>();
	if (bFailed || !PC || !PC->PlayerCameraManager || !Cabin || !Cabin->IsBuilt() || (!MID && !Build())) { return; }
	const FTransform F = Cabin->GetFrame();
	const float Gain = CVarCabinLight.GetValueOnGameThread();
	const FVector Eye = F.InverseTransformPosition(PC->PlayerCameraManager->GetCameraLocation());
	const bool bOn = Gain > 0.01f && FBox(FVector(Table->Low), FVector(Table->High)).ExpandBy(Volume->bEnabled ? 45.0 : 12.0).IsInside(Eye);      // sarsılan kamera sınırda açıp kapatmasın
	if (Volume->bEnabled != bOn) { Volume->bEnabled = bOn; bFirst = bFirst || bOn; }
	Fill(bOn ? FMath::Lerp(1.f, FMath::Clamp(CVarFill.GetValueOnGameThread(), 0.f, 1.f), FMath::Min(Gain, 1.f)) : 1.f);
	FoldFills(bOn && CVarFold.GetValueOnGameThread() > 0, F);
	if (!bOn) { return; }

	const FVector O = F.GetLocation(), Ax = F.GetUnitAxis(EAxis::X), Ay = F.GetUnitAxis(EAxis::Y), Az = F.GetUnitAxis(EAxis::Z);
	MID->SetVectorParameterValue(TEXT("Kok"), FLinearColor(static_cast<float>(O.X), static_cast<float>(O.Y), static_cast<float>(O.Z)));
	MID->SetVectorParameterValue(TEXT("Ax"), FLinearColor(static_cast<float>(Ax.X), static_cast<float>(Ax.Y), static_cast<float>(Ax.Z)));
	MID->SetVectorParameterValue(TEXT("Ay"), FLinearColor(static_cast<float>(Ay.X), static_cast<float>(Ay.Y), static_cast<float>(Ay.Z)));
	MID->SetVectorParameterValue(TEXT("Az"), FLinearColor(static_cast<float>(Az.X), static_cast<float>(Az.Y), static_cast<float>(Az.Z)));
	MID->SetScalarParameterValue(TEXT("Guc"), Gain * UA9RideShake::Lamps);

	if (Job.IsValid() && Job.IsReady())
	{
		Goal = Job.Consume();
		if (bFirst) { Now = Goal; bFirst = false; bStill = false; }
	}
	Wait -= DeltaTime;
	if (Wait <= 0.f && !Job.IsValid())
	{
		Wait = 0.10f;
		const FVector4f Key(FVector3f(F.InverseTransformVectorNoScale(Cabin->GetSunDirection())), Cabin->GetSunLux());
		const FVector3f KeyDown(F.InverseTransformVectorNoScale(FVector::DownVector));
		// Yön yarım dereceden az değiştiyse hesap aynı kalır.
		if (!bFirst && FVector3f(Key).Equals(FVector3f(LastKey), 0.006f) && FMath::IsNearlyEqual(Key.W, LastKey.W, 50.f) && KeyDown.Equals(LastDown, 0.006f)) { return Settle(DeltaTime); }
		LastKey = Key;
		LastDown = KeyDown;
		const FVector3f Sun(F.InverseTransformVectorNoScale(Cabin->GetSunDirection())), Down(F.InverseTransformVectorNoScale(FVector::DownVector));
		const float Lux = Cabin->GetSunLux();
		// Aşağıdaki yüzey: Lambert, yansıtma 0.12 (Ay'ın ortalaması). Güneş alçaldıkça söner.
		const float Ground = Lux * 0.12f / UE_PI * FMath::Max(0.f, static_cast<float>(Cabin->GetSunDirection().Z));
		Job = Async(EAsyncExecution::ThreadPool, [T = Table, Sun, Down, Lux, Ground]()
		{
			const int32 N = T->Dirs, Cells = N * N, Points = T->X * T->Y * T->Z;
			TArray<FVector4f> Out;
			Out.SetNumZeroed(Points);
			auto Add = [&](int32 Set, int32 Cell, float Weight)
			{
				if (Weight <= 0.f) { return; }
				const FFloat16* P = T->Data.GetData() + (int64(Set) * Cells + Cell) * Points * 4;
				for (int32 k = 0; k < Points; ++k, P += 4) { FVector4f& V = Out[k]; V.X += Weight * P[0].GetFloat(); V.Y += Weight * P[1].GetFloat(); V.Z += Weight * P[2].GetFloat(); V.W += Weight * P[3].GetFloat(); }
			};
			// Güneş: yalnız sekmeler, dört komşu yön arasında.
			const FVector2f UV = Octa(Sun);
			const float U = FMath::Clamp(UV.X * N - 0.5f, 0.f, N - 1.001f), V = FMath::Clamp(UV.Y * N - 0.5f, 0.f, N - 1.001f);
			const int32 A = FMath::FloorToInt(U), B = FMath::FloorToInt(V);
			const float Fu = U - A, Fv = V - B;
			for (int32 q = 0; q < 4; ++q) { const int32 X = FMath::Min(A + (q & 1), N - 1), Y = FMath::Min(B + (q >> 1), N - 1); Add(0, Y * N + X, Lux * (q & 1 ? Fu : 1.f - Fu) * (q >> 1 ? Fv : 1.f - Fv)); }
			// Yüzey: doğrudan ve seken, ufkun altındaki bütün yönler.
			if (Ground > 0.5f)
			{
				for (int32 j = 0; j < N; ++j) { for (int32 i = 0; i < N; ++i)
				{
					float Solid = 0.f;
					const FVector3f D = OctaCell(i, j, N, Solid);
					const float Below = FMath::Clamp((FVector3f::DotProduct(D, Down) - 0.02f) * 6.f, 0.f, 1.f);
					Add(0, j * N + i, Ground * Solid * Below);
					Add(1, j * N + i, Ground * Solid * Below);
				} }
			}
			return Out;
		});
	}
	Settle(DeltaTime);
}

void UA9CabinLight::Settle(float DeltaTime)
{
	const float Blend = 1.f - FMath::Exp(-9.f * DeltaTime);
	float Far = 0.f;
	for (int32 k = 0; k < Now.Num(); ++k) { const FVector4f D = Goal[k] - Now[k]; Far = FMath::Max(Far, FMath::Abs(D.X)); Now[k] += D * Blend; }
	if (Far > 0.5f || !bStill) { Upload(); }
	bStill = Far <= 0.5f;
}
