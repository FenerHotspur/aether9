// A9ExpeditionOpening.cpp : SON YAYIN. Oyun 8 Kasım 1968 Cuma, 06.20'de çiftlik evinde başlar (Documentation/SON_YAYIN.md).
// Film değildir: her sahnede oyuncu yürür, dokunur, sürer. Kaçıran kaybetmez: her sahne bir süre sonra kendiliğinden de ilerler. Ekranda tuş yazısı yoktur.
// Babanın radyosundaki uğultu Ay'dan gelir: birim 0,9 sn; T (-), O (- - -), M (- -). Yalnız Ay gökteyken ve vericinin yeri güneşteyken duyulur.
// Ay'ın yeri o günün gerçek yeridir (Cape Kennedy, ephem ile): 06.20 azimut 283,7 yükseklik 40,6; 09.30 300,2 / 3,2; batış 09.51; doğuş 19.55 azimut 57.
// Sınama: a9.Sefer acilis <1-9>.

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Crew/A9CrewBody.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInterface.h"
#include "Media/A9MediaSet.h"
#include "Mission/A9FlightLog.h"
#include "Talk/A9TomVoice.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Open, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarOpening(TEXT("a9.Acilis"), 1, TEXT("Yeni oyunun açılışı (Son Yayın, 8 Kasım 1968): 0 kapalı, 1 bir kez, 2 her seferinde (sınama)."));
	const TCHAR* const OpenDone = TEXT("LastTransmission");
	const FVector2D Dish(92.0, -62.0);                      // izleme çanağı (A9ExpeditionScene.cpp CanakTaban)
	const FVector2D DishHolm(97.6, -59.6);
	const FVector HomeAxis(47.25, 2318.5, 0.0);             // evin ekseni: X arkaya (kuzey), Y sola (batı)
	FVector FromHome(double X, double Y, double Z = 0.0) { return FVector(HomeAxis.X - Y, HomeAxis.Y + X, Z); }
	FVector2D IntoHome(const FVector& P) { return FVector2D(P.Y - HomeAxis.Y, HomeAxis.X - P.X); }
	/** Pusula açısından dünya sapmasına: üssün kuzeyi 170 derecedir. */
	double SkyYaw(double Azimuth) { return FRotator::NormalizeAxis(170.0 + Azimuth); }
	const FVector2D Stove(10.32, -2.76), Phone(0.62, -4.85);      // Tools/a9_ei_ev_ici.py: demlik ve telefon
	const FVector RadioOut(-1.4, -16.6, 0.0);                      // akşam: kamyonetin kasasının ucunda
}

