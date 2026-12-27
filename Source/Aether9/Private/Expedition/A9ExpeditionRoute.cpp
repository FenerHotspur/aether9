// A9ExpeditionRoute.cpp - Kolay düzeyde yaya yönü: sıradaki yere giden gerçek yolun ilk düz parçası ve kalan yol uzunluğu.
// Yön kuş uçuşu değildir: yürünebilir alan (yürüyüşün kendi kuralı) 25 cm'lik karelere ayrılır, hedeften geriye uzaklık yayılır. Duvarın içinden geçen ok gösterilmez.
// İş karelere bölünür: tarama ve yayılma kare başına sınırlıdır. Oyuncuyu yürütmez, yalnız gösterir (UA9PadGuide, düzey 2).

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraComponent.h"
#include "Gamepad/A9PadGuide.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Route, Log, All);

namespace
{
	/** Tünel ekseninde yol alanı (m). */
	struct FWalkField
	{
		static constexpr double X0 = -59.0, Y0 = -73.0, Step = 0.25;
		static constexpr int32 W = 926, H = 1065, Never = 65535;
		TArray<uint8> Open;
		TArray<uint16> Far;             // hedefe uzaklık, 1/8 kare
		TArray<int32> Now, Next;        // yayılan sınır
		FVector2D Goal = FVector2D::ZeroVector;
		int32 Row = 0;
		bool bScanned = false, bFar = false;

		static int32 At(double X, double Y)
		{
			const int32 I = FMath::RoundToInt32((X - X0) / Step), J = FMath::RoundToInt32((Y - Y0) / Step);
			return I < 1 || J < 1 || I >= W - 1 || J >= H - 1 ? INDEX_NONE : J * W + I;
		}
		static FVector2D Spot(int32 K) { return FVector2D(X0 + (K % W) * Step, Y0 + (K / W) * Step); }

		void Scan(int32 Rows)
		{
			if (Open.Num() == 0) { Open.SetNumZeroed(W * H); Row = 1; }
			for (; Rows > 0 && Row < H - 1; --Rows, ++Row) { for (int32 I = 1; I < W - 1; ++I) { Open[Row * W + I] = A9Base::WalkOpen(X0 + I * Step, Y0 + Row * Step) ? 1 : 0; } }
			bScanned = Row >= H - 1;
		}
		void Aim(const FVector2D& G, double Reach)
		{
			Goal = G; bFar = false; Far.Init(Never, W * H); Now.Reset(); Next.Reset();
			const int32 N = FMath::CeilToInt32(Reach / Step);
			for (int32 J = -N; J <= N; ++J) { for (int32 I = -N; I <= N; ++I) { const int32 K = At(G.X + I * Step, G.Y + J * Step); if (K != INDEX_NONE && Open[K] && I * I + J * J <= N * N) { Far[K] = 0; Now.Add(K); } } }
		}
		/** Yayılma: düz adım 8, çapraz 11 (oran 1,375). Kısalan kare yeniden sınıra girer; sınır boşalınca bitmiştir. */
		void Spread(int32 Budget)
		{
			static const int32 Way[8] = { 1, -1, W, -W, W + 1, W - 1, -W + 1, -W - 1 };
			while (Budget > 0 && Now.Num())
			{
				const int32 K = Now.Pop(EAllowShrinking::No); --Budget;
				for (int32 d = 0; d < 8; ++d)
				{
					const int32 M = K + Way[d], C = Far[K] + (d < 4 ? 8 : 11);
					if (!Open[M] || C >= Far[M] || C >= Never) { continue; }
					if (d >= 4 && (!Open[K + (Way[d] > 0 ? W : -W)] || !Open[M - (Way[d] > 0 ? W : -W)])) { continue; }      // köşeden kesme yok
					Far[M] = static_cast<uint16>(C); Next.Add(M);
				}
				if (Now.Num() == 0) { Swap(Now, Next); }
			}
			bFar = Now.Num() == 0;
		}
		bool See(const FVector2D& A, const FVector2D& B) const
		{
			const int32 N = FMath::CeilToInt32((B - A).Size() / (Step * 0.5));
			for (int32 i = 1; i < N; ++i) { const FVector2D P = FMath::Lerp(A, B, static_cast<double>(i) / N); const int32 K = At(P.X, P.Y); if (K == INDEX_NONE || !Open[K]) { return false; } }
			return true;
		}
		/** Buradan bakınca yolun görülen en uzak noktası. */
		bool Lead(const FVector2D& From, FVector2D& Out, double& Left) const
		{
			int32 K = At(From.X, From.Y), Best = INDEX_NONE;
			if (K == INDEX_NONE) { return false; }
			// Oyuncu kapalı sayılan bir karenin kenarında olabilir: yakındaki ulaşılmış kareye geç.
			if (!Open[K] || Far[K] == Never)
			{
				for (int32 J = -6; J <= 6; ++J) { for (int32 I = -6; I <= 6; ++I) { const int32 M = At(From.X + I * Step, From.Y + J * Step); if (M != INDEX_NONE && Open[M] && Far[M] != Never && (Best == INDEX_NONE || Far[M] < Far[Best])) { Best = M; } } }
				if (Best == INDEX_NONE) { return false; }
				K = Best;
			}
			Left = Far[K] * Step / 8.0;
			Out = Spot(K);
			const FVector2D Start = Out;
			for (int32 i = 0; i < 140 && Far[K] > 0; ++i)
			{
				int32 M = K;
				for (int32 J = -1; J <= 1; ++J) { for (int32 I = -1; I <= 1; ++I) { const int32 T = K + J * W + I; if (Open[T] && Far[T] < Far[M]) { M = T; } } }
				if (M == K) { break; }
				K = M;
				// İlk iki adım komşu karedir, hep gösterilir: köşe dönüşünde ok yerinde sayıyordu.
				if (i < 2) { Out = Spot(K); }
				else if (i % 4 == 3 || Far[K] == 0) { if (!See(Start, Spot(K))) { break; } Out = Spot(K); }
			}
			return true;
		}
	};
	TUniquePtr<FWalkField> WalkField;
	float WalkFieldAsk = 0.f;
}

