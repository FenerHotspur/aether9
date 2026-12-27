// A9ExpeditionCompany.cpp : MAY yakıt şirketinin dünyadaki yüzü (sahibin isteği, 27 Aralık 2026 12:41). Beyni A9MaySim.h; burada garajlar, tankerler, şoförler, dolum ağızları, defter ve kayıt var.
// Tanker her zaman yoldadır: uzaktayken yalnız yeri hesaplanır, yaklaşınca aynı yerde görünür. Oyuncu boş duran bir tankere binebilir; inip uzaklaşınca şoför kaldığı yerden sürer.
// Eksen: tünel ekseni, metre, sağ elli. Garajın ekseni: x = tünelin +Y'si, y = yoldan içeri (Tools/a9_my_depo.py).

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Crew/A9CrewBody.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Expedition/A9ExpeditionCompany.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Media/A9Papers.h"
#include "Save/A9CampaignMeta.h"
#include "Save/A9SaveStore.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Company, Log, All);

namespace
{
	A9MayCo::FCompany Co;
	constexpr int32 FirstRide = 9, SaveForm = 1;
	const int32 ManIs[A9MayCo::Depots] = { 37, 38, 31 };      // şoförler: üssün kadrosundaki yüzler (kendi yüzleri sonra)
	const TCHAR* const Hull4[4] = { TEXT("SM_DV_MayKapi_L"), TEXT("SM_DV_MayKapi_R"), TEXT("SM_DV_MayKaput_L"), TEXT("SM_DV_MayKaput_R") };
	/** Garajın döşemesi, tünel ekseninde (m): yolun kenarına 8,5 cm'lik eğimle iner. */
	double DepotFloor(int32 i) { return i == 0 ? 0.105 : 0.255; }
	FVector2D DepotIn(int32 i, double X, double Y) { return FVector2D(Y - A9MayCo::DepotY(i), A9MayCo::MainX - A9MayCo::DoorIn - X); }
	FVector2D DepotOut(int32 i, double X, double Y) { return FVector2D(A9MayCo::MainX - A9MayCo::DoorIn - Y, A9MayCo::DepotY(i) + X); }
	const FVector DepotCap(-2.86, 1.35, 0.92);                 // garajın içindeki dolum ağzı
	const FVector BookAt(-2.45, 10.36, 0.765);                 // masanın üstünde defter
	/** Garajdan fazla olan katılar: tank havuzu, dolum ağzı, levhanın direkleri, variller (Tools/a9_my_depo.py -> kati.json). */
	const double DepotMore[][4] = { { -8.5, -4.6, 0.4, 6.8 }, { -3.05, -2.80, 1.20, 1.50 }, { 4.9, 5.1, -9.3, -9.1 }, { 4.9, 5.1, -6.3, -6.1 }, { 4.45, 5.65, -1.05, 0.2 } };
	double DepotH(int32 i) { return A9MayCo::DepotY(i) - 2318.5; }      // evin ekseninde boy
	FString Money(double D) { return FString::Printf(TEXT("%s$%s"), D < -0.5 ? TEXT("-") : TEXT(""), *FString::FormatAsNumber(FMath::RoundToInt32(FMath::Abs(D)))); }
	const TCHAR* const FuelName[3][A9MayCo::FuelCount] = {
		{ TEXT("gasoline"), TEXT("diesel"), TEXT("jet fuel"), TEXT("RP-1") }, { TEXT("benzin"), TEXT("diesel"), TEXT("jetbrændstof"), TEXT("RP-1") }, { TEXT("benzin"), TEXT("mazot"), TEXT("jet yakıtı"), TEXT("RP-1") } };      // dil sırası A9Papers::FRow: İngilizce, Danca, Türkçe
	const TCHAR* const ClientName[3][A9MayCo::Clients] = {
		{ TEXT("Filling station"), TEXT("Clinic"), TEXT("Fire house"), TEXT("Future City builders"), TEXT("Marlow farm"), TEXT("Cape motor pool"), TEXT("Railroad"), TEXT("Launch complex"), TEXT("Cape airfield") },
		{ TEXT("Tankstationen"), TEXT("Klinikken"), TEXT("Brandstationen"), TEXT("Future City byggeplads"), TEXT("Marlows gård"), TEXT("Basens værksted"), TEXT("Jernbanen"), TEXT("Affyringsrampen"), TEXT("Flyvepladsen") },
		{ TEXT("Benzin istasyonu"), TEXT("Sağlık ocağı"), TEXT("İtfaiye"), TEXT("Future City şantiyesi"), TEXT("Marlow çiftliği"), TEXT("Üssün garajı"), TEXT("Demiryolu"), TEXT("Fırlatma rampası"), TEXT("Havaalanı") } };
	const TCHAR* const DepotName[3][A9MayCo::Depots] = { { TEXT("Halcyon"), TEXT("Corn Road"), TEXT("Farm Road") }, { TEXT("Halcyon"), TEXT("Majsvejen"), TEXT("Gårdvejen") }, { TEXT("Halcyon"), TEXT("Mısır Yolu"), TEXT("Çiftlik Yolu") } };
	A9Papers::FRow Row(TCHAR Kind, const FString& En, const FString& Da, const FString& Tr) { A9Papers::FRow R; R.Kind = Kind; R.Said[0] = En; R.Said[1] = Da; R.Said[2] = Tr; return R; }
	FString Doing(int32 L, int32 i)
	{
		const A9MayCo::FTruck& T = Co.Truck[i];
		const TCHAR* const S[3][9] = {
			{ TEXT("in the garage"), TEXT("on the road, going home"), TEXT("on the road, going to load"), TEXT("on the road to"), TEXT("loading"), TEXT("delivering at"), TEXT("in for service"), TEXT("you have it"), TEXT("left standing") },
			{ TEXT("i garagen"), TEXT("på vej hjem"), TEXT("på vej for at laste"), TEXT("på vej til"), TEXT("laster"), TEXT("leverer hos"), TEXT("til eftersyn"), TEXT("du har den"), TEXT("efterladt") },
			{ TEXT("garajda"), TEXT("yolda, dönüyor"), TEXT("yolda, dolmaya gidiyor"), TEXT("yolda, gittiği yer:"), TEXT("doluyor"), TEXT("boşaltıyor:"), TEXT("bakımda"), TEXT("sende"), TEXT("yolda bırakılmış") } };
		using namespace A9MayCo;
		const int32 k = T.State == Player ? 7 : T.State == Left ? 8 : T.State == Service ? 6 : T.State == Fill || T.State == Unload ? 4 : T.State == Pump ? 5 : T.State == Drive ? (T.Goal == ToDepot ? 1 : T.Goal == ToRack ? 2 : 3) : 0;
		return (k == 3 || k == 5) && T.Who >= 0 ? FString(S[L][k]) + TEXT(" ") + ClientName[L][T.Who] : FString(S[L][k]);
	}
}

