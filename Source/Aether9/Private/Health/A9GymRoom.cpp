// A9GymRoom.cpp

#include "Health/A9GymRoom.h"

#include "Player/AstronautPawn.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Health/A9Health.h"
#include "Kismet/GameplayStatics.h"
#include "Living/A9LunarMemory.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UI/A9BaseBoardWidget.h"
#include "Sound/SoundWave.h"
#include "Talk/A9ShipTalk.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Gym, Log, All);

// ---------------------------------------------------------------- kurallar
// Direnç: istasyondaki gibi vakum silindirleri; yük hıza bağlı değildir. İyi hareket yukarıda durur ve en az bir buçuk saniyede iner.
// Bant: gövdeyi koşum kayışları çeker (vücut ağırlığının yaklaşık dörtte üçü). Adım ritmi hızdan gelir.
// Bisiklet: watt; nabız yavaş izler. Hedef, en yüksek nabzın %60-85'i.
float A9Gym::MaxPulse(float Age) { return 208.f - 0.7f * Age; }                 // Tanaka 2001
float A9Gym::StepEvery(float KmH) { return 60.f / FMath::GetMappedRangeValueClamped(FVector2f(5.f, 13.f), FVector2f(118.f, 172.f), KmH); }

void A9Gym::Mount(FState& S, EGear G, float Fitness)
{
	const float Pulse = S.Pulse, Min = S.Minutes;
	S = FState();
	S.Pulse = Pulse; S.Minutes = Min; S.Gear = G;
	const float Able = 1.f - Fitness / 100.f;
	S.Load = G == EGear::Resistance ? FMath::RoundToFloat(70.f * Able / 5.f) * 5.f : (G == EGear::Treadmill ? 8.f : FMath::RoundToFloat(120.f * Able / 10.f) * 10.f);
}

void A9Gym::Change(FState& S, int32 Way)
{
	switch (S.Gear)
	{
	case EGear::Resistance: S.Load = FMath::Clamp(S.Load + Way * 5.f, 20.f, 160.f); break;
	case EGear::Treadmill: S.Load = FMath::Clamp(S.Load + Way * 0.5f, 5.f, 13.f); break;
	default: S.Load = FMath::Clamp(S.Load + Way * 10.f, 40.f, 260.f); break;
	}
}

