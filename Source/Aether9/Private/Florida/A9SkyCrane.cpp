// A9SkyCrane.cpp : bkz. A9SkyCrane.h
#include "Florida/A9SkyCrane.h"
#include "Haptics/A9Haptics.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "Florida/A9Birds.h"
#include "Florida/A9Crane.h"
#include "Florida/A9Ears.h"
#include "Florida/A9Sky.h"
#include "Florida/A9Walker.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputActionValue.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWave.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9SkyCrane, Log, All);

namespace A9SkyCrane
{
	const TCHAR* const Root = TEXT("/Game/Florida/AgirKurtarma/");
	constexpr double BlockKg = 260.0, HookDrop = 0.87, RopeK = 4.2e5, RopeC = 1.6e4, Reel = 0.62, RopeMin = 1.6, RopeMax = 30.0;      // vinç halatı 100 ft; sarma hızı yayımlanmış sınıfın yarısı (KABUL)
	const FVector WinchAt(17.0, 0.0, 260.0);
	UStaticMeshComponent* Piece(AActor* Of, USceneComponent* On, const FString& Name, const FVector& At)
	{
		UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(FString(Root) + Name + TEXT(".") + Name), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!M) { UE_LOG(LogA9SkyCrane, Error, TEXT("[A9] EKSIK MODEL: %s"), *Name); }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Of); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetupAttachment(On); C->SetRelativeLocation(At); C->RegisterComponent(); C->SetCustomPrimitiveDataFloat(0, 300.f); return C;
	}
	USoundWave* Wave(const FString& N) { return LoadObject<USoundWave>(nullptr, *(FString(Root) + TEXT("Ses/SW_VH_") + N + TEXT(".SW_VH_") + N), nullptr, LOAD_NoWarn | LOAD_Quiet); }
}

AA9SkyCrane::AA9SkyCrane() { Ride = 3; bAsyncPhysicsTickEnabled = false; }

void AA9SkyCrane::Build()
{
	Super::Build(); if (!bReady) { return; }
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *(FString(A9SkyCrane::Root) + TEXT("SM_VH_Govde.SM_VH_Govde")), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!M) { bReady = false; UE_LOG(LogA9SkyCrane, Error, TEXT("[A9] EKSIK MODEL: SM_VH_Govde")); return; }
	R.Base = 7.43; R.Mass = 11600.0; R.Nose = 7.9; R.Tail = 3.4; R.Half = 1.15; R.Lock = 0.0; R.Eye = FVector(5.93, -0.50, 2.20); R.Door = -1.0; R.Power = 0.0;      // pilot sağda oturur, kapısı sağdadır
	Skin->SetStaticMesh(M); const FVector Half(5.65, 1.15, 1.25), Mid(2.25, 0.0, 2.35);      // gövde kutusu: iniş takımı ve kuyruk dışarıda
	Body->SetSimulatePhysics(false); Body->SetBoxExtent(Half * 100.0, false); Skin->SetRelativeLocation(-Mid * 100.0); Eye->SetRelativeLocation((FVector(R.Eye.X, -R.Eye.Y, R.Eye.Z) - Mid) * 100.0);
}

void AA9SkyCrane::BeginPlay()
{
	Super::BeginPlay(); if (!bReady) { return; }
	Body->SetSimulatePhysics(false); Body->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
	FString Text; TSharedPtr<FJsonObject> J;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/A9_VH.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), J) || !J) { UE_LOG(LogA9SkyCrane, Error, TEXT("[A9] EKSIK: Data/A9_VH.json")); return; }
	auto Vec = [](const TArray<TSharedPtr<FJsonValue>>& A) { return FVector(A[0]->AsNumber(), A[1]->AsNumber(), A[2]->AsNumber()); };
	const TSet<FString> Later = { TEXT("Govde"), TEXT("Pala"), TEXT("Kuyruk_Rotor"), TEXT("Teker_Ana"), TEXT("Teker_Burun"), TEXT("Vinc_Tambur"), TEXT("Kanca_Blok"), TEXT("Halat"), TEXT("_") };
	for (int32 Pass = 0; Pass < 2; ++Pass)
	{
		for (const auto& It : J->Values)
		{
			const FString N(It.Key); if (Later.Contains(N)) { continue; } const TSharedPtr<FJsonObject> O = It.Value->AsObject(); const FString Up = O->GetStringField(TEXT("ust")); if (Up.IsEmpty() != (Pass == 0)) { continue; }
			const FVector At = Vec(O->GetArrayField(TEXT("pv"))); USceneComponent* On = Up.IsEmpty() ? static_cast<USceneComponent*>(Skin) : static_cast<USceneComponent*>(Part.FindRef(*Up)); if (!On) { continue; }
			UStaticMeshComponent* C = A9SkyCrane::Piece(this, On, TEXT("SM_VH_") + N, Up.IsEmpty() ? At : At - Pivot.FindRef(*Up)); Pivot.Add(*N, At); Part.Add(*N, C); if (N == TEXT("Camlar") || N.StartsWith(TEXT("Kapi_Cam"))) { C->SetCastShadow(false); }
		}
	}
	const TSharedPtr<FJsonObject> E = J->GetObjectField(TEXT("_")); for (const auto& It : E->GetObjectField(TEXT("ibre"))->Values) { Face.Add(*FString(It.Key), Vec(It.Value->AsArray())); }
	if (UStaticMeshComponent* Hub = Part.FindRef(TEXT("Rotor"))) { for (int32 i = 0; i < 6; ++i) { UStaticMeshComponent* C = A9SkyCrane::Piece(this, Hub, TEXT("SM_VH_Pala"), FVector::ZeroVector); C->SetRelativeRotation(FRotator(1.6, 60.0 * i, 0.0)); Part.Add(*FString::Printf(TEXT("Pala%d"), i), C); } }
	const FVector Tr = Vec(E->GetArrayField(TEXT("kuyruk"))); const TArray<TSharedPtr<FJsonValue>>& W = E->GetArrayField(TEXT("teker"));
	Part.Add(TEXT("Kuyruk"), A9SkyCrane::Piece(this, Skin, TEXT("SM_VH_Kuyruk_Rotor"), Tr));
	for (int32 i = 0; i < 2; ++i) { UStaticMeshComponent* C = A9SkyCrane::Piece(this, Skin, TEXT("SM_VH_Teker_Ana"), FVector(W[0]->AsNumber(), W[1]->AsNumber() * (i ? 1.0 : -1.0), W[2]->AsNumber())); if (i) { C->SetRelativeRotation(FRotator(0, 180, 0)); } Part.Add(i ? TEXT("Teker1") : TEXT("Teker0"), C); }
	Part.Add(TEXT("Teker2"), A9SkyCrane::Piece(this, Skin, TEXT("SM_VH_Teker_Burun"), FVector(W[3]->AsNumber(), 0.0, W[4]->AsNumber())));
	Part.Add(TEXT("Tambur"), A9SkyCrane::Piece(this, Skin, TEXT("SM_VH_Vinc_Tambur"), FVector(0, 0, 260)));
	for (const TCHAR* K : { TEXT("Kanca_Blok"), TEXT("Halat") }) { UStaticMeshComponent* C = A9SkyCrane::Piece(this, Skin, FString(TEXT("SM_VH_")) + K, FVector::ZeroVector); C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true); Part.Add(K, C); }
	for (int32 i = 0; i < 4; ++i) { UStaticMeshComponent* C = A9SkyCrane::Piece(this, Skin, TEXT("SM_VH_Halat"), FVector::ZeroVector); C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true); C->SetVisibility(false); Sling.Add(C); }
	const FVector At = Skin->GetComponentLocation() * 0.01; S.X = At.X; S.Y = -At.Y; S.Z = At.Z; S.Yaw = -FMath::DegreesToRadians(GetActorRotation().Yaw); Was = GetActorLocation();
	UE_LOG(LogA9SkyCrane, Display, TEXT("[A9] GOKLIFT hazir: %d parca, %d ibre"), Part.Num(), Face.Num());
}

