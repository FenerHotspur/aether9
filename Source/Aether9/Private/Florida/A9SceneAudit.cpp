// A9SceneAudit.cpp : a9.Denet [ad]  Çalışan sahneyi sayar ve kusurları yerleriyle yazar: Saved/A9_Denet_<ad>.txt
// Aranan: havada duran nesne (altında 25 cm'den çok boşluk), malzemesiz yüzey, çarpışmasız büyük gövde, üst üste konmuş aynı model. Hiçbir şeyi değiştirmez.
#include "CoreMinimal.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Audit, Log, All);

namespace A9Audit
{
	struct FOne { FString What, Name; FVector At; double Much; };

	/** Tabanın dokuz noktasından aşağı bakılır; en küçük boşluk nesnenin duruşudur. */
	static double Gap(const UWorld* W, const FBox& B, const FCollisionQueryParams& Q)
	{
		double Best = 1e9; const FVector C = B.GetCenter(), E = B.GetExtent();
		for (int32 x = -1; x <= 1; ++x)
		{
			for (int32 y = -1; y <= 1; ++y)
			{
				const FVector Top(C.X + 0.8 * x * E.X, C.Y + 0.8 * y * E.Y, B.Min.Z + FMath::Min(60.0, E.Z)); FHitResult H;
				if (W->LineTraceSingleByChannel(H, Top, Top - FVector(0, 0, 3000), ECC_Visibility, Q)) { Best = FMath::Min(Best, B.Min.Z - H.ImpactPoint.Z); }
			}
		}
		return Best;
	}

	static void Run(const TArray<FString>& A, UWorld* W)
	{
		if (!W) { return; }
		TArray<FOne> Bad; TMap<FString, FVector> Seen; int32 Count = 0, Inst = 0; const FString Tag = A.Num() ? A[0] : TEXT("sahne");
		for (TActorIterator<AActor> It(W); It; ++It)
		{
			TInlineComponentArray<UStaticMeshComponent*> Parts(*It);
			for (UStaticMeshComponent* C : Parts)
			{
				UStaticMesh* M = C->GetStaticMesh(); if (!M || !C->IsVisible() || It->IsHidden()) { continue; }
				++Count; const FString Name = M->GetName(); const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C);
				for (int32 i = 0; i < C->GetNumMaterials(); ++i)
				{
					const UMaterialInterface* X = C->GetMaterial(i); const FString N = X ? X->GetName() : FString();
					if (!X || N == TEXT("WorldGridMaterial") || N == TEXT("DefaultMaterial")) { Bad.Add({ TEXT("MALZEMESIZ"), Name + FString::Printf(TEXT(" yuva %d"), i), C->Bounds.Origin, 0.0 }); }
				}
				const FBox Local = M->GetBoundingBox(); const int32 N = Many ? Many->GetInstanceCount() : 1; Inst += N;
				if (N > 400 || Local.GetSize().GetMax() > 60000.0) { continue; }      // bitki ve arazi parçası
				for (int32 i = 0; i < N; ++i)
				{
					FTransform T = C->GetComponentTransform(); if (Many) { Many->GetInstanceTransform(i, T, true); }
					const FBox B = Local.TransformBy(T); const FVector S = B.GetSize();
					const FString Key = FString::Printf(TEXT("%s|%.0f|%.0f|%.0f|%.0f"), *Name, B.Min.X, B.Min.Y, B.Min.Z, B.Max.X);
					if (Seen.Contains(Key)) { Bad.Add({ TEXT("CIFT"), Name, B.GetCenter(), 0.0 }); } else { Seen.Add(Key, B.GetCenter()); }
					if (S.GetMax() > 250.0 && S.Z > 120.0 && C->GetCollisionEnabled() == ECollisionEnabled::NoCollision) { Bad.Add({ TEXT("CARPISMASIZ"), Name, B.GetCenter(), S.GetMax() * 0.01 }); }
					if (It->GetAttachParentActor() || S.GetMax() < 30.0) { continue; }
					FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Audit), true); if (!Many) { Q.AddIgnoredComponent(C); }
					const double G = Gap(W, B, Q); if (G > 25.0) { Bad.Add({ G > 1e8 ? TEXT("ALTI BOS") : TEXT("HAVADA"), Name, FVector(B.GetCenter().X, B.GetCenter().Y, B.Min.Z), G > 1e8 ? -1.0 : G * 0.01 }); }
				}
			}
		}
		Bad.Sort([](const FOne& L, const FOne& R) { return L.What == R.What ? (L.Name == R.Name ? L.Much > R.Much : L.Name < R.Name) : L.What < R.What; });
		FString Out = FString::Printf(TEXT("%s: %d parca, %d ornek, %d kusur\n"), *Tag, Count, Inst, Bad.Num()); TMap<FString, int32> Sum;
		for (const FOne& B : Bad) { ++Sum.FindOrAdd(B.What); Out += FString::Printf(TEXT("%s;%s;%.2f;%.2f;%.2f;%.2f\n"), *B.What, *B.Name, B.At.X * 0.01, B.At.Y * 0.01, B.At.Z * 0.01, B.Much); }
		FFileHelper::SaveStringToFile(Out, *(FPaths::ProjectSavedDir() / FString::Printf(TEXT("A9_Denet_%s.txt"), *Tag)), FFileHelper::EEncodingOptions::ForceUTF8);
		FString Line; for (const TPair<FString, int32>& P : Sum) { Line += FString::Printf(TEXT(" %s %d"), *P.Key, P.Value); }
		UE_LOG(LogA9Audit, Display, TEXT("[A9] DENET %s: %d parca, %d ornek, kusur:%s"), *Tag, Count, Inst, *Line);
	}
	static FAutoConsoleCommandWithWorldAndArgs GAudit(TEXT("a9.Denet"), TEXT("Sahnedeki kusurlari sayar: Saved/A9_Denet_<ad>.txt"), FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&Run));
}
