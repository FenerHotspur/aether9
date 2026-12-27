// A9Land.cpp : yeni haritanın arazisini kurar (yalnız editörde). a9.FlArazi <yükseklik.r16> <kenar> <x cm> <y cm> <z ölçeği> <malzeme yolu> [ad] [nokta aralığı cm]
// Yükseklik dosyası 16 bit, satır satır (y, x); 32768 sıfır metredir. Bileşen 2 × 63 dörtgen. Arazi World Partition ızgarasına bölünür.

#if WITH_EDITOR
#include "CoreMinimal.h"
#include "Editor.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "Landscape.h"
#include "LandscapeInfo.h"
#include "LandscapeProxy.h"
#include "LandscapeSubsystem.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Land, Log, All);

namespace
{
	void MakeLand(const TArray<FString>& A)
	{
		UWorld* World = GEditor ? GEditor->GetEditorWorldContext().World() : nullptr;
		if (!World || A.Num() < 6) { UE_LOG(LogA9Land, Error, TEXT("[A9] ARAZI: dünya ya da sayı eksik (%d)"), A.Num()); return; }
		const int32 N = FCString::Atoi(*A[1]);
		const double Gap = A.Num() > 7 ? FCString::Atod(*A[7]) : 100.0;
		TArray<uint8> Raw;
		if (!FFileHelper::LoadFileToArray(Raw, *A[0]) || Raw.Num() != N * N * 2 || (N - 1) % 126 != 0) { UE_LOG(LogA9Land, Error, TEXT("[A9] ARAZI: dosya bozuk %s, %d bayt"), *A[0], Raw.Num()); return; }
		TArray<uint16> High; High.SetNumUninitialized(N * N); FMemory::Memcpy(High.GetData(), Raw.GetData(), Raw.Num());
		ALandscape* Land = World->SpawnActor<ALandscape>(FVector(FCString::Atod(*A[2]), FCString::Atod(*A[3]), 0.0), FRotator::ZeroRotator);
		if (!Land) { UE_LOG(LogA9Land, Error, TEXT("[A9] ARAZI: kurulamadı")); return; }
		Land->LandscapeMaterial = LoadObject<UMaterialInterface>(nullptr, *A[5]);
		Land->SetActorRelativeScale3D(FVector(Gap, Gap, FCString::Atod(*A[4])));
		TMap<FGuid, TArray<uint16>> Heights; Heights.Add(FGuid(), MoveTemp(High));
		TMap<FGuid, TArray<FLandscapeImportLayerInfo>> Layers; Layers.Add(FGuid(), TArray<FLandscapeImportLayerInfo>());
		Land->Import(FGuid::NewGuid(), 0, 0, N - 1, N - 1, 2, 63, Heights, TEXT(""), Layers, ELandscapeImportAlphamapType::Additive, TArrayView<const FLandscapeLayer>());
		ULandscapeInfo* Info = Land->GetLandscapeInfo();
		if (!Info) { UE_LOG(LogA9Land, Error, TEXT("[A9] ARAZI: bilgi yok")); return; }
		Land->SetActorLabel(A.Num() > 6 ? A[6] : FString(TEXT("Arazi")));
		Info->UpdateLayerInfoMap(Land);
		if (ULandscapeSubsystem* S = World->GetSubsystem<ULandscapeSubsystem>(); S && S->IsGridBased()) { S->ChangeGridSize(Info, 2); }
		Land->ForceUpdateLayersContent();
		int32 Parts = 0; Info->ForEachLandscapeProxy([&Parts](ALandscapeProxy*) { ++Parts; return true; });
		UE_LOG(LogA9Land, Display, TEXT("[A9] ARAZI kuruldu: %d nokta kenar, %d bileşen, %d parça, malzeme %s"), N, Info->XYtoComponentMap.Num(), Parts, Land->LandscapeMaterial ? *Land->LandscapeMaterial->GetName() : TEXT("YOK"));
	}
	FAutoConsoleCommand GLandCmd(TEXT("a9.FlArazi"), TEXT("Yeni haritanın arazisini kurar: dosya kenar x y zolcek malzeme"), FConsoleCommandWithArgsDelegate::CreateStatic(&MakeLand));
}
#endif
