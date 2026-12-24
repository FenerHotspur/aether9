// A9CabinSubsystem.cpp

#include "Environment/A9CabinSubsystem.h"
#include "Environment/A9CabinLight.h"
#include "Radio/A9RadioSubsystem.h"

#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Player/A9HelmetSubsystem.h"
#include "Player/AstronautPawn.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundWave.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Cabin, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarCabin(TEXT("a9.Kabin"), 1, TEXT("Kokpit ek ayrıntıları: 0 = yok, 1 = var."));
	TAutoConsoleVariable<float> CVarDust(TEXT("a9.KabinToz"), 1.f, TEXT("Kabinde güneşte görünen toz tanecikleri: 0 = yok, 1 = olağan, 2 = yoğun."));

	TAutoConsoleVariable<float> CVarBounce(TEXT("a9.Sekme"), 1.f, TEXT("Pencereden giren güneşin panelden kabine sekmesi: 0 = yok, 1 = ölçülü, 2 = güçlü."));

	const TCHAR* Root = TEXT("/Game/Aether9/Immersion/");
	constexpr int32 MaxMotes = 520;
	// Kokpit v3 çerçevesinde yerler (cm). Raf: LMP kol dayanaklarının üstü.
	const FVector ShelfAt(69.0, 40.0, 429.2), HelmetAt(69.0, 40.0, 443.8);
	const FBox MoteBox(FVector(22, -92, 425), FVector(118, 92, 548));

	FAutoConsoleCommandWithWorldAndArgs CmdLook(TEXT("a9.Bak"), TEXT("Test: pilotun başını çevirir: a9.Bak <sapma> <yunuslama>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* World)
		{
			APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
			if (AAstronautPawn* P = PC ? Cast<AAstronautPawn>(PC->GetPawn()) : nullptr; P && A.Num() > 1) { P->SnapHeadTo(FCString::Atof(*A[0]), FCString::Atof(*A[1])); }
		}));
	FAutoConsoleCommandWithWorld CmdState(TEXT("a9.KabinDurum"), TEXT("Kabin ayrıntılarının durumunu yazar."),
		FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
		{
			if (const UA9CabinSubsystem* C = World ? World->GetSubsystem<UA9CabinSubsystem>() : nullptr) { UE_LOG(LogA9Cabin, Display, TEXT("[A9] Kabin: %s"), *C->DebugState()); }
		}));
}

bool UA9CabinSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

TStatId UA9CabinSubsystem::GetStatId() const { RETURN_QUICK_DECLARE_CYCLE_STAT(UA9CabinSubsystem, STATGROUP_Tickables); }

FTransform UA9CabinSubsystem::GetFrame() const { return Anchor.IsValid() ? Anchor->GetComponentTransform() : FTransform::Identity; }

void UA9CabinSubsystem::FindSun()
{
	double Best = -1.0;
	for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
	{
		const ULightComponent* L = It->GetLightComponent();
		if (L && L->IsVisible() && L->Intensity > Best) { Best = L->Intensity; SunLux = L->Intensity; SunDir = -L->GetForwardVector(); }
	}
}

bool UA9CabinSubsystem::RayThroughWindow(const FVector& P, const FVector& D)
{
	// Tools/blender/kokpit_layout.py WIN: iki yamuk pencere (iç cam x = 136, ağız x = 118) ve üst kenetlenme penceresi.
	auto Front = [&P, &D](double X, double Grow)
	{
		if (D.X < 0.02 || P.X >= X) { return false; }
		const FVector H = P + D * ((X - P.X) / D.X);
		if (H.Z < 474.0 - Grow || H.Z > 532.0 + Grow) { return false; }
		const double A = (H.Z - 474.0) / 58.0, Y = FMath::Abs(H.Y);
		return Y > FMath::Lerp(24.0, 14.0, A) - Grow && Y < FMath::Lerp(56.0, 70.0, A) + Grow;
	};
	if (Front(136.0, 0.0) && Front(118.0, 3.0)) { return true; }
	if (D.Z > 0.05 && P.Z < 558.0)
	{
		const FVector A = P + D * ((570.0 - P.Z) / D.Z), B = P + D * ((558.0 - P.Z) / D.Z);
		auto In = [](const FVector& H) { return FMath::Abs(H.X - 30.0) < 12.5 && FMath::Abs(H.Y + 45.0) < 8.5; };
		return In(A) && In(B);
	}
	return false;
}

