// A9Works.h
// İşleme tesisi ve atölye (dünyadan bağımsız): cevher seçimi, dört süreç, ürünler, aşınma, dört görev.
// Oksijen ve metal verimleri yerin gerçek Apollo 15 bileşiminden hesaplanır (stokiyometri). Kaynaklar ve hangi sayının
// oyun değeri olduğu: Documentation/LUNAR_INDUSTRY.md
#pragma once

#include "CoreMinimal.h"

struct FA9BaseRecord;

namespace A9Works
{
	enum EProcess : uint8 { Melt, Magnet, Salt, Sinter, ProcessCount };
	enum EMake : int32 { MakeCast, MakeFrame, MakeCutters, MakeService, MakeCount };

	constexpr float PlantKw = 30.f;                    // tesisin çekebileceği en yüksek güç
	constexpr float CellKwh = 40.f, MeltKwh = 0.6f;    // erimiş toprak: kg oksijen başına + kg toprak başına
	constexpr float SaltKwh = 45.f;                    // erimiş tuz: kg oksijen başına
	constexpr float SinterKwh = 1.2f, MagnetKwh = 0.05f, MagnetKgh = 40.f;
	constexpr float RichKg = 4000.f;                   // göktaşlı toprağın toplamı
	constexpr float SlabKg = 48.f;
	constexpr int32 PathSlabs = 36, FrameMax = 3;
	constexpr float CastKg = 40.f, FrameKg = 60.f, CutterKg = 15.f, FrameKw = 5.f, FrameParts = 2.f;

	struct FYield { float Oxygen = 0.f, Iron = 0.f, Alloy = 0.f, Nickel = 0.f, Block = 0.f, Kwh = 0.f; };   // 1 kg toprak için

	/** Kazılan yerin A9Geo::Types sırası; üssün toprağı 0. */
	AETHER9_API int32 OreType(const FA9BaseRecord& B);
	AETHER9_API bool IsRock(int32 Type);
	AETHER9_API FYield Yield(int32 Process, int32 Type, float TakenKg);
	AETHER9_API bool Ready(const FA9BaseRecord& B);
	/** Boş = seçilebilir ve çalışır; dolu = sebep. */
	AETHER9_API FString CanRun(const FA9BaseRecord& B, int32 Process);
	AETHER9_API const TCHAR* Name(int32 Process);
	AETHER9_API void Describe(const FA9BaseRecord& B, int32 Process, TArray<FString>& Out);
	AETHER9_API FString OreName(const FA9BaseRecord& B);
	/** Sıradaki bilinen yere geçer (mineralleri bilinen yerler ve üssün toprağı). */
	AETHER9_API void NextOre(FA9BaseRecord& B);
	/** Tesisin bu an çektiği güç; Spare: üretim eksi tüketim. */
	AETHER9_API float Draw(const FA9BaseRecord& B, float Spare);
	AETHER9_API const TCHAR* MakeName(int32 Make);
	AETHER9_API FString CanMake(const FA9BaseRecord& B, int32 Make);
	AETHER9_API bool Make(FA9BaseRecord& B, int32 Make);
	AETHER9_API void DescribeMake(const FA9BaseRecord& B, int32 Make, TArray<FString>& Out);
	AETHER9_API void Tick(FA9BaseRecord& B, float Hours, float Kw, TArray<FString>& OutLog);
	AETHER9_API bool SelfTest(FString& OutText);
}
