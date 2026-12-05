// CockpitDSKYDisplay.cpp

#include "Cockpit/CockpitDSKYDisplay.h"

#include "Components/SceneComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/World.h"
#include "Math/RotationMatrix.h"
#include "Materials/MaterialInterface.h"
#include "Spacecraft/SpacecraftActor.h"
#include "TimerManager.h"

ACockpitDSKYDisplay::ACockpitDSKYDisplay()
{
	PrimaryActorTick.bCanEverTick = false; // Olay güdümlü: yalnızca ekran değişince çalışır

	DisplayRoot = CreateDefaultSubobject<USceneComponent>(TEXT("DisplayRoot"));
	DisplayRoot->SetMobility(EComponentMobility::Movable);
	SetRootComponent(DisplayRoot);

	TextPlane = CreateDefaultSubobject<USceneComponent>(TEXT("TextPlane"));
	TextPlane->SetupAttachment(DisplayRoot);
	// Yatay ekran: yazının önü +Z (yukarı), yazının üstü +X (pilottan uzağa).
	TextPlane->SetRelativeRotation(FRotationMatrix::MakeFromXZ(FVector::UpVector, FVector::ForwardVector).Rotator());

	ProgLabel = MakeText(TEXT("ProgLabel"));
	ProgText = MakeText(TEXT("ProgText"));
	VerbLabel = MakeText(TEXT("VerbLabel"));
	VerbText = MakeText(TEXT("VerbText"));
	NounLabel = MakeText(TEXT("NounLabel"));
	NounText = MakeText(TEXT("NounText"));
	R1Text = MakeText(TEXT("R1Text"));
	R2Text = MakeText(TEXT("R2Text"));
	R3Text = MakeText(TEXT("R3Text"));
	StatusText = MakeText(TEXT("StatusText"));
}

UTextRenderComponent* ACockpitDSKYDisplay::MakeText(const TCHAR* Name)
{
	UTextRenderComponent* T = CreateDefaultSubobject<UTextRenderComponent>(Name);
	T->SetupAttachment(TextPlane);
	T->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	T->SetGenerateOverlapEvents(false);
	T->SetCastShadow(false);
	T->SetHorizontalAlignment(EHTA_Right);
	T->SetVerticalAlignment(EVRTA_TextCenter);
	return T;
}

void ACockpitDSKYDisplay::LayoutTexts()
{
	// Düzen TextPlane'in yerelinde. TextRender ön yüzü +X'e bakar; önden bakana göre "sağ" -Y,
	// "yukarı" +Z'dir. Aşağıdaki Y değerleri okuyanın sağını pozitif alır (lambda işaretini çevirir).
	// Ekran ~9 x 8 cm: üstte PROG / VERB / NOUN, altta üç kayıt.
	const float S = DigitSize;
	const float L = S * 0.45f;
	auto Place = [](UTextRenderComponent* T, float Y, float Z, float Size, EHorizTextAligment Align)
	{
		T->SetRelativeLocation(FVector(0.f, -Y, Z));
		T->SetWorldSize(Size);
		T->SetHorizontalAlignment(Align);
	};
	Place(ProgLabel, 3.9f, 3.6f, L, EHTA_Right);
	Place(ProgText, 3.9f, 2.6f, S, EHTA_Right);
	Place(StatusText, -4.2f, 3.0f, L, EHTA_Left);
	Place(VerbLabel, -1.6f, 1.5f, L, EHTA_Right);
	Place(VerbText, -1.6f, 0.6f, S, EHTA_Right);
	Place(NounLabel, 3.9f, 1.5f, L, EHTA_Right);
	Place(NounText, 3.9f, 0.6f, S, EHTA_Right);
	Place(R1Text, 3.9f, -0.9f, S, EHTA_Right);
	Place(R2Text, 3.9f, -2.3f, S, EHTA_Right);
	Place(R3Text, 3.9f, -3.7f, S, EHTA_Right);

	ProgLabel->SetText(FText::FromString(TEXT("PROG")));
	VerbLabel->SetText(FText::FromString(TEXT("VERB")));
	NounLabel->SetText(FText::FromString(TEXT("NOUN")));

	for (UTextRenderComponent* T : { ProgLabel.Get(), ProgText.Get(), VerbLabel.Get(), VerbText.Get(), NounLabel.Get(),
	                                 NounText.Get(), R1Text.Get(), R2Text.Get(), R3Text.Get(), StatusText.Get() })
	{
		if (TextMaterial)
		{
			T->SetTextMaterial(TextMaterial);
		}
		T->SetTextRenderColor(LitColor);
	}
	for (UTextRenderComponent* T : { ProgLabel.Get(), VerbLabel.Get(), NounLabel.Get() })
	{
		T->SetTextRenderColor(LabelColor);
	}
}

