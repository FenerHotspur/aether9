// A9MarsCockpit.cpp

#include "Mars/A9MarsCockpit.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Kismet/KismetRenderingLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Operations/A9VectorPen.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9MarsCockpit, Log, All);

const FVector UA9MarsCockpit::EyeAt(-8.0, -42.0, 119.0);

namespace
{
	// yerlesim.json: panel yüzü 20 derece arkaya yatık.
	constexpr double PanelLean = 20.0, NeedleLength = 9.4;
	struct FDial { double Side, Up, R; };
	enum EDial { DAltitude, DSink, DThrust, DPressure, DTemp, DWind, DFuel, DialCount };
	const FDial Dials[DialCount] = { { -58, 33.4, 6.6 }, { -38.5, 33.4, 6.6 }, { -38.5, 17.2, 6.6 }, { -76, 33.4, 6.0 }, { -76, 17.6, 6.0 }, { -92.5, 33.4, 6.0 }, { -92.5, 17.6, 6.0 } };
	const FDial Cross = { -58, 17.2, 6.6 };
	constexpr double BallUp = 43.6, BallOut = -2.0, BallScale = 14.9 / 8.2;      // kulenin içindeki büyük küre
	const FVector LeverAt(22.0, -7.0, 54.0), StickAt(32.0, -42.0, 63.0), GuardAt(29.2, 8.5, 64.6), ButtonAt(24.0, 8.5, 65.2);

	const FVector PencilAt(46.0, -14.0, 148.0);      // orta dikmenin üstü, ön camların arasında
	constexpr double Cord = 0.18;                    // m, ipin ucundan kalemin ağırlık merkezine

	FQuat PanelTurn() { return FRotator(-PanelLean, 0.0, 0.0).Quaternion(); }
	FVector OnPanel(double Side, double Up, double Out = 0.0)
	{
		const double A = FMath::DegreesToRadians(PanelLean);
		return FVector(56.0, 0.0, 55.0) + FVector(0, 1, 0) * Side + FVector(FMath::Sin(A), 0, FMath::Cos(A)) * Up + FVector(-FMath::Cos(A), 0, FMath::Sin(A)) * Out;
	}
	/** Pilottan bakınca saat yönünde. */
	FQuat Dial(double Deg) { return PanelTurn() * FQuat(FVector(1, 0, 0), -FMath::DegreesToRadians(Deg)); }
	/** Dış hava: yüksekle soğur (2,5 K/km), yerde -28 derece; basınç yoğunluktan (CO2, 189 J/kgK). */
	double OutsideK(double H) { return 245.0 - 0.0025 * H; }
	double OutsideMbar(double H) { return A9MarsLanding::Density(H) * 189.0 * OutsideK(H) * 0.01; }
}

UStaticMeshComponent* UA9MarsCockpit::Part(const TCHAR* Name, const FVector& At, bool bShadow, TFunctionRef<void(UMaterialInstanceDynamic*)> Light)
{
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Mars/Kokpit/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { UE_LOG(LogA9MarsCockpit, Error, TEXT("[A9] EKSIK VARLIK: %s"), Name); return nullptr; }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(GetOwner());
	C->SetStaticMesh(M);
	C->SetMobility(EComponentMobility::Movable);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCastShadow(bShadow);
	C->SetupAttachment(this);
	C->SetRelativeLocation(At);
	C->RegisterComponent();
	for (int32 k = 0; k < C->GetNumMaterials(); ++k) { if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(k)) { Light(D); Mats.Add(D); } }
	All.Add(C);
	return C;
}