A9MayCo::FCompany& A9Company::Now() { return Co; }
FVector A9Company::DepotCapAt(int32 i) { const FVector2D P = DepotOut(i, DepotCap.X, DepotCap.Y); return FVector(P.X, P.Y, DepotFloor(i) + DepotCap.Z); }

// ---------------------------------------------------------------- yer
bool A9Base::DepotUp(double X, double Y, double& Up)
{
	if (X > A9MayCo::MainX || X < 20.0) { return false; }
	for (int32 i = 0; i < A9MayCo::Depots; ++i)
	{
		const FVector2D P = DepotIn(i, X, Y);
		if (P.Y >= 0.0 && P.Y < 11.0 && FMath::Abs(P.X) < 3.25) { Up = DepotFloor(i); return true; }
		if (P.Y < 0.0 && P.Y > -9.55 && FMath::Abs(P.X) < 3.6) { Up = DepotFloor(i) - (P.Y > -2.2 ? 0.045 * -P.Y / 2.2 : 0.045 + 0.040 * (-P.Y - 2.2) / 7.35); return true; }
	}
	return false;
}
bool A9Base::DepotRoof(double X, double Y) { for (int32 i = 0; i < A9MayCo::Depots; ++i) { const FVector2D P = DepotIn(i, X, Y); if (P.Y > -0.1 && P.Y < 11.0 && FMath::Abs(P.X) < 3.25) { return true; } } return false; }
bool A9Base::InDepot(double X, double Y) { for (int32 i = 0; i < A9MayCo::Depots; ++i) { const FVector2D P = DepotIn(i, X, Y); if (P.Y > -9.5 && P.Y < 13.0 && FMath::Abs(P.X) < 9.5) { return true; } } return false; }
bool A9Base::DepotHits(double X, double Y, double Grow)
{
	for (int32 i = 0; i < A9MayCo::Depots; ++i)
	{
		const FVector2D P = DepotIn(i, X, Y);
		if (FMath::Abs(P.X) > 11.0 || P.Y < -11.0 || P.Y > 13.0) { continue; }
		auto In = [&](double X0, double X1, double Y0, double Y1) { return P.X > X0 - Grow && P.X < X1 + Grow && P.Y > Y0 - Grow && P.Y < Y1 + Grow; };
		for (const TPair<FVector2D, FVector2D>& B : MayWalls()) { if (In(B.Key.X, B.Value.X, B.Key.Y, B.Value.Y)) { return true; } }
		for (const double (&B)[4] : DepotMore) { if (In(B[0], B[1], B[2], B[3])) { return true; } }
	}
	for (int32 c = 0; c < A9MayCo::Clients; ++c) { if (FMath::Square(X - A9MayCo::Client(c).PortX) + FMath::Square(Y - A9MayCo::Client(c).PortY) < FMath::Square(0.30 + Grow)) { return true; } }
	return false;
}
bool A9Base::DepotField(double A, double B, double C, double D)
{
	for (int32 i = 1; i < A9MayCo::Depots; ++i) { if (B > DepotH(i) - 11.9 && A < DepotH(i) + 11.9 && D > 6.0 && C < 29.0) { return true; } }
	return false;
}
void A9Base::DepotRim(TFunctionRef<void(double, double, double)> Add)
{
	for (int32 i = 1; i < A9MayCo::Depots; ++i) { const double H = DepotH(i); Add(H - 12.0, 29.0, 0.0); Add(H + 12.0, 9.6, -90.0); Add(H + 12.0, 27.0, -90.0); Add(H - 12.0, 9.6, 90.0); }
}
double A9Base::ClientStock(int32 Client, double Add)
{
	if (Client < 0 || Client >= A9MayCo::Clients) { return 0.0; }
	return Co.Stock[Client] = FMath::Clamp(Co.Stock[Client] + Add, 0.0, A9MayCo::Client(Client).Full);
}

// ---------------------------------------------------------------- kurulum
void AA9ExpeditionController::BuildCompany()
{
	if (!Tunnel || CompanyPart.Num()) { return; }
	if (!bCompany) { bCompany = true; LoadCompany(); }
	const FString Dir = TEXT("/Game/Aether9/EarthSide/Meshes/");
	auto Put = [&](const TCHAR* N, double X, double Y, double Up, double Yaw) -> UStaticMeshComponent*
	{
		UStaticMeshComponent* C = AddMesh(Dir + N, Tunnel, FTransform(FRotator(0.0, -Yaw, 0.0), FVector(X, -Y, Up) * 100.0), true);
		if (!C || !C->GetStaticMesh()) { UE_LOG(LogA9Company, Error, TEXT("[A9] EKSIK MODEL: %s"), N); }
		else { CompanyPart.Add(C); }
		return C;
	};
	for (int32 i = 0; i < A9MayCo::Depots; ++i)
	{
		const FVector2D O = DepotOut(i, 0.0, 0.0);
		if (UStaticMeshComponent* C = Put(TEXT("SM_MY_Oda"), O.X, O.Y, DepotFloor(i), 90.0)) { C->SetLightingChannels(false, true, false); C->SetCullDistance(60000.f); }
		const FVector2D B = DepotOut(i, BookAt.X, BookAt.Y);
		const int32 N = A9Papers::Find(TEXT("F_Pie"));
		if (N >= 0) { CompanyBook[i] = Put(*FPaths::GetBaseFilename(A9Papers::MeshPath(A9Papers::All()[N])), B.X, B.Y, DepotFloor(i) + BookAt.Z, 100.0); if (CompanyBook[i]) { CompanyBook[i]->SetLightingChannels(false, true, false); CompanyBook[i]->SetCustomPrimitiveDataFloat(0, 0.9f); CompanyBook[i]->SetCullDistance(4000.f); } }
	}
	for (int32 c = 0; c < A9MayCo::Clients; ++c)
	{
		const A9MayCo::FClientSpec& K = A9MayCo::Client(c);
		const double Up = A9Base::GroundUp(K.PortX, K.PortY);
		UStaticMeshComponent* C = Put(TEXT("SM_MY_Dolum"), K.PortX, K.PortY, Up, K.PortX > A9MayCo::MainX ? 180.0 : 0.0);
		if (C) { C->SetCullDistance(16000.f); }
		CompanyBob[c] = Put(TEXT("SM_MY_Seviye"), K.PortX, K.PortY, Up, K.PortX > A9MayCo::MainX ? 180.0 : 0.0);
		if (CompanyBob[c]) { CompanyBob[c]->SetCullDistance(5000.f); }
	}
	if (UStaticMeshComponent* C = Put(TEXT("SM_MY_Rampa"), A9MayCo::RackX, A9MayCo::RackY, A9Base::GroundUp(A9MayCo::RackX, A9MayCo::RackY), 180.0)) { C->SetCullDistance(26000.f); }
	if (UStaticMeshComponent* C = Put(TEXT("SM_MY_Cep"), A9MayCo::AirX, 116.6, A9Base::GroundUp(A9MayCo::AirX, 116.6), 0.0)) { C->SetCullDistance(26000.f); }
	for (int32 i = 0; i < A9MayCo::Depots; ++i)
	{
		for (const TCHAR* N : Hull4)
		{
			UStaticMeshComponent* C = RideMesh[FirstRide + i] ? AddMesh(Dir + N, RideMesh[FirstRide + i], FTransform::Identity, true) : nullptr;
			CompanyDoor.Add(C);
		}
	}
	UE_LOG(LogA9Company, Display, TEXT("[A9] SIRKET kuruldu: saat %.1f, kasa %.0f / %.0f / %.0f"), Co.Hour, Co.Depot[0].Cash, Co.Depot[1].Cash, Co.Depot[2].Cash);
}