void ACockpitDSKYDisplay::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	LayoutTexts();

	// Editörde boş görünmesin: örnek değerler.
	FDSKYDisplay Preview;
	Preview.bPowered = true;
	Preview.Prog = TEXT("63");
	Preview.Verb = TEXT("16");
	Preview.Noun = TEXT("60");
	Preview.R1 = TEXT("+00000");
	Preview.R2 = TEXT("+00000");
	Preview.R3 = TEXT("+00000");
	ApplyDisplay(Preview);
}

void ACockpitDSKYDisplay::BeginPlay()
{
	Super::BeginPlay();
	LayoutTexts();

	Spacecraft = ASpacecraftActor::FindOwningSpacecraft(this);
	Computer = Spacecraft ? Spacecraft->GetGuidanceComputer() : nullptr;
	if (!Computer)
	{
		UE_LOG(LogTemp, Warning, TEXT("CockpitDSKYDisplay '%s': güdüm bilgisayarı bulunamadı (araca bağlı mı?)."), *GetName());
		return;
	}

	Computer->OnDisplayChanged.AddUniqueDynamic(this, &ACockpitDSKYDisplay::HandleDisplayChanged);
	ApplyDisplay(Computer->GetDisplay());

	if (bAutoStartMonitor)
	{
		GetWorldTimerManager().SetTimer(AutoStartTimer, this, &ACockpitDSKYDisplay::StartMonitor, FMath::Max(AutoStartDelay, 0.01f), false);
	}
}

void ACockpitDSKYDisplay::StartMonitor()
{
	if (!Computer)
	{
		return;
	}
	// V 1 6 N n n E — pilotun tuşlayacağı sıranın aynısı (enerjisizse bilgisayar yok sayar).
	Computer->PressKey(EDSKYKey::Verb);
	Computer->PressKey(EDSKYKey::Digit, 1);
	Computer->PressKey(EDSKYKey::Digit, 6);
	Computer->PressKey(EDSKYKey::Noun);
	Computer->PressKey(EDSKYKey::Digit, (AutoMonitorNoun / 10) % 10);
	Computer->PressKey(EDSKYKey::Digit, AutoMonitorNoun % 10);
	Computer->PressKey(EDSKYKey::Enter);
}

void ACockpitDSKYDisplay::HandleDisplayChanged(const FDSKYDisplay& Display)
{
	ApplyDisplay(Display);
}

void ACockpitDSKYDisplay::ApplyDisplay(const FDSKYDisplay& Display)
{
	const bool bOn = Display.bPowered;
	for (UTextRenderComponent* T : { ProgLabel.Get(), ProgText.Get(), VerbLabel.Get(), VerbText.Get(), NounLabel.Get(),
	                                 NounText.Get(), R1Text.Get(), R2Text.Get(), R3Text.Get(), StatusText.Get() })
	{
		T->SetVisibility(bOn);
	}
	if (!bOn)
	{
		return;
	}

	ProgText->SetText(FText::FromString(Display.Prog));
	VerbText->SetText(FText::FromString(Display.Verb));
	NounText->SetText(FText::FromString(Display.Noun));
	R1Text->SetText(FText::FromString(Display.R1));
	R2Text->SetText(FText::FromString(Display.R2));
	R3Text->SetText(FText::FromString(Display.R3));

	FString Status;
	if (Display.bCompActivity)  { Status += TEXT("COMP ACTY\n"); }
	if (Display.bKeyRelease)    { Status += TEXT("KEY REL\n"); }
	if (Display.bOperatorError) { Status += TEXT("OPR ERR\n"); }
	if (Display.bProgramAlarm)  { Status += TEXT("PROG\n"); }
	if (Display.bRestart)       { Status += TEXT("RESTART\n"); }
	if (Display.bAltFlag)       { Status += TEXT("ALT\n"); }
	if (Display.bRadarInhibited){ Status += TEXT("LR INH"); }
	StatusText->SetText(FText::FromString(Status));
	StatusText->SetTextRenderColor((Display.bOperatorError || Display.bProgramAlarm || Display.bKeyRelease || Display.bRestart || Display.bAltFlag)
		? WarningColor : LitColor);
}