bool UA9CabinSubsystem::SunReaches(const FVector& World) const
{
	if (!Anchor.IsValid()) { return false; }
	const FTransform F = GetFrame();
	return RayThroughWindow(F.InverseTransformPosition(World), F.InverseTransformVectorNoScale(SunDir));
}

bool UA9CabinSubsystem::Build()
{
	UWorld* World = GetWorld();
	UStaticMeshComponent* Panel = nullptr;
	for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
	{
		UStaticMeshComponent* C = It->GetStaticMeshComponent();
		if (C && C->GetStaticMesh() && C->GetStaticMesh()->GetName() == TEXT("SM_A9_K_K03_On_Paneller")) { Panel = C; break; }
	}
	auto Load = [](const TCHAR* N) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%sMeshes/%s.%s"), Root, N, N), nullptr, LOAD_NoWarn | LOAD_Quiet); };
	UStaticMesh* M[4] = { Load(TEXT("SM_IM_KokpitEk")), Load(TEXT("SM_IM_Raf")), Load(TEXT("SM_IM_Kask_Kabuk")), Load(TEXT("SM_IM_Kask_Vizor")) };
	UStaticMesh* Quad = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	UMaterialInterface* MoteMat = LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("%sMaterials/M_IM_Tanecik.M_IM_Tanecik"), Root), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Panel || !M[0] || !M[1] || !M[2] || !M[3] || !Quad || !MoteMat)
	{
		bFailed = true;
		UE_LOG(LogA9Cabin, Warning, TEXT("[A9] Kabin ek varlıkları yok (panel=%d): kokpit eski hâliyle kalır"), Panel ? 1 : 0);
		return false;
	}
	Anchor = Panel;
	FActorSpawnParameters SP;
	SP.ObjectFlags |= RF_Transient;
	Holder = World->SpawnActor<AActor>(AActor::StaticClass(), Panel->GetComponentTransform(), SP);
	if (!Holder) { bFailed = true; return false; }
	USceneComponent* Base = NewObject<USceneComponent>(Holder, TEXT("Kok"));
	Holder->SetRootComponent(Base);
	Base->SetMobility(EComponentMobility::Movable);
	Base->RegisterComponent();
	Base->AttachToComponent(Panel, FAttachmentTransformRules::SnapToTargetIncludingScale);
	auto Make = [this, Base](UStaticMesh* Mesh, const TCHAR* Name, const FVector& At, float Yaw)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Holder, Name);
		C->SetupAttachment(Base);
		C->SetRelativeLocationAndRotation(At, FRotator(0.f, Yaw, 0.f));
		C->SetStaticMesh(Mesh);
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetCastShadow(false);
		C->bReceivesDecals = false;
		C->RegisterComponent();
		return C;
	};
	Extra = Make(M[0], TEXT("KokpitEk"), FVector::ZeroVector, 0.f);
	Shelf = Make(M[1], TEXT("KaskRafi"), ShelfAt, 0.f);
	HelmetShell = Make(M[2], TEXT("KaskKabuk"), HelmetAt, -104.f);
	HelmetVisor = Make(M[3], TEXT("KaskVizor"), HelmetAt, -104.f);
	HelmetShell->SetCastShadow(true);
	Shelf->SetCastShadow(true);
	VisorMID = HelmetVisor->CreateDynamicMaterialInstance(0);

	Motes = NewObject<UInstancedStaticMeshComponent>(Holder, TEXT("Tanecikler"));
	Motes->SetupAttachment(Base);
	Motes->SetStaticMesh(Quad);
	Motes->SetMaterial(0, MoteMat);
	Motes->SetMobility(EComponentMobility::Movable);
	Motes->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Motes->SetCastShadow(false);
	Motes->bReceivesDecals = false;
	Motes->NumCustomDataFloats = 1;
	Motes->SetVisibility(false);
	Motes->RegisterComponent();
	Dust.SetNum(MaxMotes);
	Scratch.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), MaxMotes);
	for (FMote& P : Dust)
	{
		P.Pos = FVector(Rng.FRandRange(MoteBox.Min.X, MoteBox.Max.X), Rng.FRandRange(MoteBox.Min.Y, MoteBox.Max.Y), Rng.FRandRange(MoteBox.Min.Z, MoteBox.Max.Z));
		P.Vel = Rng.VRand() * 0.6;
		P.Size = FMath::Pow(Rng.FRand(), 4.f) * 0.13f + 0.030f;   // 0.3 - 1.6 mm: kumaş tiftiği ve toz
		P.Phase = Rng.FRand() * UE_TWO_PI;
		P.Lit = 0.f;
	}
	Motes->AddInstances(Scratch, false, false);
	for (int32 i = 0; i < 3; ++i)
	{
		RcsSounds[i] = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("%sAudio/SW_IM_RCS_%d.SW_IM_RCS_%d"), Root, i + 1, i + 1), nullptr, LOAD_NoWarn | LOAD_Quiet);
		CreakSounds[i] = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("%sAudio/SW_IM_Citirti_%d.SW_IM_Citirti_%d"), Root, i + 1, i + 1), nullptr, LOAD_NoWarn | LOAD_Quiet);
	}
	if (USoundWave* Air = LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("%sAudio/SW_IM_GiysiHava.SW_IM_GiysiHava"), Root), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		Air->bLooping = true;
		SuitAir = UGameplayStatics::CreateSound2D(World, Air, 1.f, 1.f, 0.f, nullptr, false, false);
		if (SuitAir) { SuitAir->SetVolumeMultiplier(0.f); SuitAir->Play(); }
	}
	FindSun();
	UE_LOG(LogA9Cabin, Display, TEXT("[A9] Kabin ek ayrıntıları kuruldu: %d + %d + %d üçgen, %d tanecik"), M[0]->GetNumTriangles(0), M[2]->GetNumTriangles(0) + M[3]->GetNumTriangles(0), M[1]->GetNumTriangles(0), MaxMotes);
	return true;
}