void A9Gym::Advance(FState& S, const FInput& In, float Dt, float Age, float Fitness)
{
	const float Able = FMath::Clamp(1.f - Fitness / 100.f, 0.3f, 1.f), Most = MaxPulse(Age), Rest = 62.f;
	float Effort = 0.f;           // 0..1, en yüksek kapasitenin payı
	S.Quality = 0.f;
	if (S.Gear == EGear::Resistance)
	{
		const float Strong = 130.f * Able, Spare = Strong - S.Load;
		const float Want = In.bPush ? (Spare <= 0.f ? -0.15f : FMath::Clamp(0.25f + Spare / 110.f, 0.25f, 0.95f)) : (In.bEase ? -0.42f : -1.6f);
		S.BarV += (Want - S.BarV) * (1.f - FMath::Exp(-Dt * 7.f));
		const float Was = S.Bar;
		S.Bar = FMath::Clamp(S.Bar + S.BarV * Dt, 0.f, 1.f);
		if (S.Bar >= 0.97f && !S.bTop) { S.bTop = true; S.Lowering = 0.f; }
		if (S.bTop && S.Bar < Was) { S.Lowering += Dt; }
		if (S.bTop && S.Bar <= 0.02f)
		{
			if (S.Lowering >= 1.5f) { ++S.Reps; } else { ++S.Dropped; }
			S.bTop = false;
		}
		if (S.Bar <= 0.f || S.Bar >= 1.f) { S.BarV = In.bPush && S.Bar <= 0.f ? S.BarV : 0.f; }
		const bool bWork = S.Bar > 0.02f && (In.bPush || In.bEase);
		Effort = bWork ? FMath::Clamp(S.Load / Strong, 0.f, 1.f) * 0.72f : 0.f;
		// Hafif yük kemiği uyarmaz: kendi gücünün yarısından azı az sayılır. Düşürülen bar hiç sayılmaz.
		if (bWork) { S.Quality = FMath::GetMappedRangeValueClamped(FVector2f(0.25f, 0.5f), FVector2f(0.2f, 1.f), S.Load / Strong); }
	}
	else if (S.Gear == EGear::Treadmill)
	{
		const float Every = StepEvery(S.Load);
		S.Belt += S.Load / 3.6f * Dt;
		S.StepAge += Dt;
		const bool bStep = (In.bLeft && S.Foot != -1) || (In.bRight && S.Foot != 1);
		if (bStep)
		{
			if (S.StepAge > Every * 0.55f && S.StepAge < Every * 1.6f) { ++S.Steps; } else if (S.Foot != 0) { ++S.Missed; }
			S.Foot = In.bLeft ? -1 : 1;
			S.StepAge = 0.f;
			S.Cadence = FMath::Min(S.Cadence + 0.25f, 1.f);
		}
		if (S.StepAge > Every * 1.6f) { S.Cadence = FMath::Max(0.f, S.Cadence - Dt * 1.2f); }
		Effort = S.Cadence * FMath::Clamp((S.Load * 0.9f + 3.f) / (15.f * Able + 1.f), 0.f, 1.f);
		S.Quality = S.Cadence >= 0.99f ? 1.f : S.Cadence * 0.4f;
	}
	else
	{
		S.Cadence += ((In.bPush ? 1.f : 0.f) - S.Cadence) * (1.f - FMath::Exp(-Dt * (In.bPush ? 1.6f : 0.8f)));
		S.Crank = FMath::Fmod(S.Crank + S.Cadence * 80.f / 60.f * 360.f * Dt, 360.f);
		Effort = S.Cadence * FMath::Clamp(S.Load / (250.f * Able), 0.f, 1.15f);
	}
	// Nabız işi yaklaşık yarım dakikada izler; oda saati hızlı aktığı için burada birkaç saniye.
	const float Aim = Rest + (Most - Rest) * FMath::Clamp(Effort * 0.88f + (Effort > 0.02f ? 0.10f : 0.f), 0.f, 1.f);
	S.Pulse += (Aim - S.Pulse) * (1.f - FMath::Exp(-Dt / (Aim > S.Pulse ? 5.f : 8.f)));
	if (S.Gear == EGear::Bicycle)
	{
		const float Share = S.Pulse / Most;
		S.Quality = S.Cadence < 0.5f ? 0.f : (Share >= 0.60f && Share <= 0.85f ? 1.f : (Share < 0.60f ? 0.35f : 0.6f));
	}
	S.Minutes += S.Quality * Dt * Fast / 60.f;
}

const TCHAR* A9Gym::Hint(const FState& S)
{
	switch (S.Gear)
	{
	case EGear::Resistance:
		if (S.Dropped > S.Reps && S.Dropped > 1) { return TEXT("Too fast. Hold S on the way down: lowering slowly is half of the work"); }
		return S.Bar > 0.9f ? TEXT("Now lower it slowly") : (S.Bar < 0.05f ? TEXT("Push up") : TEXT(""));
	case EGear::Treadmill:
		return S.Cadence < 0.3f ? TEXT("Left, right, left: find the rhythm of the belt") : (S.Missed > S.Steps ? TEXT("Slow the belt down until the steps fit") : TEXT(""));
	default:
		return S.Cadence < 0.3f ? TEXT("Keep the pedals turning") : (S.Quality >= 1.f ? TEXT("Good pulse. Stay there") : (S.Quality > 0.5f ? TEXT("Too hard. Take some load off") : TEXT("Too easy. Add load")));
	}
}