void AA9ExpeditionController::ClearCompany()
{
	if (bCompany && CompanyPart.Num()) { SaveCompany(); }
	for (TArray<TObjectPtr<UStaticMeshComponent>>* L : { &CompanyDoor, &CompanyPart }) { for (UStaticMeshComponent* C : *L) { if (C) { C->DestroyComponent(); } } L->Reset(); }
	for (TObjectPtr<UStaticMeshComponent>& C : CompanyBob) { C = nullptr; }
	for (TObjectPtr<UStaticMeshComponent>& C : CompanyBook) { C = nullptr; }
	for (TObjectPtr<AA9CrewBody>& B : CompanyMan) { if (IsValid(B)) { B->Destroy(); } B = nullptr; }
	for (TObjectPtr<UAudioComponent>& A : CompanyVoice) { if (A) { A->Stop(); A->DestroyComponent(); A = nullptr; } }
	CompanyHear = -1;
}

// ---------------------------------------------------------------- her kare
void AA9ExpeditionController::TickCompany(float Dt)
{
	if (!Tunnel || !CompanyPart.Num() || Dt <= 0.f) { return; }
	const FVector Me = bDriving ? A9Base::CarAt() : bBike ? FVector(BikeNow.X, BikeNow.Y, 0.0) : InTunnelFrame(WalkAt);
	const int32 Launched = Co.Launches, Slipped = Co.Slips;
	for (int32 i = 0; i < A9MayCo::Depots; ++i)
	{
		A9MayCo::FTruck& T = Co.Truck[i];
		const int32 r = FirstRide + i;
		const bool bMine = bDriving && RideNow == r;
		if (bMine)
		{
			if (T.State != A9MayCo::Player) { Co.Board(i); UE_LOG(LogA9Company, Display, TEXT("[A9] SIRKET tanker %d oyuncuda, yuk %.0f L"), i, T.Cargo); }
			const FVector At = A9Base::CarAt();
			const double Go = FMath::Abs(DriveV) * Dt / 1000.0; T.Km += Go; T.Wear += Go;
			T.At = A9MayCo::Rear({ At.X, At.Y, A9Base::CarYaw() }); T.V = FMath::Abs(DriveV);
			T.Own = A9Base::RideTank(r, 0.0); CompanyLeft[i] = 0.f;
			continue;
		}
		if (T.State == A9MayCo::Player || T.State == A9MayCo::Left)
		{
			// Oyuncu indi: hortumla uğraşırken ya da yanındayken kimse direksiyona geçmez. Uzaklaşınca (45 m) ya da üç dakika sonra şoför devralır.
			const double Far = FVector2D::Distance(FVector2D(Me), FVector2D(T.At.X, T.At.Y));
			CompanyLeft[i] += Dt;
			const bool bHose = A9Company::HoseOn(r);
			if (!bHose && (Far > 45.0 || (CompanyLeft[i] > 180.f && Far > 6.0)) && (T.State == A9MayCo::Player || CompanyLeft[i] > 60.f))
			{
				CompanyLeft[i] = 0.f;
				const bool bBack = Co.Return(i);
				UE_LOG(LogA9Company, Display, TEXT("[A9] SIRKET tanker %d sofore gecti: %s"), i, bBack ? TEXT("suruyor") : TEXT("yoldan uzak, bekliyor"));
			}
			T.V = 0.0;
		}
		else if (FVector2D::Distance(FVector2D(Me), FVector2D(T.At.X, T.At.Y)) < 260.0 && T.State == A9MayCo::Drive)
		{
			// Önünde biri ya da bir araç var mı: gidiş yönünde, fren yolu kadar.
			int W = 0; T.Path.At(T.S, nullptr, &W);
			const double G = W < T.Path.N ? T.Path.Seg[W].Gear : 1;
			const FVector D = FRotator(0.0, T.At.Yaw, 0.0).Vector() * G, S(-D.Y, D.X, 0.0), Tip = FVector(T.At.X, T.At.Y, 0.0) + D * (G > 0.0 ? A9MayCo::Base + 0.82 : 1.92);
			bool bStop = false;
			const double Look = G > 0.0 ? 3.2 + T.V * T.V / 5.0 : 1.6;
			for (double A = 0.4; A < Look && !bStop; A += 0.7)
			{
				for (const double B : { -1.15, 0.0, 1.15 })
				{
					const FVector P = Tip + D * A + S * B;
					if ((!bDriving && !bBike && !bHeli && FVector::DistSquared2D(P, Me) < 0.75) || A9Base::RideSolid(P, 0.1, r) > 0.0 || TrafficAt(P, 0.1) != INDEX_NONE) { bStop = true; break; }
				}
			}
			T.bOut = bStop;
		}
		else { T.bOut = false; }
	}

	Co.Tick(Dt);

	int32 Hear = -1; double Best = 130.0;
	for (int32 i = 0; i < A9MayCo::Depots; ++i)
	{
		const double Far = FVector2D::Distance(FVector2D(Me), FVector2D(Co.Truck[i].At.X, Co.Truck[i].At.Y));
		CompanyTruck(i, Dt, Me);
		CompanyDriver(i, Dt, Far < 45.0);
		const bool bRun = Co.Truck[i].State == A9MayCo::Drive || Co.Truck[i].State == A9MayCo::Pump;
		if (bRun && Far < Best) { Best = Far; Hear = i; }
	}
	if (Hear != CompanyHear) { for (TObjectPtr<UAudioComponent>& A : CompanyVoice) { if (A) { A->Stop(); A->DestroyComponent(); A = nullptr; } } CompanyHear = Hear; CompanyWas = -1.0; }
	CompanySound(Dt, Me);

	for (int32 c = 0; c < A9MayCo::Clients; ++c)
	{
		if (!CompanyBob[c]) { continue; }
		const A9MayCo::FClientSpec& K = A9MayCo::Client(c);
		if (FMath::Abs(K.PortX - Me.X) > 60.0 || FMath::Abs(K.PortY - Me.Y) > 60.0) { continue; }
		CompanyBob[c]->SetRelativeLocation(FVector(K.PortX, -K.PortY, A9Base::GroundUp(K.PortX, K.PortY) + 0.62 * Co.Stock[c] / K.Full) * 100.0);
	}
	if (Co.Launches != Launched) { UE_LOG(LogA9Company, Display, TEXT("[A9] SIRKET yakitiyla firlatma %d"), Co.Launches); if (bWalk && WhichRoom() < 0) { StartSky(4, FVector::ZeroVector); } }
	if (Co.Slips != Slipped) { UE_LOG(LogA9Company, Display, TEXT("[A9] SIRKET firlatma ertelendi, rampada %.0f L"), Co.Stock[7]); }
	if ((CompanySave += Dt) > 60.f) { CompanySave = 0.f; SaveCompany(); }
	if (IsPaperOpen() && (CompanyWrite += Dt) > 1.f) { CompanyWrite = 0.f; WriteBook(); }
}

