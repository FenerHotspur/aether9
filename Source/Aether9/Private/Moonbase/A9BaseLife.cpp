// A9BaseLife.cpp
// Üste evdeki hayat: vardiyası biten hava kilidinden girer, elbisesini çıkarır; pişirir, yer, okur, panoya bakar, uyur; saati gelince elbiseyle çıkar.
// Ay'da ağırlık vardır (altıda bir): burada yürürler. Ayak bastığı yerde kalır, bacaklar o noktaya çözülür; hazır animasyon yok. Bedeni A9CrewBody çözer.
// Gövdesi olmayan kişi (kendi modeli yapılmamış) eskisi gibi dışarıda kalır. Görev: Documentation/gorev_murettebat_2026-12-24.txt

#include "Moonbase/A9BaseSite.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Crew/A9CrewBody.h"
#include "Crew/A9CrewGrowth.h"
#include "Expedition/A9SurfaceAstronaut.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Health/A9Health.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Moonbase/A9CrewMember.h"
#include "Operations/A9Operations.h"
#include "Save/A9SaveStore.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Home, Log, All);

namespace
{
	TAutoConsoleVariable<float> CVarHomeHour(TEXT("a9.UsSaat"), -1.f, TEXT("Üs günü sınaması: 0-24, -1 = üssün saati"));
	TAutoConsoleVariable<int32> CVarHomeBody(TEXT("a9.UsBeden"), 0, TEXT("Yalnız sınama: 1 = üssün kendi insanı yerine gemi ekibinin bedenleri, 2 = ayrıca oyuncu uzakta da kapı oynar, 3 = Mira, Tomas, Ines"));
	constexpr int32 Hab = static_cast<int32>(EA9Building::Habitat);
	constexpr double Deck0 = 30.0, Tunnel = 230.0, FootOut = 9.0, HelmetUp = 2.1;      // cm: döşeme, hava kilidi, ayak aralığının yarısı
	const FVector Nil = FVector::ZeroVector;

	enum class EDo : uint8 { Panel, Stir, Eat, Drink, Read, Write, Wipe, Hold, Gaze, Stretch, Sleep };
	enum EShift : uint8 { Meal = 1, Own = 2, Rest = 4 };

	/** Bir iş. Yerler modülün ekseninde, Z döşemeden (cm). At: işin yeri; By: yanında durulan yer (oturma ve yatma için). */
	struct FChore
	{
		const TCHAR* Id;
		FVector At, By;
		double Yaw;
		EDo Do;
		FVector L, R, Look;
		const TCHAR* Prop;
		uint8 Side, When;
		float Min, Max, Weight;
		double Seat;      // oturağın yüksekliği; 0 ayakta
	};

	/** Ölçüler Tools/a9_us_mesh.py, modul_hab() ile aynıdır (Y işareti ters). */
	const TArray<FChore>& Chores()
	{
		static const TArray<FChore> C = {
			{ TEXT("console"), FVector(262, 206, 0), Nil, 38.2, EDo::Panel, FVector(316, 220, 90), FVector(289, 255, 90), FVector(318, 250, 112), nullptr, 0, Own, 30.f, 60.f, 1.6f, 0.0 },
			{ TEXT("cook"), FVector(-20, -322, 0), Nil, -90.0, EDo::Stir, FVector(-40, -372, 98), FVector(-2, -374, 100), FVector(-16, -386, 92), TEXT("Y_Guvec"), 0, Meal, 20.f, 34.f, 2.2f, 0.0 },
			{ TEXT("door_camera"), FVector(54, -322, 0), Nil, -90.0, EDo::Hold, FVector(28, -370, 95), FVector(84, -370, 95), FVector(44, -388, 118), nullptr, 0, Own, 14.f, 24.f, 0.9f, 0.0 },
			{ TEXT("eat_a"), FVector(60, -85, 0), FVector(112, -118, 0), 90.0, EDo::Eat, Nil, Nil, FVector(60, 0, 80), TEXT("Y_Guvec"), 0, Meal, 45.f, 80.f, 3.f, 46.0 },
			{ TEXT("eat_b"), FVector(60, 85, 0), FVector(112, 118, 0), -90.0, EDo::Eat, Nil, Nil, FVector(60, 0, 80), TEXT("Y_Tavuk"), 0, Meal, 45.f, 80.f, 3.f, 46.0 },
			{ TEXT("eat_c"), FVector(-50, 0, 0), FVector(-92, 48, 0), 0.0, EDo::Eat, Nil, Nil, FVector(60, 0, 80), TEXT("Y_Seftali"), 0, Meal, 45.f, 80.f, 2.8f, 46.0 },
			{ TEXT("coffee"), FVector(118, -292, 0), Nil, 120.0, EDo::Drink, Nil, Nil, FVector(60, 0, 110), TEXT("Y_KahveB"), 1, Meal | Own, 20.f, 36.f, 0.9f, 0.0 },
			{ TEXT("read"), FVector(-50, 0, 0), FVector(-92, 48, 0), 0.0, EDo::Read, Nil, Nil, Nil, TEXT("K_Defter"), 0, Own, 40.f, 75.f, 1.9f, 46.0 },
			{ TEXT("letters"), FVector(60, 85, 0), FVector(112, 118, 0), -90.0, EDo::Write, Nil, Nil, Nil, TEXT("K_Defter"), 0, Own, 35.f, 70.f, 1.6f, 46.0 },
			{ TEXT("stores"), FVector(160, 306, 0), Nil, 90.0, EDo::Write, Nil, Nil, FVector(160, 385, 95), TEXT("Tablet"), 0, Own | Meal, 20.f, 34.f, 1.0f, 0.0 },
			{ TEXT("locker"), FVector(282, -229, 0), Nil, -39.0, EDo::Hold, FVector(315, -274, 118), FVector(333, -252, 104), FVector(340, -276, 110), nullptr, 0, Own, 16.f, 28.f, 1.1f, 0.0 },
			{ TEXT("skylight"), FVector(-130, 176, 0), Nil, -52.0, EDo::Gaze, Nil, Nil, FVector(0, 0, 520), nullptr, 0, Own, 18.f, 40.f, 1.3f, 0.0 },
			{ TEXT("stretch"), FVector(-150, -186, 0), Nil, 40.0, EDo::Stretch, Nil, Nil, FVector(300, 80, 190), nullptr, 0, Own, 12.f, 22.f, 0.8f, 0.0 },
			{ TEXT("wipe_table"), FVector(-2, -92, 0), Nil, 90.0, EDo::Wipe, FVector(-12, -46, 78), FVector(20, -26, 78), FVector(20, -20, 74), TEXT("#bez"), 1, Meal, 14.f, 24.f, 0.9f, 0.0 },
			{ TEXT("bed_a"), FVector(-360, 160, 0), FVector(-286, 62, 0), 24.0, EDo::Sleep, Nil, Nil, Nil, nullptr, 0, Rest, 300.f, 600.f, 3.f, 60.0 },
			{ TEXT("bed_b"), FVector(-360, -160, 0), FVector(-286, -62, 0), -24.0, EDo::Sleep, Nil, Nil, Nil, nullptr, 0, Rest, 300.f, 600.f, 3.f, 60.0 } };
		return C;
	}
	double Day24(double H) { const double X = FMath::Fmod(H, 24.0); return X < 0.0 ? X + 24.0 : X; }
	bool Within(double H, double A, double B) { return A < B ? H >= A && H < B : H >= A || H < B; }
	/** 0: dışarıda iş; yoksa evde yapılacak şey. Biri hep gece vardiyasındadır: iki yatak üç kişiye yeter. */
	uint8 ShiftOf(int32 I, double Hours)
	{
		const bool bNight = I == FMath::FloorToInt32(Hours / 168.0) % 3;
		const double H = Day24(Hours + (bNight ? 12.0 : 0.0) + I * 0.35);
		if (Within(H, 22.0, 6.0)) { return Rest; }
		if (Within(H, 6.0, 7.5) || Within(H, 12.5, 14.0) || Within(H, 18.5, 20.0)) { return Meal; }
		return Within(H, 20.0, 22.0) ? Own : 0;
	}
	/** Masa ve tabureler: elips, cm. */
	bool HitsTable(const FVector& A, const FVector& B)
	{
		for (int32 q = 1; q < 14; ++q) { const FVector X = FMath::Lerp(A, B, q / 14.0); if (FMath::Square((X.X - 55.0) / 148.0) + FMath::Square(X.Y / 112.0) < 1.0) { return true; } }
		return false;
	}
	double Ease01(double T) { T = FMath::Clamp(T, 0.0, 1.0); return T * T * (3.0 - 2.0 * T); }
}