FTransform AA9SkyCrane::Pose() const { return FTransform(FRotator(FMath::RadiansToDegrees(S.Pitch), -FMath::RadiansToDegrees(S.Yaw), FMath::RadiansToDegrees(S.Roll)), FVector(S.X, -S.Y, S.Z) * 100.0); }

void AA9SkyCrane::Launch(const FVector& M, double YawDeg, double Speed_, double Rope)
{
	S = A9Sky64::FState(); S.X = M.X; S.Y = -M.Y; S.Z = M.Z; S.Yaw = -FMath::DegreesToRadians(YawDeg); S.U = FMath::Cos(S.Yaw) * Speed_; S.V = FMath::Sin(S.Yaw) * Speed_; S.bRun = true; S.Rotor = 1.0; S.Engine = 2.2e6; S.Coll = 0.43; S.Inflow = 9.0; S.Thrust = S.Kg * 9.81;
	const FTransform T = Pose(); SetActorTransform(FTransform(T.GetRotation(), T.TransformPositionNoScale(-Skin->GetRelativeLocation())), false, nullptr, ETeleportType::TeleportPhysics); Was = GetActorLocation(); Cable = Rope; P = T.TransformPosition(A9SkyCrane::WinchAt) * 0.01 - FVector(0, 0, Rope); V = Speed(); bPosed = true;
}

double AA9SkyCrane::Sway() const { const FVector T = Pose().TransformPosition(A9SkyCrane::WinchAt) * 0.01; return FVector::Dist2D(T, P); }

double AA9SkyCrane::Floor(const FVector& At, double From, AActor** Who) const
{
	FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(A9SkyFloor), true, this); if (Held.IsValid()) { Q.AddIgnoredActor(Held.Get()); } if (Driver) { Q.AddIgnoredActor(Driver); }
	if (!GetWorld()->LineTraceSingleByChannel(H, FVector(At.X, At.Y, From) * 100.0, FVector(At.X, At.Y, From - 400.0) * 100.0, ECC_Visibility, Q)) { return -1.0e4; }
	if (Who) { *Who = H.GetActor(); } return H.ImpactPoint.Z * 0.01;
}

/** Huey ile aynı tuşlar: W A S D ya da sol çubuk eğim; boşluk ve C ya da tetikler yükselme, alçalma; Q ve E ya da X ve B kuyruk. Yük sorumlusunda çubuk küçük düzeltme, tetikler vinçtir. */
AA9SkyCrane::FHands AA9SkyCrane::Read() const
{
	FHands H; const APlayerController* PC = Cast<APlayerController>(GetController()); if (!PC || !Driver) { return H; }
	auto K = [PC](const FKey& X) { return PC->IsInputKeyDown(X) ? 1.0 : 0.0; }; auto A = [PC](const FKey& X) { const double Z = PC->GetInputAnalogKeyState(X); return FMath::Abs(Z) < 0.10 ? 0.0 : Z; };
	const double Up = FMath::Clamp(K(EKeys::SpaceBar) - K(EKeys::C) - K(EKeys::LeftControl) + A(EKeys::Gamepad_RightTriggerAxis) - A(EKeys::Gamepad_LeftTriggerAxis), -1.0, 1.0);
	const double Ahead = FMath::Clamp(K(EKeys::W) + K(EKeys::Up) - K(EKeys::S) - K(EKeys::Down) + A(EKeys::Gamepad_LeftY), -1.0, 1.0), Right = FMath::Clamp(K(EKeys::D) + K(EKeys::Right) - K(EKeys::A) - K(EKeys::Left) + A(EKeys::Gamepad_LeftX), -1.0, 1.0), Left = K(EKeys::Q) + K(EKeys::Gamepad_FaceButton_Left) - K(EKeys::E) - K(EKeys::Gamepad_FaceButton_Right);
	if (Place == 0) { H.Lift = Up; H.Fore = Ahead; H.Side = -Right; H.Turn = S.Skids > 0 ? 0.0 : Left; H.Winch = K(EKeys::R) + K(EKeys::Gamepad_RightShoulder) - K(EKeys::F) - K(EKeys::Gamepad_LeftShoulder); }
	else { H.Fore = -Ahead * (Ahead > 0.0 ? 0.24 : 0.04); H.Side = Right * 0.18; H.Turn = Left * 0.35; H.Winch = FMath::Clamp(Up + K(EKeys::R) - K(EKeys::F), -1.0, 1.0); }      // geriye bakar: ileri itmek kuyruğa doğrudur; asılı kalmayı pilot sağlar
	return H;
}