bool UA9MarsCockpit::Build(TFunctionRef<void(UMaterialInstanceDynamic*)> Light)
{
	Shell = Part(TEXT("SM_MC_Kokpit"), FVector::ZeroVector, true, Light);
	if (!Shell) { return false; }
	Part(TEXT("SM_MC_Cam"), FVector::ZeroVector, false, Light);
	UStaticMeshComponent* Screen = Part(TEXT("SM_MC_Ekran"), FVector::ZeroVector, false, Light);
	Ball = Part(TEXT("SM_MC_Kure"), OnPanel(0.0, BallUp, BallOut), false, Light);
	if (Ball) { Ball->SetRelativeScale3D(FVector(BallScale)); }
	Lever = Part(TEXT("SM_MC_GazKolu"), LeverAt, true, Light);
	Stick = Part(TEXT("SM_MC_Cubuk"), StickAt, true, Light);
	Guard = Part(TEXT("SM_MC_AcilKapak"), GuardAt, true, Light);
	Button = Part(TEXT("SM_MC_AcilDugme"), ButtonAt, false, Light);
	Pencil = Part(TEXT("SM_MC_Kalem"), PencilAt, false, Light);
	for (const FDial& D : Dials) { UStaticMeshComponent* N = Part(TEXT("SM_MC_Ibre"), OnPanel(D.Side, D.Up, 0.3), false, Light); if (N) { N->SetRelativeScale3D(FVector(D.R * 0.80 / NeedleLength)); } Needles.Add(N); }
	for (int32 k = 0; k < 2; ++k) { UStaticMeshComponent* N = Part(TEXT("SM_MC_Capraz"), OnPanel(Cross.Side, Cross.Up, 0.3 + 0.2 * k), false, Light); if (N) { N->SetRelativeScale3D(FVector(1.0, 1.0, 0.78)); } Bars.Add(N); }
	Tubes = UKismetRenderingLibrary::CreateRenderTarget2D(this, 1024, 512, RTF_RGBA8_SRGB, FLinearColor::Black, false);
	if (Tubes) { Tubes->Filter = TF_Bilinear; }
	if (Screen && Tubes) { if (UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(Screen->GetMaterial(0))) { D->SetTextureParameterValue(TEXT("Goruntu"), Tubes); } }
	for (UMaterialInstanceDynamic* D : Mats) { D->SetScalarParameterValue(TEXT("Isik"), 0.6f); }
	return true;
}

void UA9MarsCockpit::Show(bool bShow) { for (UStaticMeshComponent* C : All) { if (C && C->IsVisible() != bShow) { C->SetVisibility(bShow); } } }

void UA9MarsCockpit::NextLight()
{
	Lamp = (Lamp + 1) % 3;
	const float V = Lamp == 0 ? 0.f : Lamp == 1 ? 0.6f : 1.6f;
	for (UMaterialInstanceDynamic* D : Mats) { D->SetScalarParameterValue(TEXT("Isik"), V); }
}

bool UA9MarsCockpit::ThroughGlass(const FVector& Dir)
{
	// Ön üç cam: 100 cm ilerideki düzlemde güneşliğin üstü ve baş üstü panelinin altı.
	if (Dir.X < 0.25) { return false; }
	const double T = (100.0 - EyeAt.X) / Dir.X, Y = EyeAt.Y + Dir.Y * T, Z = EyeAt.Z + Dir.Z * T;
	return Z > 110.0 && Z < 152.0 && FMath::Abs(Y) < 104.0;
}

