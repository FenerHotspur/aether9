// A9PadField.cpp : üsle rampa arasındaki açık arazi (sahibin bulduğu hata, 27 Aralık 2026 13:32: "lagünden fırlatma rampasına yürüyemiyor, boruların altında ve sağında görünmez duvarlar var").
// Yürüyüş üssün çitinde bitiyordu. Artık rampanın tepesine kadar yürünür; durduran şey gerçek katıdır: bacak, direk, tank, dik yamaç.
// Harita a9.RampaTara ile sahnedeki modellerin kendisinden çıkar: 1 m'de bir yükseklik (cm), 0,25 m'lik katı kareler. Content/Data/A9_Rampa.bin. Dosya yoksa eski sınır geçerlidir.

#include "CoreMinimal.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Expedition/A9ExpeditionController.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "StaticMeshResources.h"
#include "UObject/UObjectIterator.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Field, Log, All);

namespace
{
	constexpr double FieldCell = 0.25;
	constexpr int32 FieldFine = 4;
	// Eski üssün dört yanı açık kırdır (sahibin kararı, 27 Aralık 2026 23:13: "eski bir şehir olarak kalsın, ama oradaki görünmez duvarlar kalksın").
	// Dosyanın boyu hangi ölçüyle tarandığını söyler: dar (x 4..700, y -300..193) ya da geniş (x -520..999, y -900..193).
	double FieldX = 4.0, FieldY = -300.0;
	int32 FieldNX = 697, FieldNY = 494, FieldW = 0, FieldH = 0, FieldHigh = 0, FieldNeed = 0;
	void FieldSize(bool bWide)
	{
		FieldX = bWide ? -520.0 : 4.0; FieldY = bWide ? -900.0 : -300.0; FieldNX = bWide ? 1520 : 697; FieldNY = bWide ? 1094 : 494;
		FieldW = (FieldNX - 1) * FieldFine; FieldH = (FieldNY - 1) * FieldFine; FieldHigh = FieldNX * FieldNY * 2; FieldNeed = FieldHigh + (FieldW * FieldH + 7) / 8;
	}
	TArray<uint8> FieldData;
	bool bFieldRead = false;

	bool FieldReady()
	{
		if (!bFieldRead)
		{
			bFieldRead = true;
			const FString File = FPaths::ProjectContentDir() / TEXT("Data/A9_Rampa.bin");
			if (!FFileHelper::LoadFileToArray(FieldData, *File, FILEREAD_Silent)) { FieldData.Reset(); UE_LOG(LogA9Field, Error, TEXT("[A9] EKSIK DOSYA: %s"), *File); }
			else if (FieldSize(true); FieldData.Num() != FieldNeed) { FieldSize(false); }
			if (FieldData.Num() && FieldData.Num() != FieldNeed) { UE_LOG(LogA9Field, Error, TEXT("[A9] rampa arazisi bozuk: %d bayt, beklenen %d"), FieldData.Num(), FieldNeed); FieldData.Reset(); }
			else if (FieldData.Num()) { UE_LOG(LogA9Field, Display, TEXT("[A9] rampa arazisi okundu, %d bayt"), FieldNeed); }
		}
		return FieldNeed > 0 && FieldData.Num() == FieldNeed;
	}
	double FieldNode(int32 i, int32 j) { const int32 K = (j * FieldNX + i) * 2; return static_cast<int16>(FieldData[K] | (FieldData[K + 1] << 8)) * 0.01; }
	double FieldAt(double X, double Y)
	{
		const double U = FMath::Clamp(X - FieldX, 0.0, FieldNX - 1.001), W = FMath::Clamp(Y - FieldY, 0.0, FieldNY - 1.001);
		const int32 i = static_cast<int32>(U), j = static_cast<int32>(W);
		return FMath::BiLerp<double>(FieldNode(i, j), FieldNode(i + 1, j), FieldNode(i, j + 1), FieldNode(i + 1, j + 1), U - i, W - j);
	}
}

