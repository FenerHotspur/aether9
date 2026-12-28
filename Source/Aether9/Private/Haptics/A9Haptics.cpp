// A9Haptics.cpp

#include "Haptics/A9Haptics.h"

#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Haptic, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarHapEngine(TEXT("a9.PadTitresimMotor"), 100, TEXT("Motorun titreşimi (%), 0 = kapalı."));
	TAutoConsoleVariable<int32> CVarHapRoad(TEXT("a9.PadTitresimYol"), 100, TEXT("Yolun titreşimi (%), 0 = kapalı."));
	TAutoConsoleVariable<int32> CVarHapTrigger(TEXT("a9.PadTetikGuc"), 2, TEXT("Tetiklerin direnci (DualSense): 0 kapalı, 1 zayıf, 2 güçlü."));
	const TCHAR* HapNames[A9Haptic::MachineCount] = { TEXT("Car"), TEXT("Bicycle"), TEXT("Truck"), TEXT("Trailer"), TEXT("Crane"), TEXT("Helicopter"), TEXT("Aircraft"), TEXT("Spacecraft"), TEXT("Rover"), TEXT("Mars"), TEXT("Motorcycle") };
}

UA9Haptics* UA9Haptics::Get(const UObject* Context)
{
	const UWorld* W = Context ? Context->GetWorld() : nullptr; UGameInstance* G = W ? W->GetGameInstance() : nullptr;
	return G ? G->GetSubsystem<UA9Haptics>() : nullptr;
}

void UA9Haptics::Initialize(FSubsystemCollectionBase& Collection) { Super::Initialize(Collection); const int32 N = LoadProfiles(); UE_LOG(LogA9Haptic, Display, TEXT("[A9] TITRESIM motoru: %d profil"), N); }

int32 UA9Haptics::LoadProfiles()
{
	FString Text; TSharedPtr<FJsonObject> Root;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/Haptics/profiller.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid()) { UE_LOG(LogA9Haptic, Warning, TEXT("[A9] TITRESIM profilleri okunamadı")); return 0; }
	int32 Count = 0;
	for (int32 i = 0; i < A9Haptic::MachineCount; ++i)
	{
		const TSharedPtr<FJsonObject>* O = nullptr; if (!Root->TryGetObjectField(FString(HapNames[i]), O)) { continue; }
		A9Haptic::FProfile P; auto Take = [O](const TCHAR* Key, float& To) { double V = 0.0; if ((*O)->TryGetNumberField(FString(Key), V)) { To = static_cast<float>(V); } };
#define A9_TAKE(X) Take(TEXT(#X), P.X)
		A9_TAKE(Engine); A9_TAKE(EngineOrder); A9_TAKE(Road); A9_TAKE(RoadHeavy); A9_TAKE(RoadFull); A9_TAKE(Bump); A9_TAKE(BumpFrom); A9_TAKE(BumpFull); A9_TAKE(Shift);
		A9_TAKE(Spin); A9_TAKE(Skid); A9_TAKE(SkidHz); A9_TAKE(Impact); A9_TAKE(Strain); A9_TAKE(StrainFrom); A9_TAKE(Flow); A9_TAKE(Thrust); A9_TAKE(Blade); A9_TAKE(Most);
		A9_TAKE(BrakeBase); A9_TAKE(BrakeGain); A9_TAKE(BrakeLag); A9_TAKE(BrakeFrom); A9_TAKE(GasBase); A9_TAKE(GasGain); A9_TAKE(GasFrom);
#undef A9_TAKE
		Profiles[i] = P; ++Count;
	}
	return Count;
}

void UA9Haptics::Feed(A9Haptic::EMachine Which, const A9Haptic::FTelemetry& T) { if (Which != Which_) { Mixer.Clear(); } Which_ = Which; Now = T; FedFor = 0.15f; }

void UA9Haptics::FeedMachine(EA9Machine Which, const FA9HapticState& S)
{
	A9Haptic::FTelemetry T; T.Rpm = S.Rpm; T.Torque = S.Torque; T.Gas = S.Gas; T.Brake = S.Brake; T.Speed = S.Speed; T.Rough = S.Rough; T.Texture = S.Texture; T.Jolt = S.Jolt; T.Spin = S.Spin; T.Skid = S.Skid; T.Impact = S.Impact;
	T.Strain = S.Strain; T.Flow = S.Flow; T.Air = S.Air; T.Heat = S.Heat; T.Thrust = S.Thrust; T.Blade = S.Blade; T.Gear = S.Gear; T.bShift = S.bShift; T.bGround = S.bGround;
	Feed(static_cast<A9Haptic::EMachine>(Which), T);
}

void UA9Haptics::Strike(float Strength, float Seconds, bool bHeavy, int32 Priority) { Mixer.Strike(Strength, Seconds, bHeavy, Priority); }