bool A9Gym::SelfTest(FString& Out)
{
	bool bOk = true;
	FString Bad;
	auto Say = [&](bool bGood, const TCHAR* W) { if (!bGood) { bOk = false; Bad += FString(TEXT(" ")) + W; } };
	auto Run = [](FState& S, float Seconds, TFunctionRef<FInput(const FState&, float)> Hand, float Fitness = 5.f) { for (float t = 0.f; t < Seconds; t += 0.02f) { Advance(S, Hand(S, t), 0.02f, 40.f, Fitness); } };
	// Direnç: yavaş indiren sayılır, bırakan sayılmaz.
	bool bUp = true;
	auto Slow = [&bUp](const FState& S, float) { FInput I; if (S.Bar >= 0.98f) { bUp = false; } if (S.Bar <= 0.01f) { bUp = true; } I.bPush = bUp; I.bEase = !bUp; return I; };
	auto Drop = [&bUp](const FState& S, float) { FInput I; if (S.Bar >= 0.98f) { bUp = false; } if (S.Bar <= 0.01f) { bUp = true; } I.bPush = bUp; return I; };
	FState A; Mount(A, EGear::Resistance, 5.f); Run(A, 60.f, Slow);
	bUp = true; FState B; Mount(B, EGear::Resistance, 5.f); Run(B, 60.f, Drop);
	Say(A.Reps >= 8 && A.Dropped == 0, TEXT("yavas")); Say(B.Reps == 0 && B.Dropped >= 8 && B.Minutes < A.Minutes, TEXT("birakan"));
	bUp = true; FState H; Mount(H, EGear::Resistance, 5.f); H.Load = 160.f; Run(H, 30.f, Slow); Say(H.Reps == 0, TEXT("fazla-yuk"));
	// Bant: ritimde koşan sayılır, duran sayılmaz.
	float Last = -9.f; int32 Side = 0;
	auto Beat = [&](const FState& S, float t) { FInput I; if (t - Last >= StepEvery(S.Load)) { Last = t; Side ^= 1; I.bLeft = Side == 1; I.bRight = Side == 0; } return I; };
	FState C; Mount(C, EGear::Treadmill, 5.f); Run(C, 90.f, Beat);
	FState D; Mount(D, EGear::Treadmill, 5.f); Run(D, 90.f, [](const FState&, float) { return FInput(); });
	Say(C.Steps > 150 && C.Missed == 0 && C.Minutes > 25.f, TEXT("kosu")); Say(D.Minutes == 0.f, TEXT("duran"));
	// Bisiklet: nabız bölgede; kondisyonu düşük kişide aynı watt daha yüksek nabız ister.
	auto Ride = [](const FState&, float) { FInput I; I.bPush = true; return I; };
	FState E; Mount(E, EGear::Bicycle, 5.f); E.Load = 150.f; Run(E, 60.f, Ride); FState F; Mount(F, EGear::Bicycle, 25.f); F.Load = 150.f; Run(F, 60.f, Ride, 25.f);
	const float Most = MaxPulse(40.f);
	Say(E.Pulse / Most > 0.60f && E.Pulse / Most < 0.85f && E.Minutes > 15.f, TEXT("bisiklet")); Say(F.Pulse > E.Pulse + 5.f && F.Pulse <= Most, TEXT("kondisyon"));
	const float RidePulse = E.Pulse;
	Run(E, 60.f, [](const FState&, float) { return FInput(); }); Say(E.Pulse < 75.f, TEXT("dinlenme"));
	Out = FString::Printf(TEXT("direnc %d iyi / %d dusen, bant %d adim %.0f dk, bisiklet nabiz %.0f, zayif kiside %.0f%s%s"), A.Reps, B.Dropped, C.Steps, C.Minutes, RidePulse, F.Pulse, Bad.IsEmpty() ? TEXT("") : TEXT(" SORUN:"), *Bad);
	return bOk;
}

// ---------------------------------------------------------------- oda
namespace
{
	// Tools/a9_gy_mesh.py ile aynı ölçüler, cm; Blender'ın +Y'si burada -Y. Baş yeri, bakış, aletin yanında durma noktası.
	struct FPlace { FVector Head, Stand; float Yaw, Pitch; const TCHAR* Name; };
	const FPlace Spots[3] = {
		{ FVector(-90, 62, 50), FVector(-60, 0, 30), 90.f, -24.f, TEXT("Resistance machine") },
		{ FVector(128, 0, 54), FVector(20, 0, 34), 0.f, -17.f, TEXT("Treadmill") },
		{ FVector(-84, -118, 12), FVector(-90, 0, 28), 0.f, -14.f, TEXT("Bicycle") } };
	constexpr float Squat = 52.f;                                                   // barın yolu, cm
	const FVector Axle(-55, -118, -130 + 9.5 + 42);

