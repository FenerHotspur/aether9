// A9OldTown.cpp : eski şehir (sahibin kararı, 27 Aralık 2026 23:25-23:26: "Tüm vegetationu kaldır eski şehirden", "binalar, araçlar, tren yolları kalsın").
// 1) a9.EskiBitki 0: üssün, kasabanın ve ev yolunun bitkileri sahneye konmaz. Varlıklar silinmez; 1 yapılınca harita yeniden açıldığında döner. Orman yolu ve demiryolu kendi bitkisiyle kalır.
// 2) a9.SahneDok <ad>: çalışan sahnedeki bütün modelleri yerleri ve malzemeleriyle Saved/A9_Sahne_<ad>.json dosyasına yazar; ayrı haritayı Tools/a9_es_kur.py bundan kurar.
#include "Expedition/A9ExpeditionController.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstance.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "HAL/IConsoleManager.h"
#include "UObject/UObjectIterator.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9OldTown, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarOldPlants(TEXT("a9.EskiBitki"), 0, TEXT("Eski şehrin bitkileri: 0 yok, 1 var."));

	bool IsOldPlant(const FString& N)
	{
		if (N.StartsWith(TEXT("SM_OY_")) || N.StartsWith(TEXT("SM_DM_")) || !N.StartsWith(TEXT("SM_"))) { return false; }      // orman yolu, demiryolu
		static const TCHAR* const Whole[] = { TEXT("SM_EV_Agac"), TEXT("SM_EV_Duvar"), TEXT("SM_EV_Ufuk"), TEXT("SM_EV_Kasaba"), TEXT("SM_OT_Cim"), TEXT("SM_TN_Cim"), TEXT("SM_KB_Ot") };
		for (const TCHAR* W : Whole) { if (N == W) { return true; } }
		int32 At = INDEX_NONE;
		const FString Tail = N.FindLastChar(TEXT('_'), At) ? N.Mid(At + 1) : N;
		static const TCHAR* const Kinds[] = { TEXT("Cali"), TEXT("Yulaf"), TEXT("Cicek"), TEXT("Sabal"), TEXT("Palm"), TEXT("Misir"), TEXT("Kume"), TEXT("Egrelti"), TEXT("Ortanca"), TEXT("Kutucali"), TEXT("Mese"), TEXT("Cinar"),
			TEXT("Tropik"), TEXT("Hindistan"), TEXT("Degirmen"), TEXT("Yaprak"), TEXT("Trees") };
		for (const TCHAR* K : Kinds) { if (Tail.StartsWith(K)) { return true; } }
		return Tail.Len() == 4 && Tail.StartsWith(TEXT("Cam")) && FChar::IsDigit(Tail[3]);      // çam; pencere camı değil
	}

	void DumpScene(const TArray<FString>& A, UWorld* World)
	{
		const UStaticMeshComponent* Axis = nullptr;
		TArray<const UStaticMeshComponent*> All;
		for (TObjectIterator<UStaticMeshComponent> It; It; ++It)
		{
			if (It->GetWorld() != World || !It->IsRegistered() || !It->GetStaticMesh()) { continue; }
			All.Add(*It);
			if (It->GetStaticMesh()->GetName() == TEXT("SM_TN_Tunel")) { Axis = *It; }
		}
		if (!Axis) { UE_LOG(LogA9OldTown, Error, TEXT("[A9] SAHNE DOKUMU: tünel ekseni yok")); return; }
		const FTransform AxisAt = Axis->GetComponentTransform();
		FString Out = TEXT("[\n"); int32 Rows = 0, Hidden = 0;
		for (const UStaticMeshComponent* C : All)
		{
			const bool bHide = !C->IsVisible() || (C->GetOwner() && C->GetOwner()->IsHidden());
			Hidden += bHide ? 1 : 0;
			FString Mats;
			for (int32 m = 0; m < C->GetNumMaterials(); ++m) { const UMaterialInterface* M = C->GetMaterial(m); const UMaterialInterface* Base = M; while (Base && !Base->IsAsset()) { const UMaterialInstance* I = Cast<UMaterialInstance>(Base); Base = I ? I->Parent.Get() : nullptr; } Mats += FString::Printf(TEXT("%s\"%s\""), m ? TEXT(",") : TEXT(""), Base ? *Base->GetPathName() : TEXT("")); }
			TArray<FTransform> At;
			if (const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C)) { for (int32 i = 0; i < Many->GetInstanceCount(); ++i) { FTransform T; if (Many->GetInstanceTransform(i, T, true)) { At.Add(T); } } }
			else { At.Add(C->GetComponentTransform()); }
			if (!At.Num()) { continue; }
			FString Where;
			for (const FTransform& W : At)
			{
				const FTransform T = W.GetRelativeTransform(AxisAt); const FVector P = T.GetLocation(), S = T.GetScale3D(); const FQuat Q = T.GetRotation();
				Where += FString::Printf(TEXT("%s[%.2f,%.2f,%.2f,%.6f,%.6f,%.6f,%.6f,%.4f,%.4f,%.4f]"), Where.IsEmpty() ? TEXT("") : TEXT(","), P.X, P.Y, P.Z, Q.X, Q.Y, Q.Z, Q.W, S.X, S.Y, S.Z);
			}
			Out += FString::Printf(TEXT("%s{\"m\":\"%s\",\"c\":\"%s\",\"gizli\":%d,\"golge\":%d,\"mat\":[%s],\"yer\":[%s]}"), Rows++ ? TEXT(",\n") : TEXT(""), *C->GetStaticMesh()->GetPathName(), *C->GetName(), bHide ? 1 : 0, C->CastShadow ? 1 : 0, *Mats, *Where);
		}
		Out += TEXT("\n]\n");
		const FString File = FPaths::ProjectSavedDir() / FString::Printf(TEXT("A9_Sahne_%s.json"), A.Num() ? *A[0] : TEXT("0"));
		const bool bDone = FFileHelper::SaveStringToFile(Out, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		UE_LOG(LogA9OldTown, Display, TEXT("[A9] SAHNE DOKUMU %s: %d parça, %d gizli, %s"), bDone ? TEXT("yazıldı") : TEXT("YAZILAMADI"), Rows, Hidden, *File);
	}
	FAutoConsoleCommandWithWorldAndArgs CmdDump(TEXT("a9.SahneDok"), TEXT("Sahnedeki bütün modelleri yerleriyle yazar: Saved/A9_Sahne_<ad>.json"), FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&DumpScene));
}

bool A9Base::OldPlants() { return CVarOldPlants.GetValueOnAnyThread() != 0; }

void AA9ExpeditionController::BareTown(float Dt)
{
	if (A9Base::OldPlants()) { return; }
	BareIn -= Dt;
	if (BareIn > 0.f) { return; }
	BareIn = 0.4f;
	int32 Gone = 0;
	TInlineComponentArray<UStaticMeshComponent*> All(this);
	for (UStaticMeshComponent* C : All)
	{
		if (!C->GetStaticMesh() || !IsOldPlant(C->GetStaticMesh()->GetName())) { continue; }
		C->SetStaticMesh(nullptr); ++Gone;
	}
	if (Gone) { UE_LOG(LogA9OldTown, Display, TEXT("[A9] ESKI SEHIR: %d bitki katmanı kaldırıldı"), Gone); }
}