void AA9SkyCrane::Pilot(FHands& H) const
{
	const FVector D = Goal - Where(); const double Far = D.Size2D(), Cy = FMath::Cos(S.Yaw), Sy = FMath::Sin(S.Yaw), Dx = D.X, Dy = -D.Y; const double Brake = FMath::Min3(GoalFast, FMath::Sqrt(2.0 * 0.55 * Far), 0.28 * Far), K = Far > 0.05 ? Brake / Far : 0.0;
	const double Fwd = (Dx * Cy + Dy * Sy) * K, Lft = (-Dx * Sy + Dy * Cy) * K; H.Fore = FMath::Clamp(Fwd / (Fwd > 0 ? 50.0 : 7.0), -1.0, 1.0); H.Side = FMath::Clamp(Lft / 9.0, -1.0, 1.0); H.Lift = FMath::Clamp(D.Z * 0.16, -0.75, 0.75);
	const double WantYaw = Far > 40.0 ? FMath::Atan2(Dy, Dx) : GoalYaw > -900.0 ? -FMath::DegreesToRadians(GoalYaw) : S.Yaw; H.Turn = FMath::Clamp(FMath::FindDeltaAngleRadians(S.Yaw, WantYaw) * 1.6, -0.6, 0.6); if (Far > 40.0) { H.Side *= 0.2; }
}

void AA9SkyCrane::Move(double Dt, const FHands& H)
{
	A9Sky64::FInput In; In.Lift = H.Lift; In.Fore = H.Fore; In.Side = H.Side; In.Turn = H.Turn; In.Assist = 1.0;
	const FVector Me = Where(); const double From = S.Z + 2.0; In.Ground = Floor(Me, From); const double Cy = FMath::Cos(S.Yaw), Sy = FMath::Sin(S.Yaw);
	for (int32 i = 0; i < 3; ++i) { const double Bx = A9Sky64::WheelX[i], By = A9Sky64::WheelY[i]; In.Low[i] = Floor(FVector(S.X + Cy * Bx - Sy * By, -(S.Y + Sy * Bx + Cy * By), 0.0), From); }
	if (const AA9Sky* Sky = AA9Sky::Get(GetWorld())) { const FVector2D Wd = Sky->WindTo(); In.WindX = Wd.X; In.WindY = -Wd.Y; }
	// Vinç
	CableV = FMath::FInterpTo(CableV, -H.Winch * A9SkyCrane::Reel * (Held.IsValid() ? 0.7 : 1.0), Dt, 3.5); if (ReelTo > 0.0) { CableV = FMath::Clamp((ReelTo - Cable) * 1.2, -A9SkyCrane::Reel, A9SkyCrane::Reel); if (FMath::Abs(ReelTo - Cable) < 0.02) { ReelTo = -1.0; } }
	const double Old = Cable; Cable = FMath::Clamp(Cable + CableV * Dt, A9SkyCrane::RopeMin, A9SkyCrane::RopeMax); if (Cable == Old) { CableV = 0.0; } Drum += (Cable - Old) / 0.16;
	AA9Cargo* L = Held.Get(); const double Mass = A9SkyCrane::BlockKg + (L ? L->Kg : 0.0), Below = L ? L->Ring * 0.01 + A9SkyCrane::HookDrop : A9SkyCrane::HookDrop + 0.05, Wide = L ? L->WindM2 : 0.4;
	double Under = -1.0e4; AActor* On = nullptr; const FQuat Turned(FVector::ZAxisVector, FMath::DegreesToRadians(LoadYaw));
	for (int32 i = 0; i < (L ? 5 : 1); ++i)
	{
		const FVector Off = i == 0 || !L ? FVector::ZeroVector : Turned.RotateVector(FVector((i < 3 ? 1.0 : -1.0) * L->Half.X, (i % 2 ? 1.0 : -1.0) * L->Half.Y, 0.0) * 0.0095); AActor* Who = nullptr; const double Z = Floor(P + Off, P.Z - Below + 1.2, &Who); if (Z > Under) { Under = Z; On = Who; }
	}
	const int32 N = FMath::Clamp(FMath::CeilToInt32(Dt * 240.0), 1, 24); const double h = Dt / N; FVector Pull = FVector::ZeroVector; double Seen = 0.0; bRested = false;
	const FVector Wind(In.WindX, -In.WindY, 0.0);
	for (int32 i = 0; i < N; ++i)
	{
		const FTransform T = Pose(); const FVector Arm = T.TransformVectorNoScale(A9SkyCrane::WinchAt) * 0.01, Top = T.GetLocation() * 0.01 + Arm, D = P - Top, E = D.GetSafeNormal(); const double Far = D.Size(), Out = FVector::DotProduct(V - Speed(), E) - CableV;
		const double F = Far > Cable ? FMath::Max(0.0, A9SkyCrane::RopeK * (Far - Cable) + A9SkyCrane::RopeC * Out) : 0.0; const FVector Air = V - Wind, Drag = Air * (-0.5 * 1.18 * Wide * Air.Size());
		FVector A = (E * -F + Drag) / Mass - FVector(0, 0, 9.81); const double Deep = Under + Below - P.Z;
		if (Deep > 0.0) { const double Up = FMath::Clamp(Deep * 9.0e5 - V.Z * 5.0e4 * FMath::Min(1.0, Mass / 2000.0), 0.0, Mass * 9.81 * 12.0); A.Z += Up / Mass; const FVector2D Flat(V.X, V.Y); const double Sp = Flat.Size(); if (Sp > 1e-4) { const double Mu = FMath::Min(0.55 * Up / Mass, Sp / h); A.X -= Flat.X / Sp * Mu; A.Y -= Flat.Y / Sp * Mu; } if (L && V.Z < -0.15) { L->Knock = FMath::Max(L->Knock, -V.Z); if (Flick <= 0.f) { Flick = 0.5f; Say(TEXT("Oturdu"), FMath::Clamp(static_cast<float>(-V.Z) * 1.2f, 0.25f, 1.f), 1.f, FVector(P.X, P.Y, Under) * 100.0); } } bRested = true; }
		V += A * h; P += V * h; Pull = E * F; Seen += F / N; In.Px = Pull.X; In.Py = -Pull.Y; In.Pz = Pull.Z; A9Sky64::Step(S, In, h);
	}
	Tension = FMath::FInterpTo(Tension, Seen, Dt, 8.0);
	// Yükün dönüşü: hava ve halat onu gövdenin yönüne yavaşça getirir.
	if (L) { const double Err = FMath::FindDeltaAngleDegrees(LoadYaw, -FMath::RadiansToDegrees(S.Yaw)); LoadYawV += (Err * (0.05 + 0.0015 * Speed().SizeSquared2D()) - LoadYawV * 0.55) * Dt; if (bRested) { LoadYawV = 0.0; } LoadYaw += LoadYawV * Dt; L->Bed = nullptr; }
	// Gövde bir şeye değerse geçmez.
	const FTransform T = Pose(); const FVector To = T.TransformPositionNoScale(-Skin->GetRelativeLocation()); FHitResult Hit; const FVector Start = GetActorLocation(); SetActorLocationAndRotation(To, T.GetRotation(), true, &Hit);
	if (Hit.bBlockingHit && !Hit.bStartPenetrating) { const FVector N_ = Hit.ImpactNormal, Vel = Speed(); const double Into = -FVector::DotProduct(Vel, N_); if (Into > 0.0) { const FVector New = Vel + N_ * Into * 1.2; S.U = New.X; S.V = -New.Y; S.W = New.Z; if (Into > 0.8 && Flick <= 0.f) { Flick = 0.5f; Say(TEXT("Oturdu"), 1.f, 1.2f, Hit.ImpactPoint); UE_LOG(LogA9SkyCrane, Display, TEXT("[A9] GOKLIFT govde carpti: %s %.1f m/s"), *GetNameSafe(Hit.GetActor()), Into); } } const FVector Back = (GetActorLocation() - To) * 0.01; S.X += Back.X; S.Y -= Back.Y; S.Z += Back.Z; }
	Was = GetActorLocation();
}