void UA9MarsCockpit::Work(float Dt, const FA9MarsPanel& P, const FQuat& Ship, TFunctionRef<double(double, double)> Ground)
{
	if (!Shell) { return; }
	const A9MarsLanding::FState& S = P.S;
	const FVector Ahead = FRotator(0.0, S.Yaw, 0.0).Vector(), Side(-Ahead.Y, Ahead.X, 0.0);
	// ---- ibreler: gerçek değer, kadranın ucunda durur; ibre biraz ağırdan gelir
	double V[DialCount];
	V[DAltitude] = P.Agl / 5000.0;
	V[DSink] = (S.V.Z + 150.0) / 180.0;
	V[DThrust] = P.bDown ? 0.0 : S.Throttle;
	V[DPressure] = OutsideMbar(P.Agl) / 12.0;
	V[DTemp] = (OutsideK(P.Agl) - 273.15 + 140.0) / 180.0;
	V[DFuel] = S.Fuel / A9MarsLanding::Tank;
	V[DWind] = 0.0;
	for (int32 k = 0; k < DialCount; ++k)
	{
		if (!Needles.IsValidIndex(k) || !Needles[k]) { continue; }
		if (k == DWind)
		{
			const double A = FMath::RadiansToDegrees(FMath::Atan2(-FVector::DotProduct(P.Wind, Side), -FVector::DotProduct(P.Wind, Ahead)));
			Shown[k] += FRotator::NormalizeAxis(static_cast<float>(A) - Shown[k]) * FMath::Min(1.f, Dt * 3.f);
			Needles[k]->SetRelativeRotation(Dial(Shown[k]));
			continue;
		}
		Shown[k] = FMath::FInterpTo(Shown[k], static_cast<float>(FMath::Clamp(V[k], -0.01, 1.01)), Dt, 6.f);
		Needles[k]->SetRelativeRotation(Dial(-135.0 + 270.0 * Shown[k]));
	}
	if (Bars.Num() == 2 && Bars[0] && Bars[1])
	{
		const double Scale = Cross.R * 0.93 * 0.78 / 60.0, R = FMath::Clamp(FVector::DotProduct(S.V, Side), -62.0, 62.0) * Scale, F = FMath::Clamp(FVector::DotProduct(S.V, Ahead), -62.0, 62.0) * Scale;
		Bars[0]->SetRelativeLocationAndRotation(OnPanel(Cross.Side + R, Cross.Up, 0.3), Dial(0.0));
		Bars[1]->SetRelativeLocationAndRotation(OnPanel(Cross.Side, Cross.Up + F, 0.5), Dial(90.0));
	}
	// ---- durum küresi dünyada durur, araç çevresinde döner
	if (Ball) { Ball->SetRelativeRotation(PanelTurn() * Ship.Inverse()); }
	Swing(Dt, P, Ship);
	// ---- kollar
	if (Lever) { Lever->SetRelativeRotation(FRotator(35.0 - 63.5 * (P.bDown ? 0.0 : S.Throttle), 0.0, 0.0)); }
	Tilt[0] = FMath::FInterpTo(Tilt[0], static_cast<float>(FMath::Clamp(P.In.Tilt.X, -1.0, 1.0)), Dt, 9.f);
	Tilt[1] = FMath::FInterpTo(Tilt[1], static_cast<float>(FMath::Clamp(P.In.Tilt.Y, -1.0, 1.0)), Dt, 9.f);
	if (Stick) { Stick->SetRelativeRotation(FQuat(FVector(0, 1, 0), FMath::DegreesToRadians(18.0 * Tilt[0])) * FQuat(FVector(1, 0, 0), -FMath::DegreesToRadians(18.0 * Tilt[1]))); }
	Lift = FMath::FInterpTo(Lift, P.bGuard ? 1.f : 0.f, Dt, 8.f);
	Press = FMath::FInterpTo(Press, P.bAbort ? 1.f : 0.f, Dt, 14.f);
	if (Guard) { Guard->SetRelativeRotation(FQuat(FVector(0, 1, 0), FMath::DegreesToRadians(105.0 * Lift))); }
	if (Button) { Button->SetRelativeLocation(ButtonAt - FVector(0, 0, 0.8 * Press)); }
	// ---- arazi ekranı: 500 m kare, birkaç nokta her karede
	const FVector2D Centre(S.Target.X, S.Target.Y);
	if (FVector2D::Distance(Centre, MapAt) > 60.0) { MapAt = Centre; MapNext = 0; }
	for (int32 q = 0; q < 6 && MapNext < Grid * Grid; ++q, ++MapNext) { Map[MapNext] = Ground(MapAt.X + (MapNext % Grid - Grid / 2) * 31.25, MapAt.Y + (MapNext / Grid - Grid / 2) * 31.25); }
	bMapFull |= MapNext >= Grid * Grid;
	const double Far = FVector::Dist2D(S.P, S.Target);
	if (Track.Num() == 0 || FVector2D::Distance(Track.Last(), FVector2D(Far, P.Agl)) > 25.0) { Track.Add(FVector2D(Far, P.Agl)); if (Track.Num() > 400) { Track.RemoveAt(0); } }
	Sweep = FMath::Fmod(Sweep + Dt * 140.f, 360.f);
	DrawIn -= Dt;
	if (DrawIn <= 0.f) { DrawIn = 1.f / 15.f; Draw(P); }
}

