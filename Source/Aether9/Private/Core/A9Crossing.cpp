#include "Core/A9Crossing.h"

#include "Camera/PlayerCameraManager.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/PackageName.h"
#include "TimerManager.h"
#include "Mission/A9MissionProgram.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Cross, Log, All);

static TAutoConsoleVariable<int32> CVarNewEarth(TEXT("a9.YeniDunya"), 1, TEXT("1: Yeni sefer ve eve dönüş yeni Dünya haritasında açılır. 0: eski üs."));
static TAutoConsoleVariable<int32> CVarBig(TEXT("a9.UcKm"), 1, TEXT("1: yeni şehrin 3 x 3 km hâli (sahip, 28 Aralık 04:00); harita yoksa ya da 0 ise 2 x 2 km."));
const TCHAR* UA9Crossing::EarthMap()
{
	static const TCHAR* const Big = TEXT("/Game/Florida/UcKm/Harita/L_A9_Florida_3km");
	return CVarBig.GetValueOnGameThread() != 0 && FPackageName::DoesPackageExist(Big) ? Big : TEXT("/Game/Florida/Maps/L_A9_Florida");
}
static const TCHAR* const MainMap = TEXT("/Game/_Project/Maps/A9_Demo_Kokpit");

UA9Crossing* UA9Crossing::Get(const UWorld* World)
{
	UGameInstance* G = World ? World->GetGameInstance() : nullptr;
	return G ? G->GetSubsystem<UA9Crossing>() : nullptr;
}

bool UA9Crossing::Ready() { return CVarNewEarth.GetValueOnGameThread() != 0 && FPackageName::DoesPackageExist(EarthMap()); }

bool UA9Crossing::ByRoad(const TCHAR* Map, const FA9Ride& InRide) { Then = nullptr; Pin.Reset(); Ride = InRide; if (Open(Map, false)) { return true; } Ride = FA9Ride(); return false; }

bool UA9Crossing::Open(const TCHAR* Map, bool bBlack)
{
	UWorld* W = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (!W || !FPackageName::DoesPackageExist(Map)) { UE_LOG(LogA9Cross, Error, TEXT("[A9] GECIS: harita yok %s"), Map); return false; }
	if (APlayerController* PC = W->GetFirstPlayerController(); bBlack && PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 0.05f, FLinearColor::Black, true, true); }
	UGameplayStatics::SetGamePaused(W, false);
	UE_LOG(LogA9Cross, Display, TEXT("[A9] GECIS: %s"), Map);
	const FName Name(Map);
	// Çağıran nesne bu karede yok olabilir: harita bir sonraki karede açılır.
	W->GetTimerManager().SetTimerForNextTick(FTimerDelegate::CreateWeakLambda(W, [W, Name]() { UGameplayStatics::OpenLevel(W, Name, true); }));
	return true;
}

bool UA9Crossing::ToEarth(const FString& InPin) { Then = nullptr; Pin = InPin; return Ready() && Open(EarthMap()); }

bool UA9Crossing::ToMain(TFunction<void(UA9MenuSubsystem&)> InThen) { Then = MoveTemp(InThen); if (Open(MainMap)) { return true; } Then = nullptr; return false; }

void UA9Crossing::RunThen(UA9MenuSubsystem& Menu)
{
	TFunction<void(UA9MenuSubsystem&)> Do = MoveTemp(Then);
	Then = nullptr;
	if (Do) { UE_LOG(LogA9Cross, Display, TEXT("[A9] GECIS: varildi, istek yerine getiriliyor")); Do(Menu); }
}

#if !UE_BUILD_SHIPPING
static FAutoConsoleCommandWithWorldAndArgs GA9Gecis(TEXT("a9.Gecis"), TEXT("Sınama: sefer (menüdeki New Expedition) | yer <yuva> | ev | kasaba | bitti (sefer dönüşü)"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* World)
	{
		UA9MenuSubsystem* Menu = World ? World->GetSubsystem<UA9MenuSubsystem>() : nullptr;
		UA9Crossing* Crossing = UA9Crossing::Get(World);
		if (!Menu || !Crossing || !A.Num()) { return; }
		if (A[0] == TEXT("sefer")) { Menu->ActionMission(UA9MissionProgram::Find(TEXT("Expedition"))); }
		else if (A[0] == TEXT("yer") && A.Num() > 1) { Menu->ActionPlace(A[1]); }
		else if (A[0] == TEXT("bitti")) { Menu->ReturnFromEarthReturn(); }
		else { Crossing->ToEarth(A[0]); }
	}));
#endif
