// A9ExpeditionStaff.cpp : üssün kadrosu. Herkesin bir işi, bir yolu ve saatten bilinen bir yeri vardır: oyuncu görmese de gün sürer, yanına gelince kaldığı yerde bulunur.
// Beden ve yürüyüş AA9CrewBody'dendir (gerçek insan kaydı); modeller Tools/a9_kadro.py, ellerindekiler Tools/a9_kd_esya.py. En çok StaffMost kişi çizilir (4 GB kart).
// Eksen: tünel ekseni, metre, sağ elli. Bedenin odası tünelin kendisidir (cm, y ters).

#include "Expedition/A9ExpeditionController.h"

#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "Components/StaticMeshComponent.h"
#include "Crew/A9CrewBody.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"
#include "Talk/A9StaffTalk.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Staff, Log, All);

namespace
{
	enum class EStaffDo : uint8 { Wait, Sweep, Dig, Write, Watch, Guard };
	/** Durak: yer, baktığı yön (derece), orada geçen süre (sn), yaptığı iş. */
	struct FStaffStop { double X, Y, Yaw; float Stay; EStaffDo Do; };
	struct FStaffJob { int32 Person; const TCHAR* Name; const TCHAR* Prop; float Pace; bool bSilo; TArray<FStaffStop> Stops, Eve; bool bTown = false; };      // Eve: kasabalının akşamı; boşsa evindedir
	constexpr int32 StaffMost = 8, StaffTown = 12;
	constexpr double StaffBrisk = 1.25;                        // tempo: iş yerinde insan saniyede 1,1-1,4 m yürür
	constexpr double StaffNear = 105.0, StaffFar = 135.0;        // m: insan oyuncunun gözü önünde belirmez ve kaybolmaz (sahibin bulduğu hata, 27 Aralık)
	double StaffFresh = 0.0;                                   // yeni bir yere gelindiğinden beri geçen süre, s
	const double SX = -190.0, SY = 150.0;                      // SILO-4'ün ortası
	/** Kasaba durağı: x eve doğru, y sola (m); Yaw o eksende. */
	FStaffStop InTownAt(double X, double Y, double Yaw, float Stay, EStaffDo Do = EStaffDo::Wait) { const FVector P = A9Base::TownOut(X, Y); return { P.X, P.Y, Yaw + 90.0, Stay, Do }; }
	/** Future City durağı: w sokağın ortasından uzaklık (artı: çiftlik yanı; kaldırım 5,3-6,8 m), a sokak boyunca (m). Yaw: 0 sokak başına, 180 sokak sonuna, 90 çiftliğe doğru. */
	constexpr double FutY = 1432.5, FutHalf = 48.0;            // sokağın ortası, tünel ekseninde (A9ExpeditionHome.cpp: FutMid, FutX0, FutX1)
	FStaffStop InFutureAt(double W, double A, double Yaw, float Stay, EStaffDo Do = EStaffDo::Wait) { return { 47.25 - A, FutY + W, Yaw, Stay, Do }; }
	bool bStaffEve = false;
	const TArray<FStaffJob>& StaffJobs()
	{
		using D = EStaffDo;
		static const TArray<FStaffJob> J = {
			{ 31, TEXT("teknisyen"), nullptr, 1.0f, true, { { SX + 3.3, SY + 0.7, 150.0, 26.f, D::Wait }, { SX + 1.9, SY - 2.7, 215.0, 34.f, D::Wait }, { SX - 3.4, SY - 2.4, 90.0, 12.f, D::Wait }, { SX - 4.2, SY - 1.0, 60.0, 40.f, D::Wait } } },
			{ 36, TEXT("sef"), TEXT("Pano"), 0.9f, true, { { SX + 16.2, SY + 3.4, 175.0, 40.f, D::Write }, { SX + 9.2, SY + 1.9, 180.0, 28.f, D::Wait }, { SX + 14.0, SY - 6.0, 160.0, 36.f, D::Write } } },
			{ 32, TEXT("hademe"), TEXT("Firca"), 0.75f, false, { { 52.55, 13.0, 90.0, 14.f, D::Sweep }, { 52.55, 19.0, 90.0, 16.f, D::Sweep }, { 52.55, 25.0, 90.0, 14.f, D::Sweep }, { 52.55, 32.0, 90.0, 18.f, D::Sweep }, { 52.55, 38.0, 180.0, 20.f, D::Wait } } },
			// 33 ile 41'in turu aynı uzunluktadır (130 s): her turda 53 saniye aynı yerde durup konuşurlar.
			{ 33, TEXT("muhendis"), TEXT("Pano"), 1.15f, false, { { 56.5, 84.1, 0.0, 20.00f, D::Write }, { 75.2, 84.1, -90.0, 46.00f, D::Wait }, { 92.0, 84.1, 180.0, 10.11f, D::Write } } },
			{ 34, TEXT("guvenlik"), nullptr, 0.9f, false, { { 51.3, -68.6, 170.0, 60.f, D::Guard }, { 51.4, -61.5, 180.0, 22.f, D::Guard } } },
			{ 35, TEXT("biletci"), nullptr, 1.0f, false, { { 39.6, 57.5, 0.0, 30.f, D::Wait }, { 39.8, 66.5, -30.0, 24.f, D::Wait } } },
			{ 37, TEXT("yol iscisi"), TEXT("Kurek"), 0.8f, false, { { 70.0, 121.9, 90.0, 40.f, D::Dig }, { 71.3, 122.4, 150.0, 30.f, D::Dig }, { 68.4, 121.8, 0.0, 14.f, D::Wait } } },
			{ 38, TEXT("hatci"), nullptr, 0.9f, false, { { 60.0, -8.4, 90.0, 40.f, D::Wait }, { 66.0, -9.2, 100.0, 12.f, D::Wait }, { 61.0, -8.7, 120.0, 26.f, D::Wait } } },
			{ 39, TEXT("korucu"), TEXT("Durbun"), 0.95f, false, { { 53.2, -99.0, -20.0, 45.f, D::Watch }, { 50.6, -91.0, -60.0, 18.f, D::Wait }, { 54.0, -101.8, 10.0, 38.f, D::Watch } } },
			{ 40, TEXT("supurgeci"), TEXT("Supurge"), 0.7f, false, { { 42.25, 12.0, 90.0, 16.f, D::Sweep }, { 42.25, 18.5, 90.0, 14.f, D::Sweep }, { 42.25, 26.0, 90.0, 18.f, D::Sweep }, { 42.25, 34.0, 0.0, 16.f, D::Wait } } },
			{ 41, TEXT("rehber"), nullptr, 1.0f, false, { { 63.5, 84.4, -90.0, 8.00f, D::Wait }, { 82.0, 84.0, -80.0, 41.88f, D::Wait }, { 73.9, 83.8, -100.0, 46.00f, D::Wait } } },
			{ 42, TEXT("temizlikci"), TEXT("Supurge"), 0.75f, false, { { 53.6, 134.0, 20.0, 18.f, D::Sweep }, { 53.8, 140.5, 0.0, 16.f, D::Sweep }, { 53.6, 147.0, -20.0, 20.f, D::Sweep }, { 53.2, 151.5, 180.0, 14.f, D::Wait } } },
			// PORT HALCYON (Tools/a9_kb_halk.py). Kütüphaneci vitrinlere bakar, akşam parkta yürür; iki arkadaş gündüz meydanda, akşam sinemanın önündedir.
			{ 51, TEXT("kutuphaneci"), nullptr, 1.0f, false, { InTownAt(35.0, 9.1, 90.0, 24.f), InTownAt(48.2, 9.1, 90.0, 30.f), InTownAt(56.6, 9.0, 10.0, 12.f), InTownAt(27.4, 9.0, 120.0, 16.f) },
				{ InTownAt(117.3, 13.0, 90.0, 6.f), InTownAt(119.3, 18.0, 60.0, 5.f), InTownAt(123.4, 22.0, 35.0, 26.f), InTownAt(119.3, 18.0, 200.0, 4.f) }, true },
			{ 52, TEXT("arkadas"), nullptr, 1.0f, false, { InTownAt(124.4, 21.9, 20.0, 900.f) }, { InTownAt(97.4, -8.9, 200.0, 900.f) }, true },
			{ 53, TEXT("arkadas iki"), nullptr, 1.0f, false, { InTownAt(125.5, 22.3, 200.0, 900.f) }, { InTownAt(96.3, -9.3, 20.0, 900.f) }, true },
			{ 54, TEXT("ciftci"), nullptr, 0.85f, false, { InTownAt(38.6, 9.2, -90.0, 46.f), InTownAt(30.0, 9.0, 60.0, 20.f), InTownAt(43.2, 9.2, -60.0, 30.f) }, {}, true },
			{ 55, TEXT("tamirci"), nullptr, 1.05f, false, { InTownAt(31.1, -15.6, 90.0, 30.f), InTownAt(31.2, -13.0, 60.0, 10.f), InTownAt(36.4, -13.0, 0.0, 3.f), InTownAt(36.8, -20.6, -40.0, 34.f), InTownAt(36.4, -13.0, 170.0, 3.f), InTownAt(31.2, -13.0, 180.0, 2.f) }, {}, true },
			{ 56, TEXT("garson"), TEXT("Supurge"), 0.9f, false, { InTownAt(66.0, 13.1, -90.0, 30.f), InTownAt(69.8, 13.1, -90.0, 18.f, D::Sweep), InTownAt(67.6, 12.6, -90.0, 16.f, D::Sweep) }, { InTownAt(66.0, 13.1, -90.0, 60.f), InTownAt(69.8, 13.1, -90.0, 18.f, D::Sweep) }, true },
			// Ana caddenin yayaları (Tools/a9_kb_halk2.py): mühendis öğle arasında vitrinlere bakar, polis memuru karşı kaldırımda devriyededir, teknisyen berberden çıkıp eczaneye uğrar.
			{ 57, TEXT("muhendis iki"), nullptr, 1.1f, false, { InTownAt(1.6, 9.2, 90.0, 14.f), InTownAt(12.4, 9.1, 90.0, 20.f), InTownAt(24.6, 9.2, 90.0, 26.f), InTownAt(33.0, 9.0, 0.0, 8.f) }, {}, true },
			{ 58, TEXT("polis"), nullptr, 0.85f, false, { InTownAt(-1.0, -9.1, 90.0, 22.f, D::Guard), InTownAt(15.8, -9.1, 60.0, 16.f, D::Guard), InTownAt(26.2, -9.0, 90.0, 26.f, D::Guard) }, { InTownAt(60.0, -9.1, 90.0, 40.f, D::Guard), InTownAt(84.0, -9.1, 90.0, 30.f, D::Guard) }, true },
			{ 60, TEXT("teknisyen iki"), nullptr, 1.0f, false, { InTownAt(10.6, -9.2, -90.0, 18.f), InTownAt(3.4, -9.2, -90.0, 24.f), InTownAt(20.0, -9.0, 80.0, 12.f) }, {}, true },
			// FUTURE CITY (Tools/a9_cs_kisi.py, 1969 giyimi). Satıcı kadın örnek evin salonunda bekler; bir çift kaldırımdan eve bakar; ötekiler sokağın gündelik hayatıdır.
			{ 75, TEXT("ev saticisi"), nullptr, 0.8f, false, { InFutureAt(15.5, 25.95, 0.0, 50.f), InFutureAt(16.3, 27.6, -60.0, 20.f) }, {}, true },
			{ 77, TEXT("ev bakan koca"), nullptr, 0.9f, false, { InFutureAt(7.0, 28.4, 90.0, 900.f) }, { InFutureAt(8.6, 50.6, 180.0, 900.f) }, true },
			{ 73, TEXT("ev bakan es"), nullptr, 0.9f, false, { InFutureAt(7.1, 29.7, 90.0, 900.f) }, { InFutureAt(8.7, 51.9, 0.0, 900.f) }, true },
			{ 70, TEXT("isten gelen"), nullptr, 1.1f, false, { InFutureAt(5.7, 17.0, 180.0, 6.f), InFutureAt(5.7, 70.6, 90.0, 9.f), InFutureAt(5.7, 124.0, 180.0, 12.f), InFutureAt(5.7, 104.0, 0.0, 5.f) }, { InFutureAt(6.0, 60.0, 180.0, 12.f), InFutureAt(6.1, 110.0, 0.0, 10.f) }, true },
			{ 74, TEXT("komsu"), nullptr, 1.0f, false, { InFutureAt(-6.0, 20.0, 180.0, 5.f), InFutureAt(-6.1, 77.4, -90.0, 14.f), InFutureAt(-5.9, 118.0, 180.0, 8.f), InFutureAt(-6.2, 48.0, -60.0, 7.f) }, { InFutureAt(-6.0, 30.0, 180.0, 10.f), InFutureAt(-6.1, 90.0, 0.0, 14.f) }, true },
			{ 72, TEXT("emekli"), TEXT("Supurge"), 0.6f, false, { InFutureAt(-6.0, 34.0, 180.0, 18.f, D::Sweep), InFutureAt(-6.0, 38.5, 180.0, 16.f, D::Sweep), InFutureAt(-7.4, 41.5, 90.0, 22.f) }, { InFutureAt(-7.4, 41.5, 90.0, 600.f) }, true },
			{ 71, TEXT("ogretmen"), nullptr, 0.95f, false, { InFutureAt(7.0, 92.4, 180.0, 900.f) }, { InFutureAt(-6.1, 66.0, 180.0, 900.f) }, true },
			{ 76, TEXT("ogrenci"), nullptr, 0.95f, false, { InFutureAt(7.1, 93.7, 0.0, 900.f) }, { InFutureAt(-6.2, 67.3, 0.0, 900.f) }, true } };
		return J;
	}
	const TArray<FStaffStop>& StopsOf(const FStaffJob& J) { return J.bTown && bStaffEve ? J.Eve : J.Stops; }
	/** Saatten yer: tur boyunca nerede, hangi durakta ne zamandır. bWalk: durağa giderken. */
	void StaffAt(const FStaffJob& J, double Clock, FVector2D& P, int32& Stop, double& In, bool& bWalk)
	{
		const TArray<FStaffStop>& Stops = StopsOf(J);
		double Round = 0.0;
		const int32 N = Stops.Num();
		for (int32 i = 0; i < N; ++i) { const FStaffStop &A = Stops[i], &B = Stops[(i + 1) % N]; Round += A.Stay + FVector2D(B.X - A.X, B.Y - A.Y).Size() / (J.Pace * StaffBrisk) + 1.5; }
		double T = FMath::Fmod(Clock + J.Person * 37.0, Round);
		for (int32 i = 0; i < N; ++i)
		{
			const FStaffStop &A = Stops[i], &B = Stops[(i + 1) % N];
			if (T < A.Stay) { P = FVector2D(A.X, A.Y); Stop = i; In = T; bWalk = false; return; }
			T -= A.Stay;
			const double Go = FVector2D(B.X - A.X, B.Y - A.Y).Size() / (J.Pace * StaffBrisk) + 1.5;
			if (T < Go) { P = FMath::Lerp(FVector2D(A.X, A.Y), FVector2D(B.X, B.Y), FMath::Clamp(T / Go, 0.0, 1.0)); Stop = (i + 1) % N; In = T; bWalk = true; return; }
			T -= Go;
		}
		P = FVector2D(Stops[0].X, Stops[0].Y); Stop = 0; In = 0.0; bWalk = false;
	}
	constexpr int32 StaffEngineer = 33, StaffGuide = 41;
	double StaffEase(double X) { X = FMath::Clamp(X, 0.0, 1.0); return X * X * (3.0 - 2.0 * X); }
}

