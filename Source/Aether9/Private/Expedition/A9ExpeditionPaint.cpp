// A9ExpeditionPaint.cpp : MAY'ın garajında boya. Tek tuş: tenekeye bakıp basınca tabanca o renkle dolar, basılı tutunca püskürtür; zımpara takozu boyayı söker, altındaki eski yüz geri gelir.
// Araç beş yüzden bakılan 3 cm'lik karelere bölünmüştür (Tools/a9_boya_harita.py). Her karede renk ve kalınlık durur: tabancanın konisine giren, ona bakan kareler boyanır.
// Uzaktan püskürten az örter; aynı yerde bekleyenin boyası akar. Boya 75 saniyede kurur; kurumadan yağmura çıkarsa leke kalır. Cam, lastik, krom, lamba ve MAY yazısı boya tutmaz.
// Kayıt: kariyer kaydının içinde (UA9FlightLogSave::MayPaint). Sınama: a9.Sefer boya.

#include "Expedition/A9ExpeditionController.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "GameFramework/PlayerController.h"
#include "Gamepad/A9Gamepad.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/Compression.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Mission/A9FlightLog.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Paint, Log, All);

namespace
{
	constexpr int32 MapW = 256, MapH = 384, MapN = MapW * MapH, Colours = 6, Sander = 6;
	constexpr float DrySec = 75.f;
	// Doğrudan ekran rengi; sıra Tools/a9_boya_kit.py RENK ile aynıdır.
	const FVector3f Shade[Colours] = { { 224, 214, 186 }, { 232, 208, 128 }, { 146, 152, 150 }, { 116, 164, 146 }, { 124, 166, 194 }, { 152, 72, 54 } };
	const TCHAR* const ShadeName[Colours] = { TEXT("Load the gun: cream"), TEXT("Load the gun: pale yellow"), TEXT("Load the gun: grey"), TEXT("Load the gun: sea green"), TEXT("Load the gun: sky blue"), TEXT("Load the gun: brick red") };
	// Tünel ekseninde yerler: ilk üç teneke pişmiş tezgâhın üstündedir, öteki üçü önlerine konur.
	const FVector ItemAt[8] = { { 130.65, 113.50, 1.10 }, { 130.65, 113.25, 1.10 }, { 130.65, 113.00, 1.10 }, { 130.43, 113.50, 1.10 }, { 130.43, 113.25, 1.10 }, { 130.43, 113.00, 1.10 }, { 130.43, 112.72, 1.02 }, { 130.72, 111.90, 1.03 } };
	constexpr double BenchTop = 0.9875;
	struct FCell { FVector3f P, N; float Take; };
	struct FPaint
	{
		TArray<FCell> Cell;
		TArray<int32> Live;                 // boya tutan kareler
		TArray<FVector3f> Rgb;
		TArray<float> Thick;
		int32 Tool = -1;                    // 0-5 renk, 6 zımpara, -1 boş el
		float Wet = 0.f, Flow = 0.f, Push = 0.f, SinceUp = 0.f, SinceSave = 0.f;
		bool bDirty = false, bUnsaved = false, bTried = false, bSpoiled = false;
		int32 Runs = 0, Poke = 0, Skins = 0;
	} Pt;

