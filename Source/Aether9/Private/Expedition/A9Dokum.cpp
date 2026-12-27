// A9Dokum.cpp : eski dünyanın yerleşim dökümü (yeni açık dünya haritasına taşınma, sahibin onayı 27 Aralık 2026 14:06).
// a9.Dokum ad  ->  Saved/Dokum/<ad>.csv : o anda sahnede duran her model, tünel ekseninde (cm) yeri, dönüşü, ölçeği, malzemesi ve malzemeye verilen sayılar; ışıklar da. Yalnız okur.

#include "CoreMinimal.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "UObject/UObjectIterator.h"

#if !UE_BUILD_SHIPPING
DEFINE_LOG_CATEGORY_STATIC(LogA9Dokum, Log, All);

namespace
{
	void DumpWorld(const TArray<FString>& Args, UWorld* World)
	{
		const UStaticMeshComponent* Axis = nullptr;
		for (TObjectIterator<UStaticMeshComponent> It; It && !Axis; ++It) { if (It->GetWorld() == World && It->IsRegistered() && It->GetStaticMesh() && It->GetStaticMesh()->GetName() == TEXT("SM_TN_Tunel")) { Axis = *It; } }
		if (!Axis) { UE_LOG(LogA9Dokum, Error, TEXT("[A9] DOKUM: tünel yok")); return; }
		const FTransform Base = Axis->GetComponentTransform();
		TArray<FString> Out;
		auto Line = [&Out, &Base](const TCHAR* Kind, const FString& Asset, const FTransform& At, const FString& More)
		{
			const FTransform T = At.GetRelativeTransform(Base);
			const FVector P = T.GetLocation(), S = T.GetScale3D(); const FQuat Q = T.GetRotation();
			Out.Add(FString::Printf(TEXT("%s;%s;%.2f;%.2f;%.2f;%.6f;%.6f;%.6f;%.6f;%.4f;%.4f;%.4f;%s"), Kind, *Asset, P.X, P.Y, P.Z, Q.X, Q.Y, Q.Z, Q.W, S.X, S.Y, S.Z, *More));
		};
		for (TObjectIterator<UStaticMeshComponent> It; It; ++It)
		{
			const UStaticMeshComponent* C = *It;
			if (C->GetWorld() != World || !C->IsRegistered() || !C->GetStaticMesh()) { continue; }
			FString Mats, Data;
			for (int32 i = 0; i < C->GetNumMaterials(); ++i) { const UMaterialInterface* M = C->GetMaterial(i); Mats += (i ? TEXT(",") : TEXT("")) + (M ? M->GetPathName() : FString(TEXT("-"))); }
			for (const float V : C->GetCustomPrimitiveData().Data) { Data += (Data.IsEmpty() ? TEXT("") : TEXT(",")) + FString::SanitizeFloat(V); }
			const FString More = FString::Printf(TEXT("%d;%d;%s;%s;%s"), C->IsVisible() && !C->bHiddenInGame ? 1 : 0, C->CastShadow ? 1 : 0, C->GetOwner() ? *C->GetOwner()->GetClass()->GetName() : TEXT("-"), *Mats, *Data);
			const FString Asset = C->GetStaticMesh()->GetPathName();
			if (const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C))
			{
				for (int32 i = 0; i < Many->GetInstanceCount(); ++i) { FTransform T; if (Many->GetInstanceTransform(i, T, true)) { Line(TEXT("I"), Asset, T, More); } }
			}
			else { Line(TEXT("M"), Asset, C->GetComponentTransform(), More); }
		}
		for (TObjectIterator<ULocalLightComponent> It; It; ++It)
		{
			const ULocalLightComponent* L = *It;
			if (L->GetWorld() != World || !L->IsRegistered()) { continue; }
			const USpotLightComponent* Spot = Cast<USpotLightComponent>(L);
			const FLinearColor K = L->GetLightColor();
			Line(TEXT("L"), L->GetClass()->GetName(), L->GetComponentTransform(), FString::Printf(TEXT("%d;%.1f;%.3f,%.3f,%.3f;%.0f;%.1f"), L->IsVisible() ? 1 : 0, L->Intensity, K.R, K.G, K.B, L->AttenuationRadius, Spot ? Spot->OuterConeAngle : 0.f));
		}
		const FString File = FPaths::ProjectSavedDir() / TEXT("Dokum") / (Args.Num() ? Args[0] : FString(TEXT("dokum"))) + TEXT(".csv");
		const bool bDone = FFileHelper::SaveStringArrayToFile(Out, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		UE_LOG(LogA9Dokum, Display, TEXT("[A9] DOKUM %s: %d satir %s"), *File, Out.Num(), bDone ? TEXT("yazildi") : TEXT("YAZILAMADI"));
	}
	FAutoConsoleCommandWithWorldAndArgs GDumpCmd(TEXT("a9.Dokum"), TEXT("Sahnedeki her modeli tünel ekseninde Saved/Dokum/<ad>.csv dosyasına yazar."), FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&DumpWorld));
}
#endif
