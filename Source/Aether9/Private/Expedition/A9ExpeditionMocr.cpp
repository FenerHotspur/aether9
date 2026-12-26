// A9ExpeditionMocr.cpp : GÖREV KONTROL MERKEZİ (Tools/a9_gm_merkez.py), oda 12. Sahibin 26 Aralık paftaları: konsol, koltuk, projeksiyon, kulaklık.
// Projeksiyon süs değildir: dairesel yörüngedeki bir eğitim uydusunun izi, gerçek saatin gündüz-gece sınırı ve izleme istasyonlarının ufku hesaplanır; uydu ufka girince istasyon telsizden bildirir.
// Koltuk: E ile oturulur; döner, tekerlekle kayar, kulaklık takılınca telsiz yalnız sol kulaktan gelir (tek kulaklık).

#include "Expedition/A9ExpeditionRooms.h"

#include "Camera/CameraComponent.h"
#include "CanvasItem.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Expedition/A9ExpeditionController.h"
#include "Gamepad/A9Gamepad.h"
#include "Gamepad/A9PadGuide.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/KismetRenderingLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Operations/A9VectorPen.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Mocr, Log, All);

namespace
{
	const FVector2D ChairHome(-1.67, 0.79);                                       // Tools/a9_gm_merkez.py YER
	constexpr double ChairHomeYaw = -98.6, ChairR = 0.30;                         // model yüzü -Y; konsola (+X) bakar
	constexpr int32 MapW = 1536, MapH = 664;
	constexpr double LatSpan = 77.8, OrbitUp = 300.0, OrbitTilt = 28.5, EarthR = 6371.0, EarthMu = 398600.4;
	struct FStation { const TCHAR* Name; double Lat, Lon; };
	/** İzleme ağının gerçek yerleri; Cape Halcyon kurgusaldır, yeri burnun yeridir. */
	const FStation Stations[] = { { TEXT("CAPE HALCYON"), 28.5, -80.6 }, { TEXT("BERMUDA"), 32.3, -64.8 }, { TEXT("CANARY"), 27.8, -15.6 }, { TEXT("CARNARVON"), -24.9, 113.7 }, { TEXT("HAWAII"), 22.1, -159.7 }, { TEXT("GUAYMAS"), 27.9, -110.9 } };
	constexpr int32 StationN = UE_ARRAY_COUNT(Stations);
	struct FMocrState
	{
		double Yaw = ChairHomeYaw, Spin = 0.0, Lean = 0.0, LeanV = 0.0, LookYaw = 0.0, LookPitch = -4.0;
		FVector2D At = ChairHome, Speed = FVector2D::ZeroVector;
		float Next = 0.f, Pose = 0.f;
		int32 In = -1;                                                            // bitler: ufkunda uydu olan istasyonlar
		double Skip = 0.0;                                                        // deneme: saniye ileri
	} Mocr;
	double Period() { return 2.0 * UE_DOUBLE_PI * FMath::Sqrt(FMath::Cube(EarthR + OrbitUp) / EarthMu); }
	double NowSec() { return (FDateTime::UtcNow() - FDateTime(1969, 7, 1)).GetTotalSeconds() + Mocr.Skip; }
	/** Uydunun yer izi, derece. Dünya yörüngenin altında döner; düğümün kayması (J2) bu yükseklikte günde yaklaşık -7,4 derece. */
	FVector2D Below(double T)
	{
		const double U = FMath::Fmod(T / Period(), 1.0) * 2.0 * UE_DOUBLE_PI, I = FMath::DegreesToRadians(OrbitTilt);
		const double Lat = FMath::RadiansToDegrees(FMath::Asin(FMath::Sin(I) * FMath::Sin(U)));
		const double Lon = FMath::RadiansToDegrees(FMath::Atan2(FMath::Cos(I) * FMath::Sin(U), FMath::Cos(U))) - (360.0 / 86164.1 + 7.4 / 86400.0) * FMath::Fmod(T, 86164.1 * 365.0);
		return FVector2D(FRotator::NormalizeAxis(Lon), Lat);
	}
	double ArcDeg(double LonA, double LatA, double LonB, double LatB)
	{
		const double A = FMath::DegreesToRadians(LatA), B = FMath::DegreesToRadians(LatB), D = FMath::DegreesToRadians(LonA - LonB);
		return FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FMath::Sin(A) * FMath::Sin(B) + FMath::Cos(A) * FMath::Cos(B) * FMath::Cos(D), -1.0, 1.0)));
	}
	/** 5 derece yükselişte görüş yayı. */
	double Horizon() { const double E = FMath::DegreesToRadians(5.0); return FMath::RadiansToDegrees(FMath::Acos(EarthR / (EarthR + OrbitUp) * FMath::Cos(E)) - E); }
	FVector2D OnMap(double Lon, double Lat) { return FVector2D((Lon + 180.0) / 360.0 * MapW, (0.5 - Lat / (2.0 * LatSpan)) * MapH); }
	bool ChairFree(const FVector2D& P)
	{
		const double G = ChairR;
		if (FMath::Abs(P.Y) > 4.1 - G || P.X < -3.45 + G || P.X > 5.0 - G) { return false; }
		for (const double X0 : { 1.55, -1.25 }) { for (int32 k = 0; k < 4; ++k) { const double Y = -2.55 + 1.70 * k; if (P.X > X0 - 0.10 && P.X < X0 + 0.96 + G && FMath::Abs(P.Y - Y) < 0.56 + G * 0.8) { return false; } } }
		return true;
	}
}