double AA9BaseSite::HomeHour() const
{
	const float Test = CVarHomeHour.GetValueOnGameThread();
	return Test >= 0.f ? static_cast<double>(Test) : A9Ops::Today(Rec()) * 24.0;
}

/** Göreve atanmış kişi; atama yoksa üssün kendi insanı (Mira 24, Tomas 25, Ines 26). */
int32 AA9BaseSite::PersonAt(int32 I) const
{
	static const EA9CrewPost Post[3] = { EA9CrewPost::Engineer, EA9CrewPost::Medical, EA9CrewPost::Science };
	if (const int32 Test = CVarHomeBody.GetValueOnGameThread()) { return Test == 3 ? 24 + I : 1 + I; }
	bool bChosen = false;
	CrewName(I, &bChosen);
	const FA9CrewFile* F = A9Crew::File();
	return bChosen && F ? A9Crew::Flying(*F, static_cast<int32>(Post[I])) : 24 + I;
}

bool AA9BaseSite::WantsHome(int32 I) const
{
	if (!A9Base::Running(Rec(), EA9Building::Habitat) || Rec().Buildings[Hab].PressureKpa < 20.f) { return false; }
	// Güneş fırtınasında kimse dışarıda çalışmaz.
	const double Now = A9Ops::Today(Rec());
	const A9Health::FStorm S = A9Health::StormAt(Now);
	const double Since = (Now - S.Start) * 24.0;
	if (S.Id >= 0 && Since > -0.5 && Since < 30.0) { return true; }
	// Mühendis arıza varken içeri girmez.
	if (I == 0) { for (int32 k = 0; k < A9Base::N; ++k) { if (Rec().Buildings[k].Fault && Rec().Parts >= 1.f) { return false; } } }
	return ShiftOf(I, HomeHour()) != 0;
}

void AA9BaseSite::HomePath(FHome& M, const FVector& To) const
{
	M.Path.Reset();
	FVector At = M.P;
	auto Add = [&](const FVector& X) { if (FVector::Dist2D(X, At) > 10.0) { M.Path.Add(FVector(X.X, X.Y, 0.0)); At = X; } };
	// Yataklar iki bölmenin arasındaki geçitten gidilir.
	const FVector Gate(-205.0, 0.0, 0.0);
	const bool bFrom = At.X < -235.0, bInto = To.X < -235.0;
	if (bFrom && !bInto) { Add(Gate); }
	const FVector Goal = bInto && !bFrom ? Gate : To;
	if (HitsTable(At, Goal))
	{
		// Masanın çevresinde sekiz durak: kısa olan yandan dolaşılır.
		static const FVector Ring[8] = { { 250, 0, 0 }, { 222, 140, 0 }, { 60, 172, 0 }, { -110, 132, 0 }, { -138, 0, 0 }, { -110, -132, 0 }, { 60, -172, 0 }, { 222, -140, 0 } };
		auto Near = [](const FVector& X) { int32 B = 0; for (int32 k = 1; k < 8; ++k) { if (FVector::DistSquared2D(Ring[k], X) < FVector::DistSquared2D(Ring[B], X)) { B = k; } } return B; };
		const int32 A = Near(At), Z = Near(Goal), Plus = (Z - A + 8) % 8;
		const int32 Way = Plus <= 4 ? 1 : -1, Count = Plus <= 4 ? Plus : 8 - Plus;
		int32 From = 0, Until = Count;
		// Görünen en uzak duraktan başlanır, hedefi gören ilk durakta bırakılır.
		while (From < Until && !HitsTable(At, Ring[(A + Way * (From + 1) + 8) % 8])) { ++From; }
		while (Until > From && !HitsTable(Ring[(A + Way * (Until - 1) + 8) % 8], Goal)) { --Until; }
		for (int32 k = From; k <= Until; ++k) { Add(Ring[(A + Way * k + 8) % 8]); }
	}
	Add(Goal);
	if (bInto && !bFrom) { Add(To); }
}