void UA9CabinSubsystem::SetReflection(const UMaterialInstanceDynamic* Source)
{
	if (!VisorMID || !Source) { return; }
	for (const TCHAR* N : { TEXT("CekimOn"), TEXT("CekimArka") })
	{
		UTexture* T = nullptr;
		if (Source->GetTextureParameterValue(FName(N), T) && T) { VisorMID->SetTextureParameterValue(FName(N), T); }
	}
	for (const TCHAR* N : { TEXT("OnF"), TEXT("OnR"), TEXT("OnU"), TEXT("ArkaF"), TEXT("ArkaR"), TEXT("ArkaU") })
	{
		FLinearColor V;
		if (Source->GetVectorParameterValue(FName(N), V)) { VisorMID->SetVectorParameterValue(FName(N), V); }
	}
	float T = 0.f;
	if (Source->GetScalarParameterValue(FName(TEXT("CekimTan")), T)) { VisorMID->SetScalarParameterValue(TEXT("CekimTan"), T); }
	VisorMID->SetScalarParameterValue(TEXT("Hazir"), 1.f);
}

void UA9CabinSubsystem::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	APlayerController* PC = World && World->HasBegunPlay() ? World->GetFirstPlayerController() : nullptr;
	const AAstronautPawn* Pilot = PC ? Cast<AAstronautPawn>(PC->GetPawn()) : nullptr;
	if (!Pilot || bFailed || (!Holder && !Build())) { return; }
	const float Dt = FMath::Min(DeltaTime, 0.05f);
	Clock += Dt;
	SunAge += Dt;
	if (SunAge > 2.f) { SunAge = 0.f; FindSun(); }

	const UA9MenuSubsystem* Menu = World->GetSubsystem<UA9MenuSubsystem>();
	const bool bMenu = Pilot->IsMenuLookActive() || (Menu && Menu->IsMenuOpen());
	const FVector Cam = PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : FVector::ZeroVector;
	const bool bInside = MoteBox.ExpandBy(60.0).IsInside(GetFrame().InverseTransformPosition(Cam));
	const bool bOn = CVarCabin.GetValueOnGameThread() != 0;
	const bool bWorn = UA9HelmetSubsystem::IsHelmetOn();
	auto Show = [](UStaticMeshComponent* C, bool b) { if (C && C->IsVisible() != b) { C->SetVisibility(b); } };
	Show(Extra, bOn && bInside);   // dışarıdan görünmez: dış kameralarda çizim yükü yok
	Show(Shelf, bOn && bInside);
	Show(HelmetShell, bOn && bInside && !bWorn);
	Show(HelmetVisor, bOn && bInside && !bWorn);
	TickSound(Dt, !bMenu, bInside);
	TickBounce(Dt, bOn && bInside);
	TickMotes(Dt, bOn && bInside && !bMenu && CVarDust.GetValueOnGameThread() > 0.01f);
}