void AA9ExpeditionController::ClearStaff()
{
	for (FA9StaffOne& S : Staff)
	{
		if (IsValid(S.Body)) { S.Body->Destroy(); }
		if (S.Prop) { S.Prop->DestroyComponent(); }
		for (TObjectPtr<UStaticMeshComponent>& X : S.Shade) { if (X) { X->DestroyComponent(); } }
	}
	Staff.Reset();
}

void AA9ExpeditionController::TickStaff(float Dt)
{
	if (Tunnel && A9Base::Indoors()) { ClearStaff(); return; }                 // ateşleme odasının kendi görevlileri vardır
	if (!Tunnel) { return; }
	const TArray<FStaffJob>& Jobs = StaffJobs();
	if (bStaffEve != (Dawn > 0.42f)) { bStaffEve = Dawn > 0.42f; if (AtTown() || AtHome()) { ClearStaff(); } }      // gün ile akşam: kasabalı başka yerdedir
	if (Staff.Num() != Jobs.Num()) { ClearStaff(); Staff.SetNum(Jobs.Num()); }
	const FVector Me = bBike ? FVector(BikeNow.X, BikeNow.Y, 0.0) : bDriving ? A9Base::VanSpot() : InTunnelFrame(WalkAt);
	const FVector2D You(Me.X, Me.Y);
	const FVector2D Moved = (You - StaffYou) / FMath::Max(Dt, 0.001f);
	StaffYou = You;
	if (Moved.Size() < 40.0) { StaffGo = FMath::Vector2DInterpTo(StaffGo, Moved, Dt, 5.f); }
	StaffBell = FMath::Max(0.f, StaffBell - Dt);
	const FTransform RoomNow = Tunnel->GetComponentTransform();
	// En yakın birkaç kişi: her saniye bir kez seçilir.
	StaffPick -= Dt;
	StaffFresh = Moved.Size() > 60.0 ? 0.0 : StaffFresh + Dt;      // ışınlanma ya da bölge değişimi: sahne yeniden kurulur
	auto Seen = [&](const FVector2D& P)
	{
		const APlayerController* Pc = GetWorld()->GetFirstPlayerController();
		if (!Pc || !Pc->PlayerCameraManager) { return false; }
		const FVector To = Tunnel->GetComponentTransform().TransformPosition(FVector(P.X, -P.Y, 1.0) * 100.0) - Pc->PlayerCameraManager->GetCameraLocation();
		return FVector::DotProduct(To.GetSafeNormal(), Pc->PlayerCameraManager->GetCameraRotation().Vector()) > 0.55;
	};
	if (StaffPick <= 0.f)
	{
		StaffPick = StaffFresh < 6.0 ? 0.10f : 0.5f;
		TArray<TPair<double, int32>> Order;
		for (int32 i = 0; i < Jobs.Num(); ++i)
		{
			if (StopsOf(Jobs[i]).Num() == 0) { continue; }
			FVector2D P; int32 St; double In; bool bGo;
			StaffAt(Jobs[i], Clock, P, St, In, bGo);
			if (Staff[i].Body) { P = FVector2D(Staff[i].P.X, -Staff[i].P.Y) * 0.01; }
			const double D = FVector2D::Distance(P, You);
			if (D < (Staff[i].Body ? StaffFar : StaffNear) && (!Jobs[i].bSilo || Silo.Num())) { Order.Emplace(Staff[i].Body ? D - 25.0 : D, i); }
		}
		Order.Sort([](const TPair<double, int32>& A, const TPair<double, int32>& B) { return A.Key < B.Key; });
		const int32 Most = AtTown() || (FMath::Abs(You.Y - FutY) < FutHalf + 20.0 && You.X < 60.0 && You.X > -125.0) ? StaffTown : StaffMost;
		if (Order.Num() > Most) { Order.SetNum(Most); }
		bool bMade = false;
		for (int32 i = 0; i < Jobs.Num(); ++i)
		{
			const bool bWant = Order.ContainsByPredicate([i](const TPair<double, int32>& O) { return O.Value == i; });
			FA9StaffOne& S = Staff[i];
			if (!bWant && S.Body && (FVector2D::Distance(FVector2D(S.P.X, -S.P.Y) * 0.01, You) > StaffFar || !Seen(FVector2D(S.P.X, -S.P.Y) * 0.01) || StaffFresh < 1.0))      // bakılan kişi yerinde kalır
			{
				S.Body->Destroy(); S.Body = nullptr;
				if (S.Prop) { S.Prop->DestroyComponent(); S.Prop = nullptr; }
				for (TObjectPtr<UStaticMeshComponent>& X : S.Shade) { if (X) { X->DestroyComponent(); X = nullptr; } }
			}
			if (bWant && !S.Body && !S.bMissing && !bMade)       // karede en çok bir beden kurulur
			{
				{ FVector2D P0; int32 St0; double In0; bool bGo0; StaffAt(Jobs[i], Clock, P0, St0, In0, bGo0); if (StaffFresh > 6.0 && FVector2D::Distance(P0, You) < 80.0 && Seen(P0)) { continue; } }      // bakarken yakında kimse belirmez
				if (!AA9CrewBody::Has(Jobs[i].Person)) { S.bMissing = true; UE_LOG(LogA9Staff, Error, TEXT("[A9] KADRO modeli yok: %d %s"), Jobs[i].Person, Jobs[i].Name); continue; }
				AA9CrewBody* B = GetWorld()->SpawnActor<AA9CrewBody>();
				if (!B || !B->Init(Jobs[i].Person)) { S.bMissing = true; if (B) { B->Destroy(); } continue; }
				bMade = true;
				if (UPrimitiveComponent* Skin = Cast<UPrimitiveComponent>(B->GetRootComponent())) { Skin->SetCastShadow(true); }      // dışarıda gerçek gölge; odalarda ışık pişmiştir
				S.Body = B; S.bFirst = true; S.Hip = B->HipUp();
				FVector2D P; double In; bool bGo;
				StaffAt(Jobs[i], Clock, P, S.Stop, In, bGo);
				S.P = FVector(P.X, -P.Y, 0.0) * 100.0; S.Yaw = -StopsOf(Jobs[i])[S.Stop].Yaw; S.Speed = 0.0; S.Aside = FVector2D::ZeroVector; S.Beat = static_cast<float>(In);
				if (Jobs[i].Prop) { S.Prop = AddMesh(FString(TEXT("/Game/Aether9/EarthSide/Meshes/SM_OY_")) + Jobs[i].Prop, Tunnel, FTransform::Identity, false); }
				for (TObjectPtr<UStaticMeshComponent>& X : S.Shade)
				{
					X = AddMesh(TEXT("/Engine/BasicShapes/Plane"), Tunnel, FTransform::Identity, false);
					if (UMaterialInterface* Y = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/EarthSide/Materials/M_TN_Temas.M_TN_Temas"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { X->SetMaterial(0, Y); } else { X->SetVisibility(false); }
				}
				UE_LOG(LogA9Staff, Display, TEXT("[A9] KADRO %s geldi: %.1f %.1f"), Jobs[i].Name, P.X, P.Y);
			}
		}
	}
	for (int32 i = 0; i < Jobs.Num(); ++i) { if (Staff[i].Body) { StaffBody(i, Dt, RoomNow, You); } }
	if (Staff.IsValidIndex(BesideWho) && Staff[BesideWho].Body && bWalk)
	{
		const FA9StaffOne& S = Staff[BesideWho];
		const FVector Side = FRotator(0.0, S.Yaw, 0.0).Vector();
		const FVector2D At(S.P.X * 0.01 - Side.Y * BesideFar, -(S.P.Y * 0.01 + Side.X * BesideFar)), To = FVector2D(S.P.X * 0.01, -S.P.Y * 0.01) - At;
		WalkAt = FromTunnelFrame(FVector(At.X, At.Y, 0.0));
		WalkYaw = 260.0 - FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)); WalkPitch = -9.0;
	}
}

