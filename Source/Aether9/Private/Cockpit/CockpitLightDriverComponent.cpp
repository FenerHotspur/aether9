// CockpitLightDriverComponent.cpp

#include "Cockpit/CockpitLightDriverComponent.h"

#include "Components/LightComponent.h"
#include "Components/LocalLightComponent.h"
#include "Core/Aether9CVars.h"
#include "GameFramework/Actor.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialParameterCollection.h"
#include "Spacecraft/ShipSystemsComponent.h"

// Kabin içi etiketsiz dolgu ışıkları. Güneş sızıntısı (tek CSM kademesi) kapatılınca kabin gerçek karanlığına döndü;
// paneller okunur kalsın diye haritadaki değerlerin çarpanı. Harita değişmez.
static TAutoConsoleVariable<float> CVarA9KabinDolgu(
	TEXT("a9.KabinDolgu"),
	4.5f,
	TEXT("Kabin ici dolgu isiklarinin carpani (1 = haritadaki deger). Canli degisir."),
	ECVF_Default);

UCockpitLightDriverComponent::UCockpitLightDriverComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

void UCockpitLightDriverComponent::BeginPlay()
{
	Super::BeginPlay();

	AActor* Owner = GetOwner();
	if (!Owner)
	{
		return;
	}

	Systems = Owner->FindComponentByClass<UShipSystemsComponent>();

	// Platform düzeyi Device Profile'dan gelir.
	RealLightLevel = Aether9CVars::GetCockpitRealLightLevel();

	if (CockpitParameterCollection)
	{
		UKismetMaterialLibrary::SetScalarParameterValue(this, CockpitParameterCollection, BakedLampsParameter, RealLightLevel < 2 ? 1.f : 0.f);
	}

	TArray<ULightComponent*> Lights;
	Owner->GetComponents<ULightComponent>(Lights);

	// Kokpit ışıkları çoğu zaman ayrı aktör olarak araca bağlanır (seviyede yerleştirilen
	// nokta ışıklar): onları da topla, yoksa Bara A / acil durum mantığı onları hiç sürmez.
	TArray<AActor*> Attached;
	Owner->GetAttachedActors(Attached, true, true);
	for (AActor* Child : Attached)
	{
		if (Child)
		{
			TArray<ULightComponent*> ChildLights;
			Child->GetComponents<ULightComponent>(ChildLights);
			Lights.Append(ChildLights);
		}
	}

	for (ULightComponent* Light : Lights)
	{
		if (!Light)
		{
			continue;
		}

		FDrivenLight Entry;
		Entry.Light = Light;
		Entry.BaseIntensity = Light->Intensity;
		Entry.FlickerSeed = FMath::FRandRange(0.f, 100.f);

		if (Light->ComponentHasTag(BusATag))            { Entry.Group = ELightGroup::BusA; }
		else if (Light->ComponentHasTag(BacklightTag))  { Entry.Group = ELightGroup::Backlight; }
		else if (Light->ComponentHasTag(EmergencyTag))  { Entry.Group = ELightGroup::Emergency; }
		else
		{
			// Etiketsiz ışık: yalnızca kabin içi küçük yarıçaplı yerel ışıklar dolgu sayılır; dış ışıklara dokunma.
			const ULocalLightComponent* Local = Cast<ULocalLightComponent>(Light);
			if (Local && Local->AttenuationRadius <= 300.f)
			{
				Entry.Group = ELightGroup::Fill;
				Entry.LastFactor = 1.f;
				DrivenLights.Add(Entry);
			}
			continue;
		}

		// Düşük donanım: sekmeyi pişirilmiş maske taşır; gerçek ışıkları azalt.
		if (RealLightLevel < 2)
		{
			const bool bKeep = (RealLightLevel == 1) && Light->ComponentHasTag(EssentialTag);
			if (!bKeep)
			{
				Light->SetVisibility(false);
				continue;
			}
			Light->SetCastShadows(false);
		}

		DrivenLights.Add(Entry);
	}
}

void UCockpitLightDriverComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (!Systems)
	{
		return;
	}

	const FShipSystemsState& State = Systems->GetState();
	const float Glow = Systems->GetBusAGlow();

	EmergencyLevel = FMath::FInterpConstantTo(EmergencyLevel, State.bBusAPowered ? 0.f : 1.f, DeltaTime, EmergencyFadeSpeed);
	FlickerTime += DeltaTime;

	// Tüpler ısınırken (0 < Glow < 1) parlaklık hafifçe titrer; tam açıkken sabit.
	const float WarmupAmount = WarmupFlicker * Glow * (1.f - Glow) * 4.f;

	for (FDrivenLight& Entry : DrivenLights)
	{
		ULightComponent* Light = Entry.Light.Get();
		if (!Light)
		{
			continue;
		}

		float Factor = 0.f;
		switch (Entry.Group)
		{
		case ELightGroup::BusA:
			Factor = Glow * (1.f + WarmupAmount * FMath::PerlinNoise1D(FlickerTime * 22.f + Entry.FlickerSeed));
			break;
		case ELightGroup::Backlight:
			Factor = Glow * State.BacklightLevel;
			break;
		case ELightGroup::Emergency:
			Factor = EmergencyLevel;
			break;
		case ELightGroup::Fill:
			Factor = FMath::Clamp(CVarA9KabinDolgu.GetValueOnGameThread(), 0.05f, 20.f);
			break;
		}

		// Değişmeyen ışığa dokunma: her SetIntensity render durumunu kirletir.
		Factor = FMath::Max(Factor, 0.f);
		if (FMath::IsNearlyEqual(Factor, Entry.LastFactor, 0.004f))
		{
			continue;
		}
		Entry.LastFactor = Factor;

		// Sönük ışığı tamamen gizle: yoğunluğu 0 olan ışık da çizim listesinde yer tutar.
		const bool bShouldBeLit = Factor > 0.004f;
		if (bShouldBeLit != Entry.bLit)
		{
			Entry.bLit = bShouldBeLit;
			Light->SetVisibility(bShouldBeLit);
		}
		if (bShouldBeLit)
		{
			Light->SetIntensity(Entry.BaseIntensity * Factor);
		}
	}
}