	bool LoadMap()
	{
		if (Pt.Cell.Num()) { return true; }
		if (Pt.bTried) { return false; }
		Pt.bTried = true;
		TArray<uint8> Raw;
		if (!FFileHelper::LoadFileToArray(Raw, *(FPaths::ProjectContentDir() / TEXT("Data/A9_Boya_May.bin")), FILEREAD_Silent) || Raw.Num() != 12 + MapN * 14 || FMemory::Memcmp(Raw.GetData(), "A9BY", 4) != 0)
		{
			UE_LOG(LogA9Paint, Error, TEXT("[A9] BOYA haritasi yok: A9_Boya_May.bin (%d bayt)"), Raw.Num());
			return false;
		}
		const int16* V = reinterpret_cast<const int16*>(Raw.GetData() + 12);
		Pt.Cell.SetNum(MapN);
		for (int32 i = 0; i < MapN; ++i, V += 7)
		{
			FCell& C = Pt.Cell[i];
			C.P = FVector3f(V[0], V[1], V[2]) * 0.001f; C.N = FVector3f(V[3], V[4], V[5]) * 0.001f; C.Take = V[6] * 0.001f;
			if (C.Take > 0.25f) { Pt.Live.Add(i); }
		}
		Pt.Rgb.Init(FVector3f(224, 214, 186), MapN); Pt.Thick.Init(0.f, MapN);
		// Kayıttaki boya: her kare için renk ve kalınlık, sıkıştırılmış.
		const TArray<uint8> Kept = A9FlightLog::GetPaint();
		TArray<uint8> Flat; Flat.SetNumUninitialized(MapN * 4);
		if (Kept.Num() > 0 && FCompression::UncompressMemory(NAME_Zlib, Flat.GetData(), Flat.Num(), Kept.GetData(), Kept.Num()))
		{
			for (int32 i = 0; i < MapN; ++i) { Pt.Rgb[i] = FVector3f(Flat[i * 4], Flat[i * 4 + 1], Flat[i * 4 + 2]); Pt.Thick[i] = Flat[i * 4 + 3] / 160.f; }
		}
		Pt.bDirty = true;
		UE_LOG(LogA9Paint, Display, TEXT("[A9] BOYA haritasi: %d kare, %d tanesi boya tutar, kayit %d bayt"), MapN, Pt.Live.Num(), Kept.Num());
		return true;
	}
	void KeepPaint()
	{
		TArray<uint8> Flat; Flat.SetNumUninitialized(MapN * 4);
		for (int32 i = 0; i < MapN; ++i)
		{
			const FVector3f& C = Pt.Rgb[i];
			Flat[i * 4] = static_cast<uint8>(FMath::Clamp(C.X, 0.f, 255.f)); Flat[i * 4 + 1] = static_cast<uint8>(FMath::Clamp(C.Y, 0.f, 255.f)); Flat[i * 4 + 2] = static_cast<uint8>(FMath::Clamp(C.Z, 0.f, 255.f));
			Flat[i * 4 + 3] = static_cast<uint8>(FMath::Clamp(Pt.Thick[i] * 160.f, 0.f, 255.f));
		}
		int32 Size = FCompression::CompressMemoryBound(NAME_Zlib, Flat.Num());
		TArray<uint8> Out; Out.SetNumUninitialized(Size);
		if (!FCompression::CompressMemory(NAME_Zlib, Out.GetData(), Size, Flat.GetData(), Flat.Num())) { return; }
		Out.SetNum(Size);
		A9FlightLog::SetPaint(Out);
		Pt.bUnsaved = false;
		UE_LOG(LogA9Paint, Display, TEXT("[A9] BOYA kaydedildi, %d bayt"), Size);
	}
	float Covered() { int32 N = 0; for (const int32 i : Pt.Live) { N += Pt.Thick[i] > 0.5f ? 1 : 0; } return Pt.Live.Num() ? static_cast<float>(N) / Pt.Live.Num() : 0.f; }
	FVector PaintUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
}

/** Gözün önündeki eşya: 0-5 teneke, 6 zımpara, 7 tabancanın yeri, -1 hiçbiri. */
int32 AA9ExpeditionController::PaintAim() const
{
	if (!bWalk || bDriving || bHeli || !Camera || !Tunnel || LiftSide >= -1) { return -1; }
	const FVector Me = InTunnelFrame(WalkAt);
	if (FMath::Abs(Me.X - 130.4) > 2.2 || FMath::Abs(Me.Y - 112.7) > 2.4) { return -1; }
	const FTransform& Frame = Tunnel->GetComponentTransform();
	int32 Best = -1;
	double Least = 15.0;
	for (int32 i = 0; i < 8; ++i)
	{
		const FVector To = Frame.TransformPosition(PaintUe(ItemAt[i])) - Camera->GetComponentLocation();
		const double Far = To.Size() * 0.01, Off = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(To.GetSafeNormal(), Camera->GetForwardVector()), -1.0, 1.0)));
		if (Far < 2.1 && Off < Least) { Least = Off; Best = i; }
	}
	return Best;
}