void UA9MarsCockpit::Swing(float Dt, const FA9MarsPanel& P, const FQuat& Ship)
{
	if (!Pencil || Dt <= 0.f) { return; }
	// Askı noktası gemiyle döner; ağırlık merkezi kabinin yaklaşık bir metre altındadır.
	const FVector Arm = (PencilAt + FVector(0, 0, 100.0)) * 0.01;
	if (!bSwung) { bSwung = true; WasShip = Ship; Bob = Ship.RotateVector(FVector(0, 0, -1)); PivotV = FVector::ZeroVector; }
	const FVector Now = (Ship.RotateVector(Arm) - WasShip.RotateVector(Arm)) / Dt;
	const FVector Turn = ((Now - PivotV) / Dt).GetClampedToMaxSize(25.0);
	PivotV = Now;
	WasShip = Ship;
	// Serbest cismin gördüğü çekim: gövdeye etkiyen itkinin tersi. Yerde gezegenin çekimi (3,71 m/s2).
	const FVector Pull = (P.bDown ? FVector(0, 0, -3.71) : -Ship.RotateVector(FVector(0, 0, 1)) * P.S.Load * 9.80665) - Turn;
	const int32 Steps = FMath::Clamp(FMath::CeilToInt32(Dt / 0.005f), 1, 20);
	const double H = static_cast<double>(Dt) / Steps;
	for (int32 k = 0; k < Steps; ++k)
	{
		BobV += (Pull - Bob * FVector::DotProduct(Pull, Bob)) / Cord * H;
		BobV *= FMath::Exp(-0.22 * H);                                        // ipin ve havanın sönümü
		Bob = (Bob + BobV * H).GetSafeNormal();
		BobV -= Bob * FVector::DotProduct(BobV, Bob);
	}
	Pencil->SetRelativeRotation(FQuat::FindBetweenNormals(FVector(0, 0, -1), Ship.Inverse().RotateVector(Bob)));
}