/** Tankerin görünen yeri: arazinin eğimine oturur, kapılar ve kaput onunla gider. */
void AA9ExpeditionController::CompanyTruck(int32 i, float Dt, const FVector& Me)
{
	const int32 r = FirstRide + i;
	UStaticMeshComponent* Hull = RideMesh[r];
	if (!Hull) { return; }
	const bool bMine = bDriving && RideNow == r;
	const A9MayCo::FTruck& T = Co.Truck[i];
	if (!bMine)
	{
		const A9MayCo::FPose F = A9MayCo::Front(T.At);
		double Yaw = 0.0; const FVector Was = A9Base::RidePlace(r, &Yaw), Now(F.X, F.Y, 0.0);
		double Full = 0.0; const double Has = A9Base::RideTank(r, 0.0, &Full);
		if (T.State != A9MayCo::Player && T.State != A9MayCo::Left) { A9Base::RideTank(r, T.Own - Has); }
		A9Base::MoveRide(r, Now, F.Yaw);
		const bool bSee = FVector::Dist2D(Me, Now) < 640.0 && WhichRoom() < 0;
		if (bSee && (!Hull->IsVisible() || FVector::DistSquared(Was, Now) > 1e-8))
		{
			const double A = A9Base::GroundUp(F.X, F.Y), B = A9Base::GroundUp(T.At.X, T.At.Y);
			Hull->SetRelativeLocationAndRotation(FVector(F.X, -F.Y, A) * 100.0, FRotator(FMath::RadiansToDegrees(FMath::Atan2(A - B, A9MayCo::Base)), -F.Yaw, 0.0));
		}
		if (Hull->IsVisible() != bSee) { Hull->SetVisibility(bSee, false); }
	}
	for (int32 k = 0; k < 4; ++k) { if (UStaticMeshComponent* C = CompanyDoor.IsValidIndex(i * 4 + k) ? CompanyDoor[i * 4 + k] : nullptr) { if (C->IsVisible() != Hull->IsVisible()) { C->SetVisibility(Hull->IsVisible()); } } }
}