void AA9ExpeditionController::OpenStep(EOpen Next)
{
	const EOpen Was = Op.Step;
	Op.Step = Next; Op.For = 0.f; Op.Beat = 0; Op.Wait = 0.f; Op.Near = 0.f; Op.bHold = false;
	UE_LOG(LogA9Open, Display, TEXT("[A9] ACILIS %d -> %d"), static_cast<int32>(Was), static_cast<int32>(Next));
	if (!OpenHum) { OpenHum = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_OP_Ugultu")); }
	if (!OpenNoise) { OpenNoise = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_MD_Parazit")); }
	switch (Next)
	{
	case EOpen::Wake:
		// Karanlık, saat 06.20. Önce ses: aşağıdaki radyodan gelen uğultu.
		Fade(1.f, 1.f, 0.1f);
		MapFirst = -1.f;
		if (IsMapOpen()) { OpenMap(false); }
		bMorning = false; HomeFor = 0.f;
		Op.Hour = 0.60f;
		Op.MoonAz = 283.7; Op.MoonAlt = 40.6; Op.MoonRoll = 75.0;
		ParkRide(3, FromHome(-13.5, 4.5, 0.05), -90.0);        // kamyonet avluda, burnu yola
		PassIndoor(7);
		PutWalker(FromHome(2.0, -2.25));
		WalkYaw = static_cast<float>(FRotator::NormalizeAxis(260.0 - 90.0 + 150.0)); WalkPitch = 18.f;
		if (OpenHum) { OpenHum->Play(0.f); }
		break;
	case EOpen::Road: bMorning = false; break;
	case EOpen::Dish: Op.MoonAz = 298.6; Op.MoonAlt = 5.9; Op.MoonRoll = 61.0; break;
	case EOpen::Evening:
		Op.Hour = 1.f; Op.MoonAz = 57.0;      /* 19.45: güneş iki saat önce battı */ Op.MoonAlt = -0.6; Op.MoonRoll = -57.0;
		if (bDriving) { LeaveVan(); }
		if (WhichRoom() >= 0) { PassIndoor(-1); }
		ParkRide(3, FromHome(-3.6, -16.6, 0.05), -90.0);
		PutAtHome(-8.0, -13.6);
		WalkYaw = static_cast<float>(SkyYaw(50.0)); WalkPitch = 1.f;
		OpenRadio = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_MD_Radyo"), Tunnel, FTransform(FRotator(0.0, -(90.0 + 215.0), 0.0), FVector(FromHome(RadioOut.X, RadioOut.Y).X, -FromHome(RadioOut.X, RadioOut.Y).Y, 0.90) * 100.0), true);
		Fade(1.f, 0.f, 3.0f);
		break;
	default: break;
	}
}

/** Gökteki yeri, boyu ve eğikliği gerçektir: 0,49 derece. 20 km uzakta durur, gök kubbesinin önündedir. */
void AA9ExpeditionController::PlaceMoon()
{
	const bool bUp = Op.MoonAlt > -0.9 && Op.Step >= EOpen::Wake && Op.Step <= EOpen::Rise;
	if (!OpenMoon)
	{
		if (!bUp) { return; }
		OpenMoon = AddMesh(TEXT("/Engine/BasicShapes/Plane"), Root, FTransform::Identity, false);
		if (!OpenMoon) { return; }
		OpenMoon->SetUsingAbsoluteLocation(true); OpenMoon->SetUsingAbsoluteRotation(true); OpenMoon->SetUsingAbsoluteScale(true);
		OpenMoon->SetTranslucentSortPriority(-15);
		if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/EarthSide/Materials/M_OP_Ay.M_OP_Ay"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { OpenMoon->SetMaterial(0, M); }
		else { UE_LOG(LogA9Open, Error, TEXT("[A9] EKSIK MALZEME: M_OP_Ay")); }
	}
	OpenMoon->SetVisibility(bUp);
	if (!bUp || !Camera) { return; }
	const FVector D = FRotator(Op.MoonAlt, SkyYaw(Op.MoonAz), 0.0).Vector(), Right = FVector::CrossProduct(FVector::UpVector, D).GetSafeNormal(), Up = FVector::CrossProduct(D, Right);
	const double Q = FMath::DegreesToRadians(Op.MoonRoll);
	const FVector North = Up * FMath::Cos(Q) + Right * FMath::Sin(Q), East = Right * FMath::Cos(Q) - Up * FMath::Sin(Q);
	constexpr double Far = 2.0e6;
	OpenMoon->SetWorldLocationAndRotation(Camera->GetComponentLocation() + D * Far, FRotationMatrix::MakeFromXY(East, -North).ToQuat());
	OpenMoon->SetWorldScale3D(FVector(2.0 * Far * FMath::Tan(FMath::DegreesToRadians(0.245)) * 1.02 / 100.0));
	// Ufukta hava kalındır: ışığı söner ve kızarır.
	const float Low = static_cast<float>(FMath::Exp(-FMath::Max(Op.MoonAlt, 0.0) / 4.5));
	OpenMoon->SetCustomPrimitiveDataFloat(0, FMath::Lerp(1.f, 0.42f, Low));
	OpenMoon->SetCustomPrimitiveDataFloat(1, Low);
}

/** Aksel Holm: kendi bedeni 78 (Tools/a9_cs_kisi.py); yoksa yönetmeninki. */
void AA9ExpeditionController::PlaceHolm(float Dt, const FVector& At, double Yaw)
{
	if (!Tunnel) { return; }
	if (!Holm)
	{
		const int32 Who = AA9CrewBody::Has(78) ? 78 : 43;
		Holm = AA9CrewBody::Has(Who) ? GetWorld()->SpawnActor<AA9CrewBody>() : nullptr;
		if (Holm && !Holm->Init(Who)) { Holm->Destroy(); Holm = nullptr; }
		if (!Holm) { UE_LOG(LogA9Open, Error, TEXT("[A9] EKSIK MODEL: Holm")); return; }
	}
	const FTransform Frame(FRotator(0.0, -Yaw, 0.0), FVector(At.X, -At.Y, At.Z) * 100.0);
	const FTransform Spot = Frame * Tunnel->GetComponentTransform();
	const double T = GetWorld()->GetTimeSeconds();
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const FVector Eye = PC && PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : Spot.TransformPosition(FVector(300.0, 0.0, 165.0));
	const FVector You = Spot.InverseTransformPosition(Eye);
	const double Want = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(You.Y, You.X)), -110.0, 110.0);
	Op.Turn += static_cast<float>(FMath::Clamp(FMath::FindDeltaAngleDegrees(static_cast<double>(Op.Turn), Want) * 1.6, -50.0, 50.0) * Dt);
	FA9BodyAct Act;
	Act.Still = 1.f; Act.Stand = 1.f; Act.Bend = 5.f;                    // yaşlı bir sırt
	const FVector R = FRotator(0.0, Op.Turn + 90.0, 0.0).Vector(), F = FRotator(0.0, Op.Turn, 0.0).Vector();
	for (int32 s = 0; s < 2; ++s) { Act.Foot[s] = R * (s ? 11.0 : -11.0); }
	const bool bTalk = UA9TomVoice::Talking(this);
	if (bTalk) { Act.Hand[1] = F * (30.0 + 3.0 * FMath::Sin(T * 1.1)) + R * 16.0 + FVector(0.0, 0.0, 104.0 + 5.0 * FMath::Sin(T * 0.8)); Act.Use[1] = 0.8f; Act.Curl[1] = 0.35f; }
	Holm->SetPower(IsIndoors() ? 1.f : 1.05f);
	Holm->Place(Spot, FVector(0.0, 0.0, Holm->HipUp() - 1.5) + R * (1.8 * FMath::Sin(T * 0.27)), Op.Turn);
	Holm->Ground(Spot, FVector::ZeroVector, Op.Turn);
	Holm->Step(Dt, Eye, bTalk, bTalk ? FVector2D(FMath::Clamp(0.10 + 0.45 * FMath::Abs(FMath::Sin(T * 8.1)) * (0.5 + 0.5 * FMath::Sin(T * 2.9)), 0.0, 0.6), 0.4) : FVector2D::ZeroVector, Act);
}