void AA9SkyCrane::Show(float Dt)
{
	auto C = [this](const TCHAR* N) { return Part.FindRef(N).Get(); }; const FTransform T = Skin->GetComponentTransform(); const FVector Top = T.TransformPosition(A9SkyCrane::WinchAt), Blk = P * 100.0, Rod = (Top - Blk).GetSafeNormal();
	Fan = FMath::Fmod(Fan - 185.0 * 6.0 * S.Rotor * Dt, 360.0); Tail = FMath::Fmod(Tail + 850.0 * 6.0 * S.Rotor * Dt, 360.0);
	const double Tilt = -4.5 * S.CycP, Lean = 4.5 * S.CycR; const FQuat Disc = FRotator(Tilt, 0.0, Lean).Quaternion();
	if (UStaticMeshComponent* K = C(TEXT("Rotor"))) { K->SetRelativeRotation(Disc * FQuat(FVector::ZAxisVector, FMath::DegreesToRadians(Fan))); } if (UStaticMeshComponent* K = C(TEXT("Tabla_Doner"))) { K->SetRelativeRotation(Disc * FQuat(FVector::ZAxisVector, FMath::DegreesToRadians(Fan))); } if (UStaticMeshComponent* K = C(TEXT("Tabla_Duran"))) { K->SetRelativeRotation(Disc); }
	const double Cone = FMath::Lerp(-3.2, 3.4 * FMath::Clamp(S.Thrust / 1.4e5, 0.0, 1.4) + 0.6, FMath::Square(S.Rotor)); for (int32 i = 0; i < 6; ++i) { if (UStaticMeshComponent* K = C(*FString::Printf(TEXT("Pala%d"), i))) { K->SetRelativeRotation(FRotator(Cone, 60.0 * i, 0.0)); } }      // durunca palalar sarkar, taşırken koni olur
	if (UStaticMeshComponent* K = C(TEXT("Kuyruk"))) { K->SetRelativeRotation(FQuat(FVector::YAxisVector, FMath::DegreesToRadians(Tail))); }
	if (S.Skids > 0) { WheelsAt += FVector::DotProduct(Speed(), GetActorForwardVector()) * Dt; } for (int32 i = 0; i < 3; ++i) { if (UStaticMeshComponent* K = C(*FString::Printf(TEXT("Teker%d"), i))) { K->SetRelativeRotation(FRotator(0, i == 1 ? 180 : 0, 0).Quaternion() * FQuat(FVector::YAxisVector, (i == 1 ? -1.0 : 1.0) * WheelsAt / (i < 2 ? 0.56 : 0.38))); } }
	if (UStaticMeshComponent* K = C(TEXT("Tambur"))) { K->SetRelativeRotation(FQuat(FVector::YAxisVector, Drum)); }
	auto Span = [](UStaticMeshComponent* X, const FVector& A, const FVector& B) { const FVector D = A - B; X->SetWorldLocationAndRotation(A, FRotationMatrix::MakeFromZ(D.GetSafeNormal()).ToQuat()); X->SetWorldScale3D(FVector(1.0, 1.0, FMath::Max(D.Size(), 1.0) / 100.0)); };      // halat modeli 1 m, -Z'ye uzar
	if (UStaticMeshComponent* K = C(TEXT("Halat"))) { Span(K, Top, Blk); } if (UStaticMeshComponent* K = C(TEXT("Kanca_Blok"))) { K->SetWorldLocationAndRotation(Blk, FRotationMatrix::MakeFromZX(Rod, T.GetUnitAxis(EAxis::X)).ToQuat()); }
	if (AA9Cargo* L = Held.Get())
	{
		const FVector Way = bRested ? FVector::UpVector : Rod; const FQuat Q = FQuat::FindBetweenNormals(FVector::UpVector, Way) * FQuat(FVector::ZAxisVector, FMath::DegreesToRadians(LoadYaw)); const FVector Ring = Blk - Way * A9SkyCrane::HookDrop * 100.0;
		L->SetActorLocationAndRotation(Ring - Q.RotateVector(FVector(0, 0, L->Ring - L->Mid)), Q, false, nullptr, ETeleportType::TeleportPhysics); for (int32 i = 0; i < 4; ++i) { Span(Sling[i], Ring, L->GetActorTransform().TransformPosition(L->Lug[i] - FVector(0, 0, L->Mid))); }
	}
	auto Bend = [this](const TCHAR* N, const FRotator& R_) { if (UStaticMeshComponent* K = Part.FindRef(N)) { K->SetRelativeRotation(R_); } };
	for (const TCHAR* K : { TEXT("Cubuk_L"), TEXT("Cubuk_R") }) { Bend(K, FRotator(S.CycP * 9.0, 0.0, S.CycR * 9.0)); } for (const TCHAR* K : { TEXT("Kolektif_L"), TEXT("Kolektif_R") }) { Bend(K, FRotator(4.0 + 22.0 * S.Coll, 0.0, 0.0)); } for (const TCHAR* K : { TEXT("Pedal1_L"), TEXT("Pedal1_R") }) { Bend(K, FRotator(12.0 * S.Ped, 0, 0)); } for (const TCHAR* K : { TEXT("Pedal2_L"), TEXT("Pedal2_R") }) { Bend(K, FRotator(-12.0 * S.Ped, 0, 0)); }
	if (Place == 1) { Bend(TEXT("Cubuk_A"), FRotator(Last.Fore * -30.0, 0.0, Last.Side * -36.0)); } Bend(TEXT("Kol_Vinc"), FRotator(16.0 * FMath::Clamp(-CableV / A9SkyCrane::Reel, -1.0, 1.0), 0, 0)); const double Run = S.bRun ? -38.0 : 0.0; Bend(TEXT("Kol_Motor1"), FRotator(Run, 0, 0)); Bend(TEXT("Kol_Motor2"), FRotator(Run, 0, 0));
}

