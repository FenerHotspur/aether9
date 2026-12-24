// A9ItvDesk.cpp - ITV-01 köprüsünün canlı ekranları: iki tüp ve on iki durum lambası. Her değer kayıttan okunur, süs yoktur.
// Yüzey 1024x512; bölgeler Tools/a9_iv_ares.py ile aynı: sol tüp (0,0,408,304), sağ tüp (416,0,408,304), lambalar (8+168i, 320+92j, 160x84).

#include "Itv/A9ItvOrbit.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Kismet/KismetRenderingLibrary.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Moonbase/A9BaseSim.h"
#include "Operations/A9Calendar.h"
#include "Operations/A9Operations.h"
#include "Operations/A9VectorPen.h"

void AA9ItvOrbit::BuildDesk()
{
	if (Desk) { return; }
	Desk = UKismetRenderingLibrary::CreateRenderTarget2D(this, 1024, 512, RTF_RGBA8_SRGB, FLinearColor::Black, false);
	if (!Desk) { return; }
	Desk->Filter = TF_Bilinear;
	int32 Found = 0;
	for (int32 r = 0; r < FMath::Min(2, Rooms.Num()); ++r)
	{
		UStaticMeshComponent* C = Rooms[r];
		for (int32 k = 0; C && k < C->GetNumMaterials(); ++k)
		{
			if (!GetNameSafe(C->GetMaterial(k)).Contains(TEXT("IV_Canli"))) { continue; }
			if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(k)) { D->SetTextureParameterValue(TEXT("Goruntu"), Desk); ++Found; }
		}
	}
	UE_LOG(LogTemp, Display, TEXT("[A9] ITV köprü ekranı: %d yüzey bağlandı"), Found);
	DeskClock = 0.f;
}

