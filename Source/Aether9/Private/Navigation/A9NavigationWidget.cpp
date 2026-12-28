// A9NavigationWidget.cpp

#include "Navigation/A9NavigationWidget.h"

#include "Language/A9Language.h"
#include "Blueprint/WidgetLayoutLibrary.h"
#include "Camera/A9CameraManager.h"
#include "Camera/PlayerCameraManager.h"
#include "CollisionQueryParams.h"
#include "Core/Aether9CVars.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Navigation/A9NavigationSubsystem.h"
#include "Player/A9HelmetSubsystem.h"
#include "Rendering/DrawElements.h"
#include "Semiotic/A9Semiotic.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Styling/CoreStyle.h"
#include "UI/A9Type.h"

void UA9NavigationWidget::SetSource(UA9NavigationSubsystem* In) { Source = In; }

namespace
{
	const FLinearColor Way = A9Semiotic::Linear(EA9State::Info);   // yön ve hedef: mavi
	const FLinearColor Ivory(0.86f, 0.80f, 0.64f);
	const FLinearColor Green = A9Semiotic::Linear(EA9State::Normal);
	const FLinearColor Red = A9Semiotic::Linear(EA9State::Critical);

	struct FPen
	{
		const FGeometry& Geo;
		FSlateWindowElementList& Out;
		int32 Layer;
		float Alpha;
		float Unit;   // 1080p'de 1

