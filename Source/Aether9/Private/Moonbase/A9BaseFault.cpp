// A9BaseFault.cpp
// Arızalar gözle görülür: her yapının hizmet noktasında bir direk durur. Lambası arızanın türünü söyler, kutusu yalnız elektrik arızasında açılır,
// sızan kapı contasından buz taneleri düz çizgide fışkırır (boşlukta sis kıvrılmaz). Eşya sahibin tasarımı (Tools/a9_alet6_mesh.py).
// Lamba benzetimdeki gerçek arızayı gösterir (A9BaseSim, FA9BaseBuilding::Fault); kendi başına yanmaz.

#include "Moonbase/A9BaseSite.h"

#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Core/Aether9CVars.h"
#include "Engine/StaticMesh.h"
#include "HAL/IConsoleManager.h"
#include "Health/A9Health.h"
#include "Living/A9LivingMoon.h"
#include "Living/A9LunarMemory.h"
#include "Operations/A9Operations.h"
#include "Materials/MaterialInstanceDynamic.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Fault, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarShelter(TEXT("a9.Barinak"), 0, TEXT("Test: 1 = şişme barınak ev çalışsa da durur."));
	/** Lamba yaprağındaki göz: MASTER ALARM, CABIN LEAK, O2 LOW, FUEL CRIT, POWER FAIL, THERMAL, COMMS LOST, FIRE. */
	int32 LampOf(EA9Fault F) { return F == EA9Fault::Leak ? 1 : (F == EA9Fault::Dust ? 4 : (F == EA9Fault::Drift ? 6 : 5)); }
	/** Sigortanın sol ucu, kutunun önüne göre cm (Tools/a9_alet6_mesh.py). */
	FVector FuseAt(int32 K) { return FVector(-3.6, -15.0, 105.6 - 5.0 * K); }
	enum ETool { Meter, Needle, Knob, Red, Black };
	bool IsRed(EA9Fault F) { return F == EA9Fault::Leak || F == EA9Fault::Drift; }
}

UStaticMeshComponent* AA9BaseSite::FaultPart(const TCHAR* Path)
{
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!M) { UE_LOG(LogA9Fault, Error, TEXT("[A9] EKSIK VARLIK: %s"), Path); }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(M);
	C->SetupAttachment(Root);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetLightingChannels(true, true, false);
	C->RegisterComponent();
	return C;
}

void AA9BaseSite::Weather(UStaticMeshComponent* C, double Floor)
{
	if (!C) { return; }
	for (int32 k = 0; k < C->GetNumMaterials(); ++k)
	{
		UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(C->GetMaterial(k));
		if (!D) { D = C->CreateDynamicMaterialInstance(k); }
		if (D) { D->SetScalarParameterValue(TEXT("Dis"), 1.f); D->SetScalarParameterValue(TEXT("Taban"), static_cast<float>(Floor)); }
	}
}