bool AA9ExpeditionController::NearChair() const
{
	if (!A9Rooms::InMission() || bChair || !MocrPart.Num()) { return false; }
	const FVector L = InTunnelFrame(WalkAt);
	return FVector2D::Distance(A9Rooms::ToRoom(L.X, L.Y), Mocr.At) < 1.05;
}

void AA9ExpeditionController::SitInChair(bool bSit)
{
	if (bSit == bChair || (bSit && !NearChair())) { return; }
	bChair = bSit;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_SL_Gicirti"), 0.22f, bSit ? 1.35f : 1.55f);
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MD_Tik"), 0.5f, 0.7f);
	A9Gamepad::Kick(this, 0.25f, 0.08f, false);
	if (bSit) { Mocr.Pose = 0.f; Mocr.LookYaw = 0.0; Mocr.LookPitch = -4.0; Mocr.LeanV = 0.9; }
	UE_LOG(LogA9Mocr, Display, TEXT("[A9] KOLTUK %s"), bSit ? TEXT("oturuldu, kulaklik takili") : TEXT("kalkildi"));
}

void AA9ExpeditionController::DrawMission()
{
	if (!MocrBoard) { return; }
	const double T = NowSec();
	const FDateTime Utc = FDateTime::UtcNow() + FTimespan::FromSeconds(Mocr.Skip);
	// Güneşin altındaki nokta: eğiklik ve zaman denklemi (yaklaşık, 0,5 derece içinde).
	const double N = Utc.GetDayOfYear() - 1 + (Utc.GetHour() - 12) / 24.0, B = 2.0 * UE_DOUBLE_PI * (Utc.GetDayOfYear() - 81) / 364.0;
	const double Decl = -23.44 * FMath::Cos(2.0 * UE_DOUBLE_PI / 365.0 * (N + 10.0)), Eot = 9.87 * FMath::Sin(2.0 * B) - 7.53 * FMath::Cos(B) - 1.5 * FMath::Sin(B);
	const double SunLon = FRotator::NormalizeAxis(-15.0 * (Utc.GetTimeOfDay().GetTotalHours() - 12.0 + Eot / 60.0));

	FA9VectorPen P(1.f, 1.6f, 0.18f);
	const FLinearColor Line(0.62f, 0.74f, 0.50f), Dim(0.20f, 0.27f, 0.17f), Hot(1.00f, 0.72f, 0.26f), White(0.86f, 0.88f, 0.80f), Night(0.f, 0.f, 0.f, 0.52f);
	for (int32 i = 0; i < 96; ++i)                                               // gece: her boylam diliminde sınırdan kutba
	{
		const double Lon = -180.0 + (i + 0.5) * 3.75, H = FMath::Cos(FMath::DegreesToRadians(Lon - SunLon));
		const double Edge = FMath::RadiansToDegrees(FMath::Atan(-H / FMath::Tan(FMath::DegreesToRadians(FMath::Abs(Decl) < 0.3 ? 0.3 * FMath::Sign(Decl + 1.0e-6) : Decl))));
		const FVector2D E = OnMap(Lon, FMath::Clamp(Edge, -LatSpan, LatSpan));
		const float X = i * MapW / 96.f;
		if (Decl > 0.0) { P.Fill(X, E.Y, MapW / 96.f + 0.6f, MapH - E.Y, Night); } else { P.Fill(X, 0.f, MapW / 96.f + 0.6f, E.Y, Night); }
	}
	int32 In = 0;
	const FVector2D Now = Below(T);
	for (int32 i = 0; i < StationN; ++i)
	{
		const FStation& S = Stations[i];
		const bool bIn = ArcDeg(Now.X, Now.Y, S.Lon, S.Lat) < Horizon();
		In |= bIn ? 1 << i : 0;
		TArray<FVector2D> Ring;
		const double R = FMath::DegreesToRadians(Horizon()), La = FMath::DegreesToRadians(S.Lat);
		FVector2D Was = FVector2D::ZeroVector;
		for (int32 k = 0; k <= 40; ++k)
		{
			const double A = k * UE_DOUBLE_PI / 20.0, L2 = FMath::Asin(FMath::Sin(La) * FMath::Cos(R) + FMath::Cos(La) * FMath::Sin(R) * FMath::Cos(A));
			const double Lo = S.Lon + FMath::RadiansToDegrees(FMath::Atan2(FMath::Sin(A) * FMath::Sin(R) * FMath::Cos(La), FMath::Cos(R) - FMath::Sin(La) * FMath::Sin(L2)));
			const FVector2D Q = OnMap(FRotator::NormalizeAxis(Lo), FMath::RadiansToDegrees(L2));
			if (k && FMath::Abs(Q.X - Was.X) < MapW * 0.5) { P.Line(Was, Q, bIn ? Hot : Dim, bIn ? 2.6f : 1.5f); }
			Was = Q;
		}
		const FVector2D Q = OnMap(S.Lon, S.Lat);
		P.Fill(Q.X - 4.f, Q.Y - 4.f, 8.f, 8.f, bIn ? Hot : Line);
		P.Text(S.Name, Q.X, Q.Y + (i == 1 ? -26.f : 11.f), 15.f, bIn ? Hot : Line, i == 0 ? 2 : i == 1 ? 0 : 1, 1.4f);
	}
	FVector2D Was = OnMap(Below(T - Period()).X, Below(T - Period()).Y);
	for (int32 k = -119; k <= 240; ++k)                                          // geçen tur soluk, gelecek iki tur parlak
	{
		const FVector2D G = Below(T + k * Period() / 120.0), Q = OnMap(G.X, G.Y);
		if (FMath::Abs(Q.X - Was.X) < MapW * 0.5) { P.Line(Was, Q, k <= 0 ? Dim * 1.5f : (k <= 120 ? White : White * 0.45f), k > 0 && k <= 120 ? 2.4f : 1.5f); }
		Was = Q;
	}
	const FVector2D Q = OnMap(Now.X, Now.Y);
	for (int32 k = 0; k < 4; ++k) { P.Circle(Q, 3.f + 1.6f * k, Hot, 2.2f); }
	P.Circle(Q, 17.f, Hot, 2.f);
	P.Fill(0.f, 0.f, MapW, 44.f, FLinearColor(0.010f, 0.014f, 0.010f, 0.86f));
	P.Text(TEXT("NETWORK TRAINING PASS"), 22.f, 13.f, 19.f, Line, 0, 1.8f);
	P.Text(FString::Printf(TEXT("GMT %03d  %02d:%02d:%02d"), Utc.GetDayOfYear(), Utc.GetHour(), Utc.GetMinute(), Utc.GetSecond()), MapW * 0.5f, 11.f, 23.f, White, 1, 2.2f);
	P.Text(FString::Printf(TEXT("REV %d   %.1f %s  %.1f %s"), static_cast<int32>(FMath::Fmod(T / Period(), 1000.0)), FMath::Abs(Now.Y), Now.Y < 0.0 ? TEXT("S") : TEXT("N"), FMath::Abs(Now.X), Now.X < 0.0 ? TEXT("W") : TEXT("E")), MapW - 22.f, 13.f, 19.f, Line, 2, 1.8f);
	// Sıradaki temas: hesapla bulunur, 10 saniyelik adım.
	int32 Who = -1, Left = 0;
	for (int32 s = 10; s < 6000 && Who < 0; s += 10) { const FVector2D G = Below(T + s); for (int32 i = 0; i < StationN; ++i) { if (!(In & (1 << i)) && ArcDeg(G.X, G.Y, Stations[i].Lon, Stations[i].Lat) < Horizon()) { Who = i; Left = s; break; } } }
	P.Fill(0.f, MapH - 38.f, MapW, 38.f, FLinearColor(0.010f, 0.014f, 0.010f, 0.86f));
	if (Who >= 0) { P.Text(FString::Printf(TEXT("NEXT  %s  IN %02d:%02d"), Stations[Who].Name, Left / 60, Left % 60), 22.f, MapH - 28.f, 18.f, White, 0, 1.8f); }
	P.Text(FString::Printf(TEXT("%.0f KM   %.2f KM/S   %.1f MIN"), OrbitUp, FMath::Sqrt(EarthMu / (EarthR + OrbitUp)), Period() / 60.0), MapW - 22.f, MapH - 28.f, 18.f, Line, 2, 1.8f);

	UCanvas* Canvas = nullptr; FVector2D Size; FDrawToRenderTargetContext Ctx;
	UKismetRenderingLibrary::BeginDrawCanvasToRenderTarget(this, MocrBoard, Canvas, Size, Ctx);
	if (Canvas)
	{
		const double V = LatSpan / 180.0;
		if (MocrMap) { FCanvasTileItem M(FVector2D::ZeroVector, MocrMap->GetResource(), FVector2D(MapW, MapH), FVector2D(0.0, 0.5 - V), FVector2D(1.0, 0.5 + V), FLinearColor::White); M.BlendMode = SE_BLEND_Opaque; Canvas->DrawItem(M); }
		P.Flush(Canvas, false);
	}
	UKismetRenderingLibrary::EndDrawCanvasToRenderTarget(this, Ctx);

	// ---- ufka giren ve çıkan istasyon telsizden bildirir
	if (Mocr.In >= 0 && In != Mocr.In)
	{
		for (int32 i = 0; i < StationN; ++i)
		{
			const bool bIs = (In >> i) & 1, bWas = (Mocr.In >> i) & 1;
			if (bIs == bWas) { continue; }
			UE_LOG(LogA9Mocr, Display, TEXT("[A9] ISTASYON %s %s"), Stations[i].Name, bIs ? TEXT("gorus basladi") : TEXT("gorus bitti"));
			if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_GM_Ist_%d_%d.SW_GM_Ist_%d_%d"), i, bIs ? 1 : 0, i, bIs ? 1 : 0), nullptr, LOAD_NoWarn | LOAD_Quiet))
			{
				// Kulaklık takılıysa sol kulak; değilse odanın hoparlöründen, kısık.
				if (MocrVoice) { MocrVoice->Stop(); MocrVoice->DestroyComponent(); }
				MocrVoice = NewObject<UAudioComponent>(this);
				MocrVoice->bAllowSpatialization = bChair;
				MocrVoice->bAutoDestroy = false;
				MocrVoice->SetupAttachment(Camera);
				MocrVoice->SetRelativeLocation(FVector(0.0, -12.0, 0.0));
				MocrVoice->bOverrideAttenuation = true;
				MocrVoice->AttenuationOverrides.bAttenuate = false;
				MocrVoice->AttenuationOverrides.bSpatialize = bChair;
				MocrVoice->RegisterComponent();
				MocrVoice->SetSound(S);
				MocrVoice->SetVolumeMultiplier(bChair ? 0.80f : 0.34f);
				MocrVoice->Play();
			}
			else { UE_LOG(LogA9Mocr, Error, TEXT("[A9] EKSIK SES: SW_GM_Ist_%d_%d"), i, bIs ? 1 : 0); }
			break;
		}
	}
	Mocr.In = In;
}