void UA9CabinSubsystem::TickSound(float Dt, bool bPlay, bool bInside)
{
	// Vakum ses taşımaz. Kabinde duyulan: giysi havası, gövdeden iletilen itici vuruşu, metalin ısıl çıtırtısı. Dış kamerada hiçbiri yok.
	const bool bHear = bPlay && bInside;
	if (SuitAir)
	{
		AirLevel = FMath::FInterpTo(AirLevel, bHear && UA9HelmetSubsystem::IsHelmetOn() ? 0.30f : 0.f, Dt, 2.5f);
		SuitAir->SetVolumeMultiplier(AirLevel * UA9RadioSubsystem::Ambient(this));
	}
	const AActor* Craft = Anchor.IsValid() && Anchor->GetOwner() ? Anchor->GetOwner()->GetAttachParentActor() : nullptr;
	const USpacecraftFlightComponent* Flight = Craft ? Craft->FindComponentByClass<USpacecraftFlightComponent>() : nullptr;
	const float Rcs = Flight ? Flight->GetRCSActivity() : 0.f;
	RcsWait -= Dt;
	// Her yeni ateşleme tek bir vuruş; basılı tutunca yinelenmez (önceki sürümde saniyede üç kez çalıyordu). Arka arkaya kısa basışlar giderek kısılır.
	RcsTired = FMath::Max(0.f, RcsTired - Dt * 0.35f);
	if (bHear && Rcs > 0.12f && LastRcs <= 0.06f && RcsWait <= 0.f)
	{
		if (USoundBase* S = RcsSounds[Rng.RandHelper(3)]) { UGameplayStatics::PlaySound2D(this, S, (0.10f + 0.12f * FMath::Clamp(Rcs, 0.f, 1.f)) * (1.f - 0.7f * RcsTired) * UA9RadioSubsystem::Ambient(this), Rng.FRandRange(0.94f, 1.06f)); ++RcsCount; }
		RcsWait = 0.7f;
		RcsTired = FMath::Min(1.f, RcsTired + 0.34f);
	}
	LastRcs = Rcs;
	CreakWait -= Dt;
	if (bHear && CreakWait <= 0.f)
	{
		if (USoundBase* S = CreakSounds[Rng.RandHelper(3)]) { UGameplayStatics::PlaySound2D(this, S, Rng.FRandRange(0.10f, 0.22f), Rng.FRandRange(0.8f, 1.15f)); }
		CreakWait = Rng.FRandRange(14.f, 46.f);
	}
}