void AA9BaseSite::TickFaults(float Dt)
{
	if (Posts.Num() == 0) { Posts.SetNum(A9Base::N); }
	for (int32 i = 0; i < A9Base::N; ++i)
	{
		const FA9BaseBuilding& X = Rec().Buildings[i];
		FA9FaultPost& F = Posts[i];
		if (!F.Box)
		{
			FVector P;
			if (i == static_cast<int32>(EA9Building::Landing) || X.State < static_cast<uint8>(EA9BuildState::Running) || !(Banked & (1 << i))) { continue; }
			// Oyuncu hizmet noktasında durur; direk onun bir kol boyu önünde, duvar tarafında.
			const FTransform T = Place(i);
			const FVector Stand = T.TransformPosition(Service(i)), At = T.TransformPosition(Service(i) + FVector(-20.0, -88.0, 0.0));
			if (!BareGround(At, P)) { continue; }
			F.Base = FTransform(FRotator(0.0, (At - Stand).Rotation().Yaw, 0.0), P - FVector(0, 0, 1.5));
			F.Box = FaultPart(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_ArizaKutu.SM_AL_ArizaKutu"));
			F.Box->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
			F.Box->SetWorldTransform(F.Base);
			F.Door = FaultPart(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_ArizaKapak.SM_AL_ArizaKapak"));
			F.Lamp = FaultPart(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_Uyari.SM_AL_Uyari"));
			F.Lamp->SetWorldTransform(FTransform(FVector(-1.0, 0.0, 151.0)) * F.Base);
			F.Glow = F.Lamp->CreateDynamicMaterialInstance(0);
			Weather(F.Box, P.Z);
			Weather(F.Door, P.Z);
			if (F.Glow) { F.Glow->SetScalarParameterValue(TEXT("Dis"), 1.f); F.Glow->SetScalarParameterValue(TEXT("Parlak"), 9.f); }      // güneşin altında da okunur
			for (int32 k = 0; k < 3; ++k)
			{
				F.Fuse[k] = FaultPart(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_SigortB.SM_AL_SigortB"));
				F.Fuse[k]->SetWorldTransform(FTransform(FuseAt(k)) * F.Base);
			}
		}
		const EA9Fault Kind = static_cast<EA9Fault>(X.Fault);
		const bool bOn = Kind != EA9Fault::None;
		if (bOn && F.Shown != X.Fault && F.Glow) { F.Glow->SetScalarParameterValue(TEXT("Hangi"), static_cast<float>(LampOf(Kind))); }
		if (bOn) { F.Shown = X.Fault; }
		else if (F.Shown == 0) { F.Shown = static_cast<uint8>(A9Base::FaultKind(i)); if (F.Glow) { F.Glow->SetScalarParameterValue(TEXT("Hangi"), static_cast<float>(LampOf(A9Base::FaultKind(i)))); } }
		// Kırmızı yanıp söner, kehribar sabit yanar: anlam yalnız renkte değildir. Akkor telin ısınma gecikmesi vardır.
		const float Want = bOn ? (IsRed(Kind) ? (FMath::Frac(Clock * 0.9f) < 0.55f ? 1.f : 0.06f) : 1.f) : 0.f;
		F.Heat = FMath::FInterpTo(F.Heat, Want, Dt, 11.f);
		if (F.Glow) { F.Glow->SetScalarParameterValue(TEXT("Yanik"), F.Heat); }
		F.Open = FMath::FInterpTo(F.Open, (Kind == EA9Fault::Wear || Mend == i) && !(Mend == i && MendStep == 3) ? 1.f : 0.f, Dt, 3.f);
		F.Door->SetWorldTransform(FTransform(FRotator(0.0, 108.0 * F.Open, 0.0), FVector(-15.0, -20.0, 83.0)) * F.Base);

		const bool bLeak = Kind == EA9Fault::Leak && HatchOut[i] && X.PressureKpa > 3.f;
		if (bLeak && !F.Jet[0])
		{
			for (int32 k = 0; k < 2; ++k)
			{
				F.Jet[k] = FaultPart(TEXT("/Engine/BasicShapes/Plane.Plane"));
				F.Jet[k]->SetCastShadow(false);
				if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Immersion/Materials/M_TZ_Buz.M_TZ_Buz"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { F.Jet[k]->SetMaterial(0, M); F.JetMat[k] = F.Jet[k]->CreateDynamicMaterialInstance(0); }
				else { UE_LOG(LogA9Fault, Error, TEXT("[A9] EKSIK VARLIK: M_TZ_Buz")); }
			}
		}
		for (int32 k = 0; k < 2 && F.Jet[0]; ++k)
		{
			F.Jet[k]->SetVisibility(bLeak);
			if (!bLeak) { continue; }
			// Conta üst köşeden kaçırır; hız içerideki basınçla azalır.
			F.Jet[k]->SetWorldTransform(FTransform(FRotator(0.0, 0.0, k * 90.0), FVector(130.0, 0.0, 0.0), FVector(2.6, 1.5, 1.0)) * FTransform(FRotator(24.0, 14.0, 0.0), FVector(12.0, 70.0, 196.0)) * HatchOut[i]->GetComponentTransform());
			if (F.JetMat[k]) { F.JetMat[k]->SetScalarParameterValue(TEXT("Guc"), FMath::Clamp(X.PressureKpa / static_cast<float>(A9Base::WorkKpa), 0.15f, 1.f) * 5.f * (0.05f + 0.95f * FMath::Clamp(GA9SunNow, 0.f, 1.f))); }
		}
	}
}

// ---------------------------------------------------------------------------
// Sigorta tamiri. Ohm ölçümünde sağlam sigorta sıfıra yakın okur (ibre sağda), kopuk sigorta sonsuzda kalır (ibre solda): gerçek bir ölçü aletinin davranışı.
// Ölçmeden değiştirilebilir; sağlam olanı değiştirmek bir yedek harcar ve arıza sürer. Kolayda kopuk sigorta gözle de bellidir.
// ---------------------------------------------------------------------------

bool AA9BaseSite::BeginMend(int32 I)
{
	if (!Posts.IsValidIndex(I) || !Posts[I].Box || Rec().Buildings[I].Fault != static_cast<uint8>(EA9Fault::Wear)) { return false; }
	if (Rec().Parts < 1.f && Rec().Industry.Works.Cast <= 0) { return false; }      // yedek yoksa olağan yol nedenini söyler
	static const TCHAR* Names[] = { TEXT("Olcer"), TEXT("OlcerIbre"), TEXT("OlcerDugme"), TEXT("ProbK"), TEXT("ProbS") };
	if (Tools.Num() == 0) { for (const TCHAR* N : Names) { Tools.Add(FaultPart(*FString::Printf(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_%s.SM_AL_%s"), N, N))); } }
	for (UStaticMeshComponent* T : Tools) { T->SetVisibility(true); T->SetCastShadow(true); }
	Mend = I;
	MendStep = 0;
	MendT = 0.f;
	MendPick = 0;
	MendNeedle = -48.f;
	MendSpin = 0.f;
	MendTip[0] = FVector(-34.0, 10.0, 96.0);
	MendTip[1] = FVector(-34.0, 13.0, 94.0);
	// Hangisinin yandığı arızanın saatinden gelir: kayıt yüklenince değişmez.
	MendBad = (FMath::FloorToInt32(Rec().Hours / 24.0) + I * 7 + Rec().Repairs) % 3;
	const TCHAR* Burnt = TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_SigortA.SM_AL_SigortA");
	if (Aether9CVars::IsEasyMode()) { if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_Sigort.SM_AL_Sigort"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { for (int32 k = 0; k < 3; ++k) { if (k != MendBad) { Posts[I].Fuse[k]->SetStaticMesh(M); } } } }
	if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, Burnt, nullptr, LOAD_NoWarn | LOAD_Quiet)) { Posts[I].Fuse[MendBad]->SetStaticMesh(M); }
	Sound(TEXT("SW_A9_KapakKapa"), 0.4f);
	UE_LOG(LogA9Fault, Display, TEXT("[A9] Tamir başladı: %s, yanmış göz %d"), A9Base::Buildings()[I].Code, MendBad);
	return true;
}

void AA9BaseSite::EndMend()
{
	if (Mend < 0) { return; }
	Mend = -1;
	for (UStaticMeshComponent* T : Tools) { T->SetVisibility(false); }
	ShowView(false, FVector::ZeroVector, FVector::ZeroVector);
}

void AA9BaseSite::MendKey(int32 K)
{
	if (Mend < 0 || MendStep != 0) { return; }
	if (K == 0 || K == 1) { MendPick = FMath::Clamp(MendPick + (K == 0 ? -1 : 1), 0, 2); }
	else if (K == 2) { MendStep = 1; MendT = 0.f; }
	else if (K == 3) { MendStep = 2; MendT = 0.f; MendMove = 0.f; Sound(TEXT("SW_A9_KapakKapa"), 0.3f); }
	else { EndMend(); }
}

void AA9BaseSite::TickMend(float Dt)
{
	if (Mend < 0) { return; }
	FA9FaultPost& F = Posts[Mend];
	FA9BaseRecord& B = Rec();
	MendT += Dt;
	const FTransform T = F.Base;
	const double Sway = FMath::Sin(Clock * 0.9) * 0.25;
	ShowView(true, T.TransformPosition(FVector(-66.0, 2.0 + Sway, 109.0)), T.TransformPosition(FVector(0.0, 3.0, 104.5)), 66.f);

	// Uçlar: sigortanın iki başlığına değer; boşta seçili sigortanın önünde bekler.
	const FVector At = FuseAt(MendPick);
	const bool bTouch = MendStep == 1 && MendT < 2.6f;
	const FVector Goal[2] = { bTouch ? At + FVector(-2.0, 1.8, 0.0) : At + FVector(-12.0, 4.0, -1.5), bTouch ? At + FVector(-2.0, 15.2, 0.0) : At + FVector(-12.0, 14.0, -1.5) };
	for (int32 k = 0; k < 2; ++k)
	{
		const FVector Want = MendStep >= 2 ? FVector(-34.0, 24.0 + k * 3.0, 88.0) : Goal[k];
		MendTip[k] = FMath::VInterpTo(MendTip[k], Want, Dt, 9.f);
		Tools[k == 0 ? Red : Black]->SetWorldTransform(FTransform(FRotator(-16.0, k == 0 ? 172.0 : 188.0, 0.0).Quaternion(), FVector::ZeroVector) * FTransform(MendTip[k]) * T);
		// Modelin ucu eksenden 2,6 cm önde: iğnenin ucu başlığa gelsin.
		Tools[k == 0 ? Red : Black]->AddWorldOffset(T.TransformVector(FRotator(-16.0, k == 0 ? 172.0 : 188.0, 0.0).RotateVector(FVector(2.6, 0.0, 0.0))));
	}
	const bool bContact = bTouch && MendT > 0.35f && FVector::Dist(MendTip[0], Goal[0]) < 0.8;
	// İbre: yaylı, az sönümlü; değerine salınarak oturur.
	const float Read = bContact && MendPick != MendBad ? 46.f : -48.f;
	MendSpin += ((Read - MendNeedle) * 90.f - MendSpin * 9.f) * FMath::Min(Dt, 0.03f);
	MendNeedle = FMath::Clamp(MendNeedle + MendSpin * FMath::Min(Dt, 0.03f), -50.f, 52.f);
	const FTransform Dial = FTransform(FRotator(0.0, 24.0, 0.0), FVector(-24.0, 18.5, 91.0)) * T;
	Tools[Meter]->SetWorldTransform(Dial);
	Tools[Needle]->SetWorldTransform(FTransform(FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-MendNeedle)), FVector(-2.42, -0.204, 8.67)) * Dial);
	Tools[Knob]->SetWorldTransform(FTransform(FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-90.0)), FVector(-2.3, -0.204, 3.72)) * Dial);
	if (MendStep == 1)
	{
		if (bContact && !bMendWire) { bMendWire = true; Sound(TEXT("SW_EX_Bip"), MendPick != MendBad ? 0.25f : 0.f); }
		if (MendT > 3.1f) { MendStep = 0; bMendWire = false; }
	}
	// Değişim: eski sigorta öne çıkar, yenisi yerine oturur.
	if (MendStep == 2)
	{
		const float Was = MendMove;
		MendMove = FMath::Min(1.f, MendMove + Dt / 1.9f);
		const double Out = MendMove < 0.5f ? FMath::SmoothStep(0.0, 0.5, static_cast<double>(MendMove)) : 1.0 - FMath::SmoothStep(0.5, 1.0, static_cast<double>(MendMove));
		F.Fuse[MendPick]->SetWorldTransform(FTransform(FRotator(0.0, -14.0 * Out, 0.0), At + FVector(-30.0, -26.0, -16.0) * Out) * T);
		if (Was < 0.5f && MendMove >= 0.5f)
		{
			if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_Sigort.SM_AL_Sigort"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { F.Fuse[MendPick]->SetStaticMesh(M); }
		}
		if (MendMove >= 1.f)
		{
			Sound(TEXT("SW_A9_KapakKapa"), 0.45f);
			if (MendPick == MendBad)
			{
				FString Why;
				A9Base::Repair(B, Mend, Why);
				UE_LOG(LogA9Fault, Display, TEXT("[A9] Tamir bitti: %s, arıza %d, parça %.1f"), A9Base::Buildings()[Mend].Code, B.Buildings[Mend].Fault, B.Parts);
				MendStep = 3;
			}
			else
			{
				B.Parts = FMath::Max(0.f, B.Parts - 1.f);
				UE_LOG(LogA9Fault, Display, TEXT("[A9] Sağlam sigorta değişti: parça %.1f"), B.Parts);
				MendStep = 0;
				if (B.Parts < 1.f) { Tell(TEXT("Needs one spare part. Order more from Earth"), 6.f); Save(true); EndMend(); return; }
			}
			MendT = 0.f;
			Save(true);
		}
	}
	if (MendStep == 3 && MendT > 2.2f) { Sound(TEXT("SW_EX_Kayit"), 0.4f); EndMend(); }
}

void AA9BaseSite::TickGauges(float Dt)
{
	constexpr int32 H = static_cast<int32>(EA9Building::Habitat);
	const FA9BaseRecord& B = Rec();
	if (B.Buildings[H].Unpacked < 1.f) { return; }
	// Yer: konsolun üstü, yuvarlak duvarda (Tools/a9_us_mesh.py, modul_hab). Pano önü -X'tir.
	const FTransform Board_ = FTransform(FRotator(0.0, 38.0, 0.0), FVector(343.0, 268.0, 196.0)) * Place(H);
	if (Hands.Num() == 0)
	{
		auto Part_ = [this](const TCHAR* N) { return FaultPart(*FString::Printf(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_%s.SM_AL_%s"), N, N)); };
		Part_(TEXT("Panel"))->SetWorldTransform(Board_);
		for (int32 k = 0; k < 6; ++k) { Hands.Add(Part_(TEXT("Ibre"))); HandAt.Add(-135.f); }
		// Oksijeni bol, basıncı düşük havada sigara yasağı gerçek bir kuraldır; çıkış ve basınç levhaları kapının yanında.
		Part_(TEXT("Is_Cikis"))->SetWorldTransform(FTransform(FVector(444.0, 0.0, 291.0)) * Place(H));
		Part_(TEXT("Is_Basinc"))->SetWorldTransform(FTransform(FRotator(0.0, -20.0, 0.0), FVector(421.0, -153.0, 196.0)) * Place(H));
		Part_(TEXT("Is_Duman"))->SetWorldTransform(FTransform(FRotator(0.0, 19.0, 0.0), FVector(423.0, 146.0, 196.0)) * Place(H));
		// Acil durum kartları (Tools/a9_alet13_doku.py): yazılan adımlar oyunun gerçek adımlarıdır.
		Part_(TEXT("Kart2"))->SetWorldTransform(FTransform(FRotator(0.0, -20.0, 0.0), FVector(421.5, -153.0, 146.0)) * Place(H));
		Part_(TEXT("Kart3"))->SetWorldTransform(FTransform(FRotator(0.0, -24.5, 0.0), FVector(408.0, -186.0, 146.0)) * Place(H));
		Part_(TEXT("Kart4"))->SetWorldTransform(FTransform(FRotator(0.0, 24.5, 0.0), FVector(408.0, 186.0, 146.0)) * Place(H));
		Part_(TEXT("Tup9"))->SetWorldTransform(FTransform(FRotator(0.0, 19.0, 0.0), FVector(415.0, 143.0, 92.0)) * Place(H));
	}
	// Ölçekler Tools/a9_alet8_doku.py ile aynıdır.
	static const float Lo[6] = { 0.f, -40.f, 0.f, 0.f, 0.f, 0.f }, Hi[6] = { 60.f, 50.f, 500.f, 1500.f, 2000.f, 2.f };
	const double Now = A9Ops::Today(B);
	const A9Health::FPlace& Here = A9Health::Place(EA9Place::MoonBase);
	const A9Health::FStorm S = A9Health::StormAt(Now);
	const double Since = (Now - S.Start) * 24.0;
	// Fırtınada doz hızı: olayın toplamı 30 saate yayılır (A9Health fırtınasının süresi); tepe değeri değil ortalamadır.
	const float Storm = S.Id >= 0 && Since > 0.0 && Since < 30.0 ? A9Health::StormTotal(S, Here.Shield) / 30.f * 24.f : 0.f;
	const float Value[6] = { B.Buildings[H].PressureKpa, B.Buildings[H].TempC, B.BatteryKwh, B.Oxygen, B.Water, Here.MGyDay + Storm };
	for (int32 k = 0; k < 6; ++k)
	{
		const float Want = FMath::Clamp((Value[k] - Lo[k]) / (Hi[k] - Lo[k]), -0.02f, 1.03f) * 270.f - 135.f;
		HandAt[k] = FMath::FInterpTo(HandAt[k], Want, Dt, 2.4f);
		Hands[k]->SetWorldTransform(FTransform(FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-HandAt[k])), FVector(-3.6, (k % 3 - 1) * 23.0, k < 3 ? 36.5 : 13.5)) * Board_);
	}
}

void AA9BaseSite::TickWorkLamps(float Dt)
{
	// Yeri: yaşam modülünün ve yakıt binasının hizmet noktası; yapı çalışmaya başlayınca kurulur, ışığı işin yapıldığı yere bakar.
	static const EA9Building At[2] = { EA9Building::Habitat, EA9Building::Isru };
	for (int32 k = 0; k < 2; ++k)
	{
		const int32 I = static_cast<int32>(At[k]);
		if ((WorkSet & (1 << k)) || Rec().Buildings[I].State < static_cast<uint8>(EA9BuildState::Running) || !(Banked & (1 << I)) || Clock < 6.f) { continue; }
		WorkSet |= 1 << k;
		const FTransform T = Place(I);
		const FVector Look = T.TransformPosition(Service(I) + FVector(-20.0, -88.0, 0.0));
		FVector Best, P;
		double Room = 0.0;
		for (int32 a = 0; a < 16; ++a)
		{
			const FVector W = Look + FRotator(0.0, a * 22.5, 0.0).Vector() * 330.0;
			const double Free = Clearance(W, I);
			if (Free > Room && FVector::Dist2D(W, T.TransformPosition(Service(I))) > 210.0 && BareGround(W, P)) { Room = Free; Best = P; }
		}
		if (Room < 60.0) { continue; }
		UStaticMeshComponent* C = FaultPart(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_Tripod.SM_AL_Tripod"));
		C->SetWorldLocationAndRotation(Best - FVector(0, 0, 2.0), FRotator(0.0, (Best - Look).Rotation().Yaw, 0.0));
		C->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(0)) { WorkGlow.Add(D); }
		Weather(C, Best.Z);
		USpotLightComponent* L = NewObject<USpotLightComponent>(this);
		L->SetupAttachment(Root);
		L->SetMobility(EComponentMobility::Movable);
		L->SetIntensityUnits(ELightUnits::Candelas);
		L->SetIntensity(0.f);
		L->SetLightColor(FLinearColor(1.f, 0.80f, 0.55f));
		L->SetInnerConeAngle(20.f);
		L->SetOuterConeAngle(52.f);
		L->SetAttenuationRadius(2200.f);
		L->SetCastShadows(false);
		L->SetLightingChannels(true, true, false);
		L->RegisterComponent();
		const FVector From = Best + FVector(0.0, 0.0, 137.0) + (Look - Best).GetSafeNormal2D() * 24.0;
		L->SetWorldLocationAndRotation(From, (Look + FVector(0.0, 0.0, 95.0) - From).Rotation());
		WorkLamps.Add(L);
	}
	// Akkor lamba: ısınması ve sönmesi yarım saniyeyi bulur. Elektrik yoksa yanmaz.
	const bool bOn = GA9SunNow < 0.12f && (A9Base::PowerMade(Rec()) > 0.f || Rec().BatteryKwh > 1.f);
	WorkHeat = FMath::FInterpTo(WorkHeat, bOn ? 1.f : 0.f, Dt, 5.f);
	for (USpotLightComponent* L : WorkLamps) { L->SetVisibility(WorkHeat > 0.01f); L->SetIntensity(5200.f * WorkHeat * WorkHeat); }
	for (UMaterialInstanceDynamic* D : WorkGlow) { D->SetScalarParameterValue(TEXT("Yanik"), WorkHeat); }
}

void AA9BaseSite::TickShelter(float Dt)
{
	// İlk barınak gemiyle katlı gelir ve şişirilir; basılı ev aylar sonra çalışmaya başlayınca toplanır (sahibin tasarımı, Tools/a9_alet9_mesh.py).
	if (Clock < 1.5f) { return; }
	const bool bWant = Rec().bFounded && Rec().Buildings[static_cast<int32>(EA9Building::Habitat)].State < static_cast<uint8>(EA9BuildState::Running);
	if (!Shelter)
	{
		if (!bWant && !CVarShelter.GetValueOnGameThread()) { return; }
		FVector Best, P;
		double Room = 0.0;
		for (int32 k = 0; k < 24; ++k)
		{
			const FVector W = Lander + FRotator(0.0, (k & 1 ? -1.0 : 1.0) * (40.0 + (k / 2) * 11.0), 0.0).RotateVector(Heading) * 1350.0;
			double Low = 1.0e9, High = -1.0e9;
			bool bOk = Clearance(W, -1) > 430.0;
			for (int32 q = 0; q < 6 && bOk; ++q) { bOk = BareGround(W + FRotator(0.0, q * 60.0, 0.0).Vector() * 300.0, P); Low = FMath::Min(Low, P.Z); High = FMath::Max(High, P.Z); }
			const double Score = bOk ? 200.0 - (High - Low) : 0.0;
			if (Score > Room) { Room = Score; Best = FVector(W.X, W.Y, FMath::Lerp(Low, High, 0.35)); }
		}
		if (Room <= 0.0) { Best = Lander + FRotator(0.0, 90.0, 0.0).RotateVector(Heading) * 1500.0; Best.Z = GroundZ(Best); }
		Shelter = FaultPart(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_Kubbe.SM_AL_Kubbe"));
		Shelter->SetWorldLocationAndRotation(Best, FRotator(0.0, (Best - Lander).Rotation().Yaw, 0.0));      // kapısı (-X) iniş aracına bakar
		Shelter->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		Weather(Shelter, Best.Z);
		ShelterDoor = Shelter->GetComponentTransform().TransformPosition(FVector(-520.0, 0.0, 0.0));
		// Kapının yanında ilk günlerin erzağı ve suyu; barınakla birlikte kalkar.
		struct FStock { const TCHAR* Name; double X, Y, Yaw; };
		for (const FStock& Q : { FStock{ TEXT("Erzak"), -560.0, 215.0, 14.0 }, FStock{ TEXT("Bidon"), -575.0, 292.0, -22.0 }, FStock{ TEXT("Bidon"), -548.0, 318.0, 8.0 }, FStock{ TEXT("Bidon"), -590.0, -236.0, 40.0 } })
		{
			UStaticMeshComponent* C = FaultPart(*FString::Printf(TEXT("/Game/Aether9/Moonbase/Meshes/SM_AL_%s.SM_AL_%s"), Q.Name, Q.Name));
			FVector W = Shelter->GetComponentTransform().TransformPosition(FVector(Q.X, Q.Y, 0.0));
			W.Z = GroundZ(W) - 1.5;
			C->SetWorldLocationAndRotation(W, FRotator(0.0, Shelter->GetComponentRotation().Yaw + Q.Yaw, 0.0));
			Weather(C, W.Z);
			ShelterStock.Add(C);
		}
		bShelter = true;
		UE_LOG(LogA9Fault, Display, TEXT("[A9] Şişme barınak kuruldu: iniş aracından %.0f m, eğim payı %.0f cm"), FVector::Dist2D(Best, Lander) * 0.01, 200.0 - Room);
	}
	if (!bWant && bShelter && !CVarShelter.GetValueOnGameThread()) { bShelter = false; Shelter->SetVisibility(false); for (UStaticMeshComponent* C : ShelterStock) { C->SetVisibility(false); } Shelter->SetCollisionEnabled(ECollisionEnabled::NoCollision); }
}

void AA9BaseSite::DebugFault(int32 I, int32 Kind)
{
	if (!Rec().Buildings.IsValidIndex(I)) { return; }
	Rec().Buildings[I].Fault = static_cast<uint8>(Kind < 0 ? static_cast<int32>(A9Base::FaultKind(I)) : FMath::Clamp(Kind, 0, 4));
	Rec().Parts = FMath::Max(Rec().Parts, 4.f);
	UE_LOG(LogA9Fault, Display, TEXT("[A9] Arıza sınaması %s: %s"), A9Base::Buildings()[I].Code, A9Base::FaultText(Rec().Buildings[I].Fault));
}