/** İbre: yazılı değere göre açı; gerçek göstergede olduğu gibi biraz geç gelir ve titrer. */
void AA9SkyCrane::Dials(float Dt)
{
	const double Kn = FMath::Max(FVector::DotProduct(Speed(), GetActorForwardVector()), 0.0) * 1.94384, Ft = S.Z * 3.28084, Fpm = S.W * 196.85, Lbs = Tension / 9.81 * 2.20462, Tq = 100.0 * S.Torque * 1.25, Load01 = FMath::Clamp(S.Engine / 5.9e6, 0.0, 1.0), On = S.bRun ? 1.0 : 0.0; const AA9Sky* Sky = AA9Sky::Get(GetWorld()); const double Hr = Sky ? Sky->Hour : 9.0;
	auto Set = [&](const FString& N, double Deg, float Rate) { UStaticMeshComponent* K = Part.FindRef(*N); const FVector* Up = Face.Find(*N); if (!K || !Up) { return; } float& A = Now.FindOrAdd(*N); A = FMath::FInterpTo(A, static_cast<float>(Deg), Dt, Rate); K->SetRelativeRotation(FQuat(Up->GetSafeNormal(), FMath::DegreesToRadians(A + 0.25 * S.Shake * FMath::Sin(GetWorld()->GetTimeSeconds() * 61.0 + N.Len())))); };
	auto Arc = [](double V01) { return -135.0 + 270.0 * FMath::Clamp(V01, 0.0, 1.0); };
	for (const TCHAR* Z : { TEXT("_R"), TEXT("_L") })
	{
		Set(FString(TEXT("Ibre_Hiz")) + Z, 330.0 * FMath::Min(Kn / 120.0, 1.03), 3.f); Set(FString(TEXT("Ibre_Irtifa")) + Z, Ft * 0.36, 12.f); Set(FString(TEXT("Ibre_IrtBin")) + Z, Ft * 0.036, 12.f); Set(FString(TEXT("Ibre_Dikey")) + Z, -90.0 + 160.0 * FMath::Clamp(Fpm / 2000.0, -1.0, 1.0), 2.2f);
		Set(FString(TEXT("Ibre_Rotor")) + Z, Arc(S.Rotor * 100.0 / 120.0), 6.f); Set(FString(TEXT("Ibre_Dev1")) + Z, Arc(S.Rotor * 100.4 * On / 120.0), 2.f); Set(FString(TEXT("Ibre_Dev2")) + Z, Arc(S.Rotor * 99.5 * On / 120.0), 1.8f);
		Set(FString(TEXT("Ibre_Saat")) + Z, FMath::Fmod(Hr, 12.0) * 30.0, 60.f); Set(FString(TEXT("Ibre_Dakika")) + Z, FMath::Frac(Hr) * 360.0, 60.f); Set(FString(TEXT("Ibre_Yuk")) + Z, -150.0 + 300.0 * FMath::Clamp(Lbs / 24000.0, 0.0, 1.0), 5.f); Set(FString(TEXT("Ibre_Halat")) + Z, Cable * 3.28084 * 3.6, 20.f);
	}
	Set(TEXT("Ibre_Yuk_A"), -150.0 + 300.0 * FMath::Clamp(Lbs / 24000.0, 0.0, 1.0), 5.f); Set(TEXT("Ibre_Halat_A"), Cable * 3.28084 * 3.6, 20.f);
	for (int32 i = 1; i < 3; ++i)
	{
		const FString Q = FString::FromInt(i); const double Off = i == 1 ? 1.0 : 0.985; Set(TEXT("Ibre_Tork") + Q, Arc(Tq * Off / 120.0), 4.f); Set(TEXT("Ibre_Isi") + Q, Arc((0.08 + On * (0.30 + 0.34 * Load01) * Off)), 0.8f); Set(TEXT("Ibre_Gaz") + Q, Arc(On * (0.56 + 0.40 * FMath::Sqrt(Load01)) * Off * 100.0 / 120.0), 1.2f);
		Set(TEXT("Ibre_YagB") + Q, Arc(On * (0.42 + 0.10 * Load01) * Off), 1.5f); Set(TEXT("Ibre_YagI") + Q, Arc(0.38 + On * 0.22 * Off), 0.05f); Set(TEXT("Ibre_Hid") + Q, Arc(0.75 * FMath::Clamp(S.Rotor * 1.6, 0.0, 1.0) * Off), 2.f);
	}
	// Yapay ufuk: yatışla döner, yunuslamayla kayar (10 derece = yarıçapın 0,168'i). Pusula kartı yönün tersine döner; X doğu, Y güneydir. Sapma (Florida'da 1969'da 1 dereceden az) alınmadı.
	for (const TCHAR* Z : { TEXT("_R"), TEXT("_L") })
	{
		const FString U = FString(TEXT("Ufuk")) + Z; if (UStaticMeshComponent* K = Part.FindRef(*U)) { const FVector N_ = Face.FindRef(*U).GetSafeNormal(), Yuk = (FVector::ZAxisVector - N_ * N_.Z).GetSafeNormal(); if (!CardAt.Contains(*U)) { CardAt.Add(*U, K->GetRelativeLocation()); } K->SetRelativeLocationAndRotation(CardAt[*U] - Yuk * FMath::Clamp(FMath::RadiansToDegrees(S.Pitch) * 0.104, -1.05, 1.05), FQuat(N_, static_cast<float>(-S.Roll))); }
		const FString C_ = FString(TEXT("Pusula")) + Z; if (UStaticMeshComponent* K = Part.FindRef(*C_)) { K->SetRelativeRotation(FQuat(Face.FindRef(*C_).GetSafeNormal(), FMath::DegreesToRadians(-(90.0 + GetActorRotation().Yaw)))); }
	}
	Set(TEXT("Ibre_Yakit"), Arc(S.Fuel * 2.20462 / 8000.0), 1.f);
}