/** Şoför: sürerken direksiyonda, dolumda dolabın başında, garajda kapının yanında. Oyuncu tankeri alınca görünmez. */
void AA9ExpeditionController::CompanyDriver(int32 i, float Dt, bool bNear)
{
	const A9MayCo::FTruck& T = Co.Truck[i];
	const bool bWant = bNear && bWalk && !IsIndoors() && T.State != A9MayCo::Player && T.State != A9MayCo::Left;
	if (!bWant) { if (IsValid(CompanyMan[i])) { CompanyMan[i]->Destroy(); } CompanyMan[i] = nullptr; return; }
	if (!IsValid(CompanyMan[i]))
	{
		AA9CrewBody* B = GetWorld()->SpawnActor<AA9CrewBody>();
		if (!B || !B->Init(ManIs[i])) { if (B) { B->Destroy(); } return; }
		if (UPrimitiveComponent* Skin = Cast<UPrimitiveComponent>(B->GetRootComponent())) { Skin->SetCastShadow(true); }
		CompanyMan[i] = B;
	}
	AA9CrewBody* B = CompanyMan[i];
	const FTransform RoomNow = Tunnel->GetComponentTransform();
	const A9MayCo::FPose F = A9MayCo::Front(T.At);
	const double Up = A9Base::GroundUp(F.X, F.Y);
	const FRotator Turn(0.0, F.Yaw, 0.0);
	auto On = [&](double X, double Y, double Z) { const FVector P = FVector(F.X, F.Y, 0.0) + Turn.RotateVector(FVector(X, Y, 0.0)); return FVector(P.X, -P.Y, Up + Z) * 100.0; };
	FA9BodyAct Act; Act.Still = 1.f;
	if (T.State == A9MayCo::Drive)
	{
		const FVector Hips = On(-1.36, 0.405, 1.50);
		Act.Sit = 1.f; Act.Bend = 4.f;
		const double Spin = FMath::Sin(T.K * 9.0) * 0.10;
		Act.Hand[0] = On(-0.98, 0.405 + 0.17, 1.80 + Spin); Act.Hand[1] = On(-0.98, 0.405 - 0.17, 1.80 - Spin); Act.Use[0] = Act.Use[1] = 1.f; Act.Curl[0] = Act.Curl[1] = 0.85f;
		B->Place(RoomNow, Hips, static_cast<float>(-F.Yaw));
		B->SetPower(0.55f);
		B->Step(Dt, RoomNow.TransformPosition(On(20.0, 0.4 - 160.0 * T.K, 1.9)), false, FVector2D::ZeroVector, Act);
		return;
	}
	// Ayakta: iki ayak yerde; bakışı işine, yanından geçene döner.
	const bool bWork = T.State == A9MayCo::Pump || T.State == A9MayCo::Fill || T.State == A9MayCo::Unload;
	const double Side = T.State == A9MayCo::Pump && T.Who >= 0 && FRotator(0.0, F.Yaw, 0.0).UnrotateVector(FVector(A9MayCo::Client(T.Who).PortX - F.X, A9MayCo::Client(T.Who).PortY - F.Y, 0.0)).Y < 0.0 ? -1.0 : 1.0;
	const FVector2D Spot = bWork ? FVector2D(-2.2, Side * 1.95) : FVector2D(1.15, 1.75);
	const FVector P = FVector(F.X, F.Y, 0.0) + Turn.RotateVector(FVector(Spot.X, Spot.Y, 0.0));
	const double Floor = A9Base::GroundUp(P.X, P.Y), Yaw = bWork ? F.Yaw - 90.0 * Side - 25.0 : F.Yaw + 15.0;
	const FVector Feet(P.X * 100.0, -P.Y * 100.0, Floor * 100.0), Fwd = FRotator(0.0, -Yaw, 0.0).Vector(), Right(-Fwd.Y, Fwd.X, 0.0);
	Act.Stand = 1.f;
	for (int32 h = 0; h < 2; ++h) { Act.Foot[h] = Feet + Right * (h ? 10.0 : -10.0); }
	if (bWork) { Act.Hand[1] = Feet + Fwd * 46.0 + Right * 14.0 + FVector(0.0, 0.0, 104.0); Act.Use[1] = 1.f; Act.Curl[1] = 0.8f; }
	B->Place(RoomNow, Feet + FVector(0.0, 0.0, B->HipUp() - 2.6), static_cast<float>(-Yaw));
	B->SetPower(A9Base::DepotRoof(P.X, P.Y) ? 0.55f : 1.f);
	const FVector You = InTunnelFrame(WalkAt);
	const bool bGreet = !bDriving && FVector::Dist2D(You, P) < 4.5;
	B->Step(Dt, bGreet && Camera ? Camera->GetComponentLocation() : RoomNow.TransformPosition(Feet + Fwd * 160.0 + FVector(0.0, 0.0, bWork ? 96.0 : 160.0)), false, FVector2D::ZeroVector, Act);
}

/** Yalnız en yakın tankerin motoru duyulur: MAY'ın altı silindirli dizeli (iki yük) ve lastikleri. */
void AA9ExpeditionController::CompanySound(float Dt, const FVector& Me)
{
	if (CompanyHear < 0 || !Camera) { return; }
	const A9MayCo::FTruck& T = Co.Truck[CompanyHear];
	static const TCHAR* const Names[3] = { TEXT("M6_1_B"), TEXT("M6_1_Y"), TEXT("Asfalt") };
	if (!CompanyVoice[0])
	{
		for (int32 k = 0; k < 3; ++k)
		{
			USoundWave* S = LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Expedition/Audio/SW_DV_%s.SW_DV_%s"), Names[k], Names[k]), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (!S) { UE_LOG(LogA9Company, Error, TEXT("[A9] EKSIK SES: SW_DV_%s"), Names[k]); }
			UAudioComponent* A = CompanyVoice[k] = NewObject<UAudioComponent>(this);
			if (S) { S->bLooping = true; A->SetSound(S); }
			A->SetupAttachment(Tunnel);
			A->bAllowSpatialization = true; A->bOverrideAttenuation = true; A->bAutoDestroy = false; A->bAutoActivate = false;
			A->AttenuationOverrides.bAttenuate = false; A->AttenuationOverrides.bSpatialize = true;
			A->RegisterComponent(); A->SetVolumeMultiplier(0.001f); A->Play();
		}
	}
	const A9MayCo::FPose F = A9MayCo::Front(T.At);
	const FVector At(F.X * 100.0, -F.Y * 100.0, 110.0);
	const double Dist = FVector::Dist(Camera->GetComponentLocation(), Tunnel->GetComponentTransform().TransformPosition(At)) / 100.0;
	double Closing = CompanyWas < 0.0 ? 0.0 : (CompanyWas - Dist) / Dt; CompanyWas = Dist;
	if (FMath::Abs(Closing) > 45.0) { Closing = 0.0; }
	const float V = static_cast<float>(T.V), Gear = V < 2.4f ? 520.f : V < 5.4f ? 270.f : V < 10.f ? 150.f : 98.f;      // devir / (m/s)
	const float Want = T.State == A9MayCo::Pump ? 1050.f : FMath::Clamp(V * Gear, 560.f, 2100.f);
	const float Acc = (Want - CompanyRpm) / 700.f;
	CompanyRpm = FMath::FInterpTo(CompanyRpm, Want, Dt, 2.6f);
	CompanyLoad = FMath::FInterpTo(CompanyLoad, T.State == A9MayCo::Pump ? 0.35f : FMath::Clamp(0.22f + Acc + V * 0.018f, 0.f, 1.f), Dt, 3.f);
	const bool bIn = IsIndoors() || WhichRoom() >= 0;
	const float Near = static_cast<float>(FMath::Min(1.0, 5.0 / FMath::Max(Dist, 0.1)) * (1.0 - FMath::SmoothStep(85.0, 128.0, Dist))) * (bIn ? 0.2f : bDriving ? 0.45f : 1.f);
	const float Dull = bIn ? 420.f : bDriving ? 1500.f : FMath::GetMappedRangeValueClamped(FVector2f(6.f, 110.f), FVector2f(16000.f, 2200.f), static_cast<float>(Dist)), Roll = FMath::Clamp(V / 13.f, 0.f, 1.2f);
	const float Shift = static_cast<float>(A9Base::Doppler(Closing)), Loud[3] = { 0.80f * (1.f - CompanyLoad), 0.80f * CompanyLoad, FMath::Pow(Roll, 1.2f) }, Tone[3] = { CompanyRpm / 1050.f, CompanyRpm / 1050.f, 0.68f + 0.35f * Roll };
	for (int32 k = 0; k < 3; ++k)
	{
		UAudioComponent* A = CompanyVoice[k]; if (!A) { continue; }
		A->SetRelativeLocation(At); A->SetVolumeMultiplier(FMath::Max(Loud[k] * Near, 0.001f)); A->SetPitchMultiplier(FMath::Clamp(Tone[k] * Shift, 0.2f, 3.f));
		A->SetLowPassFilterEnabled(true); A->SetLowPassFilterFrequency(Dull);
	}
}