	FAutoConsoleCommandWithWorldAndArgs CmdGym(TEXT("a9.Spor"), TEXT("Spor odasi: gemi | us | alet <0-2> | oto <0|1> | bak <x y z yaw pitch> | durum | cik"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (!World) { return; }
			AA9GymRoom* G = nullptr;
			for (TActorIterator<AA9GymRoom> It(World); It; ++It) { G = *It; }
			if (Args.Num() && (Args[0] == TEXT("gemi") || Args[0] == TEXT("us")) && !G) { G = AA9GymRoom::Open(World, Args[0] == TEXT("gemi")); }
			UE_LOG(LogA9Gym, Display, TEXT("[A9] SPOR %s"), G ? *G->Debug(Args) : TEXT("oda kapali"));
		}));
}

AA9GymRoom::AA9GymRoom()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);
}

AA9GymRoom* AA9GymRoom::Open(UWorld* World, bool bInShip)
{
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	if (!PC) { return nullptr; }
	AA9GymRoom* G = World->SpawnActor<AA9GymRoom>(FVector(0.0, 0.0, -900000.0), FRotator::ZeroRotator);
	if (!G) { return nullptr; }
	G->bShip = bInShip;
	UTexture2D* Light = LoadObject<UTexture2D>(nullptr, TEXT("/Game/Aether9/Itv/Textures/T_GY_Isik.T_GY_Isik"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	for (const TCHAR* N : { TEXT("Kabuk"), TEXT("Esya"), TEXT("Bar"), TEXT("Krank") })
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Aether9/Itv/Meshes/SM_GY_%s.SM_GY_%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!M) { UE_LOG(LogA9Gym, Warning, TEXT("[A9] SPOR model yok: %s"), N); G->Destroy(); return nullptr; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(G);
		C->SetStaticMesh(M);
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetLightingChannels(false, true, false);
		C->SetupAttachment(G->Root);
		C->RegisterComponent();
		// Kabuğun ışığı odanın kendi haritasından gelir; malzemeler geminin odalarıyla ortaktır.
		if (G->Room.Num() == 0 && Light) { for (int32 i = 0; i < C->GetNumMaterials(); ++i) { if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(i)) { D->SetTextureParameterValue(TEXT("Isik"), Light); } } }
		G->Room.Add(C);
	}
	G->Air = NewObject<UAudioComponent>(G);
	if (USoundWave* W = LoadObject<USoundWave>(nullptr, TEXT("/Game/Aether9/Station/Audio/SW_IS_Hava.SW_IS_Hava"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { W->bLooping = true; G->Air->SetSound(W); }
	G->Air->SetupAttachment(G->Root);
	G->Air->bAutoActivate = false;
	G->Air->bAllowSpatialization = false;
	G->Air->RegisterComponent();
	G->Air->FadeIn(0.8f, 0.5f);

	G->Eye = World->SpawnActor<ACameraActor>();
	UCameraComponent* C = G->Eye->GetCameraComponent();
	C->bConstrainAspectRatio = false;
	C->SetFieldOfView(80.f);
	G->Before = PC->GetViewTarget();
	if (G->Before.IsValid()) { if (const UCameraComponent* Old = G->Before->FindComponentByClass<UCameraComponent>()) { C->PostProcessSettings = Old->PostProcessSettings; } }
	FPostProcessSettings& PP = C->PostProcessSettings;
	PP.bOverride_AutoExposureMinBrightness = PP.bOverride_AutoExposureMaxBrightness = PP.bOverride_AutoExposureBias = true;
	PP.AutoExposureMinBrightness = PP.AutoExposureMaxBrightness = 14.2f;          // geminin içiyle aynı pozlama
	PP.AutoExposureBias = 0.f;
	PP.bOverride_MotionBlurAmount = true; PP.MotionBlurAmount = 0.f;
	G->Eye->Tags.AddUnique(AAstronautPawn::AwayTag);
	PC->SetViewTargetWithBlend(G->Eye, 0.f);
	if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.9f, FLinearColor::Black); }
	G->Note = CreateWidget<UA9BaseBoardWidget>(PC, UA9BaseBoardWidget::StaticClass());
	if (G->Note) { G->Note->SetVisibility(ESlateVisibility::HitTestInvisible); G->Note->AddToViewport(10); G->Note->bPlate = true; }
	A9Health::Init(A9LunarMemory::Get().Health);
	A9Gym::Mount(G->S, static_cast<A9Gym::EGear>(G->Spot), A9LunarMemory::Get().Health.Crew[0].Fitness);
	G->At = FVector(-190, 0, 34);
	G->bOpen = true;
	G->Pose(0.f);
	UE_LOG(LogA9Gym, Display, TEXT("[A9] SPOR odası açıldı (%s)"), bInShip ? TEXT("gemi") : TEXT("üs"));
	return G;
}

void AA9GymRoom::Credit()
{
	FA9HealthRecord& H = A9LunarMemory::Get().Health;
	const float New = S.Minutes - Paid;
	if (New <= 0.f) { return; }
	H.DoneToday = FMath::Min(A9Gym::MostHours, H.DoneToday + New / 60.f);
	Paid = S.Minutes;
}

void AA9GymRoom::Leave()
{
	if (!bOpen) { return; }
	bOpen = false;
	Credit();
	A9LunarMemory::Save();
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		PC->SetViewTargetWithBlend(Before.IsValid() ? Before.Get() : PC->GetPawn(), 0.f);
		if (PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.7f, FLinearColor::Black); }
	}
	UE_LOG(LogA9Gym, Display, TEXT("[A9] SPOR bitti: %.0f dk, bugun %.2f sa"), S.Minutes, A9LunarMemory::Get().Health.DoneToday);
	Destroy();
}