		void Line(const TArray<FVector2D>& P, const FLinearColor& C, float W = 1.4f, float A = 1.f) const
		{
			// İnce koyu alt çizgi: parlak ay yüzeyinde de okunur.
			FSlateDrawElement::MakeLines(Out, Layer, Geo.ToPaintGeometry(), P, ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, 0.45f * Alpha * A), true, (W + 1.8f) * Unit);
			FSlateDrawElement::MakeLines(Out, Layer + 1, Geo.ToPaintGeometry(), P, ESlateDrawEffect::None, C.CopyWithNewOpacity(0.92f * Alpha * A), true, W * Unit);
		}
		void Seg(const FVector2D& A0, const FVector2D& B, const FLinearColor& C, float W = 1.4f, float A = 1.f) const { Line({ A0, B }, C, W, A); }
		void Circle(const FVector2D& O, float R, const FLinearColor& C, float W = 1.4f, float A = 1.f) const
		{
			TArray<FVector2D> P;
			for (int32 i = 0; i <= 24; ++i) { const float T = i / 24.f * UE_TWO_PI; P.Add(O + FVector2D(FMath::Cos(T), FMath::Sin(T)) * R); }
			Line(P, C, W, A);
		}
		/** Align: 0 sol, 0.5 orta, 1 sağ. Dönüş: genişlik. */
		float Text(const FString& Raw, const FVector2D& At, const FLinearColor& C, float Px, float Align = 0.f, float A = 1.f) const
		{
			if (!A9Type::Words()) { return 0.f; }   // işaretler kalır, sözler tablette
			const FString S = A9Language::T(Raw);
			const FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle("Mono", FMath::Max(FMath::RoundToInt(Px * Unit * 0.75f), 6));
			const FVector2D M = FVector2D(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(S, F));
			const FVector2D P(At.X - M.X * Align, At.Y - M.Y * 0.5);
			const FVector2D Off(1.2f * Unit, 1.2f * Unit);
			FSlateDrawElement::MakeText(Out, Layer, Geo.ToPaintGeometry(M, FSlateLayoutTransform(P + Off)), S, F, ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, 0.7f * Alpha * A));
			FSlateDrawElement::MakeText(Out, Layer + 1, Geo.ToPaintGeometry(M, FSlateLayoutTransform(P)), S, F, ESlateDrawEffect::None, C.CopyWithNewOpacity(0.95f * Alpha * A));
			return static_cast<float>(M.X);
		}
		void Brackets(const FVector2D& O, float H, float L, const FLinearColor& C, float W, float A) const
		{
			for (int32 i = 0; i < 4; ++i)
			{
				const double X = i % 2 ? 1.0 : -1.0, Y = i < 2 ? -1.0 : 1.0;
				const FVector2D K = O + FVector2D(X, Y) * H;
				Line({ K - FVector2D(X * L, 0), K, K - FVector2D(0, Y * L) }, C, W, A);
			}
		}
	};

	/** Poligonun Y yüksekliğindeki sol ve sağ kenarı. */
	bool Span(const TArray<FVector2D>& P, double Y, double& L, double& R)
	{
		L = 1.e9; R = -1.e9;
		for (int32 i = 0; i < P.Num(); ++i)
		{
			const FVector2D& A = P[i];
			const FVector2D& B = P[(i + 1) % P.Num()];
			if ((A.Y <= Y && B.Y >= Y) || (B.Y <= Y && A.Y >= Y))
			{
				const double T = FMath::Abs(B.Y - A.Y) < 1.e-6 ? 0.0 : (Y - A.Y) / (B.Y - A.Y);
				const double X = FMath::Lerp(A.X, B.X, T);
				L = FMath::Min(L, X); R = FMath::Max(R, X);
			}
		}
		return R > L;
	}

	/** Doğru parçasını dışbükey bölgeye kırpar: koridor camın dışına, panele taşmaz. */
	bool ClipSeg(const TArray<FVector2D>& Poly, FVector2D& A, FVector2D& B)
	{
		FVector2D C = FVector2D::ZeroVector;
		for (const FVector2D& V : Poly) { C += V; }
		C /= FMath::Max(Poly.Num(), 1);
		double T0 = 0.0, T1 = 1.0;
		const FVector2D D = B - A;
		for (int32 i = 0; i < Poly.Num(); ++i)
		{
			const FVector2D E = Poly[(i + 1) % Poly.Num()] - Poly[i];
			FVector2D In(-E.Y, E.X);
			if (FVector2D::DotProduct(In, C - Poly[i]) < 0.0) { In = -In; }
			const double S0 = FVector2D::DotProduct(In, A - Poly[i]), Sd = FVector2D::DotProduct(In, D);
			if (FMath::Abs(Sd) < 1.e-9) { if (S0 < 0.0) { return false; } continue; }
			const double T = -S0 / Sd;
			if (Sd > 0.0) { T0 = FMath::Max(T0, T); } else { T1 = FMath::Min(T1, T); }
		}
		if (T0 >= T1) { return false; }
		const FVector2D A0 = A;
		A = A0 + D * T0; B = A0 + D * T1;
		return true;
	}

	FString Metres(float M) { return M >= 1000.f ? FString::Printf(TEXT("%.2f KM"), M * 0.001f) : FString::Printf(TEXT("%d M"), FMath::RoundToInt(M)); }
}

TSharedRef<SWidget> UA9NavigationWidget::RebuildWidget()
{
	SetVisibility(ESlateVisibility::HitTestInvisible);
	return Super::RebuildWidget();
}

TArray<FVector2D> UA9NavigationWidget::ClipToRect(const TArray<FVector2D>& Poly, const FVector2D& Min, const FVector2D& Max, float Shrink)
{
	TArray<FVector2D> P = Poly;
	for (int32 Side = 0; Side < 4 && P.Num() > 0; ++Side)
	{
		auto D = [&](const FVector2D& V) { return Side == 0 ? V.X - Min.X : (Side == 1 ? Max.X - V.X : (Side == 2 ? V.Y - Min.Y : Max.Y - V.Y)); };
		TArray<FVector2D> N;
		for (int32 i = 0; i < P.Num(); ++i)
		{
			const FVector2D& A = P[i];
			const FVector2D& B = P[(i + 1) % P.Num()];
			const double Da = D(A), Db = D(B);
			if (Da >= 0.0) { N.Add(A); }
			if ((Da >= 0.0) != (Db >= 0.0)) { N.Add(FMath::Lerp(A, B, Da / (Da - Db))); }
		}
		P = MoveTemp(N);
	}
	if (P.Num() < 3) { return TArray<FVector2D>(); }
	FVector2D C = FVector2D::ZeroVector;
	for (const FVector2D& V : P) { C += V; }
	C /= P.Num();
	for (FVector2D& V : P) { V = C + (V - C) * (1.0 - Shrink); }
	return P;
}