void AA9ExpeditionController::TickMission(float Dt)
{
	if (!A9Rooms::InMission()) { if (bChair) { bChair = false; } MocrPart.Reset(); Mocr.In = -1; return; }
	if (!MocrPart.Num())
	{
		MocrPart.Add(AddRoomPart(TEXT("SM_GM_Koltuk"), FVector(Mocr.At.X, Mocr.At.Y, 0.0), 0.0));
		MocrPart.Add(AddRoomPart(TEXT("SM_GM_Ekran"), FVector::ZeroVector, 0.0));
		MocrPart.Add(AddRoomPart(TEXT("SM_GM_Cam"), FVector::ZeroVector, 0.0));
		for (UStaticMeshComponent* C : MocrPart) { if (C) { C->SetCustomPrimitiveDataFloat(0, 1.f); } else { UE_LOG(LogA9Mocr, Error, TEXT("[A9] EKSIK MODEL: gorev merkezi parcasi")); } }
		if (!MocrBoard) { MocrBoard = UKismetRenderingLibrary::CreateRenderTarget2D(this, MapW, MapH, RTF_RGBA8_SRGB, FLinearColor::Black, false); }
		if (!MocrMap) { MocrMap = LoadObject<UTexture2D>(nullptr, TEXT("/Game/Aether9/EarthSide/Textures/T_GM_Harita.T_GM_Harita"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!MocrMap) { UE_LOG(LogA9Mocr, Error, TEXT("[A9] EKSIK DOKU: T_GM_Harita")); } }
		if (UStaticMeshComponent* C = MocrPart[1]) { if (UMaterialInstanceDynamic* M = C->CreateDynamicMaterialInstance(0)) { M->SetTextureParameterValue(TEXT("Yansi"), MocrBoard); } }
		MocrYaw = MocrPart[0] ? MocrPart[0]->GetRelativeRotation().Yaw : 0.0;
		Mocr.Next = 0.f;
	}
	if ((Mocr.Next -= Dt) <= 0.f) { Mocr.Next = 1.f; DrawMission(); }                 // saat saniyede bir atar

	// ---- koltuk: fare ve çubuk bakışı çevirir, gövde 60 dereceden sonra koltuğu sürükler; ayakla itilince kayar
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (bChair && PC)
	{
		const bool bFree = !IsMenuUp();
		auto Down = [&](const FKey& K) { return bFree && PC->IsInputKeyDown(K); };
		auto Ax = [&](const FKey& K) { const float V = bFree ? PC->GetInputAnalogKeyState(K) : 0.f; return FMath::Abs(V) > 0.14f ? V : 0.f; };
		float Mx = 0.f, My = 0.f;
		if (bFree) { PC->GetInputMouseDelta(Mx, My); }
		Mocr.LookYaw += Mx * 1.6 + 110.0 * Dt * Ax(EKeys::Gamepad_RightX);
		Mocr.LookPitch = FMath::Clamp(Mocr.LookPitch + My * 1.6 + 80.0 * Dt * Ax(EKeys::Gamepad_RightY), -65.0, 45.0);
		const double Turn = (Down(EKeys::D) || Down(EKeys::Right) ? 1.0 : 0.0) - (Down(EKeys::A) || Down(EKeys::Left) ? 1.0 : 0.0) + Ax(EKeys::Gamepad_LeftX);
		const double Push = (Down(EKeys::W) || Down(EKeys::Up) ? 1.0 : 0.0) - (Down(EKeys::S) || Down(EKeys::Down) ? 1.0 : 0.0) + Ax(EKeys::Gamepad_LeftY);
		const double Over = FMath::Max(FMath::Abs(Mocr.LookYaw) - 60.0, 0.0) * FMath::Sign(Mocr.LookYaw);
		Mocr.Spin += (FMath::Clamp(Turn, -1.0, 1.0) * 260.0 + Over * 14.0) * Dt;
		Mocr.Spin *= FMath::Exp(-2.6 * Dt);                                      // yatağın sürtünmesi: bırakınca bir an daha döner
		const double Turned = Mocr.Spin * Dt;
		Mocr.Yaw -= Turned; if (FMath::Abs(Over) > 0.0) { Mocr.LookYaw -= Turned; }
		const double Facing = Mocr.Yaw + 90.0 - 180.0;                              // model yüzü -Y
		Mocr.Speed += FRotator(0.0, Facing, 0.0).Vector().GetSafeNormal2D().X * Push * 2.4 * Dt * FVector2D(1.0, 0.0) + FRotator(0.0, Facing, 0.0).Vector().Y * Push * 2.4 * Dt * FVector2D(0.0, 1.0);
		Mocr.Speed *= FMath::Exp(-1.9 * Dt);
		const FVector2D To = Mocr.At + Mocr.Speed * Dt;
		if (ChairFree(To)) { Mocr.At = To; }
		else { if (Mocr.Speed.Size() > 0.35) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_1"), 0.18f, 0.7f); A9Gamepad::Kick(this, 0.25f, 0.06f, false); } Mocr.Speed *= -0.25; Mocr.LeanV += 0.4; }
		Mocr.LeanV += (-46.0 * Mocr.Lean - 5.0 * Mocr.LeanV - Push * 1.6) * Dt;      // sırtın yayı
		Mocr.Lean = FMath::Clamp(Mocr.Lean + Mocr.LeanV * Dt, -0.05, 0.16);
		Mocr.Pose = FMath::FInterpTo(Mocr.Pose, 1.f, Dt, 5.f);
		if (UA9PadGuide::Wants(this))
		{
			UA9PadGuide::Offer(this, TEXT("Chair"), {
				{ { EKeys::Gamepad_LeftX }, TEXT("A / D"), TEXT("Turn the chair") },
				{ { EKeys::Gamepad_LeftY }, TEXT("W / S"), TEXT("Push with your feet") },
				{ { EKeys::Gamepad_FaceButton_Left }, TEXT("E"), TEXT("Stand up") } }, 2);
		}
		if (bFree && Mocr.Pose > 0.6f && (PC->WasInputKeyJustPressed(EKeys::E) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Left) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Right))) { StandFromChair(); }
	}
	else { Mocr.Speed = FVector2D::ZeroVector; Mocr.Spin *= FMath::Exp(-2.6 * Dt); Mocr.Yaw -= Mocr.Spin * Dt; }
	if (UStaticMeshComponent* C = MocrPart[0])
	{
		C->SetRelativeLocationAndRotation(A9Rooms::RoomUe(FVector(Mocr.At.X, Mocr.At.Y, 0.0)), FRotator(0.0, MocrYaw - Mocr.Yaw, 0.0));
		if (bChair && Camera)
		{
			const FTransform Base = C->GetComponentTransform();
			const FVector Eye = Base.TransformPosition(FVector(0.0, (-0.02 + 0.55 * Mocr.Lean) * -100.0, (1.19 - 0.10 * Mocr.Lean) * 100.0));
			const FRotator Front = Base.TransformVectorNoScale(FVector(0.0, 1.0, 0.0)).Rotation();      // kaynak -Y, Unreal'da +Y
			const FRotator R(Mocr.LookPitch + FMath::RadiansToDegrees(Mocr.Lean) * 0.5, Front.Yaw + Mocr.LookYaw, 0.0);
			const float K = FMath::Max(Mocr.Pose, 0.1f);
			Camera->SetWorldLocationAndRotation(FMath::Lerp(Camera->GetComponentLocation(), Eye, K), FQuat::Slerp(Camera->GetComponentQuat(), R.Quaternion(), K));
			Camera->SetFieldOfView(74.f);
			WalkYaw = Front.Yaw + Mocr.LookYaw; WalkPitch = Mocr.LookPitch;
		}
	}
}

