// A9VisorDust.cpp

#include "Player/A9VisorDust.h"

#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstanceDynamic.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Visor, Log, All);

namespace
{
	constexpr double Away = 11.0;          // gözden cama, cm
	constexpr float WipeSeconds = 1.15f;
	/** Eldivenin camdaki yeri, 0-1: her silişte yön değişen yay. */
	FVector2D GloveAt(float T, int32 Pass)
	{
		const double U = FMath::InterpEaseInOut(-0.22, 1.22, static_cast<double>(T), 1.7);
		return FVector2D(Pass & 1 ? 1.0 - U : U, 0.60 - 0.26 * FMath::Sin(FMath::Clamp(U, 0.0, 1.0) * UE_DOUBLE_PI) + ((Pass / 2) & 1 ? 0.20 : 0.0));
	}
}

UA9VisorDust::UA9VisorDust()
{
	SetCollisionEnabled(ECollisionEnabled::NoCollision);
	SetCastShadow(false);
	bReceivesDecals = false;
	TranslucencySortPriority = 40;
}

bool UA9VisorDust::Setup(float FovDeg)
{
	UStaticMesh* Plane = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
	UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/Immersion/Materials/M_TZ_Vizor.M_TZ_Vizor"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Plane || !M) { UE_LOG(LogA9Visor, Error, TEXT("[A9] EKSIK VARLIK: M_TZ_Vizor")); return false; }
	SetStaticMesh(Plane);
	Glass = UMaterialInstanceDynamic::Create(M, this);
	SetMaterial(0, Glass);
	// Düzlem kameraya dik; görüşten biraz geniş, ekran oranı ne olursa olsun kenarı görünmez.
	const double Half = Away * FMath::Tan(FMath::DegreesToRadians(FovDeg * 0.5)) * 1.02;
	SetRelativeLocationAndRotation(FVector(Away, 0, 0), FRotationMatrix::MakeFromXZ(FVector::RightVector, -FVector::ForwardVector).ToQuat());
	SetRelativeScale3D(FVector(Half * 0.02, Half * 0.02 * 9.0 / 16.0, 1.0));
	Cells.Init(0.f, W * H);
	Mask = UTexture2D::CreateTransient(W, H, PF_G8);
	if (Mask) { Mask->SRGB = false; Mask->Filter = TF_Bilinear; Mask->AddressX = Mask->AddressY = TA_Clamp; Mask->NeverStream = true; Upload(); Glass->SetTextureParameterValue(TEXT("Orten"), Mask); }
	return Mask != nullptr;
}

void UA9VisorDust::Upload()
{
	if (!Mask || !Mask->GetPlatformData() || Mask->GetPlatformData()->Mips.Num() == 0) { return; }
	uint8* Px = static_cast<uint8*>(Mask->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE));
	for (int32 i = 0; i < W * H; ++i) { Px[i] = static_cast<uint8>(FMath::Clamp(Cells[i], 0.f, 1.f) * 255.f); }
	Mask->GetPlatformData()->Mips[0].BulkData.Unlock();
	Mask->UpdateResource();
	bChanged = false;
}

void UA9VisorDust::Add(float Amount)
{
	// Toz alttan gelir: botlar kaldırır, aşağı kenar ve köşeler önce dolar.
	for (int32 y = 0; y < H; ++y)
	{
		for (int32 x = 0; x < W; ++x)
		{
			const float U = (x + 0.5f) / W * 2.f - 1.f, V = (y + 0.5f) / H;
			const float N = 0.55f + 0.9f * FMath::PerlinNoise2D(FVector2D(x * 0.17 + Amount * 91.0, y * 0.17));
			float& C = Cells[y * W + x];
			// Orta her zaman okunur kalır (sahibin kuralı): merkezde en çok %22, kenarda tam örtü.
			const float R = FMath::Sqrt(U * U * 0.82f + FMath::Square((V - 0.44f) * 2.f) * 0.78f), Cap = 0.22f + 0.78f * FMath::SmoothStep(0.38f, 0.98f, R);
			C = FMath::Min(FMath::Max(C, Cap), C + Amount * (0.35f + 1.15f * R + 0.35f * V) * FMath::Max(N, 0.1f) * (1.f - 0.5f * C));
		}
	}
	bChanged = true;
}

void UA9VisorDust::Wipe()
{
	if (IsWiping()) { return; }
	WipeT = 0.f;
	++Pass;
	Scratch = FMath::Min(1.f, Scratch + 0.02f + 0.05f * Mean());
}

void UA9VisorDust::SetCrack(float Amount, const FVector2D& At, float Patch)
{
	if (!Glass) { return; }
	Glass->SetVectorParameterValue(TEXT("Catlak"), FLinearColor(static_cast<float>(At.X), static_cast<float>(At.Y), Amount));
	Glass->SetScalarParameterValue(TEXT("Yama"), Patch);
}

float UA9VisorDust::Mean() const
{
	float S = 0.f;
	for (const float V : Cells) { S += V; }
	return Cells.Num() ? S / Cells.Num() : 0.f;
}

void UA9VisorDust::Step(float Dt, const FVector& ToSun, const FVector& Forward, bool bSunlit, float Effort)
{
	if (!Glass) { return; }
	FVector2D Glove(-1.0, 0.5);
	if (WipeT >= 0.f)
	{
		const int32 Sub = 4;
		for (int32 s = 0; s < Sub; ++s)
		{
			WipeT += Dt / WipeSeconds / Sub;
			Glove = GloveAt(FMath::Min(WipeT, 1.f), Pass);
			for (int32 y = 0; y < H; ++y)
			{
				for (int32 x = 0; x < W; ++x)
				{
					// Avuç içi genişliği camın üçte biri kadar; kenarında toz birikir, altında ince bir iz kalır.
					const double Dx = ((x + 0.5) / W - Glove.X) / 0.105, Dy = ((y + 0.5) / H - Glove.Y) / 0.30, R = Dx * Dx + Dy * Dy;
					float& C = Cells[y * W + x];
					if (R < 1.0) { C = FMath::Lerp(C, C * 0.10f + 0.015f * (0.5f + FMath::Sin(y * 2.3f)), 0.55f); bChanged = true; }
				}
			}
		}
		if (WipeT >= 1.f) { WipeT = -1.f; }
	}
	if (bChanged) { Upload(); }
	Sun = FMath::FInterpTo(Sun, bSunlit ? 1.f : 0.f, Dt, 5.f);
	const float Into = FMath::Max(0.f, static_cast<float>(FVector::DotProduct(ToSun, Forward)));
	Glass->SetScalarParameterValue(TEXT("Isik"), Sun * (1.05f + 3.2f * FMath::Pow(Into, 3.f)) + 0.05f);
	Glass->SetScalarParameterValue(TEXT("Parla"), Sun * Into);
	// Buğu dakikalar içinde gelir ve gider: nem camda yoğuşur, giysinin hava akışı onu kurutur. Orta görüş açık kalır.
	Fog = FMath::FInterpTo(Fog, FMath::Clamp(Effort, 0.f, 1.f), Dt, Effort > Fog ? 0.035f : 0.06f);
	Glass->SetScalarParameterValue(TEXT("Bugu"), Fog);
	Glass->SetScalarParameterValue(TEXT("Cizik"), Scratch);
	Glass->SetVectorParameterValue(TEXT("Eldiven"), FLinearColor(static_cast<float>(Glove.X), static_cast<float>(Glove.Y), IsWiping() ? 1.f : 0.f, 0.f));
	Glass->SetScalarParameterValue(TEXT("Yon"), Pass & 1 ? -1.f : 1.f);
}