void UA9NavigationWidget::NativeTick(const FGeometry& MyGeometry, float Dt)
{
	Super::NativeTick(MyGeometry, Dt);
	const UA9NavigationSubsystem* N = Source.Get();
	UWorld* World = GetWorld();
	const UA9CameraManager* Cam = World ? World->GetSubsystem<UA9CameraManager>() : nullptr;
	if (!N || !Cam) { Alpha = 0.f; return; }
	Dt = FMath::Min(Dt, 0.1f);
	const bool bShow = N->IsDisplayAllowed();
	Alpha = bShow ? FMath::Min(Alpha + Dt * 3.f, 1.f) : 0.f;   // sekansta anında gizlenir
	const uint8 Mode = static_cast<uint8>(Cam->GetMode());
	const float Goal = bPaintInside ? 0.f : 1.f;
	Edge = Mode != LastMode ? Goal : FMath::FInterpConstantTo(Edge, Goal, Dt, 5.f);
	LastMode = Mode;
	const FA9NavState& S = N->GetState();
	Cue = FMath::Vector2DInterpTo(Cue, S.Director, Dt, 6.f);

	// Arazi hedefi kapatıyor mu (saniyede 4 kez)?
	OccludeTimer -= Dt;
	if (bShow && S.Target == EA9NavTarget::Site && OccludeTimer <= 0.f)
	{
		OccludeTimer = 0.25f;
		const APlayerController* PC = GetOwningPlayer();
		if (PC && PC->PlayerCameraManager)
		{
			FCollisionQueryParams Q(SCENE_QUERY_STAT(A9Occlude), true);
			for (TActorIterator<ASpacecraftActor> It(World); It; ++It) { TArray<AActor*> A; It->GetAttachedActors(A, true, true); Q.AddIgnoredActor(*It); Q.AddIgnoredActors(A); break; }
			const FVector E = S.World + FVector(0, 0, 150.0);
			Occluded = World->LineTraceTestByChannel(PC->PlayerCameraManager->GetCameraLocation(), E, ECC_Visibility, Q) ? 1.f : 0.f;
		}
	}
}