void AA9ItvOrbit::DrawDesk(float Dt)
{
	if (!Desk || HeadP.X < 0.0) { return; }          // yalnız köprüdeyken çizilir
	DeskClock -= Dt;
	if (DeskClock > 0.f) { return; }
	DeskClock = 0.25f;
	const FA9BaseRecord& B = A9LunarMemory::Get().Base;
	const FA9ItvRecord& I = B.Itv;
	const FLinearColor Green(0.10f, 0.80f, 0.30f), Dim(0.03f, 0.26f, 0.10f), Bright(0.45f, 1.f, 0.55f), Amber(1.f, 0.50f, 0.09f), Low(0.34f, 0.16f, 0.03f), Red(1.f, 0.10f, 0.05f), Lit(0.95f, 0.72f, 0.34f), Calm(0.30f, 0.75f, 0.35f), Dark(0.035f, 0.030f, 0.024f);
	const int32 Passed = static_cast<int32>(FMath::CountBits64(static_cast<uint32>(I.Tests)));
	FA9VectorPen N(1.f, 1.7f, 0.35f);
	// ---- sol tüp: gemi boydan boya; takılı parça dolu, bekleyen kesik çizgi. Boylar tersane tablosundan (m)
	N.Text(TEXT("ITV-01"), 18, 14, 20, Bright, 0, 1.4f);
	N.Text(FString::Printf(TEXT("%.0f T"), A9Yard::Tonnes(B)), 392, 14, 20, Bright, 2, 1.4f);
	const A9Yard::FPiece* P = A9Yard::Piece();
	double Lo = 1.0e9, Hi = -1.0e9;
	for (int32 k = 0; k < A9Yard::Pieces; ++k) { Lo = FMath::Min3(Lo, P[k].Front, P[k].Back); Hi = FMath::Max3(Hi, P[k].Front, P[k].Back); }
	const double Scale = 368.0 / FMath::Max(Hi - Lo, 1.0);
	for (int32 k = 0; k < A9Yard::Pieces; ++k)
	{
		const float X0 = 20.f + static_cast<float>((FMath::Min(P[k].Front, P[k].Back) - Lo) * Scale), X1 = 20.f + static_cast<float>((FMath::Max(P[k].Front, P[k].Back) - Lo) * Scale), H = 26.f + 5.f * (k % 3);
		if (k < I.Joined) { N.Fill(X0 + 1, 92.f - H, X1 - X0 - 2, 2 * H, Dim); N.Box(X0 + 1, 92.f - H, X1 - X0 - 2, 2 * H, Green, 1.6f); }
		else { const FVector2D A(X0 + 1, 92.f - H), C(X1 - 1, 92.f + H); N.Dash(A, FVector2D(C.X, A.Y), Dim, 5, 5); N.Dash(FVector2D(A.X, C.Y), C, Dim, 5, 5); N.Dash(A, FVector2D(A.X, C.Y), Dim, 5, 5); N.Dash(FVector2D(C.X, A.Y), C, Dim, 5, 5); }
	}
	auto Bar = [&](const TCHAR* Name, int32 Have, int32 Of, float Y)
	{
		N.Text(Name, 20, Y, 14, Green, 0, 1.2f);
		for (int32 k = 0; k < Of; ++k) { const float W = 200.f / Of; if (k < Have) { N.Fill(130 + k * W, Y - 2, W - 4, 18, Green); } else { N.Box(130 + k * W, Y - 2, W - 4, 18, Dim); } }
		N.Text(FString::Printf(TEXT("%d / %d"), Have, Of), 392, Y, 14, Bright, 2, 1.2f);
	};
	Bar(TEXT("PIECES"), I.Joined, A9Yard::Pieces, 152); Bar(TEXT("TANKS"), I.Loads, A9Yard::LoadCount, 184); Bar(TEXT("TESTS"), Passed, A9Yard::TestCount, 216);
	N.Wrap(A9Yard::StateText(B).ToUpper(), 20, 254, 370, 12, 18, Amber);
	// ---- sağ tüp: Ay çevresindeki yol ve Mars'a gidiş
	const FVector2D O(536, 150);
	N.Text(TEXT("NAVIGATION"), 434, 14, 14, Amber, 0, 1.2f);
	N.Circle(O, 62, Amber, 1.6f); N.Circle(O, 90, Low, 1.f);
	for (int32 k = 0; k < 36; ++k) { const double A = k * UE_DOUBLE_TWO_PI / 36.0; const FVector2D D(FMath::Sin(A), -FMath::Cos(A)); N.Line(O + D * 90.0, O + D * (k % 9 ? 95.0 : 101.0), Low); }
	// Alçak Ay yörüngesi yaklaşık 2 saatte bir tur: üs saatiyle ilerler.
	const double Turn = FMath::Frac(B.Hours / 2.0) * UE_DOUBLE_TWO_PI;
	const FVector2D S = O + FVector2D(FMath::Sin(Turn), -FMath::Cos(Turn)) * 90.0;
	N.Fill(S.X - 4, S.Y - 4, 8, 8, Amber); N.Line(O, S, Low);
	N.Text(TEXT("MOON"), O.X, O.Y - 7, 13, Low, 1);
	if (!bWindow)
	{
		// Pencere hesabı pahalıdır: gemiye her girişte bir kez.
		bWindow = true;
		const TArray<A9Orbit::FMarsTrip> W = A9Calendar::Windows(A9Ops::Today(B), 1);
		WindowText = W.Num() && W[0].bOk ? A9Ops::DateText(W[0].Depart).ToUpper() : FString(TEXT("NONE"));
		WindowDays = W.Num() && W[0].bOk ? static_cast<float>(W[0].Days) : 0.f;
		WindowWait = W.Num() && W[0].bOk ? static_cast<float>(W[0].Depart - A9Ops::Today(B)) : 0.f;
	}
	N.Text(TEXT("NEXT WAY TO MARS"), 652, 60, 12, Amber * 0.7f); N.Wrap(WindowText, 652, 80, 160, 17, 24, Amber);
	N.Text(TEXT("DAYS TO WAIT"), 652, 140, 12, Amber * 0.7f); N.Text(FString::Printf(TEXT("%.0f"), WindowWait), 652, 158, 24, Amber, 0, 1.4f);
	N.Text(TEXT("DAYS ON THE WAY"), 652, 200, 12, Amber * 0.7f); N.Text(FString::Printf(TEXT("%.0f"), WindowDays), 652, 218, 24, Amber, 0, 1.4f);
	N.Text(A9Ops::DateText(A9Ops::Today(B)).ToUpper(), 434, 272, 14, Amber, 0, 1.2f);
	// ---- lambalar
	const bool bWink = FMath::Fmod(FPlatformTime::Seconds(), 1.0) < 0.5;
	const A9Yard::EStep Step = static_cast<A9Yard::EStep>(I.Step);
	struct FLampRow { const TCHAR* A; const TCHAR* B; bool bOn; FLinearColor C; };
	const FLampRow L[12] = {
		{ TEXT("ALL PIECES"), TEXT("JOINED"), I.Joined >= A9Yard::Pieces, Calm }, { TEXT("TANKS"), TEXT("FULL"), I.Loads >= A9Yard::LoadCount, Calm }, { TEXT("TESTS"), TEXT("PASSED"), Passed >= A9Yard::TestCount, Calm },
		{ TEXT("READY"), TEXT("TO LEAVE"), A9Yard::Ready(B), Calm }, { TEXT("CARGO"), TEXT("FLYING"), Step == A9Yard::EStep::Flying, Lit }, { TEXT("ARM"), TEXT("MOVING"), Step == A9Yard::EStep::Arm, Lit },
		{ TEXT("TEST"), TEXT("RUNNING"), I.Test >= 0, Lit }, { TEXT("CARGO"), TEXT("WAITING"), Step == A9Yard::EStep::Waiting, Lit }, { TEXT("CREW"), TEXT("ABOARD"), People.Num() > 0, Lit },
		{ TEXT("SMOKE"), TEXT(""), I.FanStage == 1, Amber }, { TEXT("FIRE"), TEXT(""), I.FanStage == 2 && bWink, Red }, { TEXT("AIR FAN"), TEXT("STOPPED"), I.FanStage == 3, Amber } };
	for (int32 k = 0; k < 12; ++k)
	{
		const float X = 8.f + (k % 6) * 168.f, Y = 320.f + (k / 6) * 92.f;
		N.Fill(X, Y, 160, 84, L[k].bOn ? L[k].C * 0.9f : Dark);
		const FLinearColor T = L[k].bOn ? FLinearColor(0.02f, 0.012f, 0.008f) : FLinearColor(0.17f, 0.14f, 0.10f);
		N.Text(L[k].A, X + 80, Y + (L[k].B[0] ? 18 : 33), 18, T, 1, 1.5f); N.Text(L[k].B, X + 80, Y + 47, 18, T, 1, 1.5f);
	}
	UKismetRenderingLibrary::ClearRenderTarget2D(this, Desk, FLinearColor(0.002f, 0.004f, 0.003f));
	UCanvas* Canvas = nullptr;
	FVector2D Size;
	FDrawToRenderTargetContext Ctx;
	UKismetRenderingLibrary::BeginDrawCanvasToRenderTarget(this, Desk, Canvas, Size, Ctx);
	if (Canvas) { N.Flush(Canvas, false); }
	UKismetRenderingLibrary::EndDrawCanvasToRenderTarget(this, Ctx);
}