void AA9ExpeditionController::ClearRoute() { WalkField.Reset(); }

void AA9ExpeditionController::TickRoute(float Dt)
{
	if (LiftSide < -1 && !bOnDuty) { return; }                       // serbest dolaşan oyuncuya yön dayatılmaz; G ya da yukarı ok açar
	if (UA9PadGuide::Level() < 1 || !Camera || bSeated || bCrane || WalkEnd >= 0.f || LiftSide == 0) { return; }
	FVector2D To = FVector2D::ZeroVector;
	double Left = 0.0;
	const TCHAR* What = TEXT("");
	FVector Toward = FVector::ZeroVector;
	if (LiftSide < -1)
	{
		const FVector Me = A9Base::ToBase(WalkAt), Bus = A9Base::VanSpot();
		if (Me.X < FWalkField::X0 || (bDriving && RideNow == 1)) { return; }
		if (bDriving && Me.X > 128.0) { To = FVector2D(Me.X + 45.0, 0.65); Left = 270.0 - Me.X; }      // rampa yolu: yalnız araca açık
		else
		{
			if (!WalkField) { WalkField = MakeUnique<FWalkField>(); }
			if (!WalkField->bScanned) { WalkField->Scan(10); return; }
			const FVector2D Goal = bDriving ? FVector2D(133.0, 0.65) : FVector2D(Bus.X, Bus.Y);
			if (WalkField->Far.Num() == 0 || FVector2D::Distance(Goal, WalkField->Goal) > 2.0) { WalkField->Aim(Goal, bDriving ? 2.0 : 3.4); }
			if (!WalkField->bFar) { WalkField->Spread(30000); return; }
			if (!WalkField->Lead(FVector2D(Me.X, Me.Y), To, Left)) { return; }
			if (bDriving) { Left += 39.0; } else if (Left < 0.5) { return; }      // yanında: tuş yardımı zaten yazar
		}
		What = bDriving ? TEXT("Launch pad") : TEXT("Van");
		Toward = A9Base::FromBase(FVector(To.X, To.Y, 0.0)) - WalkAt;
	}
	else
	{
		TArray<FVector> Way;
		A9Base::PadWay(WalkAt, LiftSide, Way);
		if (Way.Num() == 0) { return; }
		Toward = Way[0] - WalkAt; Left = Toward.Size2D();
		for (int32 i = 1; i < Way.Num(); ++i) { Left += FVector::Dist2D(Way[i - 1], Way[i]); }
		What = LiftSide < 0 ? TEXT("Lift") : TEXT("Spacecraft");
	}
	if (Toward.Size2D() < 0.15) { return; }
	const double Turn = FRotator::NormalizeAxis(FVector(Toward.X, -Toward.Y, 0.0).Rotation().Yaw - Camera->GetComponentRotation().Yaw);
	UA9PadGuide::Point(this, static_cast<float>(Turn), static_cast<float>(Left), What);
	WalkFieldAsk -= Dt;
	if (WalkFieldAsk <= 0.f) { WalkFieldAsk = 5.f; UE_LOG(LogA9Route, Verbose, TEXT("[A9] YON %s: %.0f derece, %.0f m"), What, Turn, Left); }
}

/** Sınama: başlangıçtan minibüse yol var, ok yönünde yürüyen oraya varır ve her adımı yürünebilir. */
FString A9Base::RouteGap()
{
	FWalkField R;
	while (!R.bScanned) { R.Scan(400); }
	const FVector Bus = VanSpot();
	R.Aim(FVector2D(Bus.X, Bus.Y), 3.4);
	while (!R.bFar) { R.Spread(1000000); }
	FString Bad;
	for (const FVector2D& From : { FVector2D(121.0, 22.0), FVector2D(-56.0, 0.7), FVector2D(47.0, 75.0), FVector2D(47.0, 116.0) })
	{
		FVector2D P = From, To;
		double Left = 0.0, Was = 1.0e9;
		int32 i = 0;
		for (; i < 900; ++i)
		{
			if (!R.Lead(P, To, Left)) { Bad += FString::Printf(TEXT("%.0f %.0f: yol yok | "), From.X, From.Y); break; }
			if (Left < 0.5) { break; }
			if (Left > Was + 2.5) {      // köşede komşu kare değişince sayı bir iki metre oynar; asıl ölçü varıştır
				 Bad += FString::Printf(TEXT("%.0f %.0f: %.1f %.1f noktasında uzaklaşıyor | "), From.X, From.Y, P.X, P.Y); break; }
			Was = FMath::Min(Was, Left);
			const FVector2D D = To - P;
			P = D.Size() < 0.5 ? To : P + D.GetSafeNormal() * 0.5;
		}
		if (i >= 900) { Bad += FString::Printf(TEXT("%.0f %.0f: varamadı, kalan %.0f m | "), From.X, From.Y, Left); }
	}
	return Bad;
}
