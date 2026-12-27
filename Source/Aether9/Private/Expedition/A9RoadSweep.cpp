// A9RoadSweep.cpp : a9.YolTara. Çizilen bütün katı yüzleri yol koridoruyla ve yürüme kuralıyla karşılaştırır (27 Aralık 2026).
// Sahibi yolun ortasında tel örgü ve içinden geçilen araba buldu; ışınlanıp fotoğraf çeken sınama bunları görmüyordu.
//   YOL KESIK : yolun ortasında (şerit genişliği) yerden 0,35-2,4 m yükseklikte duran yüz
//   HAYALET   : yürünebilir sayılan yerde duran katı yüz; oyuncu içinden geçer
//   DUVAR     : yolun ortasında yürüme kuralının kapattığı yer (görünmez duvar)

#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "Expedition/A9ExpeditionController.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Materials/MaterialInterface.h"
#include "StaticMeshResources.h"
#include "UObject/UObjectIterator.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Sweep, Log, All);

#if !UE_BUILD_SHIPPING
namespace
{
	/** Ana cadde, kasaba yolu, ev yolu: üssün güney kapısından çiftliğe tek düz çizgidir. */
	constexpr double SweepRoad = 47.25, SweepHalf = 3.3, SweepFrom = -70.0, SweepTo = 2268.0, SweepNear = 60.0;

	/** Yaprak, ot, ışık huzmesi ve düz örtüler katı sayılmaz. */
	bool SweepSoft(const FString& N)
	{
		static const TCHAR* const Soft[] = { TEXT("Ot"), TEXT("Cali"), TEXT("Yulaf"), TEXT("Cicek"), TEXT("Sabal"), TEXT("Palm"), TEXT("Cam1"), TEXT("Cam2"), TEXT("Cam3"), TEXT("Cam4"), TEXT("Misir"), TEXT("Kume"), TEXT("Bitki"), TEXT("Tarla"), TEXT("Kir"), TEXT("Huzme"),
			TEXT("Hale"), TEXT("Toz"), TEXT("Duman"), TEXT("Alev"), TEXT("Su"), TEXT("Gok"), TEXT("Bulut"), TEXT("Egrelti"), TEXT("Ortanca"), TEXT("Kutucali"), TEXT("Agac"), TEXT("Mese"), TEXT("Cinar"), TEXT("Tel"), TEXT("Duvar") };
		int32 At = INDEX_NONE;
		const FString Tail = N.FindLastChar(TEXT('_'), At) ? N.Mid(At + 1) : N;
		for (const TCHAR* S : Soft) { if (Tail == S || (FCString::Strlen(S) > 3 && Tail.StartsWith(S))) { return true; } }
		return false;
	}

	/** Haritaya yalnız yerinden kalkmayan modeller girer: binalar, bahçeler, banklar, çitler, yükler. Araçlar ve kapılar girmez. */
	bool SweepFixed(const FString& N)
	{
		if (N.StartsWith(TEXT("SM_KB_"))) { return !N.EndsWith(TEXT("Yol")) && !N.EndsWith(TEXT("ParkCim")); }
		static const TCHAR* const Fixed[] = { TEXT("SM_EV_Kasaba"), TEXT("SM_DV_EvBahceA"), TEXT("SM_DV_EvBahceB"), TEXT("SM_DV_EvA"), TEXT("SM_DV_EvB"), TEXT("SM_DV_EvC"), TEXT("SM_DV_EvD"), TEXT("SM_DV_Bahce"), TEXT("SM_DV_Durak"), TEXT("SM_DV_Yuk1"),
			TEXT("SM_DV_Yuk2"), TEXT("SM_DV_Yuk3"), TEXT("SM_DV_Santiye"), TEXT("SM_DV_Blok"), TEXT("SM_DV_VincAlt"), TEXT("SM_DV_Sokak"), TEXT("SM_OF_Dis") };
		for (const TCHAR* F : Fixed) { if (N == F) { return true; } }
		return false;
	}