// ---------------------------------------------------------------- defter
int32 AA9ExpeditionController::NearBook() const
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!bWalk || bDriving || LiftSide >= -1 || IsIndoors() || IsPaperOpen() || !PC || !PC->PlayerCameraManager) { return -1; }
	for (int32 i = 0; i < 3; ++i)
	{
		if (!CompanyBook[i]) { continue; }
		const FVector To = CompanyBook[i]->GetComponentLocation() - PC->PlayerCameraManager->GetCameraLocation();
		if (To.Size2D() < 170.0 && FVector::DotProduct(To.GetSafeNormal(), PC->PlayerCameraManager->GetCameraRotation().Vector()) > 0.93) { return i; }
	}
	return -1;
}

void AA9ExpeditionController::OpenBook()
{
	WriteBook();
	const int32 N = A9Papers::Find(TEXT("MAY_BOOK"));
	if (!PaperReader)
	{
		if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { PaperReader = CreateWidget<UA9PaperWidget>(PC, UA9PaperWidget::StaticClass()); }
		if (!PaperReader) { UE_LOG(LogA9Company, Error, TEXT("[A9] DEFTER ekrani kurulamadi")); return; }
		PaperReader->AddToViewport(12);
	}
	PaperReader->Open(N);
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kayit"), 0.2f);
}

/** Defterin sayfaları canlıdır: açıkken saniyede bir yeniden yazılır. Üç dil birlikte. */
void AA9ExpeditionController::WriteBook()
{
	using namespace A9MayCo;
	A9Papers::FPaper P;
	P.Id = TEXT("MAY_BOOK"); P.Name = TEXT("MAY FUEL COMPANY"); P.bFile = true; P.Date = 19690716;
	const int32 Day = FMath::FloorToInt32(Co.Hour / 24.0) + 1, Hh = FMath::FloorToInt32(Co.OfDay()), Mm = FMath::FloorToInt32(FMath::Frac(Co.OfDay()) * 60.0);
	P.Day = FString::Printf(TEXT("%d   %02d:%02d"), Day, Hh, Mm); P.Place = TEXT("HALCYON - CORN ROAD - FARM ROAD");
	auto Say = [](TCHAR K, TFunctionRef<FString(int32)> F) { return Row(K, F(0), F(1), F(2)); };
	TArray<A9Papers::FRow>& A = P.Pages.AddDefaulted_GetRef();
	double Cash = 0.0, In = 0.0; for (const A9MayCo::FDepot& D : Co.Depot) { Cash += D.Cash; In += D.DayNet; }
	A.Add(Say(TEXT('B'), [&](int32 L) { return L == 0 ? FString::Printf(TEXT("Money: %s in the box. Yesterday: %s"), *Money(Cash), *Money(In)) : L == 1 ? FString::Printf(TEXT("Penge: %s i kassen. I går: %s"), *Money(Cash), *Money(In)) : FString::Printf(TEXT("Para: kasada %s. Dün: %s"), *Money(Cash), *Money(In)); }));
	for (int32 i = 0; i < Depots; ++i)
	{
		const A9MayCo::FDepot& D = Co.Depot[i]; const A9MayCo::FTruck& T = Co.Truck[i];
		A.Add(Say(TEXT('P'), [&](int32 L)
		{
			const TCHAR* const Carry[3] = { TEXT("carrying"), TEXT("laster"), TEXT("yükü") }; const TCHAR* const Runs[3] = { TEXT("deliveries"), TEXT("leveringer"), TEXT("teslimat") };
			return FString::Printf(TEXT("%s: %s, %d %s. %s%s."), DepotName[L][i], *Money(D.Cash), D.Done, Runs[L], *Doing(L, i), T.Cargo > 1.0 ? *FString::Printf(TEXT(", %s %.0f L %s"), Carry[L], T.Cargo, FuelName[L][T.Fuel]) : TEXT(""));
		}));
	}
	A.Add(Say(TEXT('B'), [](int32 L) { const TCHAR* const S[3] = { TEXT("In the depot tanks"), TEXT("I depotets tanke"), TEXT("Garaj tanklarında") }; return FString(S[L]); }));
	for (int32 i = 0; i < Depots; ++i) { const A9MayCo::FDepot& D = Co.Depot[i]; A.Add(Say(TEXT('P'), [&](int32 L) { return FString::Printf(TEXT("%s: %.0f L %s, %.0f L %s, %.0f L %s"), DepotName[L][i], D.Stock[0], FuelName[L][0], D.Stock[1], FuelName[L][1], D.Stock[2], FuelName[L][2]); })); }
	A.Add(Say(TEXT('K'), [&](int32 L) { return L == 0 ? FString::Printf(TEXT("Next launch in %.0f hours. The pad has %.0f of %.0f litres."), Co.Launch, Co.Stock[7], LaunchNeeds) : L == 1 ? FString::Printf(TEXT("Næste affyring om %.0f timer. Rampen har %.0f af %.0f liter."), Co.Launch, Co.Stock[7], LaunchNeeds) : FString::Printf(TEXT("Sonraki fırlatma %.0f saat sonra. Rampada %.0f / %.0f litre var."), Co.Launch, Co.Stock[7], LaunchNeeds); }));

	TArray<A9Papers::FRow>& B = P.Pages.AddDefaulted_GetRef();
	B.Add(Say(TEXT('B'), [](int32 L) { const TCHAR* const S[3] = { TEXT("Customers and contracts"), TEXT("Kunder og aftaler"), TEXT("Müşteriler ve anlaşmalar") }; return FString(S[L]); }));
	for (int32 c = 0; c < Clients; ++c)
	{
		const A9MayCo::FOrder& Q = Co.Order[c];
		B.Add(Say(TEXT('P'), [&](int32 L)
		{
			const TCHAR* const Gov[3] = { TEXT("gov."), TEXT("stat"), TEXT("devlet") };
			FString S = FString::Printf(TEXT("%s%s: %.0f%% %s"), ClientName[L][c], Client(c).bState ? *FString::Printf(TEXT(" (%s)"), Gov[L]) : TEXT(""), 100.0 * Co.Stock[c] / Client(c).Full, FuelName[L][Client(c).Fuel]);
			if (Q.bOn && Q.Depot >= 0) { S += FString::Printf(TEXT(" > %.0f L, %s, %s"), Q.Litres, *Money(Q.Litres * Q.Price), DepotName[L][Q.Depot]); }
			return S;
		}));
	}
	TArray<A9Papers::FRow>& C = P.Pages.AddDefaulted_GetRef();
	C.Add(Say(TEXT('B'), [](int32 L) { const TCHAR* const S[3] = { TEXT("Last entries"), TEXT("Seneste poster"), TEXT("Son kayıtlar") }; return FString(S[L]); }));
	for (int32 k = FMath::Max(0, Co.Lines - 12); k < Co.Lines; ++k)
	{
		const A9MayCo::FLine& N = Co.Book[k];
		C.Add(Say(TEXT('P'), [&](int32 L)
		{
			const TCHAR* const Kind[3][6] = { { TEXT("delivered"), TEXT("bought"), TEXT("service"), TEXT("LAUNCH, fuel used"), TEXT("order taken"), TEXT("LAUNCH HELD, fuel on the pad") }, { TEXT("leveret"), TEXT("købt"), TEXT("eftersyn"), TEXT("AFFYRING, brugt"), TEXT("ordre taget"), TEXT("AFFYRING UDSAT, på rampen") }, { TEXT("teslim"), TEXT("alındı"), TEXT("bakım"), TEXT("FIRLATMA, yanan"), TEXT("sipariş alındı"), TEXT("FIRLATMA BEKLİYOR, rampada") } };
			FString S = FString::Printf(TEXT("%d. %02d:%02d "), FMath::FloorToInt32(N.Hour / 24.0) + 1, FMath::FloorToInt32(FMath::Fmod(N.Hour, 24.0)), FMath::FloorToInt32(FMath::Frac(N.Hour) * 60.0));
			if (N.Depot >= 0) { S += FString(DepotName[L][N.Depot]) + TEXT(": "); }
			S += Kind[L][FMath::Clamp(N.Kind, 0, 5)];
			if (N.Litres > 1.0) { S += FString::Printf(TEXT(" %.0f L"), N.Litres); }
			if (N.Client >= 0 && N.Kind != 3 && N.Kind != 5) { S += FString(TEXT(", ")) + ClientName[L][N.Client]; }
			if (FMath::Abs(N.Money) > 0.5) { S += TEXT(", ") + Money(N.Money); }
			return S;
		}));
	}
	A9Papers::Rewrite(MoveTemp(P));
}