void UA9MarsCockpit::Draw(const FA9MarsPanel& P)
{
	if (!Tubes) { return; }
	const A9MarsLanding::FState& S = P.S;
	const FLinearColor Green(0.10f, 0.75f, 0.26f), Dim(0.04f, 0.30f, 0.11f), Bright(0.45f, 1.f, 0.55f), Amber(1.f, 0.42f, 0.06f), Red(0.95f, 0.06f, 0.03f), Dark(0.035f, 0.028f, 0.022f), Lit(0.20f, 0.85f, 0.28f);
	FA9VectorPen N(1.f, 1.7f, 0.35f);
	const FVector2D Ahead = FVector2D(FRotator(0.0, S.Yaw, 0.0).Vector()), Side(-Ahead.Y, Ahead.X);
	auto Local = [&](const FVector& W) { const FVector2D D(W.X - S.P.X, W.Y - S.P.Y); return FVector2D(FVector2D::DotProduct(D, Side), -FVector2D::DotProduct(D, Ahead)); };
	// ---- 1: iniş radarı, yukarıdan; burun yukarı
	{
		const FVector2D O(170, 176);
		const double Need = FMath::Max(Local(S.Target).Size(), Local(P.Fall).Size()) * 1.25;
		double Range = 100.0;
		while (Range < Need && Range < 6400.0) { Range *= 2.0; }
		for (int32 k = 1; k <= 4; ++k) { N.Circle(O, 33.f * k, k == 4 ? Green : Dim); }
		N.Line(O - FVector2D(132, 0), O + FVector2D(132, 0), Dim); N.Line(O - FVector2D(0, 132), O + FVector2D(0, 132), Dim);
		const double A = FMath::DegreesToRadians(Sweep);
		for (int32 k = 0; k < 9; ++k) { const double B = A - k * 0.05; N.Line(O, O + FVector2D(FMath::Sin(B), -FMath::Cos(B)) * 131.0, Green * (0.5f - 0.05f * k)); }
		const double K = 132.0 / Range;
		const FVector2D M = O + Local(S.Target).GetClampedToMaxSize(Range) * K, F = O + Local(P.Fall).GetClampedToMaxSize(Range) * K;
		N.Circle(M, 8.f, Bright, 1.4f); N.Line(M - FVector2D(13, 0), M + FVector2D(13, 0), Bright); N.Line(M - FVector2D(0, 13), M + FVector2D(0, 13), Bright);
		N.Line(F - FVector2D(6, 6), F + FVector2D(6, 6), Bright, 1.3f); N.Line(F - FVector2D(6, -6), F + FVector2D(6, -6), Bright, 1.3f);
		N.Text(FString::Printf(TEXT("RING %.0f M"), Range / 4.0), 12, 12, 13, Green); N.Text(P.Agl < 4000.0 && S.Up.Z > 0.35 ? TEXT("LOCK") : TEXT("NO TRACK"), 328, 12, 13, Bright, 2);
		N.Text(TEXT("O MARK  X YOUR PATH"), 170, 320, 11, Dim, 1);
	}
	// ---- 2: arazi: 500 m x 500 m; dik kareler üçgen
	if (bMapFull)
	{
		const double Base = Map[Grid * Grid / 2];
		auto At = [&](int32 X, int32 Y, double* Z = nullptr)
		{
			const FVector2D W((X - Grid / 2) * 31.25, (Y - Grid / 2) * 31.25);
			const double U = FVector2D::DotProduct(W, Side), V = FVector2D::DotProduct(W, Ahead), H = Map[Y * Grid + X] - Base, D = 1.0 / (1.0 + (V + 270.0) * 0.0009);
			if (Z) { *Z = H; }
			return FVector2D(340 + 170 + U * 0.60 * D, 292 - (V + 270.0) * 0.46 * D - H * 1.6 * D);
		};
		auto In = [](const FVector2D& Q) { return Q.X > 346.0 && Q.X < 674.0 && Q.Y > 30.0 && Q.Y < 306.0; };
		for (int32 y = 0; y < Grid; ++y)
		{
			for (int32 x = 0; x < Grid; ++x)
			{
				const FVector2D Q = At(x, y);
				if (x + 1 < Grid) { const FVector2D R = At(x + 1, y); if (In(Q) && In(R)) { N.Line(Q, R, Dim, 0.8f); } }
				if (y + 1 < Grid) { const FVector2D R = At(x, y + 1); if (In(Q) && In(R)) { N.Line(Q, R, Dim, 0.8f); } }
				if (x + 1 < Grid && y + 1 < Grid)
				{
					const double Dx = Map[y * Grid + x + 1] - Map[y * Grid + x], Dy = Map[(y + 1) * Grid + x] - Map[y * Grid + x];
					const FVector2D C = (Q + At(x + 1, y + 1)) * 0.5;
					if (FMath::Sqrt(Dx * Dx + Dy * Dy) / 31.25 > 0.176 && In(C) && In(C - FVector2D(0, 8))) { N.Path({ C + FVector2D(-4, 3), C + FVector2D(0, -5), C + FVector2D(4, 3) }, Green, 0.9f, true); }
				}
			}
		}
		const FVector2D M = At(Grid / 2, Grid / 2);
		TArray<FVector2D> E;
		for (int32 q = 0; q < 28; ++q) { const double A = q * UE_DOUBLE_TWO_PI / 28.0; E.Add(M + FVector2D(FMath::Cos(A) * 24.0, FMath::Sin(A) * 11.0)); }
		N.Path(E, Bright, 1.3f, true);
	}
	N.Text(TEXT("SITE 04-B"), 352, 12, 13, Green); N.Text(TEXT("500 M"), 668, 12, 13, Green, 2);
	N.Text(FString::Printf(TEXT("SLOPE %.0f"), P.Slope), 352, 320, 12, P.Slope > 10.0 ? Bright : Dim); N.Text(TEXT("OVER 10 DEGREES: A"), 668, 320, 10, Dim, 2);
	// ---- 3: iniş yolu: yükseklik ve uzaklık; kesikli = plan (A9MarsLander::Setup ile aynı eğri)
	{
		const FVector2D O(722, 296);
		auto At = [&O](double Far, double H) { return O + FVector2D(FMath::Min(Far, 4400.0) * 0.062, -FMath::Min(H, 2600.0) * 0.1); };
		N.Line(O, O + FVector2D(282, 0), Dim); N.Line(O, O - FVector2D(0, 262), Dim);
		for (int32 k = 1; k <= 4; ++k) { const FVector2D Q = At(k * 1000.0, 0.0); N.Line(Q, Q + FVector2D(0, 6), Green); N.Text(FString::FromInt(k), Q.X, Q.Y + 10, 11, Dim, 1); }
		for (int32 k = 1; k <= 2; ++k) { const FVector2D Q = At(0.0, k * 1000.0); N.Line(Q - FVector2D(6, 0), Q, Green); N.Text(FString::FromInt(k), Q.X - 12, Q.Y - 5, 11, Dim, 2); }
		for (int32 k = 0; k < 28; k += 2) { auto Plan = [&](double q) { const double F = 4200.0 * q / 28.0; return At(F, 45.0 + 2355.0 * FMath::Pow(q / 28.0, 1.12)); }; N.Line(Plan(k), Plan(k + 1), Green, 0.9f); }
		for (int32 k = 1; k < Track.Num(); ++k) { N.Line(At(Track[k - 1].X, Track[k - 1].Y), At(Track[k].X, Track[k].Y), Bright, 1.4f); }
		if (Track.Num()) { N.Circle(At(Track.Last().X, Track.Last().Y), 4.f, Bright, 1.5f); }
		N.Text(TEXT("KM HIGH"), 692, 12, 12, Green); N.Text(TEXT("KM TO THE MARK"), 1010, 320, 11, Dim, 2);
	}
	// ---- lambalar: yanan her lamba bir durumdur; sönük olan okunur ama karanlıktır
	const double Burn = A9MarsLanding::BurnTime(S);
	const bool bAuto = S.Mode == A9MarsLanding::EMode::Autopilot, bWink = FMath::Fmod(FPlatformTime::Seconds(), 0.4) < 0.2;
	struct FLampRow { const TCHAR* A; const TCHAR* B; bool bOn; FLinearColor C; };
	const FLampRow L[12] = {
		{ TEXT("RADAR"), TEXT("LOCK"), P.Agl < 4000.0 && S.Up.Z > 0.35, Lit }, { TEXT("LEGS"), TEXT("LOCKED"), true, Lit }, { TEXT("AUTO"), TEXT("PILOT"), bAuto, Lit },
		{ TEXT("MANUAL"), TEXT("FLIGHT"), !bAuto, Amber }, { TEXT("ENGINES"), TEXT("ON"), !P.bDown && S.Throttle > 0.01, Lit }, { TEXT("CONTACT"), TEXT(""), P.bDown, Lit },
		{ TEXT("SMALL"), TEXT("ENGINES"), P.Turning > 0.6, Amber }, { TEXT("GROUND"), TEXT("DUST"), P.bDust, Amber }, { TEXT("STEEP"), TEXT("GROUND"), P.Slope > 10.0, Amber },
		{ TEXT("MARK TOO"), TEXT("FAR"), S.bShort, Amber }, { TEXT("SINKING"), TEXT("TOO FAST"), P.bFast && bWink, Red }, { TEXT("FUEL"), TEXT("LOW"), Burn < 35.0 && (Burn > 15.0 || bWink), Burn < 15.0 ? Red : Amber } };
	for (int32 k = 0; k < 12; ++k)
	{
		const float X = 6.f + (k % 6) * 127.f, Y = 350.f + (k / 6) * 55.f;
		N.Fill(X, Y, 120, 49, L[k].bOn ? L[k].C * 0.85f : Dark);
		const FLinearColor T = L[k].bOn ? FLinearColor(0.01f, 0.01f, 0.01f) : FLinearColor(0.16f, 0.14f, 0.11f);
		N.Text(L[k].A, X + 60, Y + (L[k].B[0] ? 8 : 18), 13, T, 1, 1.25f); N.Text(L[k].B, X + 60, Y + 28, 13, T, 1, 1.25f);
	}
	// ---- sayılar
	N.Text(TEXT("RADAR ALT"), 14, 480, 15, Amber * 0.6f); N.Text(P.Agl < 4000.0 ? FString::Printf(TEXT("%.1f M"), P.Agl) : FString(TEXT("----")), 496, 472, 30, Amber, 2, 1.5f);
	const double Down = -S.V.Z, T = Down > 0.3 ? FMath::Min(P.Agl / Down, 899.0) : 0.0;
	N.Text(TEXT("GROUND AT THIS SPEED"), 526, 482, 12, Amber * 0.6f); N.Text(P.bDown ? FString(TEXT("DOWN")) : T > 0.0 ? FString::Printf(TEXT("%02d:%02d"), FMath::FloorToInt32(T / 60.0), FMath::FloorToInt32(FMath::Fmod(T, 60.0))) : FString(TEXT("--:--")), 860, 472, 30, Amber, 2, 1.5f);
	N.Text(P.bAbort ? TEXT("ABORT") : bAuto ? TEXT("PROG 64") : TEXT("PROG 66"), 1012, 477, 20, Amber, 2, 1.3f);

	UKismetRenderingLibrary::ClearRenderTarget2D(this, Tubes, FLinearColor(0.002f, 0.004f, 0.003f));
	UCanvas* Canvas = nullptr;
	FVector2D Size;
	FDrawToRenderTargetContext Ctx;
	UKismetRenderingLibrary::BeginDrawCanvasToRenderTarget(this, Tubes, Canvas, Size, Ctx);
	if (Canvas) { N.Flush(Canvas, false); }
	UKismetRenderingLibrary::EndDrawCanvasToRenderTarget(this, Ctx);
}
