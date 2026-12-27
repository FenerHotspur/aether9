// A9Thumb.cpp : envanter galerisinin küçük resimleri (yalnız editörde). a9.Kucuk <liste.txt> <çıktı klasörü> [kenar]
// Listenin her satırı "nesne yolu;dosya adı" biçimindedir. Varlık yalnız yüklenir ve çizilir, kaydedilmez.

#if WITH_EDITOR
#include "CoreMinimal.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "ImageUtils.h"
#include "Misc/FileHelper.h"
#include "Misc/ObjectThumbnail.h"
#include "Misc/Paths.h"
#include "ObjectTools.h"
#include "ShaderCompiler.h"
#include "ThumbnailRendering/ThumbnailManager.h"
#include "UObject/Package.h"
#include "UObject/UObjectGlobals.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Thumb, Log, All);

namespace
{
	void Draw(const TArray<FString>& Args)
	{
		if (Args.Num() < 2) { return; }
		TArray<FString> Rows; FFileHelper::LoadFileToStringArray(Rows, *Args[0]);
		const int32 Edge = Args.Num() > 2 ? FCString::Atoi(*Args[2]) : 192;
		TArray<FString> Bad; int32 Done = 0;
		for (int32 i = 0; i < Rows.Num(); ++i)
		{
			FString Path, Name;
			if (!Rows[i].Split(TEXT(";"), &Path, &Name)) { continue; }
			const FString File = Args[1] / Name;
			if (IFileManager::Get().FileExists(*File)) { ++Done; continue; }
			UObject* Thing = LoadObject<UObject>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (!Thing) { Bad.Add(Path + TEXT(";yuklenmedi")); continue; }
			if (GShaderCompilingManager) { GShaderCompilingManager->FinishAllCompilation(); }
			FObjectThumbnail Pic;
			ThumbnailTools::RenderThumbnail(Thing, Edge, Edge, ThumbnailTools::EThumbnailTextureFlushMode::AlwaysFlush, nullptr, &Pic);
			const TArray<uint8>& Raw = Pic.GetUncompressedImageData();
			if (Raw.Num() < Pic.GetImageWidth() * Pic.GetImageHeight() * 4 || Pic.GetImageWidth() <= 0) { Bad.Add(Path + TEXT(";cizilmedi")); continue; }
			TArray<FColor> Px; Px.SetNumUninitialized(Pic.GetImageWidth() * Pic.GetImageHeight());
			FMemory::Memcpy(Px.GetData(), Raw.GetData(), Px.Num() * 4);
			for (FColor& C : Px) { C.A = 255; }
			TArray64<uint8> Out; FImageUtils::PNGCompressImageArray(Pic.GetImageWidth(), Pic.GetImageHeight(), Px, Out);
			if (FFileHelper::SaveArrayToFile(Out, *File)) { ++Done; }
			if (i % 60 == 59) { CollectGarbage(GARBAGE_COLLECTION_KEEPFLAGS); UE_LOG(LogA9Thumb, Display, TEXT("[A9] KUCUK %d / %d"), i + 1, Rows.Num()); }
		}
		FFileHelper::SaveStringArrayToFile(Bad, *(Args[1] / TEXT("_cizilmeyen.txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		UE_LOG(LogA9Thumb, Display, TEXT("[A9] KUCUK bitti: %d cizildi, %d cizilmedi"), Done, Bad.Num());
	}
	FAutoConsoleCommand GThumbCmd(TEXT("a9.Kucuk"), TEXT("Envanter galerisi: listedeki varlıkların küçük resimlerini yazar."), FConsoleCommandWithArgsDelegate::CreateStatic(&Draw));
}
#endif