FString AA9ExpeditionController::StaffBeside(int32 Person, double Metres)
{
	BesideWho = -1;
	const TArray<FStaffJob>& Jobs = StaffJobs();
	for (int32 i = 0; i < Jobs.Num() && i < Staff.Num(); ++i)
	{
		if (Jobs[i].Person != Person || FMath::Abs(Metres) < 0.1) { continue; }
		if (!Staff[i].Body) { return FString::Printf(TEXT("KADRO %d uzakta"), Person); }
		const TArray<FStaffStop>& Stops = Jobs[i].Stops;
		const FStaffStop& From = Stops[(Staff[i].Stop + Stops.Num() - 1) % Stops.Num()];
		Staff[i].P = FVector(From.X, -From.Y, 0.0) * 100.0; Staff[i].bFirst = true; Staff[i].bThere = false; Staff[i].Speed = 0.0;
		BesideWho = i; BesideFar = Metres;
	}
	return StaffText();
}

/** Bir kişinin bir karesi: saatin gösterdiği yere yürür, işini yapar, gelene bakar, yol verir. */
void AA9ExpeditionController::StaffBody(int32 I, float Dt, const FTransform& RoomNow, const FVector2D& You)
{
	const FStaffJob& J = StaffJobs()[I];
	FA9StaffOne& S = Staff[I];
	FVector2D Plan; int32 Stop; double In; bool bGo;
	StaffAt(J, Clock, Plan, Stop, In, bGo);
	const FStaffStop& At = StopsOf(J)[Stop];
	S.Beat += Dt; S.Met = FMath::Max(0.f, S.Met - Dt); S.Hello = FMath::Max(0.f, S.Hello - Dt);
	const FVector2D Here(S.P.X * 0.01, -S.P.Y * 0.01);
	const double Far = FVector2D::Distance(Here, You), Fast = StaffGo.Size();

	// ---- Yol verme: üstüne gelen bisiklet ya da araç bir buçuk saniye içinde yanından geçecekse kenara çekilir.
	FVector2D Want = FVector2D::ZeroVector;
	if (Fast > 1.6 && Far < 14.0)
	{
		const FVector2D Way = StaffGo / Fast, To = Here - You;
		const double Ahead = FVector2D::DotProduct(To, Way), Off = Way.X * To.Y - Way.Y * To.X;
		if (Ahead > 0.0 && Ahead < FMath::Max(3.5, Fast * 1.7) && FMath::Abs(Off) < 1.35) { Want = FVector2D(-Way.Y, Way.X) * (Off >= 0.0 ? 1.0 : -1.0) * (1.45 - FMath::Abs(Off)); S.Hold = 1.6f; }
	}
	else if (Far < 0.75) { Want = (Here - You).GetSafeNormal() * 0.5; S.Hold = 0.8f; }
	S.Hold = FMath::Max(0.f, S.Hold - Dt);
	if (!Want.IsNearlyZero() || S.Hold <= 0.f) { S.Aside = FMath::Vector2DInterpConstantTo(S.Aside, Want, Dt, Want.IsNearlyZero() ? 0.5f : 1.7f); }

	// ---- Yürüyüş
	const FVector2D Goal2 = (bGo ? FVector2D(At.X, At.Y) : Plan) + S.Aside;
	const FVector Goal(Goal2.X * 100.0, -Goal2.Y * 100.0, 0.0);
	const FVector To = FVector(Goal.X - S.P.X, Goal.Y - S.P.Y, 0.0);
	const double Left = To.Size();
	const bool bThere = Left < (S.bThere ? 14.0 : 4.0);
	if (bThere && !S.bThere) { S.Beat = 0.f; }
	S.bThere = bThere;
	const FVector Dir = To.GetSafeNormal();
	double WantYaw = bThere ? -At.Yaw : Dir.Rotation().Yaw, WantV = 0.0;
	if (bThere && StopsOf(J)[Stop].Do != EStaffDo::Dig && S.Hello > 0.f) { WantYaw = FMath::RadiansToDegrees(FMath::Atan2(-(You.Y - Here.Y), You.X - Here.X)); }
	// Yan yana duran iki kişi birbirine döner ve sırayla konuşur (gerçek sohbet kayıtları). Mühendisle rehberin sözleri kayıtlıdır (UA9StaffTalk); başka ikililer sessiz bakışır.
	int32 Mate = -1;
	if (bThere && At.Do == EStaffDo::Wait)
	{
		for (int32 k = 0; k < Staff.Num(); ++k)
		{
			if (k == I || !Staff[k].Body || !Staff[k].bThere || FVector::Dist2D(Staff[k].P, S.P) > 260.0) { continue; }
			FVector2D P2; int32 St2; double In2; bool bGo2;
			StaffAt(StaffJobs()[k], Clock, P2, St2, In2, bGo2);
			if (StopsOf(StaffJobs()[k])[St2].Do == EStaffDo::Wait) { Mate = k; break; }
		}
	}
	if (Mate >= 0 && S.Hello <= 0.f) { WantYaw = (Staff[Mate].P - S.P).Rotation().Yaw; }
	UA9StaffTalk* Chat = J.Person == StaffEngineer || J.Person == StaffGuide ? GetWorld()->GetSubsystem<UA9StaffTalk>() : nullptr;
	const int32 Part = J.Person == StaffEngineer ? 0 : 1;
	if (Chat && Part == 0 && Mate >= 0 && StaffJobs()[Mate].Person == StaffGuide)
	{
		const FVector Lips(0.0, 0.0, 158.0);
		Chat->Feed(RoomNow.TransformPosition(S.P + Lips), RoomNow.TransformPosition(Staff[Mate].P + Lips), FMath::Min(Far, FVector2D::Distance(FVector2D(Staff[Mate].P.X * 0.01, -Staff[Mate].P.Y * 0.01), You)), true);
	}
	const bool bChat = Chat && Mate >= 0 && Chat->IsTalking();
	if (!bThere)
	{
		const double Err = FMath::Abs(FMath::FindDeltaAngleDegrees(S.Yaw, WantYaw)), Top = J.Pace * StaffBrisk * 100.0 * (S.Hold > 0.f ? 1.7 : 1.12);
		// Yana bir adım: gövde dönmeden atılır.
		if (S.Hold > 0.f && Left < 160.0) { WantYaw = S.Yaw; WantV = FMath::Min(Top, 20.0 + Left * 2.2); }
		else { WantV = FMath::Min(Top, 9.0 + Left * 1.1) * FMath::Clamp(1.25 - Err / 62.0, 0.0, 1.0); }
	}
	S.Speed = FMath::FInterpConstantTo(S.Speed, WantV, Dt, WantV > S.Speed ? 130.0 : 170.0);
	S.Yaw = FRotator::NormalizeAxis(S.Yaw + (S.bFirst ? 0.0 : FMath::Clamp(FMath::FindDeltaAngleDegrees(S.Yaw, WantYaw) * 3.4, -135.0, 135.0) * Dt));
	const FVector Fwd = FRotator(0.0, S.Yaw, 0.0).Vector(), Right(-Fwd.Y, Fwd.X, 0.0);
	const FVector Vel = bThere ? FVector::ZeroVector : Dir * S.Speed;
	S.P += Dir * FMath::Min(S.Speed * Dt, Left);
	S.P.Z = 0.0;
	auto Floor = [](const FVector& X) { return A9Base::FloorUp(X.X * 0.01, -X.Y * 0.01) * 100.0; };
	const double Ground = Floor(S.P);
	S.Up = S.bFirst ? Ground : FMath::FInterpTo(S.Up, Ground, Dt, 9.f);

	// ---- Ayaklar: basan ayak yerinden oynamaz. Yol yürürken adım gerçek insan kaydındandır (FA9Gait); yerinde düzeltme ve yana kaçış küçük tek adımlardır.
	const FA9Gait& G9 = AA9CrewBody::Gait();
	const double LegK = S.Body->LegCm() / FMath::Max(40.f, G9.Leg), Usual = G9.Ok() ? G9.Stride * 0.826 : 85.0;      // Usual: kaydın hızı, cm/s (tur 1,21 s)
	const double Big = FMath::Clamp(FMath::Sqrt(FMath::Max(S.Speed, 1.0) / Usual), 0.50, 1.32);
	const bool bGait = G9.Ok() && !bThere && S.Hold <= 0.f && S.Speed > (S.Gait > 0.5 ? 28.0 : 36.0);
	S.Gait = S.bFirst ? (bGait ? 1.0 : 0.0) : FMath::FInterpConstantTo(S.Gait, bGait ? 1.0 : 0.0, static_cast<double>(Dt), 3.6);
	const FVector Body0(S.P.X, S.P.Y, 0.0);
	if (bGait && (S.bFirst || !S.bLock[0]))
	{
		if (S.bFirst) { S.Foot[0] = Body0 - Right * 9.5; S.Foot[1] = Body0 + Right * 9.5; }
		// Geride kalan ayak ilk kalkandır.
		const double B0 = FVector::DotProduct(S.Foot[0] - S.P, Fwd), B1 = FVector::DotProduct(S.Foot[1] - S.P, Fwd);
		S.Phase = B0 < B1 ? 0.56 : 0.06;
		for (int32 s = 0; s < 2; ++s) { S.Lock[s] = S.Foot[s]; S.bLock[s] = true; }
	}
	FVector Hips(S.P.X, S.P.Y, S.Up + S.Hip - 2.6);
	auto Ideal = [&](int32 s) { return Body0 + Right * (s ? 9.5 : -9.5); };
	FA9BodyAct Act;
	double Dip = 0.0;
	if (S.Gait > 0.0 && bGait)
	{
		const double Tour = G9.Stride * LegK * Big, Reach = LegK * Big, Mild = FMath::Clamp(Big, 0.55, 1.1), Toe = S.Body->FootCm();
		constexpr double Off = 0.56, Rest = 0.15;      // Off: parmak ucu yerden kalkar; Rest: taban tümüyle yerde
		const double Was = S.Phase;
		S.Phase = FMath::Fmod(S.Phase + S.Speed * Dt / Tour, 1.0);
		const double RestOn = (G9.Sample(Rest).On + 4.0) * Reach - Toe;      // 4: bacak önde ve arkada eşit uzansın
		for (int32 s = 0; s < 2; ++s)
		{
			const double Q = FMath::Fmod(S.Phase + (s ? 0.5 : 0.0), 1.0), Q0 = FMath::Fmod(Was + (s ? 0.5 : 0.0), 1.0);
			const FA9Gait::FAt A = G9.Sample(Q);
			// Topuk yere değdiği anda ayak kilitlenir (Lock) ve parmak ucu kalkana kadar oynamaz. Havadayken yerde sabit bir noktaya gider: gövde oraya vardığında ayak tam yerinde olur.
			if (Q < Off)
			{
				if (Q0 >= Off) { S.Lock[s] = S.Foot[s]; }
				S.Foot[s] = S.Lock[s];
			}
			else
			{
				const FVector Land = Ideal(s) + Fwd * ((1.0 - Q + Rest) * Tour + RestOn);
				S.Foot[s] = FMath::Lerp(S.Lock[s], Land, StaffEase((Q - Off) / (0.985 - Off)));
			}
			S.Foot[s].Z = 0.0;
			// Kayıttaki kalkma parmak kökünündür. Topuk basışında parmak zaten eğimle havadadır; o pay düşülür.
			const double Tilt = A.Tilt * Mild, Up = FMath::Max(0.0, A.Lift * Mild - FMath::Max(0.0, FMath::Sin(FMath::DegreesToRadians(-Tilt))) * (Toe + 5.0));
			S.Plant[s] = S.Foot[s];
			S.From[s] = S.Foot[s]; S.Step[s] = Q < Off ? 1.f : 0.f;      // yürüyüş burada kesilirse havadaki ayak kısa bir adımla iner
			Act.Foot[s] = S.Foot[s] + FVector(0.0, 0.0, Floor(S.Foot[s] + Fwd * Toe) + (Q < Off ? 0.0 : Up));
			Act.Heel[s] = static_cast<float>(Tilt);
		}
		const FA9Gait::FAt H0 = G9.Sample(S.Phase);
		Hips += Fwd * (H0.HipOn * Reach) - Right * (H0.HipLeft * 0.55) + FVector(0.0, 0.0, FMath::Lerp(0.0, 4.4 + H0.HipUp * LegK - FMath::Max(0.0, Big * Big - 1.0) * 3.6, S.Gait));
		Act.Phase = static_cast<float>(S.Phase); Act.Gait = static_cast<float>(StaffEase(S.Gait));
	}
	else
	{
		const double Span = FMath::Lerp(0.36, 0.46, FMath::Clamp(S.Speed / 100.0, 0.0, 1.0));
		if (S.bFirst) { for (int32 s = 0; s < 2; ++s) { S.Plant[s] = S.Foot[s] = Ideal(s); S.Step[s] = 1.f; } }
		if (S.Step[0] >= 1.f && S.Step[1] >= 1.f)
		{
			const FVector G = Vel.GetSafeNormal();
			const double D0 = FVector::Dist2D(S.Plant[0], Ideal(0)), D1 = FVector::Dist2D(S.Plant[1], Ideal(1)), B0 = FVector::DotProduct(Ideal(0) - S.Plant[0], G), B1 = FVector::DotProduct(Ideal(1) - S.Plant[1], G);
			const int32 s = S.Speed > 8.0 ? (B0 > B1 ? 0 : 1) : (D0 > D1 ? 0 : 1);
			if (FMath::Max(D0, D1) > 6.0) { S.From[s] = S.Plant[s]; S.Step[s] = 0.f; }
		}
		for (int32 s = 0; s < 2; ++s)
		{
			if (S.Step[s] < 1.f)
			{
				const FVector To1 = Ideal(s) + Vel * ((1.0 - S.Step[s]) * Span + Span * 0.5);
				S.Step[s] = FMath::Min(1.f, S.Step[s] + Dt / static_cast<float>(Span));
				S.Foot[s] = FMath::Lerp(S.From[s], To1, StaffEase(S.Step[s]));
				S.Foot[s].Z = FMath::Sin(UE_DOUBLE_PI * FMath::Pow(static_cast<double>(S.Step[s]), 0.85)) * FMath::Clamp(FVector::Dist2D(S.From[s], To1) * 0.09, 1.2, 4.0);
				if (S.Step[s] >= 1.f) { S.Plant[s] = FVector(S.Foot[s].X, S.Foot[s].Y, 0.0); S.Foot[s] = S.Plant[s]; }
			}
			else { S.Foot[s] = S.Plant[s]; }
			Dip = FMath::Max(Dip, FMath::Abs(FVector::DotProduct(S.Foot[s] - Body0, Fwd)));
			Act.Foot[s] = S.Foot[s] + FVector(0.0, 0.0, Floor(S.Foot[s]));
			S.bLock[s] = false;
		}
		Hips.Z += 1.6 - FMath::Min(6.0, Dip * Dip / 210.0);
		Act.Phase = static_cast<float>(S.Phase); Act.Gait = static_cast<float>(StaffEase(S.Gait));      // gövde yürüyüşten duruşa yumuşak döner
	}
	Act.Stand = 1.f; Act.Still = 1.f;

	// ---- İş, bakış, selam
	auto Near = [&](double X, double Y, double Z) { return Hips + Fwd * X + Right * Y + FVector(0.0, 0.0, Z); };
	auto Take = [&Act](int32 K, const FVector& P, float Curl) { Act.Hand[K] = P; Act.Use[K] = 1.f; Act.Curl[K] = Curl; };
	const double T = S.Beat + I * 1.7, YouZ = Ground + (bDriving ? 130.0 : 158.0);
	const FVector YouAt(You.X * 100.0, -You.Y * 100.0, YouZ);
	const EStaffDo Do = bThere ? At.Do : EStaffDo::Wait;
	FVector LookTo = Near(420.0, 60.0 * FMath::Sin(T * 0.23), 40.0), From = FVector::ZeroVector, Tip = FVector::ZeroVector;
	const bool bPole = J.Prop && FCString::Strcmp(J.Prop, TEXT("Pano")) != 0 && FCString::Strcmp(J.Prop, TEXT("Durbun")) != 0;
	if (bPole)
	{
		if (Do == EStaffDo::Sweep)
		{
			const double A = FMath::Sin(T * 2.5), Lift = FMath::Max(0.0, -FMath::Cos(T * 2.5)) * 5.0;
			From = Near(17.0, 5.0 + 3.0 * A, 36.0);
			Tip = FVector(S.P.X, S.P.Y, S.Up) + Fwd * (66.0 + 9.0 * FMath::Cos(T * 1.25)) + Right * (34.0 * A) + FVector(0, 0, 0.5 + Lift);
			Act.Bend = 13.f; LookTo = Tip;
		}
		else if (Do == EStaffDo::Dig)
		{
			const double Q = FMath::Fmod(T, 4.2) / 4.2, Push = StaffEase(Q / 0.28) * (1.0 - StaffEase((Q - 0.36) / 0.2)), Throw = StaffEase((Q - 0.46) / 0.18) * (1.0 - StaffEase((Q - 0.74) / 0.24));
			From = Near(19.0 + 6.0 * Push, 7.0, 24.0 - 12.0 * Push + 10.0 * Throw);
			Tip = FVector(S.P.X, S.P.Y, S.Up) + Fwd * (84.0 - 8.0 * Push) + Right * (58.0 * Throw) + FVector(0, 0, -4.0 * Push + 34.0 * Throw);
			Act.Bend = 17.f + 9.f * static_cast<float>(Push); Act.Brow = -0.4f; LookTo = Tip;
		}
		else
		{
			// Taşırken sap sağ elde, dik; dururken ucu yerde.
			From = Near(16.0, 27.0, 36.0); Tip = FVector(From.X, From.Y, S.Up + (bThere ? 0.5 : 9.0)) + Fwd * 10.0;
		}
		const FVector Line = (Tip - From).GetSafeNormal();
		const double Reach = (Tip - From).Size();
		if (Reach > 60.0) { From = Tip - Line * 138.0; }
		const bool bWork = Do == EStaffDo::Sweep || Do == EStaffDo::Dig;
		Take(1, bWork ? From + Line * 10.0 : From + Line * 24.0, 0.85f);
		if (bWork) { Take(0, From + Line * 58.0, 0.85f); }
	}
	else if (J.Prop && FCString::Strcmp(J.Prop, TEXT("Pano")) == 0)
	{
		const bool bWrite = Do == EStaffDo::Write;
		Take(0, bWrite ? Near(27.0, -9.0, 24.0) : Near(10.0, -25.0, -2.0), 0.7f);
		if (bWrite) { Take(1, Near(29.0 + 0.6 * FMath::Sin(T * 7.0), 1.0 + 7.0 * FMath::Frac(T * 0.22), 31.0 + 0.8 * FMath::Sin(T * 8.3)), 0.75f); LookTo = FMath::Fmod(T, 11.0) < 7.5 ? Near(32.0, -4.0, 26.0) : Near(400.0, 30.0, 60.0); Act.Bend = 5.f; }
	}
	else if (J.Prop)
	{
		const double Raise = Do == EStaffDo::Watch ? StaffEase((FMath::Fmod(T, 16.0) - 1.5) / 1.0) * (1.0 - StaffEase((FMath::Fmod(T, 16.0) - 12.0) / 1.0)) : 0.0;
		Take(0, FMath::Lerp(Near(20.0, -8.0, 26.0), Near(17.0, -7.0, 70.0), Raise), 0.6f); Take(1, FMath::Lerp(Near(20.0, 8.0, 26.0), Near(17.0, 7.0, 70.0), Raise), 0.6f);
		if (Raise < 0.05 && Do != EStaffDo::Watch) { Act.Use[0] = Act.Use[1] = 0.f; }
		LookTo = Near(2000.0, 700.0 * FMath::Sin(T * 0.12), 90.0);
	}
	// Tanıma: ilk gelişte baş selamı, bisiklet zilinde dönüp el sallar; görevi başındaki bekçi asker gibi selamlar.
	if (S.Met <= 0.f && Far < (Chat && Mate >= 0 ? 2.6 : 6.5)) { S.Met = 75.f; S.Hello = 2.8f; ++S.Times; }
	if (StaffBell > 0.f && Far < 16.0 && S.Hello <= 0.f && S.Met < 70.f) { S.Hello = 2.4f; S.Met = 75.f; }
	const bool bHands = !(Do == EStaffDo::Dig || Do == EStaffDo::Sweep);
	if (Far < 9.0 && (S.Hello > 0.f || (bHands && FMath::Fmod(T, 9.0) < 5.0)) && !(Do == EStaffDo::Watch && S.Hello <= 0.f)) { LookTo = YouAt; }
	if (S.Hello > 0.f)
	{
		const float K = static_cast<float>(StaffEase(S.Hello / 0.4) * StaffEase((2.8 - S.Hello) / 0.4 + 0.1));
		Act.Smile = 0.6f; Act.Brow = 0.4f;
		if (bHands && K > 0.3f && !(J.Prop && bPole))
		{
			if (Do == EStaffDo::Guard) { Take(1, Near(15.0, 15.0, 73.0), 0.05f); }
			else { Take(1, Near(24.0, 30.0 + 5.0 * FMath::Sin(T * 8.0), 62.0), 0.05f); }
		}
	}
	S.Body->SetPower((J.bSilo ? 1.35f * FMath::Clamp(SiloPower < 0.f ? 0.12f : SiloPower / 5.f, 0.12f, 1.f) : FMath::Lerp(1.42f, 0.09f, Dawn)));
	S.Body->Place(RoomNow, Hips, S.Yaw);
	const bool bSpeak = bChat && Chat->Speaker() == Part;
	if (Mate >= 0 && Far > (Chat ? 2.6 : 5.0)) { LookTo = Staff[Mate].P + FVector(0.0, 0.0, Staff[Mate].Up + 158.0); }
	S.Body->Step(Dt, RoomNow.TransformPosition(LookTo), bSpeak, bSpeak ? Chat->Mouth() : FVector2D::ZeroVector, Act);

	// ---- Elindeki ve ayağının dibindeki gölge
	if (S.Prop)
	{
		if (bPole)
		{
			const FVector Down = (Tip - From).GetSafeNormal();
			S.Prop->SetRelativeTransform(FTransform(FRotationMatrix::MakeFromZY(-Down, Do == EStaffDo::Sweep ? Fwd : Right).ToQuat(), From));
		}
		else if (FCString::Strcmp(J.Prop, TEXT("Pano")) == 0)
		{
			const FVector L = RoomNow.InverseTransformPosition(S.Body->Palm(0));
			const bool bWrite = Act.Use[1] > 0.f && Do == EStaffDo::Write;
			S.Prop->SetRelativeTransform(bWrite ? FTransform(FRotationMatrix::MakeFromZX(Fwd * 0.72 + FVector(0, 0, 0.69), Right).ToQuat(), L + Right * 9.0 + Fwd * 4.0 + FVector(0, 0, 4.0)) : FTransform(FRotationMatrix::MakeFromZX(Fwd * 0.96 - FVector(0, 0, 0.25), FVector(0, 0, 1)).ToQuat(), L + FVector(0, 0, -3.0)));
		}
		else
		{
			const FVector A = RoomNow.InverseTransformPosition(S.Body->Palm(0)), B = RoomNow.InverseTransformPosition(S.Body->Palm(1));
			const bool bUp = Act.Use[0] > 0.f;
			S.Prop->SetRelativeTransform(FTransform(FRotationMatrix::MakeFromYZ(-Fwd, FVector::UpVector).ToQuat(), bUp ? (A + B) * 0.5 : Near(15.5, 0.0, 33.0)));
		}
	}
	for (int32 s = 0; s < 2; ++s)
	{
		if (!S.Shade[s]) { continue; }
		const double High = S.Foot[s].Z;
		S.Shade[s]->SetRelativeTransform(FTransform(FRotator(0.0, S.Yaw, 0.0), FVector(S.Foot[s].X + Fwd.X * 7.0, S.Foot[s].Y + Fwd.Y * 7.0, Floor(S.Foot[s]) + 0.9 + 0.1 * s), FVector(0.60 + High * 0.012, 0.40 + High * 0.012, 1.0)));
	}
	S.bFirst = false;
}

FString AA9ExpeditionController::StaffText() const
{
	FString R;
	const TArray<FStaffJob>& Jobs = StaffJobs();
	for (int32 i = 0; i < Staff.Num() && i < Jobs.Num(); ++i) { if (Staff[i].Body) { R += FString::Printf(TEXT("%s %.1f %.1f durak %d hiz %.0f selam %d | "), Jobs[i].Name, Staff[i].P.X * 0.01, -Staff[i].P.Y * 0.01, Staff[i].Stop, Staff[i].Speed, Staff[i].Times); } }
	return FString::Printf(TEXT("KADRO %s"), *R);
}