FString AA9ExpeditionController::OpenUse() const
{
	if (!InOpening() || bDriving) { return FString(); }
	const FVector Me = InTunnelFrame(WalkAt);
	const FVector2D H = IntoHome(Me);
	if (Op.Step == EOpen::Kitchen || Op.Step == EOpen::Phone)
	{
		if (WhichRoom() != 6) { return FString(); }
		// Yakın olmak yetmez, oyuncu ona bakıyor olmalı.
		const double Look = FMath::DegreesToRadians(170.0 - WalkYaw);
		auto At = [&](const FVector2D& P, double Reach) { const FVector2D To = P - H; return To.Size() < Reach && (To.Size() < 0.6 || FVector2D::DotProduct(To.GetSafeNormal(), FVector2D(FMath::Cos(Look), FMath::Sin(Look))) > 0.70); };
		if (Op.Step == EOpen::Phone && Op.Beat == 0 && At(Phone, 1.7)) { return TEXT("Answer the telephone"); }
		if (!Op.bFence && At(FVector2D(4.35, -4.97), 2.1)) { return TEXT("Hit the radio"); }
		if (!Op.bCoffee && At(Stove, 2.0)) { return TEXT("Pour the coffee"); }
	}
	if (Op.Step == EOpen::Dish && Op.Beat >= 1 && Op.Beat < 4 && FVector2D::Distance(FVector2D(Me.X, Me.Y), Dish) < 7.4) { return TEXT("Hold: turn the dish"); }
	return FString();
}

