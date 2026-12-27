// A9SolidMap.cpp : modellerin gerçek yüzeyinden çıkarılmış katı yer haritası (27 Aralık 2026).
// El ile yazılan engel dikdörtgenleri bankları, çitleri, bahçe eşyasını kaçırıyordu; yol taraması 47 modelin içinden geçildiğini gösterdi.
// Harita a9.YolTara yaz ile üretilir (A9RoadSweep.cpp), Content/Data/A9_Kati.bin olarak pakete girer: 0,2 m'lik kareler, kare başına bir bit.

#include "CoreMinimal.h"
#include "Expedition/A9ExpeditionController.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Solid, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarSolidMap(TEXT("a9.Engel"), 1, TEXT("Modellerden çıkarılan katı yer haritası: 0 kapalı, 1 açık."));
	TArray<uint8> SolidBits;
	bool bSolidRead = false;

	void ReadSolid()
	{
		bSolidRead = true;
		const FString File = FPaths::ProjectContentDir() / TEXT("Data/A9_Kati.bin");
		const int32 Need = (A9Base::SolidW * A9Base::SolidH + 7) / 8;
		if (!FFileHelper::LoadFileToArray(SolidBits, *File, FILEREAD_Silent)) { UE_LOG(LogA9Solid, Error, TEXT("[A9] EKSIK DOSYA: %s"), *File); }
		else if (SolidBits.Num() != Need) { UE_LOG(LogA9Solid, Error, TEXT("[A9] katı yer haritası bozuk: %d bayt, beklenen %d"), SolidBits.Num(), Need); SolidBits.Reset(); }
		else { UE_LOG(LogA9Solid, Display, TEXT("[A9] katı yer haritası okundu, %d bayt"), Need); }
	}
}

bool A9Base::Walled(double X, double Y, double Grow)
{
	if (InDepot(X, Y)) { return false; }      // MAY garajının yeri: eski ağaçlar söküldü, kendi katısı DepotHits
	if (CVarSolidMap.GetValueOnAnyThread() <= 0) { return false; }
	if (!bSolidRead) { ReadSolid(); }
	if (!SolidBits.Num()) { return false; }
	const int32 I0 = FMath::FloorToInt32((X - Grow - SolidX) / SolidStep), I1 = FMath::FloorToInt32((X + Grow - SolidX) / SolidStep);
	const int32 J0 = FMath::FloorToInt32((Y - Grow - SolidY) / SolidStep), J1 = FMath::FloorToInt32((Y + Grow - SolidY) / SolidStep);
	for (int32 J = FMath::Max(J0, 0); J <= FMath::Min(J1, SolidH - 1); ++J)
	{
		for (int32 I = FMath::Max(I0, 0); I <= FMath::Min(I1, SolidW - 1); ++I)
		{
			const int32 K = J * SolidW + I;
			if (!(SolidBits[K >> 3] & (1 << (K & 7)))) { continue; }
			const double Dx = X - FMath::Clamp(X, SolidX + I * SolidStep, SolidX + (I + 1) * SolidStep), Dy = Y - FMath::Clamp(Y, SolidY + J * SolidStep, SolidY + (J + 1) * SolidStep);
			if (Dx * Dx + Dy * Dy < Grow * Grow || (Dx == 0.0 && Dy == 0.0)) { return true; }
		}
	}
	return false;
}