/** Üssün, gölün ve kasaba bölgesinin dışında kalan arazi. Harita yoksa boştur. */
bool A9Base::InField(double X, double Y)
{
	if (!FieldReady() || X < FieldX || X >= FieldX + FieldNX - 1.0 || Y <= FieldY || Y >= 192.5) { return false; }
	if (X < 4.0 && X > -70.0 && FMath::Abs(Y) < 9.0) { return false; }      // çıkış tüneli ve brifing odası: tepenin altı
	if (InSilo(X, Y)) { return false; }
	if ((X >= 4.0 && X < (Y > 50.0 ? 172.0 : 135.6) && Y > -73.0) || ByLake(X, Y)) { return false; }
	return true;
}

double A9Base::FieldUp(double X, double Y) { return FieldAt(X, Y); }

bool A9Base::FieldFree(double X, double Y, double Grow)
{
	const int32 I0 = FMath::Max(FMath::FloorToInt32((X - Grow - FieldX) / FieldCell), 0), I1 = FMath::Min(FMath::FloorToInt32((X + Grow - FieldX) / FieldCell), FieldW - 1);
	const int32 J0 = FMath::Max(FMath::FloorToInt32((Y - Grow - FieldY) / FieldCell), 0), J1 = FMath::Min(FMath::FloorToInt32((Y + Grow - FieldY) / FieldCell), FieldH - 1);
	for (int32 J = J0; J <= J1; ++J) { for (int32 I = I0; I <= I1; ++I) { const int32 K = J * FieldW + I; if (FieldData[FieldHigh + (K >> 3)] & (1 << (K & 7))) { return false; } } }
	// Dik yamaç: 45 dereceden çoğuna çıkılmaz.
	const double Dx = FieldAt(X + 0.5, Y) - FieldAt(X - 0.5, Y), Dy = FieldAt(X, Y + 0.5) - FieldAt(X, Y - 0.5);
	return Dx * Dx + Dy * Dy < 1.0;
}

#if !UE_BUILD_SHIPPING
namespace
{
	bool FieldSoft(const FString& N)
	{
		static const TCHAR* const Soft[] = { TEXT("Ot"), TEXT("Cali"), TEXT("Yulaf"), TEXT("Cicek"), TEXT("Sabal"), TEXT("Palm"), TEXT("Cam1"), TEXT("Cam2"), TEXT("Cam3"), TEXT("Cam4"), TEXT("Misir"), TEXT("Kume"), TEXT("Bitki"), TEXT("Tarla"), TEXT("Kir"), TEXT("Huzme"), TEXT("Cayir"), TEXT("Yollar"),
			TEXT("Hale"), TEXT("Toz"), TEXT("Duman"), TEXT("Alev"), TEXT("Su"), TEXT("Gok"), TEXT("Bulut"), TEXT("Agac"), TEXT("Tel"), TEXT("Marti"), TEXT("Plane"), TEXT("Sphere"), TEXT("Ufuk"), TEXT("Deniz"), TEXT("Zemin"), TEXT("Arazi") };
		int32 At = INDEX_NONE;
		const FString Tail = N.FindLastChar(TEXT('_'), At) ? N.Mid(At + 1) : N;
		for (const TCHAR* S : Soft) { if (Tail == S || (FCString::Strlen(S) > 3 && Tail.StartsWith(S))) { return true; } }
		return N.StartsWith(TEXT("SM_KB_")) || N.StartsWith(TEXT("SM_EV_")) || N.StartsWith(TEXT("SM_FB_")) || N.StartsWith(TEXT("SM_CP_"));
	}
	bool FieldLand(const FString& N) { return N.StartsWith(TEXT("SM_ED_Zemin")) || N == TEXT("SM_DV_GolZemin") || N == TEXT("SM_BH_Arazi") || N == TEXT("SM_TN_Saha"); }