A9Haptic::FOut UA9Haptics::Step(float Dt, bool bOff)
{
	HumFor -= Dt; if (HumFor <= 0.f) { HumWant = 0.f; } FedFor -= Dt; Clock += Dt;
	static IConsoleVariable* Master = IConsoleManager::Get().FindConsoleVariable(TEXT("a9.PadTitresim"));
	A9Haptic::FGains G; G.Master = FMath::Clamp(Master ? Master->GetInt() : 100, 0, 150) * 0.01f; G.Engine = FMath::Clamp(CVarHapEngine.GetValueOnGameThread(), 0, 150) * 0.01f; G.Road = FMath::Clamp(CVarHapRoad.GetValueOnGameThread(), 0, 150) * 0.01f;
	const int32 Tr = CVarHapTrigger.GetValueOnGameThread(); G.Trigger = Tr <= 0 ? 0.f : Tr == 1 ? 0.5f : 1.f;
	if (bOff) { Mixer.Clear(); Out = A9Haptic::FOut(); return Out; }
	Mixer.Hum(HumWant);
	Out = Mixer.Step(Dt, FedFor > 0.f ? &Now : nullptr, Profiles[Which_], G);
	if (WatchFor > 0.f)
	{
		Rows.Add(FString::Printf(TEXT("%.3f,%s,%.0f,%.2f,%.2f,%.2f,%.2f,%.3f,%.3f,%.3f,%.3f,%.3f,%.2f,%.2f,%d,%d,%.3f,%.3f,%d,%d,%d,%d"), Clock, FedFor > 0.f ? HapNames[Which_] : TEXT("-"), Now.Rpm, Now.Torque, Now.Gas, Now.Brake, Now.Speed, Now.Rough, Now.Texture, Now.Jolt, Now.Spin, Now.Skid, Now.Strain, Now.Impact, Now.Gear, Now.bGround ? 1 : 0, Out.Heavy, Out.Light, Out.L.Mode, Out.L.Level, Out.R.Mode, Out.R.Level));
		if ((WatchFor -= Dt) <= 0.f)
		{
			Rows.Insert(TEXT("t,makine,devir,tork,gaz,fren,hiz,sarsinti,puruz,yay,patinaj,kilit,yuk,carpma,vites,yerde,agir,hafif,L2kip,L2,R2kip,R2"), 0);
			const FString File = FPaths::ProjectSavedDir() / TEXT("Ses/Titresim.csv"); FFileHelper::SaveStringArrayToFile(Rows, *File); UE_LOG(LogA9Haptic, Display, TEXT("[A9] TITRESIM kaydı: %d kare"), Rows.Num() - 1); Rows.Reset();
		}
	}
	return Out;
}

void UA9Haptics::Watch(float Seconds) { Rows.Reset(); WatchFor = FMath::Clamp(Seconds, 1.f, 600.f); }

FString UA9Haptics::Report() const
{
	return FString::Printf(TEXT("%s devir %.0f tork %.2f fren %.2f hiz %.1f sarsinti %.2f puruz %.2f yay %.2f patinaj %.2f kilit %.2f yuk %.2f vites %d yerde %d | agir %.2f hafif %.2f taze %.2f | L2 %d/%d R2 %d/%d"),
		FedFor > 0.f ? HapNames[Which_] : TEXT("makine yok"), Now.Rpm, Now.Torque, Now.Brake, Now.Speed, Now.Rough, Now.Texture, Now.Jolt, Now.Spin, Now.Skid, Now.Strain, Now.Gear, Now.bGround ? 1 : 0, Out.Heavy, Out.Light, Mixer.GetFresh(), Out.L.Mode, Out.L.Level, Out.R.Mode, Out.R.Level);
}

static FAutoConsoleCommandWithWorldAndArgs CmdA9Titresim(TEXT("a9.Titresim"), TEXT("Dokunma motoru: durum | izle <sn> | vur <güç 0-1> <sn> | profil (dosyayı yeniden okur)"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
	{
		UA9Haptics* H = UA9Haptics::Get(W); if (!H) { return; } auto F = [&A](int32 i, float D) { return A.IsValidIndex(i) ? FCString::Atof(*A[i]) : D; };
		if (A.Num() && A[0] == TEXT("izle")) { H->Watch(F(1, 20.f)); } else if (A.Num() && A[0] == TEXT("vur")) { H->Strike(F(1, 0.7f), F(2, 0.2f), true, 2); } else if (A.Num() && A[0] == TEXT("profil")) { UE_LOG(LogA9Haptic, Display, TEXT("[A9] TITRESIM %d profil"), H->LoadProfiles()); }
		UE_LOG(LogA9Haptic, Display, TEXT("[A9] TITRESIM %s"), *H->Report());
	}));