void AA9SkyCrane::Tick(float Dt)
{
	APawn::Tick(Dt); if (!bReady || !Part.Num() || Dt <= 0.f) { return; } Dt = FMath::Min(Dt, 0.1f);
	if (FVector::Dist(Was, GetActorLocation()) > 50.0) { const FVector At = Skin->GetComponentLocation() * 0.01; S.X = At.X; S.Y = -At.Y; S.Z = At.Z; S.U = S.V = S.W = 0.0; S.Yaw = -FMath::DegreesToRadians(GetActorRotation().Yaw); bPosed = false; }      // başka biri yerini değiştirdi (kayıt)
	if (!bPosed) { bPosed = true; P = Pose().TransformPosition(A9SkyCrane::WinchAt) * 0.01 - FVector(0, 0, Cable); V = FVector::ZeroVector; }
	if (Since >= 0.f) { Since += Dt; } Flick = FMath::Max(0.f, Flick - Dt); SeenV.store(S.Skids > 1 ? Speed().Size() : 9.0);
	FHands H = Read(); if (bAuto) { const double W = H.Winch; Pilot(H); if (FVector::Dist2D(Goal, Where()) < 5.0 && (S.bHoldXY || Speed().Size2D() < 1.2)) { H.Fore = H.Side = 0.0; if (S.bHoldXY) { S.HoldX = FMath::FInterpConstantTo(S.HoldX, Goal.X, static_cast<double>(Dt), 0.45); S.HoldY = FMath::FInterpConstantTo(S.HoldY, -Goal.Y, static_cast<double>(Dt), 0.45); } } if (Place == 1 || Driver == nullptr) { H.Winch = W; } } Last = H;
	const bool bSleep = !Driver && !bAuto && S.Skids > 2 && S.Rotor < 0.02 && !Held.IsValid(); if (!bSleep) { Move(Dt, H); } Show(Dt); Dials(Dt);
	if (Driver)
	{
		if (!Stick.IsNearlyZero()) { LookYaw = FMath::Clamp(LookYaw + static_cast<float>(Stick.X) * 120.f * Dt, -150.f, 150.f); LookPitch = FMath::Clamp(LookPitch + static_cast<float>(Stick.Y) * 80.f * Dt, -86.f, 60.f); Stick = FVector2D::ZeroVector; Idle = 0.f; } else { Idle += Dt; }
		// Arka koltuk: yük sorumlusu yana eğilir, kolun yanından aşağı bakar; göz kendi haline bırakılınca yükü izler.
		if (Place == 1 && Idle > 1.6f) { const FVector To = Skin->GetComponentTransform().InverseTransformPositionNoScale(P * 100.0) - FMath::Lerp(FVector(502, -27, 222), FVector(434, -27, 196), static_cast<double>(LeanNow)); const float Down = static_cast<float>(FMath::RadiansToDegrees(FMath::Atan2(To.Z, FMath::Max(-To.X, 60.0)))), Yana = static_cast<float>(FMath::RadiansToDegrees(FMath::Atan2(-To.Y, FMath::Max(-To.X, 60.0)))); LookPitch = FMath::FInterpTo(LookPitch, FMath::Clamp(Down - 4.f, -84.f, -20.f), Dt, 1.3f); LookYaw = FMath::FInterpTo(LookYaw, FMath::Clamp(Yana, -30.f, 30.f), Dt, 1.3f); }
		if (Place == 1)      // aşağı bakınca başını arka camın çıkıntısına uzatır: arka duvar x 462'dedir, alt kenarı koniyi örtüyordu (sahip, 28 Aralık 19:19). Yük, halat ve halka birlikte görünür
		{
			LeanNow = FMath::FInterpTo(LeanNow, 1.f - FMath::SmoothStep(-46.f, -26.f, LookPitch), Dt, 3.2f); const double LeanBy = LeanNow;
			Eye->SetRelativeLocation(Skin->GetRelativeLocation() + FMath::Lerp(FVector(502, -27, 222), FVector(434, -27, 196), LeanBy) + FVector(0, 0, 10.0 * FMath::Sin(UE_DOUBLE_PI * LeanBy))); Eye->SetFieldOfView(FMath::Lerp(90.f, 68.f, LeanNow));
		}
		else if (LeanNow > 0.f) { LeanNow = 0.f; Eye->SetFieldOfView(90.f); }
		const float J = static_cast<float>(S.Shake) * 0.05f, T = GetWorld()->GetTimeSeconds(); Eye->SetRelativeRotation(FRotator(LookPitch + J * FMath::Sin(T * 116.f), LookYaw + (Place ? 180.f : 0.f), J * FMath::Sin(T * 87.f))); if (UA9Ears* E = UA9Ears::Get(this)) { E->Shell = OpenCab(); }
	}
	Sound(Dt);
	if (UA9Haptics* Hap = Driver ? UA9Haptics::Get(this) : nullptr)      // palin geçişi: 185 devir/dk x 6 pal = 18,5 Hz; geçiş hızındaki titreme ve ip yükü benzetimden gelir
	{
		A9Haptic::FTelemetry T; const float Lift = FMath::Clamp(static_cast<float>(S.Thrust / 1.35e5), 0.f, 1.5f); T.Blade = static_cast<float>(S.Rotor) * 18.5f; T.Strain = FMath::Clamp(0.45f * static_cast<float>(S.Shake) + 0.35f * Lift + static_cast<float>(RopeTons()) / 9.f * 0.3f, 0.f, 1.2f);
		T.Torque = Lift / 1.5f; T.Speed = static_cast<float>(Speed().Size()); const float Tug = static_cast<float>(FMath::Abs(RopeTons() - FeltRope)) / Dt; FeltRope = RopeTons(); T.Jolt = Tug / 30.f; T.bGround = true; Hap->Feed(A9Haptic::Helicopter, T);
	}
	if ((Gust -= Dt) <= 0.f && S.Rotor > 0.5) { Gust = 1.2f; AA9Birds::Scare(this, GetActorLocation(), 14000.f); }
	if ((TellIn -= Dt) <= 0.f && S.Rotor > 0.3) { TellIn = 10.f; UE_LOG(LogA9SkyCrane, Display, TEXT("[A9] %s"), *Report()); }
}