void UA9CabinSubsystem::TickBounce(float Dt, bool bOn)
{
	// Güneş ışığı üç pencereden girer; huzme kabinin içinde bir yüzeye düşer ve oradan yayılır. Akı = aydınlık x pencere alanı x açı x yüzeyin yansıtması.
	struct FPane { FVector At, Out; float Area; };
	static const FPane Panes[3] = { { FVector(127, -41, 503), FVector(1, 0, 0), 0.24f }, { FVector(127, 41, 503), FVector(1, 0, 0), 0.24f }, { FVector(30, -45, 564), FVector(0, 0, 1), 0.04f } };
	const FBox Room(FVector(-20, -92, 425), FVector(118, 92, 552));
	const FVector S = GetFrame().InverseTransformVectorNoScale(SunDir);
	// Önceden hesaplanmış ışık varsa bu kaba yaklaşıma gerek yok.
	const UA9CabinLight* Real = GetWorld()->GetSubsystem<UA9CabinLight>();
	const float Gain = Real && Real->IsReady() ? 0.f : CVarBounce.GetValueOnGameThread();
	for (int32 i = 0; i < 3; ++i)
	{
		const float Face = static_cast<float>(FMath::Max(0.0, FVector::DotProduct(S, Panes[i].Out)));
		const float Want = bOn && Gain > 0.01f && Face > 0.04f ? FMath::Min(GetSunLux() * Panes[i].Area * Face * 0.22f, 6000.f) * Gain : 0.f;
		BounceLm[i] = FMath::FInterpTo(BounceLm[i], Want, Dt, 5.f);
		if (BounceLm[i] < 1.f) { if (Bounce[i] && Bounce[i]->IsVisible()) { Bounce[i]->SetVisibility(false); } continue; }
		if (!Bounce[i])
		{
			UPointLightComponent* L = NewObject<UPointLightComponent>(Holder);
			L->SetupAttachment(Holder->GetRootComponent());
			L->SetMobility(EComponentMobility::Movable);
			L->SetIntensityUnits(ELightUnits::Lumens);
			L->SetCastShadows(false);
			L->SetAttenuationRadius(210.f);
			L->SetSourceRadius(16.f);
			L->SetSoftSourceRadius(30.f);
			L->SetSpecularScale(0.15f);
			L->SetLightColor(FLinearColor(1.f, 0.93f, 0.82f));
			L->RegisterComponent();
			Bounce[i] = L;
		}
		// Huzmenin düştüğü nokta: pencereden içeri doğru, kabinin iç yüzeyine kadar.
		if (Face > 0.02f)
		{
			const FVector D = -S;
			FVector P = Panes[i].At;
			double T = 260.0;
			for (int32 k = 0; k < 3; ++k) { if (FMath::Abs(D[k]) > 1e-4) { const double Far = ((D[k] > 0.0 ? Room.Max[k] : Room.Min[k]) - P[k]) / D[k]; if (Far > 0.0) { T = FMath::Min(T, Far); } } }
			P += D * FMath::Max(T - 22.0, 12.0);      // yüzeyin biraz önünde
			P = FVector(FMath::Clamp(P.X, Room.Min.X, Room.Max.X), FMath::Clamp(P.Y, Room.Min.Y + 12.0, Room.Max.Y - 12.0), FMath::Clamp(P.Z, Room.Min.Z + 12.0, Room.Max.Z - 12.0));
			Bounce[i]->SetRelativeLocation(P);
		}
		Bounce[i]->SetIntensity(BounceLm[i]);
		if (!Bounce[i]->IsVisible()) { Bounce[i]->SetVisibility(true); }
	}
}