int32 AA9BaseSite::PickHome(int32 I) const
{
	const FHome& M = Homes[I];
	const TArray<FChore>& C = Chores();
	const uint8 Want = ShiftOf(I, HomeHour());
	const uint8 Now = Want ? Want : static_cast<uint8>(Own);
	TArray<double> W;
	W.Init(0.0, C.Num());
	double Sum = 0.0;
	for (int32 k = 0; k < C.Num(); ++k)
	{
		if (!(C[k].When & Now)) { continue; }
		bool bFree = true;
		for (int32 o = 0; o < 3; ++o) { bFree = bFree && (o == I || Homes[o].Deed < 0 || Homes[o].Stage == EHome::Out || FVector::Dist2D(C[Homes[o].Deed].At, C[k].At) > 74.0); }
		// Oyuncunun durduğu yere gidilmez.
		if (Who.IsValid() && FVector::Dist2D(Local(Hab, Who->GetActorLocation()), C[k].At) < 85.0) { bFree = false; }
		if (!bFree) { continue; }
		double V = C[k].Weight * (0.6 + 0.3 * ((static_cast<uint32>(M.Id + 3) * 2654435761u ^ static_cast<uint32>(k) * 40503u) % 5u));
		if (const double* T = M.Last.Find(k)) { V *= FMath::Clamp((HomeClock - *T) / 240.0, k == M.Deed ? 0.0 : 0.05, 1.0); }
		W[k] = V;
		Sum += V;
	}
	// Yatak dolu ya da yer yok: çatı penceresi.
	if (Sum <= 0.0) { return C.IndexOfByPredicate([](const FChore& X) { return X.Do == EDo::Gaze; }); }
	double R = FMath::FRand() * Sum;
	for (int32 k = 0; k < C.Num(); ++k) { if (W[k] > 0.0 && (R -= W[k]) <= 0.0) { return k; } }
	return -1;
}

void AA9BaseSite::HomeDeed(int32 I, int32 Deed, bool bAtOnce)
{
	FHome& M = Homes[I];
	const FChore& C = Chores()[Deed];
	if (M.Deed >= 0) { M.Last.Add(M.Deed, HomeClock); }
	M.Deed = Deed;
	M.Left = FMath::FRandRange(C.Min, C.Max);
	M.Beat = 0.f;
	M.Stuck = 0.f;
	const FVector To = C.Seat > 0.0 ? C.By : C.At;
	if (bAtOnce) { M.P = To; M.Yaw = C.Yaw; M.Path.Reset(); M.bThere = true; M.Ease = C.Seat > 0.0 ? 1.f : 0.f; M.bFirst = true; }
	else { M.bThere = false; HomePath(M, To); }
	UE_LOG(LogA9Home, Display, TEXT("[A9] EV %s (%02d) saat %.1f: %s"), *CrewName(I), M.Id, Day24(HomeHour()), C.Id);
}

void AA9BaseSite::EndHome()
{
	for (FHome& M : Homes) { if (IsValid(M.Body)) { M.Body->Destroy(); } M = FHome(); }
	LockUser = -1;
}