void AA9SkyCrane::Enter(AA9Walker* Who)
{
	if (!Who || !bReady || Driver) { return; }
	const bool bAir = S.Skids < 2; Super::Enter(Who); if (!Driver) { return; } Since = 1.2f; Place = 0; if (!bAir && !S.bRun) { S.bRun = true; Say(TEXT("Mars"), 1.f, 1.f, GetActorLocation()); }
}

void AA9SkyCrane::Chair(int32 To)
{
	if (To == Place) { return; } Place = To & 1; const FVector At = Place ? FVector(502, -27, 222) : FVector(593, 50, 220); Eye->SetRelativeLocation(Skin->GetRelativeLocation() + At); LookYaw = 0.f; LookPitch = Place ? -50.f : -6.f; Idle = 9.f;
	if (const APlayerController* PC = Cast<APlayerController>(GetController()); PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); } UE_LOG(LogA9SkyCrane, Display, TEXT("[A9] GOKLIFT koltuk %s"), Place ? TEXT("yuk sorumlusu") : TEXT("pilot"));
}

AA9Walker* AA9SkyCrane::HandOver()
{
	APlayerController* PC = Cast<APlayerController>(GetController()); AA9Walker* W = Driver; if (!PC || !W) { return nullptr; }
	Driver = nullptr; Place = 0; W->DetachFromActor(FDetachmentTransformRules::KeepWorldTransform); W->SetActorHiddenInGame(false); W->SetActorEnableCollision(true); if (UA9Ears* E = UA9Ears::Get(this)) { E->Shell = 1.f; }
	PC->Possess(W); UE_LOG(LogA9SkyCrane, Display, TEXT("[A9] GOKLIFT oyuncu ayrildi, ucus suruyor")); return W;
}

bool AA9SkyCrane::Hold(AA9Cargo* L, double Rope)
{
	if (!L || Held.IsValid()) { return false; }
	Held = L; L->DetachFromActor(FDetachmentTransformRules::KeepWorldTransform); L->SetActorEnableCollision(false); Cable = Rope > 0.0 ? Rope : Cable; LoadYaw = Rope > 0.0 ? GetActorRotation().Yaw : L->GetActorRotation().Yaw; LoadYawV = 0.0; if (Rope > 0.0) { P = Pose().TransformPosition(A9SkyCrane::WinchAt) * 0.01 - FVector(0, 0, Cable); V = Speed(); } for (UStaticMeshComponent* C : Sling) { C->SetVisibility(true); }
	S.HoldZ = S.Z; UE_LOG(LogA9SkyCrane, Display, TEXT("[A9] GOKLIFT yuk kancada: %.0f kg"), L->Kg); return true;
}

bool AA9SkyCrane::Drop()
{
	AA9Cargo* L = Held.Get(); if (!L) { return false; } if (!bRested || Tension > 5000.0) { Say(TEXT("Tik"), 0.6f, 0.8f, GetActorLocation()); return false; }      // yük havadayken ya da halat gerginken kanca açılmaz
	Held.Reset(); L->SetActorEnableCollision(true); for (UStaticMeshComponent* C : Sling) { C->SetVisibility(false); } Say(TEXT("Kanca"), 0.9f, 1.f, P * 100.0); UE_LOG(LogA9SkyCrane, Display, TEXT("[A9] GOKLIFT yuk birakildi, en sert degis %.2f m/s"), L->Knock); return true;
}

void AA9SkyCrane::OnClutch(const FInputActionValue& Value)
{
	if (!Value.Get<bool>()) { return; } if (Held.IsValid()) { Drop(); return; }
	for (TActorIterator<AA9Cargo> It(GetWorld()); It; ++It) { const FVector Ring = It->GetActorTransform().TransformPosition(FVector(0, 0, It->Ring - It->Mid)) * 0.01, Hook = P - FVector(0, 0, A9SkyCrane::HookDrop); if (FVector::Dist2D(Ring, Hook) < 0.9 && FMath::Abs(Ring.Z - Hook.Z) < 1.2) { Hold(*It, 0.0); return; } }
}

bool AA9SkyCrane::Grab() { return S.Skids < 3 || Speed().Size() > 0.5; }      // havadayken E kuyruktur, kapı değil

void AA9SkyCrane::Say(const TCHAR* Name, float Volume, float Pitch, const FVector& World) const { USoundWave* W = A9SkyCrane::Wave(FString::Printf(TEXT("%s_%d"), Name, FMath::RandRange(1, 3))); if (!W) { W = A9SkyCrane::Wave(Name); } if (UA9Ears* E = UA9Ears::Get(this); E && W) { E->Strike(W, World, Volume, Pitch, 0.4f); } }

UAudioComponent* AA9SkyCrane::Keep(const TCHAR* Name, const FVector& At, float Near, float Far)
{
	if (TObjectPtr<UAudioComponent>* C = Loops.Find(Name)) { return *C; }
	USoundWave* W = A9SkyCrane::Wave(Name); if (!W) { UE_LOG(LogA9SkyCrane, Warning, TEXT("[A9] EKSIK SES SW_VH_%s"), Name); Loops.Add(Name, nullptr); return nullptr; }
	W->bLooping = true; UAudioComponent* C = NewObject<UAudioComponent>(this); C->SetSound(W); C->SetupAttachment(Skin); C->SetRelativeLocation(At); C->bAllowSpatialization = true; C->bOverrideAttenuation = true; FSoundAttenuationSettings& Q = C->AttenuationOverrides; Q.AttenuationShapeExtents = FVector(Near); Q.FalloffDistance = Far; Q.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound; Q.dBAttenuationAtMax = -48.f; Q.bAttenuateWithLPF = true; Q.LPFRadiusMin = Near * 2.f; Q.LPFRadiusMax = Far; Q.LPFFrequencyAtMin = 20000.f; Q.LPFFrequencyAtMax = 420.f;
	C->bAutoDestroy = false; C->RegisterComponent(); C->SetVolumeMultiplier(0.001f); C->Play(); Loops.Add(Name, C); return C;
}