	void SweepReach();

	void SweepRoads(const TArray<FString>& Args, UWorld* World)
	{
		if (Args.Num() && Args[0] == TEXT("eris")) { SweepReach(); return; }
		const bool bWrite = Args.Num() && Args[0] == TEXT("yaz");
		TArray<uint8> Bits;
		if (bWrite) { Bits.SetNumZeroed((A9Base::SolidW * A9Base::SolidH + 7) / 8); }
		struct FHit { int32 N = 0; FVector At = FVector::ZeroVector; };
		TMap<FString, FHit> Cut, Ghost;
		int32 Meshes = 0, Blind = 0;
		// Dünya santiminden tünel eksenine: tünel parçasının kendi yeri.
		const UStaticMeshComponent* Axis = nullptr;
		for (TObjectIterator<UStaticMeshComponent> It; It && !Axis; ++It) { if (It->GetWorld() == World && It->IsRegistered() && It->GetStaticMesh() && It->GetStaticMesh()->GetName() == TEXT("SM_TN_Tunel")) { Axis = *It; } }
		if (!Axis) { UE_LOG(LogA9Sweep, Error, TEXT("[A9] YOL TARAMASI: tünel yok, tarama yapılmadı")); return; }
		const FTransform AxisAt = Axis->GetComponentTransform();
		auto ToBase = [&AxisAt](const FVector& W) { const FVector L = AxisAt.InverseTransformPosition(W) * 0.01; return FVector(L.X, -L.Y, L.Z); };
		const double Start = FPlatformTime::Seconds();
		for (TObjectIterator<UStaticMeshComponent> It; It; ++It)
		{
			UStaticMeshComponent* C = *It;
			if (C->GetWorld() != World || !C->IsRegistered() || !C->IsVisible() || (C->GetOwner() && C->GetOwner()->IsHidden()) || !C->GetStaticMesh()) { continue; }
			const FString Name = C->GetStaticMesh()->GetName();
			if (SweepSoft(Name)) { continue; }
			const bool bFixed = SweepFixed(Name);
			const FStaticMeshRenderData* Data = C->GetStaticMesh()->GetRenderData();
			if (!Data || !Data->LODResources.Num()) { continue; }
			const FStaticMeshLODResources& L = Data->LODResources[0];
			const FPositionVertexBuffer& Pos = L.VertexBuffers.PositionVertexBuffer;
			const FIndexArrayView Index = L.IndexBuffer.GetArrayView();
			if (!Pos.GetVertexData() || Index.Num() < 3) { ++Blind; continue; }
			const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C);
			const FBox Local = C->GetStaticMesh()->GetBoundingBox();
			// Aynı modelin içindeki ağaç ve ot kartları katı sayılmaz: kart çaprazı görünmez duvar olurdu.
			TArray<FIntPoint> LeafFrom;
			for (const FStaticMeshSection& Part : L.Sections)
			{
				const UMaterialInterface* Skin = C->GetStaticMesh()->GetMaterial(Part.MaterialIndex);
				if (Skin && Skin->GetBlendMode() != BLEND_Opaque) { LeafFrom.Add(FIntPoint(Part.FirstIndex, Part.FirstIndex + Part.NumTriangles * 3)); }
			}
			auto Leaf = [&LeafFrom](int32 At) { for (const FIntPoint& R : LeafFrom) { if (At >= R.X && At < R.Y) { return true; } } return false; };
			for (int32 i = 0, Num = Many ? Many->GetInstanceCount() : 1; i < Num; ++i)
			{
				FTransform T = C->GetComponentTransform();
				if (Many && !Many->GetInstanceTransform(i, T, true)) { continue; }
				FBox Box(ForceInit);
				for (int32 k = 0; k < 8; ++k) { Box += ToBase(T.TransformPosition(FVector(k & 1 ? Local.Max.X : Local.Min.X, k & 2 ? Local.Max.Y : Local.Min.Y, k & 4 ? Local.Max.Z : Local.Min.Z))); }
				if (Box.Max.X < SweepRoad - SweepNear || Box.Min.X > SweepRoad + SweepNear || Box.Max.Y < SweepFrom || Box.Min.Y > SweepTo) { continue; }
				++Meshes;
				TArray<FVector> P; P.SetNumUninitialized(Pos.GetNumVertices());
				for (uint32 v = 0; v < Pos.GetNumVertices(); ++v) { P[v] = ToBase(T.TransformPosition(FVector(Pos.VertexPosition(v)))); }
				for (int32 f = 0; f + 2 < Index.Num(); f += 3)
				{
					const FVector &A = P[Index[f]], &B = P[Index[f + 1]], &D = P[Index[f + 2]];
					if (FMath::Max3(A.X, B.X, D.X) < SweepRoad - SweepNear || FMath::Min3(A.X, B.X, D.X) > SweepRoad + SweepNear) { continue; }
					const FVector G = FVector::CrossProduct(B - A, D - A);
					if (G.SizeSquared() < 1.0e-6) { continue; }
					const int32 Steps = FMath::Clamp(FMath::CeilToInt32(FMath::Max3((B - A).Size(), (D - A).Size(), (D - B).Size()) / (bWrite && bFixed ? 0.15 : 0.35)), 1, bWrite && bFixed ? 160 : 40);
					for (int32 a = 0; a <= Steps; ++a)
					{
						for (int32 b = 0; b <= Steps - a; ++b)
						{
							const FVector Q = A + (B - A) * (static_cast<double>(a) / Steps) + (D - A) * (static_cast<double>(b) / Steps);
							if (Q.Y < SweepFrom || Q.Y > SweepTo || FMath::Abs(Q.X - SweepRoad) > SweepNear) { continue; }
							const double Up = Q.Z - A9Base::GroundUp(Q.X, Q.Y);
							if (Up < 0.35 || Up > 2.4) { continue; }
							if (bWrite && bFixed && !(LeafFrom.Num() && Leaf(f)) && Up < 1.6 && FMath::Abs(Q.X - SweepRoad) > SweepHalf + 0.3)
							{
								const int32 I = FMath::FloorToInt32((Q.X - A9Base::SolidX) / A9Base::SolidStep), J = FMath::FloorToInt32((Q.Y - A9Base::SolidY) / A9Base::SolidStep);
								if (I >= 0 && J >= 0 && I < A9Base::SolidW && J < A9Base::SolidH) { const int32 K = J * A9Base::SolidW + I; Bits[K >> 3] |= 1 << (K & 7); }
							}
							if (FMath::Abs(Q.X - SweepRoad) < SweepHalf) { FHit& H = Cut.FindOrAdd(FString::Printf(TEXT("%s y %d"), *Name, FMath::RoundToInt32(Q.Y / 6.0) * 6)); if (!H.N++) { H.At = Q; } }
							else if (Up < 1.6 && A9Base::WalkOpen(Q.X, Q.Y)) { FHit& H = Ghost.FindOrAdd(Name); if (!H.N++) { H.At = Q; } }
						}
					}
				}
			}
		}
		if (bWrite)
		{
			int32 Full = 0;
			for (const uint8 B : Bits) { Full += FMath::CountBits(static_cast<uint64>(B)); }
			const FString File = FPaths::ProjectSavedDir() / TEXT("A9_Kati.bin");
			const bool bDone = FFileHelper::SaveArrayToFile(Bits, *File);
			UE_LOG(LogA9Sweep, Display, TEXT("[A9] KATI HARITA %s: %d dolu kare"), bDone ? TEXT("yazıldı") : TEXT("YAZILAMADI"), Full);
		}
		Cut.ValueSort([](const FHit& A, const FHit& B) { return A.N > B.N; });
		Ghost.ValueSort([](const FHit& A, const FHit& B) { return A.N > B.N; });
		for (const TPair<FString, FHit>& K : Cut) { UE_LOG(LogA9Sweep, Display, TEXT("[A9] YOL KESIK %s: %d nokta, ilk %.1f %.1f %.2f"), *K.Key, K.Value.N, K.Value.At.X, K.Value.At.Y, K.Value.At.Z); }
		for (const TPair<FString, FHit>& K : Ghost) { UE_LOG(LogA9Sweep, Display, TEXT("[A9] HAYALET %s: %d nokta, ilk %.1f %.1f %.2f"), *K.Key, K.Value.N, K.Value.At.X, K.Value.At.Y, K.Value.At.Z); }
		int32 Walls = 0;
		for (double Y = SweepFrom + 2.0; Y < SweepTo; Y += 0.5)
		{
			for (const double Side : { -1.95, 0.0, 1.95 }) { if (!A9Base::WalkOpen(SweepRoad + Side, Y)) { if (Walls++ < 24) { UE_LOG(LogA9Sweep, Display, TEXT("[A9] DUVAR yolda %.1f %.1f"), SweepRoad + Side, Y); } } }
		}
		UE_LOG(LogA9Sweep, Display, TEXT("[A9] YOL TARAMASI: kesik %d, hayalet %d, duvar %d | %d model, okunamayan %d, %.1f sn"), Cut.Num(), Ghost.Num(), Walls, Meshes, Blind, FPlatformTime::Seconds() - Start);
	}

	/** Erişim: 3 numaralı kapının önünden yürüyerek gidilebilen her yer. Kare başına bir bayt: 0 kapalı, 1 açık ama ulaşılamayan, 2 ulaşılan. Saved/A9_Erisim.bin */
	void SweepReach()
	{
		constexpr double Step = 0.25, X0 = -215.0, Y0 = -110.0;
		constexpr int32 W = 1580, H = 10360;
		const double Start = FPlatformTime::Seconds();
		TArray<uint8> Cell; Cell.SetNumZeroed(W * H);
		int32 Free = 0;
		for (int32 J = 0; J < H; ++J) { for (int32 I = 0; I < W; ++I) { if (A9Base::WalkOpen(X0 + I * Step, Y0 + J * Step)) { Cell[J * W + I] = 1; ++Free; } } }
		TArray<int32> Queue;
		const int32 Seed = FMath::RoundToInt32((60.0 - Y0) / Step) * W + FMath::RoundToInt32((47.25 - X0) / Step);
		if (!Cell[Seed]) { UE_LOG(LogA9Sweep, Error, TEXT("[A9] ERISIM: başlangıç kapalı")); return; }
		Cell[Seed] = 2; Queue.Add(Seed);
		for (int32 At = 0; At < Queue.Num(); ++At)
		{
			const int32 K = Queue[At], I = K % W, J = K / W;
			const int32 Next[4] = { I > 0 ? K - 1 : -1, I < W - 1 ? K + 1 : -1, J > 0 ? K - W : -1, J < H - 1 ? K + W : -1 };
			for (const int32 N : Next) { if (N >= 0 && Cell[N] == 1) { Cell[N] = 2; Queue.Add(N); } }
		}
		const bool bDone = FFileHelper::SaveArrayToFile(Cell, *(FPaths::ProjectSavedDir() / TEXT("A9_Erisim.bin")));
		UE_LOG(LogA9Sweep, Display, TEXT("[A9] ERISIM %s: açık %d, ulaşılan %d, ulaşılamayan %d kare, %.1f sn"), bDone ? TEXT("yazıldı") : TEXT("YAZILAMADI"), Free, Queue.Num(), Free - Queue.Num(), FPlatformTime::Seconds() - Start);
	}

	FAutoConsoleCommandWithWorldAndArgs GSweepCmd(TEXT("a9.YolTara"), TEXT("Yolu kesen, içinden geçilen ve görünmez duvar olan yerleri listeler; yaz: katı yer haritasını Saved/A9_Kati.bin olarak üretir; eris: yürüyerek ulaşılamayan yerleri çıkarır."), FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&SweepRoads));
}
#endif