void AA9GymRoom::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Note) { Note->RemoveFromParent(); Note = nullptr; }
	if (Eye) { Eye->Destroy(); Eye = nullptr; }
	Super::EndPlay(Reason);
}

void AA9GymRoom::Sound(const TCHAR* Path, float Volume, float InPitch) const
{
	if (USoundBase* W = LoadObject<USoundBase>(nullptr, Path, nullptr, LOAD_NoWarn | LOAD_Quiet)) { UGameplayStatics::PlaySound2D(this, W, Volume, InPitch); }
}

void AA9GymRoom::Keys(float Dt)
{
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC) { return; }
	auto Hit = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->WasInputKeyJustPressed(K)) { return true; } } return false; };
	auto Held = [PC](std::initializer_list<FKey> L) { for (const FKey& K : L) { if (PC->IsInputKeyDown(K)) { return true; } } return false; };
	float MX = 0.f, MY = 0.f;
	PC->GetInputMouseDelta(MX, MY);
	auto Axis = [PC](const FKey& K) { const float V = PC->GetInputAnalogKeyState(K); return FMath::Abs(V) > 0.12f ? V : 0.f; };
	Yaw = FRotator::NormalizeAxis(Yaw + MX * 1.4f + Axis(EKeys::Gamepad_RightX) * 95.f * Dt);
	Pitch = FMath::Clamp(Pitch + MY * 1.4f + Axis(EKeys::Gamepad_RightY) * 70.f * Dt, -80.f, 80.f);
	const float Fitness = A9LunarMemory::Get().Health.Crew[0].Fitness;
	const bool bUse = Hit({ EKeys::E, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom }), bBack = Hit({ EKeys::Q, EKeys::BackSpace, EKeys::Gamepad_FaceButton_Right });
	if (!bOn)
	{
		if (bBack) { Leave(); return; }
		if (Hit({ EKeys::A, EKeys::Left, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_LeftStick_Left })) { Spot = (Spot + 2) % 3; Yaw = Pitch = 0.f; }
		if (Hit({ EKeys::D, EKeys::Right, EKeys::Gamepad_DPad_Right, EKeys::Gamepad_LeftStick_Right })) { Spot = (Spot + 1) % 3; Yaw = Pitch = 0.f; }
		if (bUse) { bOn = true; Yaw = Pitch = 0.f; A9Gym::Mount(S, static_cast<A9Gym::EGear>(Spot), Fitness); Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.3f, 0.8f); }
		A9Gym::Advance(S, A9Gym::FInput(), Dt, 40.f, Fitness);
		return;
	}
	if (bUse || bBack) { bOn = false; Yaw = Pitch = 0.f; Credit(); return; }
	if (Hit({ EKeys::One, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftShoulder })) { A9Gym::Change(S, -1); Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.2f, 0.9f); }
	if (Hit({ EKeys::Two, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_RightShoulder })) { A9Gym::Change(S, 1); Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.2f, 1.1f); }
	A9Gym::FInput In;
	In.bPush = Held({ EKeys::W, EKeys::Up, EKeys::Gamepad_RightTrigger });
	In.bEase = Held({ EKeys::S, EKeys::Down, EKeys::Gamepad_LeftTrigger });
	In.bLeft = Hit({ EKeys::A, EKeys::Left, EKeys::Gamepad_LeftTrigger });
	In.bRight = Hit({ EKeys::D, EKeys::Right, EKeys::Gamepad_RightTrigger });
	if (bAuto)
	{
		In = A9Gym::FInput();
		if (S.Gear == A9Gym::EGear::Resistance) { static bool bUp = true; if (S.Bar >= 0.98f) { bUp = false; } if (S.Bar <= 0.01f) { bUp = true; } In.bPush = bUp; In.bEase = !bUp; }
		else if (S.Gear == A9Gym::EGear::Bicycle) { In.bPush = true; }
		else if (S.StepAge >= A9Gym::StepEvery(S.Load)) { In.bLeft = S.Foot != -1; In.bRight = !In.bLeft; }
	}
	const int32 Reps = S.Reps, Dropped = S.Dropped, Foot = S.Foot;
	const bool bTop = S.bTop;
	A9Gym::Advance(S, In, Dt, 40.f, Fitness);
	// Ses olaydan gelir: barın durağı, düşen bar, bantta adım.
	if (S.Dropped > Dropped) { Sound(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Kenetlenme"), 0.35f, 1.3f); }
	else if (S.Reps > Reps || S.bTop != bTop) { Sound(TEXT("/Game/_Project/Audio/A9/SW_A9_SalterKlik"), 0.25f, 0.6f); }
	if (S.Foot != Foot) { Sound(TEXT("/Game/Aether9/Immersion/Audio/SW_IM_Citirti_1"), 0.22f, S.Foot < 0 ? 0.62f : 0.68f); }
}

void AA9GymRoom::Pose(float Dt)
{
	const FPlace& P = Spots[Spot];
	FVector Head = bOn ? P.Head : P.Stand;
	FRotator Q(P.Pitch + Pitch, P.Yaw + Yaw, 0.f);
	if (!bOn) { Q = (FVector(Spot == 1 ? 150.0 : (Spot == 0 ? -90.0 : -55.0), Spot == 1 ? 0.0 : (Spot == 0 ? 150.0 : -130.0), -30.0) - P.Stand).Rotation() + FRotator(Pitch, Yaw, 0.f); if (bShip) { Head.Z += 3.0 * FMath::Sin(Clock * 0.5); } }
	else if (S.Gear == A9Gym::EGear::Resistance) { Head.Z -= 14.0 * (1.f - FMath::SmoothStep(0.f, 1.f, S.Bar)); }      // bar ellerde iner çıkar, dizler az bükülür
	else if (S.Gear == A9Gym::EGear::Treadmill)
	{
		// Adımın yarısında baş yükselir; ritim yoksa durgun.
		const float Phase = FMath::Clamp(S.StepAge / A9Gym::StepEvery(S.Load), 0.f, 1.f);
		Head.Z += 3.2 * S.Cadence * FMath::Sin(Phase * PI);
		Sway += (S.Foot * 1.4f * S.Cadence - Sway) * (1.f - FMath::Exp(-Dt * 9.f));
		Head.Y += Sway;
	}
	else { Head.Y += 1.1 * S.Cadence * FMath::Sin(FMath::DegreesToRadians(S.Crank)); }
	At = Dt > 0.f ? FMath::Lerp(At, Head, 1.0 - FMath::Exp(-Dt * (bOn ? 16.0 : 3.5))) : Head;
	if (Eye && !bFixed) { Eye->SetActorLocationAndRotation(GetActorLocation() + At, Q); }
	if (Room.Num() == 4)
	{
		const float Low = bOn && S.Gear == A9Gym::EGear::Resistance ? Squat * (1.f - FMath::SmoothStep(0.f, 1.f, S.Bar)) : 0.f;
		Room[2]->SetRelativeLocation(FVector(0, 0, -Low));
		const FQuat R(FVector(0, 1, 0), FMath::DegreesToRadians(S.Crank));
		Room[3]->SetRelativeLocationAndRotation(Axle - R.RotateVector(Axle), R);
	}
}

void AA9GymRoom::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bOpen || !Eye) { return; }
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);
	Clock += Dt;
	const UA9MenuSubsystem* Menu = GetWorld()->GetSubsystem<UA9MenuSubsystem>();
	if (!(Menu && Menu->IsMenuOpen())) { Keys(Dt); }
	if (!bOpen) { return; }
	Pose(Dt);
	if (bShip) { if (UA9ShipTalkSubsystem* Life = GetWorld()->GetSubsystem<UA9ShipTalkSubsystem>()) { Life->At(TEXT("gym")); } }
	if (!Note) { return; }
	const FA9HealthRecord& H = A9LunarMemory::Get().Health;
	const float Today = (H.DoneToday * 60.f + S.Minutes - Paid);
	Note->Strip.Reset();
	const UA9ShipTalkSubsystem* Heard = GetWorld()->GetSubsystem<UA9ShipTalkSubsystem>();
	Note->Lift = 0.f;       // altyazı düğme satırının üstüne kendisi çıkar (A9Subs::Occupy)
	FString One, Two;
	UA9ShipTalkSubsystem* Life = bShip ? GetWorld()->GetSubsystem<UA9ShipTalkSubsystem>() : nullptr;
	if (Life && !bOn && Life->Options(One, Two))
	{
		Note->Strip = { TEXT("1   ") + One, TEXT("2   ") + Two };
		if (const APlayerController* PC = GetWorld()->GetFirstPlayerController()) { if (PC->WasInputKeyJustPressed(EKeys::One)) { Life->Answer(1); } else if (PC->WasInputKeyJustPressed(EKeys::Two)) { Life->Answer(2); } }
	}
	else if (!bOn)
	{
		Note->Strip = { FString::Printf(TEXT("%s     today %.0f min"), Spots[Spot].Name, Today), TEXT("A / D: next machine      E: Start      Q: Leave the room") };
	}
	else
	{
		const FString Pulse = FString::Printf(TEXT("pulse %.0f     today %.0f min"), S.Pulse, Today), Tip = A9Gym::Hint(S);
		switch (S.Gear)
		{
		case A9Gym::EGear::Resistance: Note->Strip = { FString::Printf(TEXT("%.0f kg     %d lifts     %s"), S.Load, S.Reps, *Pulse), Tip.IsEmpty() ? TEXT("W: push up      S: lower slowly      1 / 2: load      E: Stop") : Tip }; break;
		case A9Gym::EGear::Treadmill: Note->Strip = { FString::Printf(TEXT("%.1f km/h     %.0f m     %s"), S.Load, S.Belt, *Pulse), Tip.IsEmpty() ? TEXT("A / D: left and right step      1 / 2: speed      E: Stop") : Tip }; break;
		default: Note->Strip = { FString::Printf(TEXT("%.0f W     %s"), S.Load, *Pulse), Tip.IsEmpty() ? TEXT("W: pedal      1 / 2: load      E: Stop") : Tip }; break;
		}
	}
	Note->Redraw();
}