// ---------------------------------------------------------------- kayıt
void AA9ExpeditionController::SaveCompany()
{
	UA9CampaignMeta* M = Cast<UA9CampaignMeta>(A9Save::Get(EA9SaveCat::Meta));
	if (!M) { return; }
	TArray<double>& L = M->Company;
	L.Reset(); L.Add(SaveForm);
	L.Append({ Co.Hour, Co.Rail, Co.RailNext, Co.Launch, static_cast<double>(Co.Launches), static_cast<double>(Co.Slips) });
	for (const A9MayCo::FDepot& D : Co.Depot) { L.Append({ D.Cash, D.Stock[0], D.Stock[1], D.Stock[2], D.Stock[3], D.In, D.OutFuel, D.OutPay, D.OutTruck, D.Fixed, D.DayNet, D.Mark, static_cast<double>(D.Done), static_cast<double>(D.Late) }); }
	for (const A9MayCo::FTruck& T : Co.Truck) { L.Append({ static_cast<double>(T.State), static_cast<double>(T.Goal), static_cast<double>(T.Who), T.At.X, T.At.Y, T.At.Yaw, T.Cargo, T.Own, T.Wear, T.Km, static_cast<double>(T.Fuel), static_cast<double>(T.Loads) }); }
	for (int32 c = 0; c < A9MayCo::Clients; ++c) { const A9MayCo::FOrder& Q = Co.Order[c]; L.Append({ Co.Stock[c], Q.bOn ? 1.0 : 0.0, static_cast<double>(Q.Depot), Q.Litres, Q.Price, Q.Age }); }
	A9Save::Touch(EA9SaveCat::Meta);
}

void AA9ExpeditionController::LoadCompany()
{
	Co = A9MayCo::FCompany();
	const UA9CampaignMeta* M = Cast<UA9CampaignMeta>(A9Save::Get(EA9SaveCat::Meta));
	constexpr int32 Need = 7 + 14 * A9MayCo::Depots + 12 * A9MayCo::Depots + 6 * A9MayCo::Clients;
	if (!M || !M->Company.Num()) { return; }
	const TArray<double>& L = M->Company;
	if (L[0] != SaveForm || L.Num() != Need) { UE_LOG(LogA9Company, Error, TEXT("[A9] SIRKET kaydi okunamadi (bicim %.0f, %d sayi); defter bastan baslar"), L[0], L.Num()); return; }
	int32 k = 1; auto N = [&]() { return FMath::IsFinite(L[k]) ? L[k++] : (++k, 0.0); };
	Co.Hour = N(); Co.Rail = N(); Co.RailNext = N(); Co.Launch = N(); Co.Launches = static_cast<int32>(N()); Co.Slips = static_cast<int32>(N());
	for (A9MayCo::FDepot& D : Co.Depot) { D.Cash = N(); for (double& S : D.Stock) { S = N(); } D.In = N(); D.OutFuel = N(); D.OutPay = N(); D.OutTruck = N(); D.Fixed = N(); D.DayNet = N(); D.Mark = N(); D.Done = static_cast<int32>(N()); D.Late = static_cast<int32>(N()); }
	for (int32 i = 0; i < A9MayCo::Depots; ++i)
	{
		A9MayCo::FTruck& T = Co.Truck[i];
		const int32 State = static_cast<int32>(N()); N(); N();
		T.At.X = N(); T.At.Y = N(); T.At.Yaw = N(); T.Cargo = FMath::Clamp(N(), 0.0, A9MayCo::Load); T.Own = N(); T.Wear = N(); T.Km = N(); T.Fuel = FMath::Clamp(static_cast<int32>(N()), 0, A9MayCo::FuelCount - 1); T.Loads = static_cast<int32>(N());
		T.State = A9MayCo::Player; T.Rest = 2.0;
		if (State == A9MayCo::Service || !Co.Return(i)) { T.At = A9MayCo::FCompany::Park(i); T.State = A9MayCo::Idle; T.Goal = A9MayCo::ToDepot; T.Who = -1; }
	}
	for (int32 c = 0; c < A9MayCo::Clients; ++c) { Co.Stock[c] = FMath::Clamp(N(), 0.0, A9MayCo::Client(c).Full); A9MayCo::FOrder& Q = Co.Order[c]; Q.bOn = N() > 0.5; Q.Depot = FMath::Clamp(static_cast<int32>(N()), 0, A9MayCo::Depots - 1); Q.Litres = N(); Q.Price = N(); Q.Age = N(); }
	UE_LOG(LogA9Company, Display, TEXT("[A9] SIRKET kaydi okundu, saat %.1f"), Co.Hour);
}

