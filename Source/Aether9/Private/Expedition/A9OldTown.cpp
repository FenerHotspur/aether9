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
#include "StaticMeshResources.h"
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

	// Plan: x -520..1000, y -900..1300 (tünel ekseni, y yukarı +), 0,5 m'lik kareler. Kat: bit 0 gövde hizasında katı (0,35-1,9 m), bit 1 çatı ya da saçak (2,2 m üstü), bit 2 yere serili örtü (yol, kaldırım; 0,35 m altı), bit 3 ray ve travers.
	constexpr double PlanX = -520.0, PlanY = -900.0, PlanCell = 0.5; constexpr int32 PlanW = 3040, PlanH = 4400;
	double PlanUp(double X, double Y) { return A9Base::InField(X, Y) ? A9Base::FieldUp(X, Y) : A9Base::GroundUp(X, Y); }

	void DumpPlan(const FString& Tag, const TArray<const UStaticMeshComponent*>& All, const FTransform& AxisAt)
	{
		TArray<uint8> Plan; Plan.SetNumZeroed(PlanW * PlanH);
		TArray<int16> High; High.SetNumUninitialized((PlanW / 2) * (PlanH / 2));
		for (int32 j = 0; j < PlanH / 2; ++j) { for (int32 i = 0; i < PlanW / 2; ++i) { High[j * (PlanW / 2) + i] = static_cast<int16>(FMath::Clamp(PlanUp(PlanX + i, PlanY + j) * 100.0, -30000.0, 30000.0)); } }
		auto Ground = [&High](double X, double Y) { const int32 i = FMath::Clamp(FMath::FloorToInt32(X - PlanX), 0, PlanW / 2 - 1), j = FMath::Clamp(FMath::FloorToInt32(Y - PlanY), 0, PlanH / 2 - 1); return High[j * (PlanW / 2) + i] * 0.01; };
		for (const UStaticMeshComponent* C : All)
		{
			const FString N = C->GetStaticMesh()->GetName();
			if (!N.StartsWith(TEXT("SM_")) || N.StartsWith(TEXT("SM_ED_Zemin")) || N == TEXT("SM_BH_Arazi") || N == TEXT("SM_DV_GolZemin") || N == TEXT("SM_EV_Tarla") || N == TEXT("SM_EV_Avlu") || N.EndsWith(TEXT("Cayir")) || N.EndsWith(TEXT("Kir")) || IsOldPlant(N)) { continue; }
			if (!C->IsVisible() || (C->GetOwner() && C->GetOwner()->IsHidden())) { continue; }
			const FStaticMeshRenderData* Data = C->GetStaticMesh()->GetRenderData();
			if (!Data || !Data->LODResources.Num()) { continue; }
			const FPositionVertexBuffer& Pos = Data->LODResources[0].VertexBuffers.PositionVertexBuffer; const FIndexArrayView Index = Data->LODResources[0].IndexBuffer.GetArrayView();
			if (!Pos.GetVertexData() || Index.Num() < 3) { continue; }
			const bool bRail = N.Contains(TEXT("DmHat")) || N.Contains(TEXT("Ray"));
			const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C);
			for (int32 k = 0, Num = Many ? Many->GetInstanceCount() : 1; k < Num; ++k)
			{
				FTransform W = C->GetComponentTransform();
				if (Many && !Many->GetInstanceTransform(k, W, true)) { continue; }
				const FTransform T = W.GetRelativeTransform(AxisAt);
				const FBox Box = C->GetStaticMesh()->GetBoundingBox().TransformBy(T);
				if (Box.GetSize().GetMax() > 60000.0) { continue; }      // gök ve ufuk
				TArray<FVector> P; P.SetNumUninitialized(Pos.GetNumVertices());
				for (uint32 v = 0; v < Pos.GetNumVertices(); ++v) { const FVector Q = T.TransformPosition(FVector(Pos.VertexPosition(v))) * 0.01; P[v] = FVector(Q.X, -Q.Y, Q.Z); }
				for (int32 f = 0; f + 2 < Index.Num(); f += 3)
				{
					const FVector &A = P[Index[f]], &B = P[Index[f + 1]], &D = P[Index[f + 2]];
					const int32 Steps = FMath::Clamp(FMath::CeilToInt32(FMath::Max3((B - A).Size(), (D - A).Size(), (D - B).Size()) / 0.4), 1, 400);
					for (int32 a = 0; a <= Steps; ++a) { for (int32 b = 0; b <= Steps - a; ++b)
					{
						const FVector Q = A + (B - A) * (static_cast<double>(a) / Steps) + (D - A) * (static_cast<double>(b) / Steps);
						const int32 I = FMath::FloorToInt32((Q.X - PlanX) / PlanCell), J = FMath::FloorToInt32((Q.Y - PlanY) / PlanCell);
						if (I < 0 || J < 0 || I >= PlanW || J >= PlanH) { continue; }
						const double Up = Q.Z - Ground(Q.X, Q.Y);
						Plan[J * PlanW + I] |= bRail ? 8 : Up > 2.2 ? 2 : Up > 0.35 && Up < 1.9 ? 1 : Up > -0.25 && Up <= 0.35 ? 4 : 0;
					} }
				}
			}
		}
		TArray<uint8> Raw; Raw.SetNumUninitialized(High.Num() * 2); FMemory::Memcpy(Raw.GetData(), High.GetData(), Raw.Num());
		const FString Root = FPaths::ProjectSavedDir() / TEXT("A9_Plan_") + Tag;
		const bool bDone = FFileHelper::SaveArrayToFile(Plan, *(Root + TEXT(".raw"))) && FFileHelper::SaveArrayToFile(Raw, *(Root + TEXT(".r16")));
		UE_LOG(LogA9OldTown, Display, TEXT("[A9] PLAN %s: %s"), bDone ? TEXT("yazıldı") : TEXT("YAZILAMADI"), *Root);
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
			const FBox B0 = C->GetStaticMesh()->GetBoundingBox();
			FString Where;
			for (const FTransform& W : At)
			{
				const FTransform T = W.GetRelativeTransform(AxisAt); const FVector P = T.GetLocation(), S = T.GetScale3D(); const FQuat Q = T.GetRotation();
				Where += FString::Printf(TEXT("%s[%.2f,%.2f,%.2f,%.6f,%.6f,%.6f,%.6f,%.4f,%.4f,%.4f]"), Where.IsEmpty() ? TEXT("") : TEXT(","), P.X, P.Y, P.Z, Q.X, Q.Y, Q.Z, Q.W, S.X, S.Y, S.Z);
			}
			Out += FString::Printf(TEXT("%s{\"m\":\"%s\",\"kutu\":[%.1f,%.1f,%.1f,%.1f,%.1f,%.1f],\"c\":\"%s\",\"gizli\":%d,\"golge\":%d,\"mat\":[%s],\"yer\":[%s]}"), Rows++ ? TEXT(",\n") : TEXT(""), *C->GetStaticMesh()->GetPathName(), B0.Min.X, B0.Min.Y, B0.Min.Z, B0.Max.X, B0.Max.Y, B0.Max.Z, *C->GetName(), bHide ? 1 : 0, C->CastShadow ? 1 : 0, *Mats, *Where);
		}
		Out += TEXT("\n]\n");
		const FString File = FPaths::ProjectSavedDir() / FString::Printf(TEXT("A9_Sahne_%s.json"), A.Num() ? *A[0] : TEXT("0"));
		const bool bDone = FFileHelper::SaveStringToFile(Out, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		UE_LOG(LogA9OldTown, Display, TEXT("[A9] SAHNE DOKUMU %s: %d parça, %d gizli, %s"), bDone ? TEXT("yazıldı") : TEXT("YAZILAMADI"), Rows, Hidden, *File);
		DumpPlan(A.Num() ? A[0] : FString(TEXT("0")), All, AxisAt);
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
	// İstasyonun ve hattın ağaçları da (sahibin isteği, 28 Aralık 00:01): sıra BuildRail ile aynıdır, 1-6 orman kümeleri. Ray, direk ve tel kalır.
	for (int32 i = 1; i <= 6 && i < RailSet.Num(); ++i) { if (RailSet[i] && RailSet[i]->GetStaticMesh()) { RailSet[i]->SetStaticMesh(nullptr); ++Gone; } }
	if (Gone) { UE_LOG(LogA9OldTown, Display, TEXT("[A9] ESKI SEHIR: %d bitki katmanı kaldırıldı"), Gone); }
}