/** Kalkınca koltuğun yanına basar: arkada yer varsa arkaya, yoksa yana. */
void AA9ExpeditionController::StandFromChair()
{
	const double Facing = Mocr.Yaw - 90.0;
	for (const double Off : { 180.0, 90.0, -90.0, 135.0, -135.0, 0.0 })
	{
		const FVector V = FRotator(0.0, Facing + Off, 0.0).Vector();
		const FVector2D P = Mocr.At + FVector2D(V.X, V.Y) * 0.62;
		if (!ChairFree(P)) { continue; }
		PutWalker(A9Rooms::ToTunnelOf(P));
		SitInChair(false);
		return;
	}
}

/** Deneme: a9.Sefer merkez K (0 otur/kalk, 1 durum, >1 saati K saniye ileri al). */
FString AA9ExpeditionController::MissionTest(int32 K)
{
	if (K == 0) { if (bChair) { StandFromChair(); } else { SitInChair(true); } }
	if (K > 1) { Mocr.Skip += K; Mocr.Next = 0.f; }
	const FVector2D G = Below(NowSec());
	return FString::Printf(TEXT("MERKEZ oturuyor %d, koltuk %.2f %.2f yon %.0f, uydu %.1f %.1f, periyot %.1f dk, ufuk %.1f, istasyon bitleri %d, parca %d"), bChair ? 1 : 0, Mocr.At.X, Mocr.At.Y, Mocr.Yaw, G.Y, G.X, Period() / 60.0, Horizon(), Mocr.In, MocrPart.Num());
}