	void SweepField(UWorld* World)
	{
		const UStaticMeshComponent* Axis = nullptr;
		for (TObjectIterator<UStaticMeshComponent> It; It && !Axis; ++It) { if (It->GetWorld() == World && It->IsRegistered() && It->GetStaticMesh() && It->GetStaticMesh()->GetName() == TEXT("SM_TN_Tunel")) { Axis = *It; } }
		if (!Axis) { UE_LOG(LogA9Field, Error, TEXT("[A9] RAMPA TARAMASI: tünel yok")); return; }
		FieldData.Reset(); bFieldRead = true; FieldSize(true);      // tarama hep geniş ölçüyledir
		const FTransform AxisAt = Axis->GetComponentTransform();
		auto ToBase = [&AxisAt](const FVector& W) { const FVector L = AxisAt.InverseTransformPosition(W) * 0.01; return FVector(L.X, -L.Y, L.Z); };
		const double X1 = FieldX + FieldNX - 1.0, Y1 = FieldY + FieldNY - 1.0;
		TArray<float> High; High.Init(-1000.f, FieldNX * FieldNY);
		TArray<uint8> Bits; Bits.SetNumZeroed((FieldW * FieldH + 7) / 8);
		TMap<FString, int32> Said;
		auto Up = [&High](double X, double Y)
		{
			const double U = FMath::Clamp(X - FieldX, 0.0, FieldNX - 1.001), W = FMath::Clamp(Y - FieldY, 0.0, FieldNY - 1.001);
			const int32 i = static_cast<int32>(U), j = static_cast<int32>(W);
			return FMath::BiLerp<double>(High[j * FieldNX + i], High[j * FieldNX + i + 1], High[(j + 1) * FieldNX + i], High[(j + 1) * FieldNX + i + 1], U - i, W - j);
		};
		for (int32 Pass = 0; Pass < 2; ++Pass)      // önce arazi, sonra üstünde duranlar
		{
			for (TObjectIterator<UStaticMeshComponent> It; It; ++It)
			{
				UStaticMeshComponent* C = *It;
				if (C->GetWorld() != World || !C->IsRegistered() || !C->IsVisible() || (C->GetOwner() && C->GetOwner()->IsHidden()) || !C->GetStaticMesh()) { continue; }
				const FString Name = C->GetStaticMesh()->GetName();
				if (Pass == 0 ? !FieldLand(Name) : (FieldLand(Name) || FieldSoft(Name))) { continue; }
				const FStaticMeshRenderData* Data = C->GetStaticMesh()->GetRenderData();
				if (!Data || !Data->LODResources.Num()) { continue; }
				const FStaticMeshLODResources& L = Data->LODResources[0];
				const FPositionVertexBuffer& Pos = L.VertexBuffers.PositionVertexBuffer;
				const FIndexArrayView Index = L.IndexBuffer.GetArrayView();
				if (!Pos.GetVertexData() || Index.Num() < 3) { UE_LOG(LogA9Field, Warning, TEXT("[A9] RAMPA TARAMASI: %s okunamadı"), *Name); continue; }
				const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C);
				const FBox Local = C->GetStaticMesh()->GetBoundingBox();
				for (int32 i = 0, Num = Many ? Many->GetInstanceCount() : 1; i < Num; ++i)
				{
					FTransform T = C->GetComponentTransform();
					if (Many && !Many->GetInstanceTransform(i, T, true)) { continue; }
					FBox Box(ForceInit);
					for (int32 k = 0; k < 8; ++k) { Box += ToBase(T.TransformPosition(FVector(k & 1 ? Local.Max.X : Local.Min.X, k & 2 ? Local.Max.Y : Local.Min.Y, k & 4 ? Local.Max.Z : Local.Min.Z))); }
					if (Box.Max.X < FieldX || Box.Min.X > X1 || Box.Max.Y < FieldY || Box.Min.Y > Y1) { continue; }
					TArray<FVector> P; P.SetNumUninitialized(Pos.GetNumVertices());
					for (uint32 v = 0; v < Pos.GetNumVertices(); ++v) { P[v] = ToBase(T.TransformPosition(FVector(Pos.VertexPosition(v)))); }
					for (int32 f = 0; f + 2 < Index.Num(); f += 3)
					{
						const FVector &A = P[Index[f]], &B = P[Index[f + 1]], &D = P[Index[f + 2]];
						const double Lx = FMath::Min3(A.X, B.X, D.X), Hx = FMath::Max3(A.X, B.X, D.X), Ly = FMath::Min3(A.Y, B.Y, D.Y), Hy = FMath::Max3(A.Y, B.Y, D.Y);
						if (Hx < FieldX || Lx > X1 || Hy < FieldY || Ly > Y1) { continue; }
						if (Pass == 0)
						{
							const double Area = (B.X - A.X) * (D.Y - A.Y) - (D.X - A.X) * (B.Y - A.Y);
							if (FMath::Abs(Area) < 1.0e-6) { continue; }
							for (int32 j = FMath::Max(0, FMath::CeilToInt32(Ly - FieldY)); j <= FMath::Min(FieldNY - 1, FMath::FloorToInt32(Hy - FieldY)); ++j)
							{
								for (int32 k = FMath::Max(0, FMath::CeilToInt32(Lx - FieldX)); k <= FMath::Min(FieldNX - 1, FMath::FloorToInt32(Hx - FieldX)); ++k)
								{
									const double Px = FieldX + k, Py = FieldY + j;
									const double Wb = ((Px - A.X) * (D.Y - A.Y) - (D.X - A.X) * (Py - A.Y)) / Area, Wd = ((B.X - A.X) * (Py - A.Y) - (Px - A.X) * (B.Y - A.Y)) / Area;
									if (Wb < -1.0e-4 || Wd < -1.0e-4 || Wb + Wd > 1.0001) { continue; }
									float& H = High[j * FieldNX + k];
									H = FMath::Max(H, static_cast<float>(A.Z + (B.Z - A.Z) * Wb + (D.Z - A.Z) * Wd));
								}
							}
							continue;
						}
						const double Low = FMath::Min3(A.Z, B.Z, D.Z), Top = FMath::Max3(A.Z, B.Z, D.Z);
						if (Low > 16.0 || Top < -2.0) { continue; }
						const int32 Steps = FMath::Clamp(FMath::CeilToInt32(FMath::Max3((B - A).Size(), (D - A).Size(), (D - B).Size()) / 0.18), 1, 600);
						for (int32 a = 0; a <= Steps; ++a)
						{
							for (int32 b = 0; b <= Steps - a; ++b)
							{
								const FVector Q = A + (B - A) * (static_cast<double>(a) / Steps) + (D - A) * (static_cast<double>(b) / Steps);
								const int32 I = FMath::FloorToInt32((Q.X - FieldX) / FieldCell), J = FMath::FloorToInt32((Q.Y - FieldY) / FieldCell);
								if (I < 0 || J < 0 || I >= FieldW || J >= FieldH) { continue; }
								const double Above = Q.Z - Up(Q.X, Q.Y);
								if (Above < 0.35 || Above > 1.75) { continue; }
								const int32 K = J * FieldW + I;
								if (!(Bits[K >> 3] & (1 << (K & 7)))) { Bits[K >> 3] |= 1 << (K & 7); ++Said.FindOrAdd(Name); }
							}
						}
					}
				}
			}
			if (Pass == 0) { int32 None = 0; for (float& H : High) { if (H < -900.f) { H = 0.f; ++None; } } UE_LOG(LogA9Field, Display, TEXT("[A9] RAMPA TARAMASI: arazisiz %d nokta"), None); }
		}
		TArray<uint8> Whole; Whole.SetNumUninitialized(FieldHigh);
		for (int32 k = 0; k < High.Num(); ++k) { const int16 V = static_cast<int16>(FMath::Clamp(FMath::RoundToInt32(High[k] * 100.f), -3000, 30000)); Whole[k * 2] = static_cast<uint8>(V & 255); Whole[k * 2 + 1] = static_cast<uint8>((V >> 8) & 255); }
		Whole.Append(Bits);
		const bool bDone = FFileHelper::SaveArrayToFile(Whole, *(FPaths::ProjectSavedDir() / TEXT("A9_Rampa.bin")));
		for (const TPair<FString, int32>& K : Said) { UE_LOG(LogA9Field, Display, TEXT("[A9] RAMPA KATI %s: %d kare"), *K.Key, K.Value); }
		UE_LOG(LogA9Field, Display, TEXT("[A9] RAMPA HARITASI %s, %d bayt"), bDone ? TEXT("yazıldı") : TEXT("YAZILAMADI"), Whole.Num());
		if (bDone) { FieldData = MoveTemp(Whole); bFieldRead = true; }
	}
	FAutoConsoleCommandWithWorld CmdField(TEXT("a9.RampaTara"), TEXT("Üsle rampa arasındaki araziyi sahneden çıkarır: Saved/A9_Rampa.bin"), FConsoleCommandWithWorldDelegate::CreateStatic(&SweepField));
}
#endif