FString AA9GymRoom::Debug(const TArray<FString>& Args)
{
	const FString A = Args.Num() ? Args[0] : TEXT("durum");
	if (A == TEXT("alet") && Args.Num() > 1) { Spot = FMath::Clamp(FCString::Atoi(*Args[1]), 0, 2); bOn = true; Yaw = Pitch = 0.f; Credit(); A9Gym::Mount(S, static_cast<A9Gym::EGear>(Spot), A9LunarMemory::Get().Health.Crew[0].Fitness); }
	else if (A == TEXT("oto") && Args.Num() > 1) { bAuto = Args[1] == TEXT("1"); }
	else if (A == TEXT("dur")) { bOn = false; Credit(); }
	else if (A == TEXT("bak") && Args.Num() > 5 && Eye) { bFixed = true; Eye->SetActorLocationAndRotation(GetActorLocation() + FVector(FCString::Atof(*Args[1]), FCString::Atof(*Args[2]), FCString::Atof(*Args[3])), FRotator(FCString::Atof(*Args[5]), FCString::Atof(*Args[4]), 0)); }
	else if (A == TEXT("cik")) { Leave(); return TEXT("cikildi"); }
	return FString::Printf(TEXT("%s alet %d calisiyor %d yuk %.1f nabiz %.0f tekrar %d/%d adim %d/%d dk %.1f bugun %.2f sa"), bShip ? TEXT("gemi") : TEXT("us"), Spot, bOn ? 1 : 0, S.Load, S.Pulse, S.Reps, S.Dropped, S.Steps, S.Missed, S.Minutes, A9LunarMemory::Get().Health.DoneToday);
}