/** Uzaktan yalnız palaların alçak vuruşu gelir, yaklaştıkça türbin ve dişli eklenir; kabinde şanzımanın inlemesi baskındır. */
void AA9SkyCrane::Sound(float Dt)
{
	const float Rot = static_cast<float>(S.Rotor), Lift = FMath::Clamp(static_cast<float>(S.Thrust / 1.35e5), 0.f, 1.5f), Work_ = static_cast<float>(FMath::Clamp(S.Engine / 5.9e6, 0.0, 1.0)); const bool bIn = Driver != nullptr;
	if (Rot < 0.02f && !S.bRun) { for (auto& It : Loops) { if (It.Value) { It.Value->SetVolumeMultiplier(0.001f); } } return; }
	auto Set = [](UAudioComponent* C, float Vol, float Pit) { if (C) { C->SetVolumeMultiplier(FMath::Max(Vol, 0.001f)); C->SetPitchMultiplier(FMath::Clamp(Pit, 0.25f, 2.f)); } };
	Set(Keep(TEXT("Pala"), FVector(0, 0, 560), 1500.f, 160000.f), Rot * Rot * (0.45f + 0.40f * Lift + 0.5f * static_cast<float>(S.Ring)) * (bIn ? 0.62f : 1.f), Rot);
	Set(Keep(TEXT("Turbin"), FVector(60, 0, 430), 700.f, 45000.f), (0.12f + 0.42f * Work_) * (S.bRun ? 1.f : Rot) * (bIn ? 0.45f : 1.f), 0.62f + 0.38f * Rot + 0.06f * Work_);
	Set(Keep(TEXT("Disli"), FVector(0, 0, 400), 500.f, 14000.f), Rot * (0.16f + 0.22f * Work_) * (bIn ? 1.f : 0.6f), Rot);
	Set(Keep(TEXT("Kuyruk"), FVector(-1310, 0, 531), 600.f, 40000.f), Rot * Rot * 0.35f * (bIn ? 0.3f : 1.f), Rot);
	Set(Keep(TEXT("Vinc"), FVector(0, 0, 260), 300.f, 6000.f), 0.5f * FMath::Clamp(static_cast<float>(FMath::Abs(CableV) / A9SkyCrane::Reel), 0.f, 1.f), CableV < 0.0 ? 0.92f : 1.06f);
}

FString AA9SkyCrane::Report() const { return FString::Printf(TEXT("GOKLIFT yer %.1f %.1f %.1f hiz %.1f dikey %.1f yon %.0f egim %.1f yatis %.1f devir %.2f guc %.0f kW teker %d | halat %.1f gerilim %.2f t salinim %.2f yuk %d dayali %d koltuk %d oto %d halka %.2f%s"), S.X, -S.Y, S.Z, Speed().Size2D(), S.W, -FMath::RadiansToDegrees(S.Yaw), FMath::RadiansToDegrees(S.Pitch), FMath::RadiansToDegrees(S.Roll), S.Rotor, S.Power * 0.001, S.Skids, Cable, RopeTons(), Sway(), Held.IsValid() ? 1 : 0, bRested ? 1 : 0, Place, bAuto ? 1 : 0, S.Ring, S.bBroken ? TEXT(" KIRIK") : TEXT("")); }

static FAutoConsoleCommandWithWorldAndArgs GSkyCrane(TEXT("a9.Goklift"), TEXT("Helikopter: a9.Goklift kur x y z yon | bin | git x y z hiz [yon] | serbest | koltuk 0|1 | vinc m | yuk halat | birak | durum"), FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
{
	if (!W) { return; } const FString C = A.Num() ? A[0] : TEXT("durum"); auto N = [&A](int32 i, double D = 0.0) { return A.IsValidIndex(i) ? FCString::Atod(*A[i]) : D; };
	AA9SkyCrane* H = nullptr; for (TActorIterator<AA9SkyCrane> It(W); It; ++It) { H = *It; break; }
	if (C == TEXT("kur")) { if (!H) { FActorSpawnParameters Q; Q.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn; H = W->SpawnActor<AA9SkyCrane>(FVector(N(1), N(2), N(3)) * 100.0, FRotator(0, N(4), 0), Q); } if (H) { H->Launch(FVector(N(1), N(2), N(3)), N(4), 0.0, N(5, 8.0)); } }
	if (!H) { UE_LOG(LogA9SkyCrane, Warning, TEXT("[A9] GOKLIFT yok")); return; } APlayerController* PC = W->GetFirstPlayerController();
	if (C == TEXT("bin")) { if (AA9Walker* K = PC ? Cast<AA9Walker>(PC->GetPawn()) : nullptr) { K->SetActorLocation(H->GetActorLocation() + FVector(0, 0, 300), false, nullptr, ETeleportType::TeleportPhysics); H->Enter(K); } }
	else if (C == TEXT("git")) { H->Fly(FVector(N(1), N(2), N(3)), N(4, 20.0), N(5, -999.0)); } else if (C == TEXT("serbest")) { H->Free(); } else if (C == TEXT("koltuk")) { H->Chair(static_cast<int32>(N(1))); } else if (C == TEXT("vinc")) { H->Reel(N(1)); } else if (C == TEXT("birak")) { H->Drop(); }
	else if (C == TEXT("yuk")) { AA9Cargo* L = nullptr; for (TActorIterator<AA9Cargo> It(W); It; ++It) { if (It->Kind == 1) { L = *It; break; } } if (!L) { L = W->SpawnActorDeferred<AA9Cargo>(AA9Cargo::StaticClass(), FTransform(H->GetActorLocation() - FVector(0, 0, 2000))); L->Cone(); L->FinishSpawning(FTransform(H->GetActorLocation() - FVector(0, 0, 2000))); } H->Hold(L, N(1, 12.0)); }
	UE_LOG(LogA9SkyCrane, Display, TEXT("[A9] %s"), *H->Report());
}));