void UA9CabinSubsystem::TickMotes(float Dt, bool bShow)
{
	if (Motes->IsVisible() != bShow) { Motes->SetVisibility(bShow); }
	const FTransform F = GetFrame();
	const FVector V = Anchor->GetComponentVelocity().IsNearlyZero() && Anchor->GetOwner() && Anchor->GetOwner()->GetAttachParentActor() ? Anchor->GetOwner()->GetAttachParentActor()->GetVelocity() : Anchor->GetComponentVelocity();
	// Araç hızlanınca kabin havasındaki tanecikler geride kalır; hava onları yavaşça yeniden taşır.
	const FVector Accel = Dt > 0.f ? F.InverseTransformVectorNoScale(V - LastVelocity) / Dt : FVector::ZeroVector;
	LastVelocity = V;
	Drift += -Accel.GetClampedToMaxSize(600.0) * Dt * 0.35;
	Drift *= FMath::Exp(-1.6f * Dt);
	if (!bShow) { return; }
	const APlayerCameraManager* Cam = GetWorld()->GetFirstPlayerController()->PlayerCameraManager;
	const FVector Eye = F.InverseTransformPosition(Cam->GetCameraLocation());
	const FVector S = F.InverseTransformVectorNoScale(SunDir);
	const float Amount = FMath::Clamp(CVarDust.GetValueOnGameThread(), 0.f, 2.f);
	const int32 Count = FMath::RoundToInt(MaxMotes * FMath::Min(Amount, 1.f));
	LitCount = 0;
	const FVector Size = MoteBox.GetSize();
	for (int32 i = 0; i < Dust.Num(); ++i)
	{
		FMote& P = Dust[i];
		// Havalandırma: üstten öne, alttan geriye çok yavaş dolaşım (1-2 cm/s) ve küçük girdaplar.
		const FVector Air(0.9 * FMath::Sin((P.Pos.Z - 486.0) * 0.045), 0.5 * FMath::Sin(Clock * 0.21 + P.Phase), 0.45 * FMath::Cos(P.Pos.X * 0.05 + Clock * 0.17 + P.Phase));
		P.Vel = FMath::VInterpTo(P.Vel, Air * 1.3 + Drift, Dt, 1.2f);
		P.Pos += P.Vel * Dt;
		for (int32 k = 0; k < 3; ++k)
		{
			if (P.Pos[k] < MoteBox.Min[k]) { P.Pos[k] += Size[k]; P.Lit = 0.f; }
			else if (P.Pos[k] > MoteBox.Max[k]) { P.Pos[k] -= Size[k]; P.Lit = 0.f; }
		}
		const bool bLit = RayThroughWindow(P.Pos, S);
		P.Lit = FMath::FInterpTo(P.Lit, bLit ? 1.f : 0.f, Dt, 7.f);
		LitCount += bLit ? 1 : 0;
		const FVector To = Eye - P.Pos;
		const double Dist = To.Size();
		// Uzaktaki tanecik bir pikselin altına inince titremesin: en az ~1.1 piksel çizilir, parlaklığı alanla düşer.
		const double Min = Dist * 0.0013, Real = P.Size, Draw = FMath::Max(Real, Min);
		const float Glint = 0.75f + 0.25f * FMath::Sin(Clock * (0.8f + P.Size * 20.f) + P.Phase * 3.f);   // düzensiz tiftik dönerken parlar
		// Güneşe doğru bakınca öne saçılım: aynı taneciğin parlaklığı artar.
		const float Forward = 0.35f + 1.9f * FMath::Pow(FMath::Clamp(static_cast<float>(FVector::DotProduct(-To / FMath::Max(Dist, 1.0), S)), 0.f, 1.f), 4.f);
		const float Near = FMath::Clamp((static_cast<float>(Dist) - 14.f) / 14.f, 0.f, 1.f);
		// Tavan lambalarının yakınında çok hafif seçilir.
		const float Lamp = 0.11f + 0.35f * FMath::Exp(-static_cast<float>(FMath::Min((P.Pos - FVector(55, -25, 545)).SizeSquared(), (P.Pos - FVector(55, 25, 545)).SizeSquared())) / 1100.f);
		const float Bright = i < Count ? FMath::Max(P.Lit * Forward, Lamp) * Glint * Near * static_cast<float>(Real / Draw) * FMath::Max(Amount, 1.f) : 0.f;
		Scratch[i] = FTransform(FRotationMatrix::MakeFromZ(To).ToQuat(), P.Pos, Bright > 0.002f ? FVector(Draw * 2.2 / 100.0) : FVector::ZeroVector);
		Motes->SetCustomDataValue(i, 0, Bright, false);
	}
	Motes->BatchUpdateInstancesTransforms(0, Scratch, false, true, true);
}

FString UA9CabinSubsystem::DebugState() const
{
	const UA9HelmetSubsystem* H = GetWorld()->GetSubsystem<UA9HelmetSubsystem>();
	return FString::Printf(TEXT("itici_sesi=%d kurulu=%d ek=%d rafta_kask=%d tanecik=%d guneste=%d kubbe=%d cekim=%d gunes_goze=%d"), RcsCount, Holder ? 1 : 0, Extra && Extra->IsVisible() ? 1 : 0, HelmetShell && HelmetShell->IsVisible() ? 1 : 0, Dust.Num(), LitCount,
		H && H->IsDome() ? 1 : 0, H ? H->GetCaptureCount() : 0, GetWorld()->GetFirstPlayerController() && GetWorld()->GetFirstPlayerController()->PlayerCameraManager && SunReaches(GetWorld()->GetFirstPlayerController()->PlayerCameraManager->GetCameraLocation()) ? 1 : 0);
}