FString AA9ExpeditionController::PaintUse() const
{
	const int32 At = PaintAim();
	if (At >= 0 && At < Colours) { return At == Pt.Tool ? FString() : FString(ShadeName[At]); }
	if (At == Sander) { return Pt.Tool == Sander ? TEXT("Put it back") : TEXT("Take the sanding block"); }
	if (At == 7 && Pt.Tool >= 0) { return TEXT("Put it back"); }
	if (Pt.Tool >= 0) { return Pt.Tool == Sander ? TEXT("Hold: sand the paint off") : TEXT("Hold: spray"); }
	return FString();
}

/** Tüketildiyse true. Elde alet varken tuş hep aletindir: kapı açılmaz, araca binilmez. */
bool AA9ExpeditionController::UsePaint()
{
	const int32 At = PaintAim();
	if (At < 0) { return Pt.Tool >= 0; }
	if (!LoadMap()) { return false; }
	const int32 Was = Pt.Tool;
	if (At < Colours) { Pt.Tool = At; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_OP_Kahve"), 0.22f, 1.5f); PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_2"), 0.16f, 1.8f); }
	else if (At == Sander) { Pt.Tool = Was == Sander ? -1 : Sander; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_1"), 0.10f, 0.6f); }
	else { Pt.Tool = -1; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_1"), 0.22f, 1.5f); }
	A9Gamepad::Kick(this, 0.18f, 0.05f, false);
	UE_LOG(LogA9Paint, Display, TEXT("[A9] BOYA elde %d (once %d)"), Pt.Tool, Was);
	return true;
}

FString AA9ExpeditionController::PaintText() const
{
	return FString::Printf(TEXT("BOYA elde %d, bakilan %d, akis %.2f, islak %.0f sn, ortulen %.3f, akma %d"), Pt.Tool, PaintAim(), Pt.Flow, Pt.Wet, Covered(), Pt.Runs);
}

void AA9ExpeditionController::PaintTest(int32 Tool, float Seconds) { if (LoadMap()) { Pt.Tool = FMath::Clamp(Tool, -1, 6); PaintHold = Seconds; } }

/** MAY'ın dış yüzü ve kabini aynı malzemeyi kullanır; ikisi de oyuncunun boyasını okur. */
void AA9ExpeditionController::DressMay()
{
	if (!PaintMap) { return; }
	TInlineComponentArray<UStaticMeshComponent*> All(this);
	for (UStaticMeshComponent* C : All)
	{
		if (!C || !C->GetStaticMesh()) { continue; }
		for (int32 i = 0; i < C->GetNumMaterials(); ++i)
		{
			UMaterialInterface* M = C->GetMaterial(i);
			if (!M || M->GetName() != TEXT("M_DV_May")) { continue; }
			UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(i, M);
			if (D) { D->SetTextureParameterValue(TEXT("Boya"), PaintMap); PaintSkin.Add(D); }
		}
	}
}

void AA9ExpeditionController::TickPaint(float Dt)
{
	if (!bWalk || !Tunnel || !Camera || Dt <= 0.f) { return; }
	const FVector Me = bDriving ? A9Base::CarAt() : InTunnelFrame(WalkAt), Truck = A9Base::MayAt();
	const double Far = FVector::Dist2D(Me, FVector(A9Base::MayX, A9Base::MayY - 5.0, 0.0)), ToMay = FVector::Dist2D(Me, Truck);
	if (FMath::Min(Far, ToMay) > 90.0 || !LoadMap()) { if (Pt.Tool >= 0) { Pt.Tool = -1; } return; }

	// ---- görünüş: kaplama bir kez kurulur, kabin sonradan yüklenirse ona da takılır
	if (!PaintMap)
	{
		PaintMap = UTexture2D::CreateTransient(MapW, MapH, PF_B8G8R8A8, TEXT("T_A9_MayBoya"));
		if (!PaintMap) { return; }
		PaintMap->SRGB = true; PaintMap->Filter = TF_Bilinear; PaintMap->AddressX = PaintMap->AddressY = TA_Clamp; PaintMap->NeverStream = true;
		Pt.bDirty = true; PaintSkin.Reset();
	}
	if ((PaintLook -= Dt) <= 0.f)
	{
		PaintLook = 1.f; DressMay();
		if (ToMay < 45.0) { for (const TObjectPtr<UMaterialInstanceDynamic>& D : PaintSkin) { if (D) { D->SetForceMipLevelsToBeResident(false, false, 3.f, 0, true); } } }      // yanına varınca bulanık karşılamaz
	}

	// ---- pişmiş ışık kamyonu bilmez: garajda dururken altına yumuşak gölge serilir, yoksa havada duruyor gibi görünür
	{
		static TWeakObjectPtr<UStaticMeshComponent> Under[7];      // gövde, ön iki teker, arka dört teker
		const UStaticMeshComponent* Hull = nullptr; double Big = 0.0;
		for (const TObjectPtr<UMaterialInstanceDynamic>& D : PaintSkin)
		{
			const UStaticMeshComponent* C = D ? Cast<UStaticMeshComponent>(D->GetOuter()) : nullptr;
			if (C && C->GetStaticMesh() && C->GetStaticMesh()->GetBounds().SphereRadius > Big) { Big = C->GetStaticMesh()->GetBounds().SphereRadius; Hull = C; }
		}
		const bool bIn = Hull && A9Base::InMayGarage(Truck.X, Truck.Y - 2.0);
		static const FVector2D Tyre[6] = { { -0.03, 0.97 }, { -0.03, -0.97 }, { -3.85, 0.90 }, { -3.85, -0.90 }, { -4.92, 0.90 }, { -4.92, -0.90 } };      // SM_DV_May.fbx'ten ölçüldü
		for (int32 i = 0; i < 7; ++i)
		{
			if (bIn && !Under[i].IsValid())
			{
				UMaterialInterface* Y = LoadObject<UMaterialInterface>(nullptr, i == 0 ? TEXT("/Game/Aether9/EarthSide/Materials/M_TN_Golge.M_TN_Golge") : TEXT("/Game/Aether9/EarthSide/Materials/M_TN_Temas.M_TN_Temas"), nullptr, LOAD_NoWarn | LOAD_Quiet);
				UStaticMeshComponent* C = Y ? AddMesh(TEXT("/Engine/BasicShapes/Plane"), Tunnel, FTransform::Identity, false) : nullptr;
				if (C) { C->SetMaterial(0, i == 1 ? LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Aether9/EarthSide/Materials/M_TN_Deney.M_TN_Deney")) : Y); C->SetCastShadow(false); Under[i] = C; } else { UE_LOG(LogA9Paint, Error, TEXT("[A9] EKSIK MODEL: kamyon golgesi %d"), i); }
			}
			if (!Under[i].IsValid()) { continue; }
			Under[i]->SetVisibility(bIn);
			if (!bIn) { continue; }
			const FBox Box = Hull->GetStaticMesh()->GetBoundingBox();
			const FVector At = i == 0 ? FVector(Box.GetCenter().X, 0.0, 0.0) : FVector(Tyre[i - 1].X * 100.0, Tyre[i - 1].Y * 100.0, 0.0);
			const FVector L = Tunnel->GetComponentTransform().InverseTransformPosition(Hull->GetComponentTransform().TransformPosition(At));
			Under[i]->SetRelativeLocation(FVector(L.X, L.Y, (A9Base::GroundUp(Truck.X, Truck.Y) + (i == 0 ? 0.012 : 0.016)) * 100.0));
			static float Tell = 0.f; Tell += i == 0 ? Dt : 0.f;
			if (Tell > 5.f && i < 3)
			{
				if (i == 2) { Tell = 0.f; }
				const UStaticMeshComponent* U = Under[i].Get();
				UE_LOG(LogA9Paint, Display, TEXT("[A9] KAMYON GOLGE %d: gorunur %d kurulu %d son cizim %.1f sn once, yer %s, yukari %s, olcek %s, kutu %s, malzeme %s, kamera %s"), i, U->IsVisible(), U->IsRenderStateCreated(), GetWorld()->GetTimeSeconds() - U->GetLastRenderTime(), *U->GetComponentLocation().ToString(), *U->GetUpVector().ToString(), *U->GetComponentScale().ToString(), *U->Bounds.BoxExtent.ToString(), *GetNameSafe(U->GetMaterial(0)), *Camera->GetComponentLocation().ToString());
			}
			Under[i]->SetWorldRotation(Hull->GetComponentQuat());
			Under[i]->SetWorldScale3D(i == 0 ? FVector(Box.GetSize().X * 0.0135, Box.GetSize().Y * 0.0165, 1.0) : FVector(1.15, 0.80, 1.0));
		}
	}

	// ---- eşya: üç yeni teneke, zımpara, tezgâhtaki ya da eldeki tabanca, kabındaki renk
	if (PaintPart.Num() == 0)
	{
		auto Set = [this](const FString& Name, const FVector& P, double Yaw) { UStaticMeshComponent* C = AddMesh(TEXT("/Game/Aether9/EarthSide/Meshes/SM_DV_Boya") + Name, Tunnel, FTransform(FRotator(0.0, Yaw, 0.0), PaintUe(P)), false); if (!C) { UE_LOG(LogA9Paint, Error, TEXT("[A9] EKSIK MODEL: SM_DV_Boya%s"), *Name); } else { C->SetLightingChannels(false, true, false); C->SetCullDistance(6000.f); } PaintPart.Add(C); };
		for (int32 i = 3; i < 6; ++i) { Set(FString::Printf(TEXT("Teneke_%d"), i), FVector(ItemAt[i].X, ItemAt[i].Y, BenchTop), 40.0 * i); }
		Set(TEXT("Zimpara"), FVector(ItemAt[Sander].X, ItemAt[Sander].Y, BenchTop), 20.0);
		Set(TEXT("Tabanca"), ItemAt[7], 0.0);
		for (int32 i = 0; i < Colours; ++i) { Set(FString::Printf(TEXT("Kap_%d"), i), ItemAt[7], 0.0); }
	}

	const bool bHands = !bDriving && !bHeli && LiftSide < -1 && WhichRoom() < 0;
	if (Pt.Tool >= 0 && (!bHands || Far > 11.0)) { Pt.Tool = -1; PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_EX_Metal_1"), 0.15f, 1.4f); }      // hortum buraya kadar

	// ---- püskürtme
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	PaintHold = FMath::Max(PaintHold - Dt, 0.f);
	const bool bKey = PC && (PC->IsInputKeyDown(EKeys::E) || PC->IsInputKeyDown(EKeys::LeftMouseButton) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Left) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Bottom) || PC->IsInputKeyDown(EKeys::Gamepad_RightTrigger));
	if (!bKey) { bPaintHeld = false; }
	const bool bWork = Pt.Tool >= 0 && ((bKey && !bPaintHeld && PaintAim() < 0) || PaintHold > 0.f);
	Pt.Flow = FMath::FInterpTo(Pt.Flow, bWork ? 1.f : 0.f, Dt, bWork ? 12.f : 18.f);
	Pt.Push = FMath::FInterpTo(Pt.Push, bWork ? 1.f : 0.f, Dt, 6.f);
	const FTransform& Frame = Tunnel->GetComponentTransform();
	const FVector EyeW = Camera->GetComponentLocation(), Fwd = Camera->GetForwardVector(), Right = Camera->GetRightVector(), Up = Camera->GetUpVector();
	const bool bSand = Pt.Tool == Sander;
	const FVector MuzzleW = EyeW + Fwd * 58.0 + Right * 13.0 - Up * 6.5;
	double Reach = 9.0;
	if (Pt.Flow > 0.05f)
	{
		auto ToTruck = [&](const FVector& World) { const FVector P = Frame.InverseTransformPosition(World) * 0.01; return FRotator(0.0, A9Base::MayFacing(), 0.0).UnrotateVector(FVector(P.X, -P.Y, P.Z) - Truck); };
		const FVector3f Eye(ToTruck(EyeW)), Nozzle(bSand ? ToTruck(EyeW) : ToTruck(MuzzleW)), Aim(ToTruck(EyeW + Fwd * 110.0));
		const FVector3f Dir = (Aim - Nozzle).GetSafeNormal();
		// Önce en yakın yüzey: koni arkadaki yüzü boyamaz.
		const float Wide = bSand ? 0.055f : FMath::DegreesToRadians(7.5f);
		float Close = 9.f;
		TArray<int32, TInlineAllocator<4096>> In;
		for (const int32 i : Pt.Live)
		{
			const FCell& C = Pt.Cell[i];
			const FVector3f D = C.P - Nozzle;
			const float Along = FVector3f::DotProduct(D, Dir);
			if (Along < 0.08f || Along > (bSand ? 1.05f : 1.9f) || FVector3f::DotProduct(C.N, Dir) > -0.12f) { continue; }
			const float Side2 = FMath::Max(D.SizeSquared() - Along * Along, 0.f), R = bSand ? 0.085f : Along * Wide * 2.6f + 0.02f;
			if (Side2 > R * R) { continue; }
			In.Add(i); Close = FMath::Min(Close, Along);
		}
		Reach = Close;
		const float Rate = Pt.Flow * Dt;
		for (const int32 i : In)
		{
			const FCell& C = Pt.Cell[i];
			const FVector3f D = C.P - Nozzle;
			const float Along = FVector3f::DotProduct(D, Dir);
			if (Along > Close + 0.40f) { continue; }
			const float Side2 = FMath::Max(D.SizeSquared() - Along * Along, 0.f);
			if (bSand) { Pt.Thick[i] = FMath::Max(Pt.Thick[i] - Rate * 1.9f * (0.55f + 0.45f * FMath::FRand()), 0.f); continue; }
			const float S = Along * Wide + 0.008f, Gives = 1.9f * FMath::Exp(-0.5f * Side2 / (S * S)) * FMath::Min(1.f, FMath::Square(0.45f / Along)) * -FVector3f::DotProduct(C.N, Dir) * C.Take * Rate;
			if (Gives < 1e-5f) { continue; }
			const float Cover = Pt.Thick[i] < 0.02f ? 1.f : 1.f - FMath::Exp(-Gives * 3.2f);
			Pt.Rgb[i] = FMath::Lerp(Pt.Rgb[i], Shade[Pt.Tool], Cover);
			Pt.Thick[i] = FMath::Min(Pt.Thick[i] + Gives, 2.2f);
		}
		if (In.Num())
		{
			Pt.bDirty = Pt.bUnsaved = true; Pt.SinceSave = 0.f;
			if (!bSand) { Pt.Wet = DrySec; Pt.bSpoiled = false; }
			A9Gamepad::SetHum(this, bSand ? 0.10f : 0.05f);
		}
	}

	// ---- ıslak boya: kalın yerde aşağı yürür; yağmur düşerse beneklenir
	if (Pt.Wet > 0.f)
	{
		Pt.Wet = FMath::Max(Pt.Wet - Dt, 0.f);
		if ((PaintRun -= Dt) <= 0.f)
		{
			PaintRun = 0.08f;
			for (int32 n = Pt.Live.Num() - 1; n >= 0; --n)
			{
				const int32 i = Pt.Live[n], To = i + MapW;
				if (Pt.Thick[i] < 1.45f || To >= MapN || (i >= 192 * MapW && i < 288 * MapW) || (i / MapW) % 96 == 95 || Pt.Cell[To].Take < 0.25f) { continue; }
				// Yüzey gerilimi: damla birkaç kareden birinde birikip akar, hepsi birden değil.
				if (((i % MapW) * 7919) % 5 > 1) { continue; }
				const float Go = (Pt.Thick[i] - 1.30f) * 0.55f;
				Pt.Rgb[To] = FMath::Lerp(Pt.Rgb[To], Pt.Rgb[i], Pt.Thick[To] < 0.05f ? 1.f : 0.6f); Pt.Thick[To] = FMath::Min(Pt.Thick[To] + Go, 2.2f); Pt.Thick[i] -= Go;
				++Pt.Runs; Pt.bDirty = Pt.bUnsaved = true;
			}
			if (StormNow > 0.35f && !A9Base::InMayGarage(Truck.X, Truck.Y) && !A9Base::InGarage(Truck.X, Truck.Y))
			{
				if (!Pt.bSpoiled) { Pt.bSpoiled = true; UE_LOG(LogA9Paint, Display, TEXT("[A9] BOYA kurumadan yagmura cikti")); }
				for (int32 k = 0; k < 260; ++k) { const int32 i = Pt.Live[FMath::RandRange(0, Pt.Live.Num() - 1)]; if (Pt.Thick[i] > 0.1f) { Pt.Thick[i] *= FMath::FRandRange(0.35f, 0.8f); } }
				Pt.bDirty = Pt.bUnsaved = true;
			}
		}
	}

	// ---- kaplama karta gider: saniyede en çok 20 kez, yalnız değişince
	Pt.SinceUp += Dt;
	if (Pt.bDirty && Pt.SinceUp > 0.05f && PaintMap->GetPlatformData() && PaintMap->GetPlatformData()->Mips.Num())
	{
		uint8* Px = static_cast<uint8*>(PaintMap->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE));
		for (int32 i = 0; i < MapN; ++i)
		{
			const FVector3f& C = Pt.Rgb[i];
			Px[i * 4] = static_cast<uint8>(FMath::Clamp(C.Z, 0.f, 255.f)); Px[i * 4 + 1] = static_cast<uint8>(FMath::Clamp(C.Y, 0.f, 255.f)); Px[i * 4 + 2] = static_cast<uint8>(FMath::Clamp(C.X, 0.f, 255.f)); Px[i * 4 + 3] = static_cast<uint8>(FMath::Clamp(Pt.Thick[i] * 116.f, 0.f, 255.f));
		}
		PaintMap->GetPlatformData()->Mips[0].BulkData.Unlock();
		PaintMap->UpdateResource();
		Pt.bDirty = false; Pt.SinceUp = 0.f; Pt.Poke = 6;
	}
	// Kaplamanın kart kaynağı yenilenince malzeme onu ancak bir değeri değişirse yeniden okur; yoksa araç bembeyaz görünür (27 Aralık'ta oyunda görüldü).
	Pt.Poke = FMath::Max(Pt.Poke - 1, 0);
	if (PaintSkin.Num() != Pt.Skins) { Pt.Skins = PaintSkin.Num(); Pt.Poke = 6; }
	for (const TObjectPtr<UMaterialInstanceDynamic>& D : PaintSkin) { if (D) { D->SetScalarParameterValue(TEXT("Islak"), Pt.Wet / DrySec + (Pt.Poke % 2) * 0.0005f); } }
	Pt.SinceSave += Dt;
	if (Pt.bUnsaved && Pt.SinceSave > 4.f) { Pt.SinceSave = 0.f; KeepPaint(); }

	// ---- ses
	if (Pt.Flow > 0.02f && !PaintHiss) { PaintHiss = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_MG_Puskur")); PaintRub = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_MG_Zimpara")); }
	if (PaintHiss) { PaintHiss->SetVolumeMultiplier(FMath::Max(0.001f, bSand || Pt.Tool < 0 ? 0.f : 0.42f * Pt.Flow)); PaintHiss->SetPitchMultiplier(Reach < 0.6 ? 0.96f : 1.f); }
	if (PaintRub) { PaintRub->SetVolumeMultiplier(FMath::Max(0.001f, bSand && Reach < 1.1 ? 0.5f * Pt.Flow : 0.f)); }

	// ---- eldeki alet
	if (PaintPart.Num() == 5 + Colours)
	{
		const FQuat Rest = FRotator(0.0, -160.0, -88.0).Quaternion();
		const FVector RestAt = PaintUe(FVector(ItemAt[7].X, ItemAt[7].Y, BenchTop + 0.045));
		const bool bGun = Pt.Tool >= 0 && Pt.Tool < Colours;
		const FVector Sway = Right * FMath::Sin(Clock * 1.2) * 0.3 + Up * FMath::Sin(Clock * 1.7 + 0.6) * 0.25;
		const FQuat Hold = FRotationMatrix::MakeFromXZ((Fwd * 100.0 - Right * 34.0 + Up * 12.5).GetSafeNormal(), Up).ToQuat();
		for (int32 i = 4; i < PaintPart.Num(); ++i)
		{
			UStaticMeshComponent* C = PaintPart[i];
			if (!C) { continue; }
			const bool bCup = i >= 5;
			C->SetVisibility(!bCup || (bGun && Pt.Tool == i - 5));
			if (bGun) { C->SetWorldLocationAndRotation(MuzzleW - Hold.RotateVector(FVector(20.5, 0.0, 5.0)) + Sway - Fwd * Pt.Push * 0.6, Hold); }
			else { C->SetRelativeLocationAndRotation(RestAt, Rest); }
		}
		if (UStaticMeshComponent* C = PaintPart[3])
		{
			if (bSand)
			{
				const double Stroke = FMath::Sin(Clock * 7.85) * 5.0 * Pt.Push, Out = Pt.Flow > 0.05f && Reach < 1.05 ? FMath::Clamp(Reach * 100.0 - 1.5, 30.0, 92.0) : 48.0;
				C->SetWorldLocationAndRotation(EyeW + Fwd * Out + Right * (Pt.Push > 0.3f ? Stroke : 14.0) - Up * (Pt.Push > 0.3f ? 1.0 : 15.0), FRotationMatrix::MakeFromXZ((Right + Up * 0.25).GetSafeNormal(), (-Fwd - Up * 0.30).GetSafeNormal()).ToQuat());
			}
			else { C->SetRelativeLocationAndRotation(PaintUe(FVector(ItemAt[Sander].X, ItemAt[Sander].Y, BenchTop)), FRotator(0.0, 20.0, 0.0)); }
		}
	}
}

/** Sahne kapanırken: boya kaydedilir, parçalar düşer. */
void AA9ExpeditionController::ClosePaint()
{
	if (Pt.bUnsaved) { KeepPaint(); }
	Pt.Tool = -1; Pt.Flow = 0.f; Pt.bDirty = true;
	for (TObjectPtr<UStaticMeshComponent>& C : PaintPart) { if (C) { C->DestroyComponent(); } }
	PaintPart.Reset(); PaintSkin.Reset(); PaintMap = nullptr;
	for (TObjectPtr<UAudioComponent>* C : { &PaintHiss, &PaintRub }) { if (*C) { (*C)->Stop(); (*C)->DestroyComponent(); *C = nullptr; } }
}