/** a9.Sefer sirket A B C. 0: yazı; 1 i: oyuncuyu i. garajın önüne koyar; 2 s: s saniye ileri sarar; 3 c L: müşteri deposu; 4: bütün yolları katılarla tarar; 5 i: tankerin yanına koyar; 6 i c: siparişi olan tankeri yollar; 7: defteri açar; 8 i: masanın başına. */
FString AA9ExpeditionController::CompanyText(int32 A, float B, float C)
{
	using namespace A9MayCo;
	const int32 i = FMath::Clamp(FMath::RoundToInt32(B), 0, Depots - 1);
	auto Stand = [this](const FVector2D& P, double Yaw) { PutWalker(FVector(P.X, P.Y, 0.0)); WalkYaw = static_cast<float>(FRotator::NormalizeAxis(260.0 - Yaw)); WalkPitch = -4.f; };
	if (A == 1) { Stand(DepotOut(i, C, -17.5), 180.0); }
	else if (A == 2) { for (float S = 0.f; S < B; S += 0.5f) { Co.Tick(0.5); } }
	else if (A == 3) { Co.Stock[FMath::Clamp(FMath::RoundToInt32(B), 0, Clients - 1)] = C; }
	else if (A == 4)
	{
		// Kamyonun gövdesi yol boyunca katılara değiyor mu: bütün duruşlar arası.
		A9MayCo::FStop S[Depots + Clients + 1]; for (int32 k = 0; k < Depots; ++k) { S[k] = Home(k); } for (int32 k = 0; k < Clients; ++k) { S[Depots + k] = Client(k).Stop; } S[Depots + Clients] = Rack();
		TMap<FIntPoint, FString> Bad; int32 Lost = 0;
		TArray<A9MayCo::FPose> At; for (int32 k = 0; k <= Depots + Clients; ++k) { At.Add(k < Depots ? FCompany::Park(k) : Route(At[0], S[0], S[k]).End); }
		for (int32 f = 0; f <= Depots + Clients; ++f) { for (int32 g = 0; g <= Depots + Clients; ++g)
		{
			if (f == g) { continue; }
			const A9MayCo::FPath P = Route(At[f], S[f], S[g]); if (!P.N) { ++Lost; continue; }
			for (double D = 0.0; D < P.Len; D += 1.0)
			{
				const A9MayCo::FPose Q = P.At(D); const FRotator R(0.0, Q.Yaw, 0.0);
				for (const double X : { -1.92, 0.0, 2.6, Base + 0.82 }) { for (const double Y : { -1.26, 1.26 })
				{
					const FVector K = FVector(Q.X, Q.Y, 0.0) + R.RotateVector(FVector(X, Y, 0.0));
					if (!A9Base::WalkOpen(K.X, K.Y)) { Bad.FindOrAdd(FIntPoint(FMath::RoundToInt32(K.X), FMath::RoundToInt32(K.Y)), FString::Printf(TEXT("%d>%d"), f, g)); }
				} }
			}
		} }
		int32 Said = 0; for (const TPair<FIntPoint, FString>& K : Bad) { if (Said++ < 120) { UE_LOG(LogA9Company, Display, TEXT("[A9] YOLDA KATI %d %d (%s)"), K.Key.X, K.Key.Y, *K.Value); } }
		return FString::Printf(TEXT("SIRKET tarama: %d kati nokta, %d yolsuz cift"), Bad.Num(), Lost);
	}
	else if (A == 5) { const A9MayCo::FPose F = Front(Co.Truck[i].At); const FVector P = FVector(F.X, F.Y, 0.0) + FRotator(0.0, F.Yaw, 0.0).RotateVector(FVector(C, 2.05, 0.0)); Stand(FVector2D(P), F.Yaw - 90.0); }
	else if (A == 6) { A9MayCo::FTruck& T = Co.Truck[i]; const int32 c = FMath::Clamp(FMath::RoundToInt32(C), 0, Clients - 1); T.Fuel = Client(c).Fuel; T.Cargo = Load; Co.Stock[c] = FMath::Min(Co.Stock[c], 0.3 * Client(c).Full); Co.Order[c].bOn = true; Co.Order[c].Depot = i; Co.Order[c].Litres = Load; Co.Order[c].Price = Co.Quote(i, c); Co.Send(i, ToClient, c); }
	else if (A == 7) { if (IsPaperOpen()) { if (B > 0.5f) { PaperReader->Turn(1); } else { ReadPaper(-1); } } else { OpenBook(); } }
	else if (A == 8) { Stand(DepotOut(i, -1.4, 9.4), 180.0 + 48.0); WalkPitch = -32.f; }
	FString S = FString::Printf(TEXT("SIRKET saat %.1f rampa %.0f firlatma %.0f sa (%d, erteleme %d)"), Co.Hour, Co.Rail, Co.Launch, Co.Launches, Co.Slips);
	for (int32 k = 0; k < Depots; ++k) { const A9MayCo::FTruck& T = Co.Truck[k]; S += FString::Printf(TEXT(" | T%d hal %d hedef %d/%d yer %.1f %.1f yon %.0f v %.1f yuk %.0f %d tut %d kasa %.0f teslim %d"), k, static_cast<int32>(T.State), static_cast<int32>(T.Goal), T.Who, T.At.X, T.At.Y, T.At.Yaw, T.V, T.Cargo, T.Fuel, T.bHold ? 1 : 0, Co.Depot[k].Cash, Co.Depot[k].Done); }
	return S;
}