/** Oyuncu dokundu. Tüketildiyse true. */
bool AA9ExpeditionController::UseOpen()
{
	const FString Use = OpenUse();
	if (Use.IsEmpty()) { return false; }
	if (Use.StartsWith(TEXT("Answer"))) { Op.Beat = 1; Op.Ring = 0.f; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_YK_Kapa"), 0.5f, 1.2f); UA9TomVoice::Play(this, TEXT("op_phone")); }
	else if (Use.StartsWith(TEXT("Hit"))) { Op.bFence = true; Op.Hush = 14.f; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_OP_Vur"), 0.8f); Op.Wait = 1.1f; }
	else if (Use.StartsWith(TEXT("Pour")))
	{
		Op.bCoffee = true;
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_OP_Kahve"), 0.6f);
		const FVector A = FromHome(8.90, -2.88);
		OpenCup = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_SL_Kupa"), Tunnel, FTransform(FRotator(0.0, 60.0, 0.0), FVector(A.X, -A.Y, 1.70) * 100.0), false);
		if (OpenCup) { OpenCup->SetLightingChannels(false, true, false); OpenCup->SetCustomPrimitiveDataFloat(0, 0.9f); OpenCup->SetCustomPrimitiveDataFloat(1, 0.f); }
		Op.Wait = 4.4f;
	}
	UE_LOG(LogA9Open, Display, TEXT("[A9] ACILIS dokunuldu: %s"), *Use);
	return true;
}

void AA9ExpeditionController::EndOpening()
{
	for (TObjectPtr<UAudioComponent>* C : { &OpenHum, &OpenNoise, &OpenCrank }) { if (*C) { (*C)->Stop(); (*C)->DestroyComponent(); *C = nullptr; } }
	for (TObjectPtr<UStaticMeshComponent>* C : { &OpenMoon, &OpenRadio, &OpenCup }) { if (*C) { (*C)->DestroyComponent(); *C = nullptr; } }
	if (Holm) { Holm->Destroy(); Holm = nullptr; }
	Op = FOpening();
}

FString AA9ExpeditionController::OpenText() const
{
	return FString::Printf(TEXT("ACILIS sahne %d vurus %d sure %.0f sinyal %.2f ay %.1f %.1f canak %.1f %.1f cit %d kahve %d, oda %d yer %.2f %.2f arac %d"), static_cast<int32>(Op.Step), Op.Beat, Op.For, Op.Signal, Op.MoonAz, Op.MoonAlt, TrackYaw[0], TrackPitch[0], Op.bFence ? 1 : 0, Op.bCoffee ? 1 : 0, WhichRoom(), InTunnelFrame(WalkAt).Y - 2318.5, 47.25 - InTunnelFrame(WalkAt).X, bDriving ? 1 : 0);
}

void AA9ExpeditionController::TickOpening(float Dt)
{
	if (!InOpening()) { return; }
	if (!bWalk || Phase != EA9ExPhase::Preflight) { EndOpening(); return; }
	if (IsMenuUp()) { return; }
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC || !Tunnel) { return; }
	Op.For += Dt;
	UA9TomVoice::Hush(this, 5.f);
	const bool bTalk = UA9TomVoice::Talking(this);
	const FVector Me = bDriving ? A9Base::CarAt() : InTunnelFrame(WalkAt);
	const FVector2D H = IntoHome(Me), You(Me.X, Me.Y);
	const int32 Spot = WhichRoom();
	Op.Hush = FMath::Max(Op.Hush - Dt, 0.f);
	// Avludaki duran kamyonet, sürülebilen kamyonetin kendisidir: ikisi birden görünmez.
	for (UStaticMeshComponent* C : HomePart) { if (C && C->IsVisible() && C->GetStaticMesh() && C->GetStaticMesh()->GetName() == TEXT("SM_EV_Kamyonet")) { C->SetVisibility(false); } }
	float Hum = 0.f, Noise = 0.f, Crank = 0.f;

	switch (Op.Step)
	{
	case EOpen::Wake:
		Hum = Spot == 7 ? 0.10f : 0.f; Noise = 0.02f;
		if (Op.Beat == 0 && Op.For > 2.2f) { Op.Beat = 1; Fade(1.f, 0.f, 3.2f); }      // 16 saniye karanlık "devasa bir boşluk" gibi duruyordu (sahip, 27 Aralık)
		if (Op.Beat == 1 && Op.For > 9.f) { Op.Beat = 2; UA9TomVoice::Play(this, TEXT("op_wake")); }
		if (Spot == 6) { OpenStep(EOpen::Kitchen); }
		else if (Spot != 7) { OpenStep(EOpen::Kitchen); }
		break;
	case EOpen::Kitchen:
	case EOpen::Phone:
	{
		// Uğultu babanın radyosundan gelir: yaklaşınca büyür, tepesine vurunca bir süre susar.
		const double Far = Spot == 6 ? FVector2D::Distance(H, FVector2D(4.35, -4.97)) : 12.0;
		Hum = Op.Hush > 0.f ? 0.f : static_cast<float>(0.42 / (1.0 + Far * Far / 7.0));
		Noise = Hum * 0.16f;
		if (Op.Wait > 0.f && (Op.Wait -= Dt) <= 0.f) { UA9TomVoice::Play(this, Op.bCoffee && Op.Beat == 0 && Op.Hush <= 9.f && !Op.bTruck ? TEXT("op_coffee") : TEXT("op_fence")); if (Op.Hush <= 9.f) { Op.bTruck = true; } }
		if (Op.Step == EOpen::Kitchen)
		{
			const bool bBoth = Op.bFence && Op.bCoffee && Op.Wait <= 0.f && !bTalk;
			Op.Near = bBoth ? Op.Near + Dt : 0.f;
			if (Op.Near > 5.f || Op.For > 170.f) { Op.bTruck = false; OpenStep(EOpen::Phone); }
			if (Spot < 0 && Op.For > 12.f && H.X < -20.0) { Op.bTruck = false; OpenStep(EOpen::Road); }
		}
		else if (Op.Beat == 0)
		{
			// Telefon iki saniye çalar, dört saniye susar; açılmazsa dokuzuncu çalışta vazgeçer.
			if (Op.Ring <= 0.f && Op.For < 54.f) { Op.Ring = 6.f; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_OP_Zil"), Spot == 6 ? static_cast<float>(0.85 / (1.0 + FVector2D::Distance(H, Phone) / 4.0)) : 0.12f); }
			Op.Ring -= Dt;
			if (Op.For > 60.f || H.X < -20.0) { OpenStep(EOpen::Road); }
		}
		else if (!bTalk && Op.For > 2.f) { PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_YK_Kapa"), 0.5f); OpenStep(EOpen::Road); }
		break;
	}
	case EOpen::Road:
		// Güneş yükselir, Ay alçalır: kapıdan üsse kadar iki saat akar.
		Op.Hour = FMath::Max(0.f, Op.Hour - Dt / 260.f);
		{ const double U = FMath::Clamp((-H.X - 20.0) / 2150.0, 0.0, 1.0); Op.MoonAz = FMath::Lerp(287.0, 297.1, U); Op.MoonAlt = FMath::Lerp(32.0, 8.7, U); Op.MoonRoll = FMath::Lerp(73.0, 63.0, U); }
		if (bDriving && !Op.bTruck && DriveStart > 3.f) { Op.bTruck = true; UA9TomVoice::Play(this, TEXT("op_truck")); }
		else if (Op.bTruck && !Op.bMoonSaid && !bTalk && H.X < -420.0) { Op.bMoonSaid = true; UA9TomVoice::Play(this, TEXT("op_moon")); }
		if (Spot == 4) { OpenStep(EOpen::Lobby); }
		else if (Spot == 3) { OpenStep(EOpen::Archive); }
		break;
	case EOpen::Lobby:
		if (Op.Beat == 0 && Op.For > 2.2f) { Op.Beat = 1; UA9TomVoice::Play(this, TEXT("op_lobby")); }
		if (Spot == 3) { OpenStep(EOpen::Archive); }
		break;
	case EOpen::Archive:
	{
		if (Spot != 3) { if (Op.Beat >= 5 || Op.For > 150.f) { OpenStep(EOpen::Dish); } break; }
		PlaceHolm(Dt, FVector(58.9 - 0.95, 104.0 - 2.05, 0.14), 55.0);
		if (bTalk) { Op.Wait = 0.f; break; }
		Op.Wait += Dt;
		// Susmalar metin kadar önemlidir: her cümlenin arkasında oda bir an durur.
		static const TCHAR* const Lines[] = { TEXT("op_holm1"), TEXT("op_holm2"), TEXT("op_holm3") };
		static const float Pause[] = { 2.4f, 2.2f, 4.2f };
		if (Op.Beat < 3) { if (Op.Wait > Pause[Op.Beat]) { UA9TomVoice::Play(this, Lines[Op.Beat]); ++Op.Beat; Op.Wait = 0.f; } }
		else if (Op.Wait > 1.0f) { Op.Beat = 5; }
		break;
	}
	case EOpen::Dish:
	{
		PlaceHolm(Dt, FVector(DishHolm.X, DishHolm.Y, 0.0), 195.0);
		const double Far = FVector2D::Distance(You, Dish);
		if (Op.Beat == 0) { if (Far < 9.0) { Op.Beat = 1; UA9TomVoice::Play(this, TEXT("op_dish")); } break; }
		// Ay'ın yönü sahnenin ekseninde: boyun ve baş ona göre döner.
		const FVector Way = Site->GetComponentTransform().InverseTransformVectorNoScale(FRotator(Op.MoonAlt, SkyYaw(Op.MoonAz), 0.0).Vector());
		const double Off = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(Way, FRotator(TrackPitch[0], TrackYaw[0], 0.0).Vector()), -1.0, 1.0)));
		const float Sky = static_cast<float>(FMath::SmoothStep(-0.6, 0.4, Op.MoonAlt));
		Op.Signal = static_cast<float>(FMath::Exp(-FMath::Square(Off / 4.2))) * Sky;
		const bool bHeld = Op.Beat < 4 && !OpenUse().IsEmpty() && (PC->IsInputKeyDown(EKeys::E) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Left) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Bottom));
		if (bHeld && !Op.bHold) { Op.bHold = true; Op.HoldAt = WalkAt; Op.HoldYaw = WalkYaw; Op.HoldPitch = WalkPitch; }
		if (!bHeld) { Op.bHold = false; }
		if (Op.bHold)
		{
			// El çarkta: bakmak yerine çanağı çevirir. Çark ağırdır, hızı sınırlıdır.
			const float Turn = FMath::Clamp(FMath::FindDeltaAngleDegrees(Op.HoldYaw, WalkYaw) * 0.55f, -11.f * Dt, 11.f * Dt), Lift = FMath::Clamp((WalkPitch - Op.HoldPitch) * 0.55f, -7.f * Dt, 7.f * Dt);
			const float Keys = (PC->IsInputKeyDown(EKeys::D) ? 1.f : 0.f) - (PC->IsInputKeyDown(EKeys::A) ? 1.f : 0.f), KeysUp = (PC->IsInputKeyDown(EKeys::W) ? 1.f : 0.f) - (PC->IsInputKeyDown(EKeys::S) ? 1.f : 0.f);
			TrackYaw[0] = FRotator::NormalizeAxis(TrackYaw[0] + FMath::Clamp(Turn + Keys * 9.f * Dt, -11.f * Dt, 11.f * Dt));
			TrackPitch[0] = FMath::Clamp(TrackPitch[0] + FMath::Clamp(Lift + KeysUp * 5.f * Dt, -7.f * Dt, 7.f * Dt), -1.f, 88.f);
			Crank = FMath::Min(1.f, (FMath::Abs(Turn) + FMath::Abs(Lift)) / FMath::Max(Dt, 0.001f) * 0.12f + 0.6f * FMath::Max(FMath::Abs(Keys), FMath::Abs(KeysUp)));
			WalkAt = Op.HoldAt; WalkSpeed = FVector::ZeroVector; WalkYaw = Op.HoldYaw; WalkPitch = Op.HoldPitch;
		}
		Noise = 0.17f * (1.f - 0.75f * Op.Signal); Hum = 0.75f * Op.Signal;
		if (Op.Beat == 1 && !bTalk) { Op.Beat = 2; Op.For = 0.f; }
		if (Op.Beat == 2)
		{
			Op.Good = Op.Signal > 0.72f ? Op.Good + Dt : FMath::Max(Op.Good - Dt, 0.f);
			// Bulamayan yalnız bırakılmaz: bir dakika sonra Ay'ın yönü kendini belli eder, çanak yavaşça çekilir.
			if (Op.For > 60.f && Op.bHold) { TrackYaw[0] += FMath::Clamp(FMath::FindDeltaAngleDegrees(TrackYaw[0], static_cast<float>(Way.Rotation().Yaw)), -6.f * Dt, 6.f * Dt); TrackPitch[0] = FMath::FInterpConstantTo(TrackPitch[0], static_cast<float>(Op.MoonAlt), Dt, 4.f); }
			if (Op.Good > 7.f) { Op.Beat = 3; Op.For = 0.f; UA9TomVoice::Play(this, TEXT("op_signal")); }
		}
		else if (Op.Beat == 3)
		{
			// Bulunan sinyal kaçmaz: oyuncu bıraksa da çanak Ay'ı izler.
			TrackYaw[0] += FMath::Clamp(FMath::FindDeltaAngleDegrees(TrackYaw[0], static_cast<float>(Way.Rotation().Yaw)), -2.f * Dt, 2.f * Dt);
			TrackPitch[0] = FMath::FInterpConstantTo(TrackPitch[0], static_cast<float>(Op.MoonAlt), Dt, 1.f);
			if (!bTalk && Op.For > 4.f) { Op.Beat = 4; Op.For = 0.f; }
		}
		else if (Op.Beat == 4)
		{
			// 09.51: Ay batar, ses kesilir.
			Op.MoonAlt -= Dt * 0.17; Op.MoonAz += Dt * 0.10;
			TrackPitch[0] = FMath::FInterpConstantTo(TrackPitch[0], FMath::Max(static_cast<float>(Op.MoonAlt), -1.f), Dt, 1.f);
			if (Op.MoonAlt < -0.8) { Op.Wait += Dt; if (Op.Wait > 3.6f) { Op.Beat = 5; Op.Wait = 0.f; UA9TomVoice::Play(this, TEXT("op_set")); } }
		}
		else if (Op.Beat == 5 && !bTalk) { Op.Wait += Dt; if (Op.Wait > 3.f) { Op.Beat = 6; Op.Wait = 0.f; Fade(0.f, 1.f, 3.f); } }
		else if (Op.Beat == 6) { Op.Wait += Dt; if (Op.Wait > 4.f) { if (Holm) { Holm->Destroy(); Holm = nullptr; } OpenStep(EOpen::Evening); } }
		break;
	}
	case EOpen::Evening:
		Noise = 0.05f;
		if (Op.Beat == 0 && Op.For > 9.f) { Op.Beat = 1; UA9TomVoice::Play(this, TEXT("op_home")); }
		if (Op.Beat == 1 && !bTalk && Op.For > 24.f) { OpenStep(EOpen::Rise); }
		break;
	case EOpen::Rise:
	{
		// 19.55. Kimse konuşmaz. Ay ufuktan kalkar, radyo uğuldamaya başlar.
		Op.MoonAlt = FMath::Min(4.2, -0.6 + Op.For * 0.055); Op.MoonAz = 57.0 + (Op.MoonAlt + 0.6) * 0.62;
		const float Up = static_cast<float>(FMath::SmoothStep(0.1, 1.1, Op.MoonAlt));
		Hum = 0.50f * Up; Noise = 0.05f * (1.f - 0.6f * Up);
		if (Up > 0.02f && Op.Beat == 0) { Op.Beat = 1; if (OpenHum) { OpenHum->Play(0.f); } }
		if (Op.Beat == 1 && Op.MoonAlt >= 4.2) { Op.Wait += Dt; if (Op.Wait > 12.f) { Op.Beat = 2; Op.Wait = 0.f; Fade(0.f, 1.f, 5.f); } }
		if (Op.Beat == 2) { Op.Wait += Dt; Hum = 0.50f; if (Op.Wait > 9.f) { Op.Beat = 3; } }
		if (Op.Beat == 3)
		{
			A9FlightLog::AddStat(OpenDone);
			UE_LOG(LogA9Open, Display, TEXT("[A9] ACILIS bitti"));
			EndOpening();
			StartAtHome(); MapFirst = 4.f;
			Fade(1.f, 0.f, 3.f);
			return;
		}
		break;
	}
	default: break;
	}
	if (OpenHum) { OpenHum->SetVolumeMultiplier(FMath::Max(Hum, 0.001f)); }
	if (OpenNoise) { OpenNoise->SetVolumeMultiplier(FMath::Max(Noise, 0.001f)); }
	if (Crank > 0.f && !OpenCrank) { OpenCrank = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_OP_Kol")); }
	if (OpenCrank) { OpenCrank->SetVolumeMultiplier(FMath::Max(0.55f * Crank, 0.001f)); }
	PlaceMoon();
	// Gözün odaklanması: oyuncu Ay'a bakarsa görüş yavaşça daralır, başını çevirince açılır. Kamera hiç zorlanmaz.
	if (Camera && !bDriving && (Op.Step == EOpen::Road || Op.Step == EOpen::Dish || Op.Step == EOpen::Rise) && Op.MoonAlt > 0.2)
	{
		const double Off = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(Camera->GetForwardVector(), FRotator(Op.MoonAlt, SkyYaw(Op.MoonAz), 0.0).Vector()), -1.0, 1.0)));
		OpenFocus = FMath::FInterpTo(OpenFocus, !Op.bHold && Off < 9.0 ? 1.f : 0.f, Dt, 0.9f);
	}
	else { OpenFocus = FMath::FInterpTo(OpenFocus, 0.f, Dt, 2.f); }
}

/** Yeni oyunda açılış oynanmadıysa başlar. */
static bool WantsOpening() { const int32 On = CVarOpening.GetValueOnGameThread(); return On > 1 || (On > 0 && A9FlightLog::GetStat(OpenDone) < 1.f); }
bool AA9ExpeditionController::TryOpening() { if (!WantsOpening()) { return false; } OpenStep(EOpen::Wake); return true; }