UStaticMeshComponent* AA9BaseSite::HomeProp(int32 I, const TCHAR* Name)
{
	while (HomeProps.Num() < 3) { HomeProps.Add(nullptr); HomePropName.Add(FString()); }
	const FString Want = Name ? Name : TEXT("");
	if (HomePropName[I] == Want) { return HomeProps[I]; }
	HomePropName[I] = Want;
	if (HomeProps[I]) { Keep.Remove(HomeProps[I]); HomeProps[I]->DestroyComponent(); HomeProps[I] = nullptr; }
	if (Want.IsEmpty()) { return nullptr; }
	const bool bPlain = Want.StartsWith(TEXT("#"));
	UStaticMeshComponent* C = FaultPart(bPlain ? TEXT("/Engine/BasicShapes/Cube.Cube") : *FString::Printf(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_%s.SM_AL_%s"), *Want, *Want));
	if (!C) { return nullptr; }
	C->SetCastShadow(false);
	if (bPlain)
	{
		C->SetWorldScale3D(FVector(0.15, 0.12, 0.008));
		if (UMaterialInterface* X = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Crew/Materials/M_MH_Kumas.M_MH_Kumas"), nullptr, LOAD_NoWarn | LOAD_Quiet))
		{
			UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(X, this);
			D->SetTextureParameterValue(TEXT("BC"), LoadObject<UTexture>(nullptr, TEXT("/Engine/EngineResources/WhiteSquareTexture.WhiteSquareTexture")));
			D->SetTextureParameterValue(TEXT("N"), LoadObject<UTexture>(nullptr, TEXT("/Game/Aether9/Crew/Textures/T_MH_Duz_N.T_MH_Duz_N")));
			C->SetMaterial(0, D);
		}
	}
	HomeProps[I] = C;
	return C;
}

void AA9BaseSite::TickHome(float Dt)
{
	if (!Who.IsValid() || !A9Base::Running(Rec(), EA9Building::Habitat)) { return; }
	HomeClock += Dt;
	const FTransform T = Place(Hab), Room = FTransform(FVector(0.0, 0.0, Deck0)) * T;
	const double Door = A9Base::Buildings()[Hab].DoorM * 100.0, Mid = Door - Tunnel * 0.5;
	const FVector You = Local(Hab, Who->GetActorLocation());
	const bool bYouIn = You.X < Door - Tunnel && FVector2D(You).Size() < 620.0, bYouLock = You.X >= Door - Tunnel - 40.0 && You.X < Door + 60.0 && FMath::Abs(You.Y) < 130.0;
	const bool bWatched = (!bResting && !bFlying && FVector2D(You).Size() < 4500.0) || CVarHomeBody.GetValueOnGameThread() == 2;
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const FVector Eyes = PC && PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : Who->GetActorLocation();
	const FVector Step = T.TransformPosition(FVector(Door + 215.0, 0.0, 0.0)), Inside = T.TransformPosition(FVector(Mid, 0.0, Deck0));
	const double ToRoom = T.Rotator().Yaw + 180.0;
	// Giysi dolabı: evde olanın kaskı kendi gözünün üstünde durur. Dolaba bakan kimin içeride olduğunu bilir.
	if (!Locker)
	{
		const FTransform Stand = FTransform(FRotator(0.0, -39.0, 0.0), FVector(340.0, -276.0, Deck0)) * T;
		Locker = FaultPart(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_Dolap.SM_AL_Dolap"));
		Locker->SetWorldTransform(Stand);
		static const double Bay[3] = { 1.0, -50.0, 50.0 };      // ENG ortada, CMD solda, SCI sağda
		for (int32 k = 0; k < 3; ++k)
		{
			UStaticMeshComponent* C = FaultPart(TEXT("/Game/Aether9/Moonbase/Crew/Meshes/SM_MR_Kask.SM_MR_Kask"));
			C->SetWorldTransform(FTransform(FRotator(0.0, 172.0 + 9.0 * k, 0.0), FVector(-2.0, Bay[k], 171.0 + HelmetUp)) * Stand);
			C->SetVisibility(false);
			Helmets.Add(C);
		}
	}
	for (int32 i = 0; i < 3; ++i)
	{
		FHome& M = Homes[i];
		AA9CrewMember* Man = Crew[i].Man;
		if (!Man) { continue; }
		M.T += Dt;
		auto Go = [&](EHome S) { M.Stage = S; M.T = 0.f; };
		auto Suit = [&](bool bOn) { Man->SetActorHiddenInGame(!bOn); Man->SetActorTickEnabled(bOn); };
		// Oyuncu uzaktayken kapı oynatılmaz: kişi doğrudan yer değiştirir. Kapı takılırsa da böyle çözülür.
		const bool bCut = !bWatched || M.T > 120.f;
		switch (M.Stage)
		{
		case EHome::Out:
		{
			if (M.T < 3.f || Crew[i].bTest || !WantsHome(i)) { break; }
			M.T = 0.f;
			const int32 P = PersonAt(i);
			if (!AA9CrewBody::Has(P)) { break; }
			if (!IsValid(M.Body) || M.Id != P)
			{
				if (IsValid(M.Body)) { M.Body->Destroy(); }
				M.Id = P;
				M.Body = GetWorld()->SpawnActor<AA9CrewBody>();
				if (!M.Body || !M.Body->Init(P)) { if (M.Body) { M.Body->Destroy(); M.Body = nullptr; } break; }
				M.Body->SetActorHiddenInGame(true);
				M.Hip = M.Body->HipUp();
			}
			Man->SetDeck(T, Door, Deck0);
			Go(EHome::ToDoor);
			break;
		}
		case EHome::ToDoor:
		{
			// Kapının önüne yürür. Yol üstündeki yapıların çevresinden dolaşır; kendi evi son metrelerde engel sayılmaz.
			Man->KeepOut.Reset();
			AddKeepOut(Man->KeepOut);
			Man->KeepOut.RemoveAll([&T](const TPair<FVector, double>& K) { return FVector::Dist2D(K.Key, T.GetLocation()) < 50.0; });
			const FVector Him = Local(Hab, Man->GetActorLocation());
			if (Him.X < Door + 60.0 && FVector2D(Him).Size() > 640.0) { Man->KeepOut.Emplace(T.GetLocation(), 790.0); }
			Man->KeepOut.Emplace(Lander, 620.0);
			Man->SetPose(AA9CrewMember::EPose::Stand);
			Man->GoTo(Step, ToRoom);
			if (bCut) { Suit(false); M.P = FVector(300.0, 0.0, 0.0); Go(EHome::In); HomeDeed(i, FMath::Max(0, PickHome(i)), true); break; }
			if (FVector::Dist2D(Man->GetActorLocation(), Step) < 60.0 && LockUser < 0 && !bYouLock) { LockUser = i; WantIn[Hab] = false; WantOut[Hab] = true; Go(EHome::ComeIn); }
			break;
		}
		case EHome::ComeIn:
			if (OutOpen[Hab] > 0.95f) { Man->KeepOut.Reset(); Man->GoTo(Inside, ToRoom); }
			if (FVector::Dist2D(Man->GetActorLocation(), Inside) < 45.0 || bCut) { WantOut[Hab] = false; WantIn[Hab] = true; Go(EHome::SwapIn); }
			break;
		case EHome::SwapIn:
			// Kapaklar kapalıyken elbise çıkar: iç kapak açılınca tulumuyla görünür.
			if ((OutOpen[Hab] <= 0.f && Lock[Hab] >= 1.f) || bCut)
			{
				Suit(false);
				M.P = FVector(Mid, 0.0, 0.0);
				M.Yaw = 180.0;
				M.Ease = 0.f;
				M.bFirst = true;
				M.Deed = -1;
				M.bThere = false;
				M.Path = { FVector(Door - Tunnel - 95.0, 0.0, 0.0) };
				Go(EHome::WalkIn);
			}
			break;
		case EHome::WalkIn:
			if (M.P.X < Door - Tunnel - 70.0 || bCut) { if (LockUser == i) { LockUser = -1; WantIn[Hab] = false; } Go(EHome::In); HomeDeed(i, FMath::Max(0, PickHome(i)), bCut); }
			break;
		case EHome::In:
		{
			if (!M.bThere) { break; }
			M.Left -= Dt;
			const bool bAsleep = Chores()[M.Deed].Do == EDo::Sleep;
			if (!WantsHome(i))
			{
				if (!bWatched) { Suit(true); double Yaw1 = 0.0; Man->Begin2(CrewSpot(Hab, Yaw1), Yaw1); M.Body->SetActorHiddenInGame(true); Go(EHome::Out); break; }
				if (LockUser < 0 && !bYouLock) { LockUser = i; WantOut[Hab] = false; WantIn[Hab] = true; M.bThere = false; HomePath(M, FVector(Door - Tunnel - 95.0, 0.0, 0.0)); M.Path.Add(FVector(Mid, 0.0, 0.0)); M.Last.Add(M.Deed, HomeClock); M.Deed = -1; Go(EHome::ToLock); break; }
			}
			const bool bRest = ShiftOf(i, HomeHour()) == Rest;
			if (bAsleep ? !bRest : M.Left <= 0.f || (bRest && M.Left > 12.f)) { const int32 D = PickHome(i); if (D >= 0 && D != M.Deed) { HomeDeed(i, D, false); } else { M.Left = 12.f; } }
			break;
		}
		case EHome::ToLock:
			if (M.P.X > Mid - 12.0 || bCut) { WantIn[Hab] = false; WantOut[Hab] = false; if (InOpen[Hab] <= 0.f || bCut) { WantOut[Hab] = true; Go(EHome::SwapOut); } }
			break;
		case EHome::SwapOut:
			if (Lock[Hab] <= 0.5f || bCut)
			{
				M.Body->SetActorHiddenInGame(true);
				Suit(true);
				Man->Begin2(Inside, T.Rotator().Yaw);
				Go(EHome::GoOut);
			}
			break;
		case EHome::GoOut:
			Man->KeepOut.Reset();
			if (OutOpen[Hab] > 0.95f) { Man->GoTo(Step, T.Rotator().Yaw); }
			if (FVector::Dist2D(Man->GetActorLocation(), Step) < 60.0 || bCut) { WantOut[Hab] = false; if (LockUser == i) { LockUser = -1; } Crew[i].At = -1; Crew[i].Stay = 0.f; Man->SetPose(AA9CrewMember::EPose::Work); Go(EHome::Out); }
			break;
		}
		const bool bIndoor = M.Stage == EHome::WalkIn || M.Stage == EHome::In || M.Stage == EHome::ToLock || M.Stage == EHome::SwapOut;
		if (Helmets.IsValidIndex(i)) { Helmets[i]->SetVisibility(M.Stage == EHome::In || (M.Stage == EHome::WalkIn && M.T > 6.f)); }
		if (!bIndoor || !IsValid(M.Body)) { if (HomeProps.IsValidIndex(i) && HomeProps[i]) { HomeProps[i]->SetVisibility(false); } for (int32 s = 0; s < 2; ++s) { if (HomeShade.IsValidIndex(i * 2 + s)) { HomeShade[i * 2 + s]->SetVisibility(false); } } continue; }
		// Kapalı kapının arkasında kimse çizilmez: oyuncu içeride, kilitte ya da açık iç kapağa yakınsa görünür. Yürüyüş yine de sürer.
		const bool bShow = bYouIn || bYouLock || FVector2D(Local(Hab, Eyes)).Size() < 470.0 || InOpen[Hab] > 0.f;
		M.Body->SetActorHiddenInGame(!bShow);
		HomeBody(i, Dt, Room, Eyes);
		if (!bShow && HomeProps.IsValidIndex(i) && HomeProps[i]) { HomeProps[i]->SetVisibility(false); }
	}
}

/** Evdeki bir kişinin bir karesi: yürüyüş, oturma, eller, bakış. */
void AA9BaseSite::HomeBody(int32 I, float Dt, const FTransform& Room, const FVector& Eyes)
{
	FHome& M = Homes[I];
	const FVector You = Room.InverseTransformPosition(Eyes);
	const FChore* C = M.Deed >= 0 ? &Chores()[M.Deed] : nullptr;
	const bool bSeat = C && C->Seat > 0.0;
	M.Beat += Dt;

	// ---- Yürüyüş: 0,65 m/s. Kalkmadan yürünmez.
	double WantYaw = M.bThere && C ? C->Yaw : M.Yaw, WantV = 0.0;
	if (!M.bThere)
	{
		M.Ease = FMath::Max(0.f, M.Ease - Dt / 1.7f);
		while (M.Path.Num() > 1 && FVector::Dist2D(M.P, M.Path[0]) < 26.0) { M.Path.RemoveAt(0); }
		if (M.Ease <= 0.f && M.Path.Num())
		{
			const FVector To = M.Path[0] - M.P;
			double Rest0 = To.Size2D();
			for (int32 q = 1; q < M.Path.Num(); ++q) { Rest0 += FVector::Dist2D(M.Path[q - 1], M.Path[q]); }
			const FVector Dir = To.GetSafeNormal2D();
			// Önündeki kişiye ve oyuncuya yol verir; uzun sürerse başka iş bulur.
			bool bWait = false;
			auto Ahead = [&](const FVector& X, double R) { const FVector Q = FVector(X.X - M.P.X, X.Y - M.P.Y, 0.0); return Q.Size() < R && FVector::DotProduct(Q.GetSafeNormal(), Dir) > 0.35; };
			bWait = Ahead(You, 92.0);
			for (int32 o = 0; o < 3; ++o) { if (o != I && Homes[o].Stage != EHome::Out && Homes[o].Stage != EHome::ToDoor && Homes[o].Stage != EHome::GoOut && (o < I || Homes[o].bThere) && Ahead(Homes[o].P, 62.0)) { bWait = true; } }
			// İç kapak açılmadan geçilmez.
			const double Gate = A9Base::Buildings()[Hab].DoorM * 100.0 - Tunnel;
			if (InOpen[Hab] < 0.9f && ((M.P.X > Gate - 60.0 && To.X > 0.0 && M.Path[0].X > Gate - 20.0) || (M.P.X > Gate + 30.0 && To.X < 0.0))) { bWait = true; M.Stuck = 0.f; }
			M.Stuck = bWait ? M.Stuck + Dt : 0.f;
			if (M.Stuck > 6.f && M.Stage == EHome::In) { const int32 D = PickHome(I); if (D >= 0) { HomeDeed(I, D, false); } return; }
			if (Rest0 < 5.0) { M.bThere = true; M.Beat = 0.f; }
			else
			{
				WantYaw = Dir.Rotation().Yaw;
				const double Err = FMath::Abs(FMath::FindDeltaAngleDegrees(M.Yaw, WantYaw));
				WantV = bWait ? 0.0 : FMath::Min(65.0, 9.0 + Rest0 * 1.1) * FMath::Clamp(1.25 - Err / 62.0, 0.0, 1.0);
			}
		}
	}
	else if (bSeat && FMath::Abs(FMath::FindDeltaAngleDegrees(M.Yaw, C->Yaw)) < 14.0) { M.Ease = FMath::Min(1.f, M.Ease + Dt / 1.9f); }
	M.Speed = FMath::FInterpConstantTo(M.Speed, WantV, Dt, WantV > M.Speed ? 75.0 : 130.0);
	const double Turn = FMath::Clamp(FMath::FindDeltaAngleDegrees(M.Yaw, WantYaw) * 3.4, -125.0, 125.0);
	M.Yaw = FRotator::NormalizeAxis(M.Yaw + Turn * Dt * (M.bFirst ? 0.0 : 1.0));
	const FVector Fwd = FRotator(0.0, M.Yaw, 0.0).Vector(), Right(-Fwd.Y, Fwd.X, 0.0);
	if (!M.bThere && M.Path.Num()) { M.P += (M.Path[0] - M.P).GetSafeNormal2D() * FMath::Min(M.Speed * Dt, FVector::Dist2D(M.Path[0], M.P)); }

	// ---- Oturma ve yatma: yanındaki yerden taburenin ya da yatağın üstüne.
	const double E = Ease01(M.Ease);
	const bool bBed = C && C->Do == EDo::Sleep;
	FVector Hips(M.P.X, M.P.Y, M.Hip - 2.6);
	FQuat Q = FRotator(0.0, M.Yaw, 0.0).Quaternion();
	if (bSeat && E > 0.0)
	{
		if (bBed)
		{
			// Yastık yatağın kapıdan uzak ucunda (yerel -Y).
			const FVector Head = FRotator(0.0, C->Yaw, 0.0).RotateVector(FVector(0.0, C->At.Y > 0.0 ? -1.0 : -1.0, 0.0));
			const FVector Lie = C->At + FVector(0.0, 0.0, C->Seat + 11.0) - Head * 6.0;
			const double Up1 = FMath::Sin(E * UE_DOUBLE_PI) * 10.0;
			Hips = FMath::Lerp(Hips, Lie, E) + FVector(0.0, 0.0, Up1);
			Q = FQuat::Slerp(Q, FRotationMatrix::MakeFromZX(Head, FVector::UpVector).ToQuat(), E);
		}
		else { Hips = FMath::Lerp(Hips, FVector(C->At.X, C->At.Y, C->Seat + 9.0), E); }
	}

	// ---- Ayaklar: basan ayak yerinden oynamaz; geride kalan adım atar.
	const FVector Body0(Hips.X, Hips.Y, 0.0);
	const double SeatFwd = bSeat && !bBed ? 34.0 * E : 0.0;
	auto Ideal = [&](int32 s) { return Body0 + Right * (s ? FootOut : -FootOut) * (1.0 + 0.6 * E) + Fwd * SeatFwd; };
	const double Span = FMath::Lerp(0.42, 0.56, FMath::Clamp(M.Speed / 65.0, 0.0, 1.0));
	if (M.bFirst) { for (int32 s = 0; s < 2; ++s) { M.Foot[s].Plant = M.Foot[s].Now = Ideal(s); M.Foot[s].K = 1.f; } }
	const bool bAir = M.Foot[0].K < 1.f || M.Foot[1].K < 1.f;
	const FVector Vel = !M.bThere && M.Path.Num() ? (M.Path[0] - M.P).GetSafeNormal2D() * M.Speed : Nil;
	if (!bAir)
	{
		const double D0 = FVector::Dist2D(M.Foot[0].Plant, Ideal(0)), D1 = FVector::Dist2D(M.Foot[1].Plant, Ideal(1));
		// Yürürken geride kalan ayak, dururken yerinden çok ayrılan ayak kalkar.
		const double B0 = FVector::DotProduct(Ideal(0) - M.Foot[0].Plant, Vel.GetSafeNormal()), B1 = FVector::DotProduct(Ideal(1) - M.Foot[1].Plant, Vel.GetSafeNormal());
		const int32 s = M.Speed > 8.0 ? (B0 > B1 ? 0 : 1) : (D0 > D1 ? 0 : 1);
		if (FMath::Max(D0, D1) > (M.Speed > 8.0 ? 6.0 : 5.0)) { M.Foot[s].From = M.Foot[s].Plant; M.Foot[s].K = 0.f; }
	}
	FA9BodyAct Act;
	double Dip = 0.0;
	for (int32 s = 0; s < 2; ++s)
	{
		FHome::FStep& X = M.Foot[s];
		const FVector Was = X.Now;
		if (X.K < 1.f)
		{
			const double Rest1 = (1.0 - X.K) * Span;
			X.To = Ideal(s) + Vel * (Rest1 + Span * 0.5);
			X.K = FMath::Min(1.f, X.K + Dt / static_cast<float>(Span));
			const double K = Ease01(X.K);
			X.Now = FMath::Lerp(X.From, X.To, K);
			X.Now.Z = FMath::Sin(UE_DOUBLE_PI * FMath::Pow(static_cast<double>(X.K), 0.85)) * FMath::Clamp(FVector::Dist2D(X.From, X.To) * 0.16, 2.5, 8.0);
			Act.Heel[s] = static_cast<float>((X.K < 0.5f ? 22.0 * (1.0 - X.K * 2.0) : -9.0 * FMath::Sin((X.K - 0.5) * 2.0 * UE_DOUBLE_PI)) * FMath::Clamp(M.Speed / 60.0, 0.0, 1.0));
			if (X.K >= 1.f) { X.Plant = FVector(X.Now.X, X.Now.Y, 0.0); X.Now = X.Plant; }
		}
		else
		{
			X.Now = X.Plant;
			M.Slide = FMath::Max(M.Slide, M.bFirst ? 0.f : static_cast<float>(FVector::Dist2D(Was, X.Now)));
			// Gövde öne geçince topuk kalkar.
			const double Back = FVector::DotProduct(Body0 - X.Plant, Fwd);
			Act.Heel[s] = static_cast<float>(FMath::Clamp((Back - 8.0) * 1.5, 0.0, 24.0) * FMath::Clamp(M.Speed / 50.0, 0.0, 1.0));
		}
		Dip = FMath::Max(Dip, FMath::Abs(FVector::DotProduct(X.Now - Body0, Fwd)));
		Act.Foot[s] = X.Now;
		// Kol karşı bacakla salınır.
		Act.Swing[1 - s] = static_cast<float>(FMath::Clamp(FVector::DotProduct(X.Now - Body0, Fwd) / 34.0, -1.0, 1.0) * FMath::Clamp(M.Speed / 55.0, 0.0, 1.0));
	}
	// Adım açıkken kalça biraz alçalır: bacak boyu yeter.
	Hips.Z -= (1.0 - E) * FMath::Min(5.0, Dip * Dip / 190.0);
	Act.Stand = bBed ? static_cast<float>(1.0 - Ease01(E * 1.6)) : 1.f;

	// ---- Eller ve bakış.
	auto Near = [&](double X, double Y, double Z) { return Hips + Q.RotateVector(FVector(X, Y, Z)); };
	auto Take = [&Act](int32 S, const FVector& P, float Curl) { if (!P.IsNearlyZero()) { Act.Hand[S] = P; Act.Use[S] = 1.f; Act.Curl[S] = Curl; } };
	const double T = M.Beat + M.Id * 1.7;
	const bool bBusy = M.bThere && C && (!bSeat || M.Ease > 0.85f);
	const bool bProp = C && C->Prop;
	FVector LookTo = Near(300.0, 0.0, 52.0);
	Act.Still = 1.f;
	if (bBusy)
	{
		if (!C->Look.IsNearlyZero()) { LookTo = C->Look; }
		const double Tick2 = FMath::Fmod(T, 2.8) / 2.8, Turn2 = FMath::FloorToDouble(T / 2.8);
		auto Dice = [&](double A) { return FMath::Frac(FMath::Sin((Turn2 + A) * 12.9898) * 43758.5453); };
		switch (C->Do)
		{
		case EDo::Panel:
		{
			const double Press = Ease01((Tick2 - 0.42) / 0.16) * (1.0 - Ease01((Tick2 - 0.70) / 0.2));
			Take(0, C->L, 0.35f);
			Take(1, C->R + Right * (18.0 * (Dice(1.0) - 0.5)) + FVector(0, 0, 9.0 * (1.0 - Press)), 0.4f);
			if (Dice(2.0) > 0.6) { LookTo = FVector(343, 268, 172); }      // göstergeler
			Act.Bend = 9.f; Act.Brow = Rec().Buildings[Hab].Fault ? -0.6f : -0.1f;
			break;
		}
		case EDo::Stir:
			Take(0, C->L, 0.6f);
			Take(1, C->R + FVector(5.0 * FMath::Cos(T * 2.6), 4.0 * FMath::Sin(T * 2.6), 1.5 * FMath::Sin(T * 1.3)), 0.75f);
			Act.Bend = 14.f; Act.Smile = 0.15f;
			break;
		case EDo::Eat:
		case EDo::Drink:
		{
			const double Q2 = FMath::Fmod(T, 8.5), Up1 = Ease01((Q2 - 2.0) / 1.1) * (1.0 - Ease01((Q2 - 4.3) / 1.1));
			Take(C->Side, FMath::Lerp(Near(31.0, C->Side ? 11.0 : -11.0, 27.0), Near(18.0, C->Side ? 3.0 : -3.0, 53.0), Up1), 0.7f);
			if (C->Do == EDo::Eat) { Take(1 - C->Side, Near(34.0, C->Side ? -13.0 : 13.0, 27.0), 0.4f); }
			Act.Smile = 0.2f;
			if (Up1 < 0.3) { for (int32 o = 0; o < 3; ++o) { if (o != I && Homes[o].Stage == EHome::In && Homes[o].bThere && Dice(5.0) > 0.45) { LookTo = Homes[o].P + FVector(0, 0, Homes[o].Ease > 0.5f ? 118.0 : 160.0); } } }
			break;
		}
		case EDo::Read:
			Take(0, Near(30.0, -9.0, 32.0), 0.62f);
			Take(1, Near(30.0, 10.0, 32.0), 0.62f);
			LookTo = Near(33.0, 3.0 * FMath::Sin(T * 1.1), 34.0 - 3.0 * FMath::Frac(T * 0.09));
			Act.Bend = 10.f;
			break;
		case EDo::Write:
			Take(0, Near(29.0, -8.0, 28.0), 0.62f);
			Take(1, Near(30.0 + 0.6 * FMath::Sin(T * 7.0), 1.0 + 7.0 * FMath::Frac(T * 0.22), 32.0 + 0.8 * FMath::Sin(T * 8.3)), 0.75f);
			if (C->Look.IsNearlyZero() || Dice(4.0) > 0.4) { LookTo = Near(31.0, 0.0, 30.0); }
			Act.Bend = 9.f;
			break;
		case EDo::Wipe:
			Take(0, C->L, 0.3f);
			Take(1, C->R + FVector(24.0 * FMath::Sin(T * 0.6) + 8.0 * FMath::Sin(T * 3.1), 10.0 * FMath::Cos(T * 3.1), 0.0), 0.25f);
			LookTo = Act.Hand[1];
			Act.Bend = 30.f;
			break;
		case EDo::Hold:
			Take(0, C->L + FVector(0, 3.0 * FMath::Sin(T * 0.6), 3.0 * FMath::Cos(T * 0.5)), 0.45f);
			Take(1, C->R + FVector(0, 4.0 * FMath::Sin(T * 0.55 + 1.0), 3.0 * FMath::Sin(T * 0.6)), 0.45f);
			Act.Bend = 8.f;
			break;
		case EDo::Gaze:
			Act.Smile = 0.3f; Act.Brow = 0.25f; Act.Bend = -6.f;
			break;
		case EDo::Stretch:
		{
			const double A = Ease01((FMath::Sin(T * 0.55) + 0.4) / 1.2);
			Take(0, Near(12.0 + 10.0 * (1.0 - A), -15.0, 26.0 + 74.0 * A), 0.1f);
			Take(1, Near(12.0 + 10.0 * (1.0 - A), 15.0, 26.0 + 74.0 * A), 0.1f);
			Act.Bend = static_cast<float>(-9.0 * A);
			break;
		}
		case EDo::Sleep:
			Take(0, Near(14.0, -5.0, 16.0), 0.35f);
			Take(1, Near(16.0, 5.0, 24.0), 0.35f);
			Act.bShut = true;
			LookTo = Near(200.0, 0.0, 70.0);
			break;
		}
	}
	if (bBed && E > 0.3) { Act.Long = 1.f; }
	if (!bBusy && bProp && !M.bThere && C->Do != EDo::Wipe) { Take(C->Side, Near(27.0, C->Side ? 13.0 : -13.0, 22.0), 0.7f); }      // eşyasını taşır
	// Yaklaşan oyuncu: göz teması, küçük bir gülümseme, bir söz; sonra işe dönüş.
	const double Far = FVector::Dist(You, Hips + FVector(0, 0, 62));
	const bool bAwake = !(bBed && E > 0.2);
	M.Met = Far < 190.0 ? M.Met + Dt : FMath::Max(0.f, M.Met - Dt * 0.12f);
	bool bTalk = false;
	if (bAwake && Far < 190.0 && M.Met < 4.2f) { LookTo = You; Act.Smile = 0.5f; Act.Brow = 0.3f; }
	FCrew& S = Crew[I];
	S.Shy -= Dt;
	if (bAwake && Far < 170.0 && M.Met > 0.8f && S.Shy <= 0.f && CrewQuiet <= 0.f && !HasInput()) { S.Shy = 95.f; CrewQuiet = 16.f; Tell(CrewWords(I), 6.5f); }
	if (S.Shy > 91.5f) { bTalk = true; LookTo = You; }

	M.Body->Place(Room, Hips, Q);
	const FVector2D Lips = bTalk ? FVector2D(FMath::Max(0.0, FMath::Sin(T * 13.0) * 0.45 + FMath::Sin(T * 7.3) * 0.35), 0.3 + 0.3 * FMath::Sin(T * 5.1)) : FVector2D::ZeroVector;
	M.Body->Step(Dt, Room.TransformPosition(LookTo), bTalk, Lips, Act);
	while (HomeShade.Num() < 6)
	{
		UStaticMeshComponent* X = FaultPart(TEXT("/Engine/BasicShapes/Plane.Plane"));
		X->SetCastShadow(false);
		if (UMaterialInterface* Y = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Crew/Materials/M_MH_Golge.M_MH_Golge"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { X->SetMaterial(0, Y); } else { X->SetHiddenInGame(true); }
		HomeShade.Add(X);
	}
	for (int32 s = 0; s < 2; ++s)
	{
		UStaticMeshComponent* X = HomeShade[I * 2 + s];
		X->SetVisibility(!M.Body->IsHidden() && !(bBed && E > 0.5));
		const double High = Act.Foot[s].Z;
		const FVector F(Act.Foot[s].X + Fwd.X * 7.0, Act.Foot[s].Y + Fwd.Y * 7.0, 0.7 + 0.1 * (I * 2 + s));
		X->SetWorldTransform(FTransform(FRotator(0.0, M.Yaw, 0.0), F, FVector(0.46 + High * 0.012, 0.27 + High * 0.012, 1.0)) * Room);
	}
	M.bFirst = false;
	++M.Frames;
	if (bBusy && M.Beat > 3.5f) { M.Miss = FMath::Max(M.Body->Miss(0) * Act.Use[0], M.Body->Miss(1) * Act.Use[1]); }
	if (UStaticMeshComponent* X = HomeProp(I, bProp ? C->Prop : nullptr))
	{
		X->SetVisibility(!M.Body->IsHidden());
		const FVector H = M.Body->Palm(C->Side);
		const FQuat Up1 = Room.GetRotation() * Q;
		FQuat F = Up1;
		if (bBusy && (C->Do == EDo::Read || C->Do == EDo::Write)) { F = FRotationMatrix::MakeFromXZ((H - Room.TransformPosition(Hips + FVector(0, 0, 66))).GetSafeNormal(), Up1.GetUpVector()).ToQuat(); }
		X->SetWorldLocationAndRotation(H, F);
	}
}

/** Sınama: ev | ev ver <kişi> <iş> [1 = hemen] | ev bak <kişi> <uzaklık> <yan> | ev gir <kişi> (kapıdan) */
void AA9BaseSite::HomeTest(const TArray<FString>& Args)
{
	const FString K = Args.Num() > 1 ? Args[1] : TEXT("durum");
	const int32 I = Args.Num() > 2 ? FMath::Clamp(FCString::Atoi(*Args[2]), 0, 2) : 0;
	if (A9Save::IsTest())
	{
		if (K == TEXT("ver") && Args.Num() > 3 && Homes[I].Stage == EHome::In)
		{
			const FString N = Args[3];
			const int32 D = Chores().IndexOfByPredicate([&N](const FChore& X) { return N == X.Id; });
			if (D >= 0) { HomeDeed(I, D, Args.Num() > 4 && Args[4] == TEXT("1")); Homes[I].Left = 600.f; }
		}
		else if (K == TEXT("bak"))
		{
			const FTransform Room = FTransform(FVector(0.0, 0.0, Deck0)) * Place(Hab);
			const FHome& M = Homes[I];
			const double Away = Args.Num() > 3 ? FCString::Atod(*Args[3]) : 200.0, Side = Args.Num() > 4 ? FCString::Atod(*Args[4]) : 60.0;
			const FRotator R(0.0, M.Yaw, 0.0);
			ViewHold = 60.f;
			ShowView(true, Room.TransformPosition(M.P + R.RotateVector(FVector(Away, Side, 0.0)) + FVector(0, 0, 140.0)), Room.TransformPosition(M.P + FVector(0, 0, 88.0)), 62.f);
		}
	}
	for (int32 i = 0; i < 3; ++i)
	{
		const FHome& M = Homes[i];
		UE_LOG(LogA9Home, Display, TEXT("[A9] EV durum %s (%02d): aşama %d, iş %s, %s, yer %s, el açığı %.0f, ayak kayması %.2f cm, saat %.1f"), *CrewName(i), M.Id, static_cast<int32>(M.Stage), M.Deed >= 0 ? Chores()[M.Deed].Id : TEXT("-"), M.bThere ? TEXT("yerinde") : TEXT("yolda"), *M.P.ToCompactString(), M.Miss, M.Slide, Day24(HomeHour()));
	}
}

bool AA9BaseSite::HomeCheck(FString& Out)
{
	// Her saat: en az bir kişi uyanık, uyuyan en çok iki (iki yatak); herkes günde 8 saat uyur, 4,5 saat sofrada, işi vardır. Hiçbir iş masanın içinde değil.
	bool bOk = true;
	int32 MostAsleep = 0;
	for (int32 Week = 0; Week < 3; ++Week)
	{
		int32 Slept[3] = {}, Ate[3] = {}, Out1[3] = {};
		for (int32 q = 0; q < 480; ++q)
		{
			int32 A = 0;
			for (int32 i = 0; i < 3; ++i) { const uint8 S = ShiftOf(i, Week * 168.0 + 24.0 + q * 0.05); A += S == Rest; Slept[i] += S == Rest; Ate[i] += S == Meal; Out1[i] += S == 0; }
			MostAsleep = FMath::Max(MostAsleep, A);
		}
		for (int32 i = 0; i < 3; ++i) { bOk = bOk && FMath::Abs(Slept[i] - 160) < 4 && FMath::Abs(Ate[i] - 90) < 6 && Out1[i] > 180; }
	}
	int32 Bad = 0;
	for (const FChore& C : Chores()) { const FVector P = C.Seat > 0.0 ? C.By : C.At; if (FMath::Square((P.X - 60.0) / 78.0) + FMath::Square(P.Y / 54.0) < 1.0 || P.Size2D() > 440.0) { ++Bad; Out += FString(C.Id) + TEXT(" "); } }
	Out += FString::Printf(TEXT("%d iş, aynı anda uyuyan en çok %d, yeri yanlış %d"), Chores().Num(), MostAsleep, Bad);
	return bOk && MostAsleep <= 2 && Bad == 0;
}