int32 UA9NavigationWidget::NativePaint(const FPaintArgs& Args, const FGeometry& Geo, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bParentEnabled) const
{
	Layer = Super::NativePaint(Args, Geo, Cull, Out, Layer, Style, bParentEnabled);
	const UA9NavigationSubsystem* N = Source.Get();
	const UWorld* World = GetWorld();
	const APlayerController* PC = GetOwningPlayer();
	const UA9CameraManager* Cam = World ? World->GetSubsystem<UA9CameraManager>() : nullptr;
	if (!N || !PC || !PC->PlayerCameraManager || !Cam || Alpha <= 0.f) { return Layer; }
	const FVector2D Size(Geo.GetLocalSize());
	if (Size.X < 10.0 || Size.Y < 10.0) { return Layer; }
	const float H = static_cast<float>(Size.Y) / 1080.f;
	const EA9CameraMode Mode = Cam->GetMode();
	const bool bExterior = Cam->IsExterior();
	const int32 Level = N->GetLevel();
	const FA9NavState& S = N->GetState();
	const int32 L = Layer + 1;

	// ---- Kamera kipinin adı: kısa süre görünür ----
	const float Age = Cam->GetModeAge();
	if (Age < 2.8f)
	{
		const FPen P{ Geo, Out, L, Alpha * FMath::Clamp((2.8f - Age) / 0.6f, 0.f, 1.f), H };
		const double X = Size.X * 0.5, Y = Size.Y * 0.935;
		P.Text(FString::Printf(TEXT("CAM %d  %s"), static_cast<int32>(Mode) + 1, UA9CameraManager::ModeName(Mode)), FVector2D(X, Y), Ivory, 20.f, 0.5f);
		for (int32 i = 0; i < 5; ++i)
		{
			const FVector2D A(X + (i - 2) * 30.0 * H - 11.0 * H, Y + 20.0 * H);
			const bool bThis = i == static_cast<int32>(Mode);
			P.Seg(A, A + FVector2D(22.0 * H, 0), bThis ? Way : Ivory, bThis ? 3.f : 1.2f, bThis ? 1.f : (Cam->IsAvailable(static_cast<EA9CameraMode>(i)) ? 0.6f : 0.2f));
		}
	}
	if (Level <= 0) { Debug = TEXT("kapali"); return L + 2; }

	const FMinimalViewInfo& View = PC->PlayerCameraManager->GetCameraCacheView();
	const FQuat Rot = View.Rotation.Quaternion();
	const double Focal = Size.X * 0.5 / FMath::Tan(FMath::DegreesToRadians(View.FOV * 0.5));

	// ---- Çizim bölgesi ----
	TArray<FVector2D> Region;
	const ASpacecraftActor* Craft = nullptr;
	for (TActorIterator<ASpacecraftActor> It(World); It; ++It) { Craft = *It; break; }
	if (!Craft) { return L + 2; }
	if (bExterior)
	{
		Region = { FVector2D(Size.X * 0.045, Size.Y * 0.06), FVector2D(Size.X * 0.955, Size.Y * 0.06), FVector2D(Size.X * 0.955, Size.Y * 0.86), FVector2D(Size.X * 0.045, Size.Y * 0.86) };
	}
	else
	{
		TArray<FVector2D> Quad;
		for (const FVector& K : UA9CameraManager::WindowCorners())
		{
			const FVector V = Rot.UnrotateVector(Craft->GetActorLocation() + Craft->GetActorQuat().RotateVector(K) - View.Location);
			if (V.X < 5.0) { Quad.Reset(); break; }
			Quad.Add(FVector2D(Size.X * 0.5 + V.Y / V.X * Focal, Size.Y * 0.5 - V.Z / V.X * Focal));
		}
		if (Quad.Num() == 4)
		{
			const bool bHelmet = Mode == EA9CameraMode::Cockpit && UA9HelmetSubsystem::IsHelmetOn();
			const FVector2D M(Size.X * (bHelmet ? 0.05 : 0.02), Size.Y * (bHelmet ? 0.075 : 0.03));
			// Pencere görünüşünde alt pay kamera adına kalır.
			Region = ClipToRect(Quad, M, Size - FVector2D(M.X, Mode == EA9CameraMode::Window ? Size.Y * 0.11 : M.Y), 0.06f);
		}
	}
	double Top = 1.e9, Bottom = -1.e9;
	for (const FVector2D& P : Region) { Top = FMath::Min(Top, P.Y); Bottom = FMath::Max(Bottom, P.Y); }
	double X0, X1;
	if (Region.Num() < 3 || Bottom - Top < 120.0 * H || !Span(Region, (Top + Bottom) * 0.5, X0, X1) || X1 - X0 < 160.0 * H) { Debug = TEXT("cam kadrajda degil"); return L + 2; }

	const double Wide = X1 - X0;
	const float K = bExterior ? 1.2f : static_cast<float>(FMath::Clamp(Wide / (480.0 * H), 0.86, 1.25));
	const FPen P{ Geo, Out, L, Alpha, H * K };
	const double U = H * K;

	// ---- Pusula: araç yönü; kamera nereye bakarsa baksın aynı değer ----
	if (Level >= 2)
	{
		const double Y = Top + 34.0 * U;
		double A = 0.0, B = 0.0;
		Span(Region, Y + 16.0 * U, A, B);
		const double Cx = bExterior ? Size.X * 0.5 : (A + B) * 0.5;
		const double Half = FMath::Min((B - A) * 0.42, 250.0 * U);
		const double PerDeg = Half / 20.0;
		const int32 First = FMath::CeilToInt((S.Heading - 20.f) / 2.f) * 2;
		for (int32 D = First; D <= S.Heading + 20.f; D += 2)
		{
			const double X = Cx + (D - S.Heading) * PerDeg;
			const float Fade = FMath::Clamp(static_cast<float>((Half - FMath::Abs(X - Cx)) / (Half * 0.3)), 0.f, 1.f);
			const bool bTen = D % 10 == 0;
			P.Seg(FVector2D(X, Y), FVector2D(X, Y + (bTen ? 15.0 : 8.0) * U), Way, 1.3f, Fade);
			if (bTen) { P.Text(FString::Printf(TEXT("%03d"), FMath::RoundToInt(UA9NavigationSubsystem::NormalizeHeading(D)) % 360), FVector2D(X, Y - 11.0 * U), Way, 14.f, 0.5f, Fade); }
		}
		P.Line({ FVector2D(Cx - 6.0 * U, Y + 26.0 * U), FVector2D(Cx, Y + 18.0 * U), FVector2D(Cx + 6.0 * U, Y + 26.0 * U) }, Ivory);
		P.Text(FString::Printf(TEXT("HDG %03d"), FMath::RoundToInt(S.Heading) % 360), FVector2D(Cx, Y + 38.0 * U), Ivory, 15.f, 0.5f);
		if (S.Target != EA9NavTarget::None && !S.bLanded && S.GroundRangeM > 3.f)
		{
			// Hedef kerterizi: şeridin üstünde içi boş elmas; menzil dışındaysa uca yaslanır.
			const double X = Cx + FMath::Clamp(S.Relative * PerDeg, -Half, Half);
			const FVector2D O(X, Y + 21.0 * U);
			P.Line({ O + FVector2D(0, -5.0 * U), O + FVector2D(5.0 * U, 0), O + FVector2D(0, 5.0 * U), O + FVector2D(-5.0 * U, 0), O + FVector2D(0, -5.0 * U) }, Green, 1.6f);
			if (Level >= 3) { P.Text(FString::Printf(TEXT("BRG %03d"), FMath::RoundToInt(S.Bearing) % 360), FVector2D(Cx, Y + 55.0 * U), Green, 13.f, 0.5f, 0.9f); }
		}
	}

	// ---- Ölçülen değerler ----
	if (Level >= 2)
	{
		TArray<TPair<FString, FString>> Rows;
		Rows.Emplace(TEXT("ALT"), S.bAltitudeValid ? Metres(S.AltitudeM) : TEXT("NO RADAR"));
		if (S.Target == EA9NavTarget::Moon) { Rows.Emplace(TEXT("SPD"), FString::Printf(TEXT("%d M/S"), FMath::RoundToInt(S.HorizontalSpeed))); }
		else
		{
			Rows.Emplace(TEXT("V/S"), FString::Printf(TEXT("%+.1f M/S"), S.VerticalSpeed));
			Rows.Emplace(TEXT("DRIFT"), FString::Printf(TEXT("%.1f M/S"), S.HorizontalSpeed));
			if (S.Target == EA9NavTarget::Site)
			{
				Rows.Emplace(TEXT("SITE"), Metres(S.GroundRangeM));
				if (Level >= 3) { Rows.Emplace(TEXT("SLOPE"), FString::Printf(TEXT("%.1f DEG"), S.SiteSlopeDeg)); }
			}
		}
		const double Y = bExterior ? Size.Y * 0.66 : Top + FMath::Max((Bottom - Top) * 0.22, 104.0 * U);
		const double Step = 19.0 * U;
		double A = 0.0, B = 0.0;
		Span(Region, FMath::Min(Y + Step * Rows.Num(), Bottom - 1.0), A, B);
		const double X = A + 6.0 * U;
		for (int32 i = 0; i < Rows.Num(); ++i)
		{
			P.Text(Rows[i].Key, FVector2D(X, Y + i * Step), Way, 14.f);
			P.Text(Rows[i].Value, FVector2D(X + 56.0 * U, Y + i * Step), Ivory, 14.f);
		}
		if (!S.Status.IsEmpty()) { P.Text(S.Status, FVector2D(X, Y + (Rows.Num() + 0.4) * Step), S.bStatusGood ? Green : Red, 14.f); }
	}

	// ---- İniş koridoru: yere inen kapılar. 1960'ların optik nişangâhı gibi soluk ışık; yalnız yardımlı düzeyde ----
	if (Level >= 3 && N->Gates().Num() > 0)
	{
		auto Draw3 = [&](const FVector& A3, const FVector& B3, const FLinearColor& C, float W, float A)
		{
			FVector Va = Rot.UnrotateVector(A3 - View.Location), Vb = Rot.UnrotateVector(B3 - View.Location);
			if (Va.X < 20.0 && Vb.X < 20.0) { return; }
			if (Va.X < 20.0) { Va = FMath::Lerp(Va, Vb, (20.0 - Va.X) / (Vb.X - Va.X)); }
			if (Vb.X < 20.0) { Vb = FMath::Lerp(Vb, Va, (20.0 - Vb.X) / (Va.X - Vb.X)); }
			FVector2D A2(Size.X * 0.5 + Va.Y / Va.X * Focal, Size.Y * 0.5 - Va.Z / Va.X * Focal), B2(Size.X * 0.5 + Vb.Y / Vb.X * Focal, Size.Y * 0.5 - Vb.Z / Vb.X * Focal);
			if (ClipSeg(Region, A2, B2)) { P.Seg(A2, B2, C, W, A); }
		};
		const FLinearColor Tone = S.bStatusGood ? Ivory : FLinearColor(0.95f, 0.62f, 0.22f);      // yoldan sapınca kehribar; biçim de değişir: köşeler uzar
		const double Arm = S.bStatusGood ? 0.45 : 0.80;
		const TArray<UA9NavigationSubsystem::FGate>& Gates = N->Gates();
		const FVector Fwd = FRotator(0.0, Craft->GetActorRotation().Yaw, 0.0).Vector(), Side(-Fwd.Y, Fwd.X, 0.0);
		for (int32 g = 0; g < Gates.Num(); ++g)
		{
			const UA9NavigationSubsystem::FGate& G = Gates[g];
			const float A = FMath::Max(0.85f - 0.13f * g, 0.30f);
			for (int32 k = 0; k < 4; ++k)
			{
				const double Sx = k % 2 ? 1.0 : -1.0, Sy = k < 2 ? 1.0 : -1.0;
				const FVector K0 = G.At + (Side * Sx + Fwd * Sy) * G.Half;
				Draw3(K0, K0 - Side * Sx * G.Half * Arm, Tone, 1.5f, A);
				Draw3(K0, K0 - Fwd * Sy * G.Half * Arm, Tone, 1.5f, A);
			}
		}
		const TArray<FVector>& W = N->Path();
		for (int32 i = 3; i + 1 < W.Num(); i += 2) { Draw3(W[i], W[i + 1], Tone, 1.1f, 0.38f); }      // kesik çizgi: yolun kendisi
		constexpr double Foot = 450.0;                                                           // iniş ayaklarının açıklığı
		for (int32 i = 0; i < 20; ++i)
		{
			const double A0 = i / 20.0 * UE_TWO_PI, A1 = (i + 1) / 20.0 * UE_TWO_PI;
			Draw3(S.World + FVector(FMath::Cos(A0), FMath::Sin(A0), 0.0) * Foot + FVector(0, 0, 20), S.World + FVector(FMath::Cos(A1), FMath::Sin(A1), 0.0) * Foot + FVector(0, 0, 20), Green, 1.4f, 0.8f);
		}
	}

	// ---- Hedef işareti ----
	FA9MarkerSolution Sol;
	if (S.Target != EA9NavTarget::None && !S.bLanded)
	{
		// İşaret çevresindeki yazı cam kenarına taşmasın diye bölge biraz daraltılır.
		FVector2D C = FVector2D::ZeroVector;
		for (const FVector2D& V : Region) { C += V; }
		C /= Region.Num();
		TArray<FVector2D> Inner = Region;
		for (FVector2D& V : Inner) { V = C + (V - C) * 0.93; }
		Sol = UA9NavigationSubsystem::Solve(S.World, View.Location, Rot, View.FOV, Size, Inner);
		bPaintInside = Sol.bInside;
		if (bExterior && !Sol.bInside && Sol.Position.X < Size.X * 0.26 && Sol.Position.Y > Size.Y * 0.60) { Sol.Position.Y = Size.Y * 0.60; }   // ölçüm sütununun üstünde kalır
		const float In = 1.f - Edge, Dim = 1.f - 0.45f * Occluded;
		const FString Range = S.Target == EA9NavTarget::Moon ? FString::Printf(TEXT("ALT %s"), *Metres(S.RangeM)) : Metres(S.RangeM);
		// Yazı bölgenin içine doğru durur.
		const bool bLeft = Sol.Position.X > C.X;
		if (In > 0.02f)
		{
			const double Hs = 19.0 * U;
			P.Brackets(Sol.Position, static_cast<float>(Hs), static_cast<float>(8.0 * U), Ivory, 1.6f, In * Dim);
			for (int32 i = 0; i < 4; ++i)
			{
				const FVector2D D(i < 2 ? (i ? 1.0 : -1.0) : 0.0, i < 2 ? 0.0 : (i == 2 ? 1.0 : -1.0));
				P.Seg(Sol.Position + D * 5.0 * U, Sol.Position + D * 11.0 * U, Ivory, 1.3f, In * Dim);
			}
			const FVector2D T(Sol.Position.X + (bLeft ? -1.0 : 1.0) * (Hs + 9.0 * U), Sol.Position.Y);
			P.Text(S.Name, T + FVector2D(0, -9.0 * U), Ivory, 15.f, bLeft ? 1.f : 0.f, In * Dim);
			P.Text(Range, T + FVector2D(0, 9.0 * U), Ivory, 15.f, bLeft ? 1.f : 0.f, In * Dim);
		}
		if (Edge > 0.02f)
		{
			const FVector2D D = Sol.Direction, Side(-D.Y, D.X);
			const FVector2D O = Sol.Position;
			P.Line({ O - D * 9.0 * U + Side * 10.0 * U, O, O - D * 9.0 * U - Side * 10.0 * U }, Way, 2.f, Edge);
			const FVector2D T = O - D * 26.0 * U;
			const float Al = FMath::Abs(D.X) > 0.5 ? (D.X > 0.0 ? 1.f : 0.f) : 0.5f;
			const FVector2D Base = FMath::Abs(D.X) > 0.5 ? T : O - D * 38.0 * U;
			P.Text(S.Name, Base + FVector2D(0, -9.0 * U), Way, 14.f, Al, Edge);
			// Aşağı / yukarı bilgisi araca göredir (irtifa farkı), kameranın eğiminden etkilenmez.
			const TCHAR* Vertical = S.Target == EA9NavTarget::Site && FMath::Abs(S.HeightDiffM) > S.GroundRangeM ? (S.HeightDiffM < 0.f ? TEXT("  BELOW") : TEXT("  ABOVE")) : TEXT("");
			P.Text(Range + Vertical, Base + FVector2D(0, 9.0 * U), Ivory, 14.f, Al, Edge);
		}
	}

	// ---- Flight director: haç = aracın itki ekseni, halka = istenen eğim. Yalnız yardımlı düzeyde ----
	if (Level >= 3 && S.bDirector)
	{
		FVector2D O;
		if (bExterior) { O = FVector2D(Size.X * 0.875, Size.Y * 0.72); }   // araç kadrajın ortasında açık kalır
		else
		{
			const FVector V = Rot.UnrotateVector(Craft->GetActorQuat().RotateVector(FVector(1.0, 0.0, -0.13)));
			O = V.X > 0.05 ? FVector2D(Size.X * 0.5 + V.Y / V.X * Focal, Size.Y * 0.5 - V.Z / V.X * Focal) : FVector2D(-1.e4, 0.0);
		}
		double A = 0.0, B = 0.0;
		if (O.Y > Top + 60.0 * U && O.Y < Bottom - 30.0 * U && Span(Region, O.Y, A, B) && O.X > A + 60.0 * U && O.X < B - 60.0 * U)
		{
			for (int32 i = 0; i < 4; ++i)
			{
				const FVector2D D(i < 2 ? (i ? 1.0 : -1.0) : 0.0, i < 2 ? 0.0 : (i == 2 ? 1.0 : -1.0));
				P.Seg(O + D * 8.0 * U, O + D * 26.0 * U, Way, 1.6f);
			}
			P.Circle(O, static_cast<float>(5.0 * U), Way, 1.6f);
			const FVector2D Off = (FVector2D(Cue.X, -Cue.Y) * 5.5 * U).GetClampedToMaxSize(66.0 * U);
			const bool bNull = Cue.Size() < 1.5;
			const FLinearColor& Cc = bNull ? Green : Way;
			if (Off.Size() > 20.0 * U) { P.Seg(O + Off.GetSafeNormal() * 8.0 * U, O + Off - Off.GetSafeNormal() * 9.0 * U, Green, 1.2f, 0.8f); }
			P.Circle(O + Off, static_cast<float>(9.0 * U), Cc, 1.8f);
			FString Words;
			if (bNull) { Words = TEXT("HOLD ATTITUDE"); }
			else
			{
				if (FMath::Abs(Cue.Y) > 1.0) { Words = Cue.Y > 0.0 ? TEXT("LEAN FORWARD") : TEXT("LEAN BACK"); }
				if (FMath::Abs(Cue.X) > 1.0) { Words += (Words.IsEmpty() ? TEXT("LEAN ") : TEXT(" + ")) + FString(Cue.X > 0.0 ? TEXT("RIGHT") : TEXT("LEFT")); }
			}
			P.Text(Words, O + FVector2D(0, 84.0 * U), bNull ? Green : Ivory, 13.f, 0.5f, 0.95f);
		}
	}
	// Kanıt: kendi izdüşümümüz motorunkiyle aynı mı?
	FVector2D Engine(0, 0);
	const float Dpi = UWidgetLayoutLibrary::GetViewportScale(PC);
	const bool bEngine = S.Target != EA9NavTarget::None && PC->ProjectWorldLocationToScreen(S.World, Engine);
	Debug = FString::Printf(TEXT("isaret=%s (%.0f %.0f) yon=(%.2f %.2f) ortulu=%.0f motor=%s fark=%.2f px"), Sol.bInside ? TEXT("kadrajda") : (Sol.bInFront ? TEXT("kenarda") : TEXT("arkada")), Sol.Position.X, Sol.Position.Y, Sol.Direction.X, Sol.Direction.Y, Occluded,
		bEngine ? TEXT("var") : TEXT("yok"), bEngine && Sol.bInside ? (Engine / FMath::Max(Dpi, 0.01f) - Sol.Position).Size() * Dpi : -1.0);
	return L + 2;
}
