// A9ExpeditionTypewriter.cpp : Thomas'ın odasındaki ayaklı daktilo (sahibin Batch33 teleprinteri; model Tools/a9_te_daktilo.py, malzeme a9_hv_kur.py "Daktilo").
// Klavyede basılan harfin tuşu iner, kolu kalkar, harf kâğıda vurulur. Silgi yoktur: geri gidilip üstüne yazılır, ikisi de görünür. 62. harfte zil çalar, Enter şaryoyu döndürür.
// Mürekkep yalnız basıldığı anda çizilir (2048x2560 tek kanallı halka doku, 75 satır): her karede yeniden çizim yoktur. Biten sayfa koparılıp Saved/A9Letters'a yazılır.

#include "Expedition/A9ExpeditionRooms.h"

#include "Blueprint/UserWidget.h"
#include "Camera/CameraComponent.h"
#include "CanvasItem.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Expedition/A9ExpeditionController.h"
#include "Gamepad/A9Gamepad.h"
#include "Gamepad/A9PadGuide.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/KismetRenderingLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Language/A9Language.h"
#include "Letters/A9Post.h"
#include "UI/A9LetterWidget.h"
#include "UI/A9TypeKeys.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Type, Log, All);

namespace
{
	// ---- modelin ölçüleri (/tmp/t/te.json): metre; -Y yazan kişi, +X sağ
	const FVector StrikeAt(0.0, 0.024608, 1.081018);
	constexpr double ColW = 0.00254, RowH = 0.0042333, LeftX = -0.0914, PaperW = 0.254, RingH = 0.3175, KeyPitch = 0.0242;
	constexpr int32 Cols = 72, BellCol = 62, InkW = 2048, InkH = 2560, RingRows = 75, AheadRows = 9;
	const FVector2D TypeSpot(-1.96, -0.62);                                       // odadaki yeri; yüzü odaya (+X) bakar
	constexpr double TypeYaw = 90.0;
	const TCHAR* const TypeRows[4] = { TEXT("1234567890-=\b"), TEXT("QWERTYUIOP[]\\"), TEXT("ASDFGHJKL;'\r"), TEXT("\tZXCVBNM,./\t") };      // \b geri, \r satır, \t büyük harf
	const TCHAR* const Glyphs = TEXT("!\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~\u011f\u011e\u015f\u015e\u0131\u0130\u00e7\u00c7\u00f6\u00d6\u00fc\u00dc\u00e6\u00c6\u00f8\u00d8\u00e5\u00c5\u00e9\u00c9\u2019\u201c\u201d\u2013\u00a3\u00bd\u00a7");
	struct FTypeKey { TCHAR C; double X; int32 Row; };
	struct FInk { TCHAR C; int32 Col, Row; float Force; };
	struct FTypeState
	{
		TArray<FTypeKey> Keys;
		TArray<FString> Page;                                                     // yazılan sayfa; kopunca boşalır
		TArray<TCHAR> Queue;
		TArray<FInk> Fresh;
		int32 Col = 0, Row = 0, Drawn = -1, Letters = 0, Sel = 28;
		float Feed = 0.025f, HeadX = 0.f, Hit = -1.f, Wait = 0.f, Return = 0.f, Tear = -1.f, Pose = 0.f, LookX = 0.f, LookY = 0.f, StickHold = 0.f;
		int32 Down[2] = { -1, -1 };
		float Press[2] = { 0.f, 0.f };
		bool bPad = false, bWipe = true;
	} Tw;
	enum ETypePart { TpBody, TpKeys, TpHead, TpBar, TpPaper, TpGlass, TpCount };

	void LayKeys()
	{
		if (Tw.Keys.Num()) { return; }
		const double Shift[4] = { 0.0, 0.004, 0.007, 0.003 };
		for (int32 r = 0; r < 4; ++r)
		{
			auto Wide = [](TCHAR C) { return C == TEXT('\r') ? 1.9 : C == TEXT('\t') ? 1.7 : C == TEXT('\b') ? 1.6 : 1.0; };
			double Sum = 0.0;
			for (const TCHAR* C = TypeRows[r]; *C; ++C) { Sum += Wide(*C); }
			double X = -Sum * KeyPitch * 0.5 + Shift[r];
			for (const TCHAR* C = TypeRows[r]; *C; ++C) { const double W = Wide(*C) * KeyPitch; Tw.Keys.Add({ *C, X + W * 0.5, r }); X += W; }
		}
		Tw.Keys.Add({ TEXT(' '), 0.0, 4 });
	}
	/** Harfin tuşu; bShift: üst harf. Türkçe ve Danca harfler en yakın Latin tuşuna basar, kâğıda kendileri çıkar. */
	int32 KeyOf(TCHAR C, bool& bShift)
	{
		bShift = false;
		const TCHAR* From = TEXT("\u011f\u011e\u015f\u015e\u0131\u0130\u00e7\u00c7\u00f6\u00d6\u00fc\u00dc\u00e6\u00c6\u00f8\u00d8\u00e5\u00c5\u00e9\u00c9\u2019\u201c\u201d\u2013");
		const TCHAR* To = TEXT("gGsSiIcCoOuUaAoOaAeE'\"\"-");
		if (const TCHAR* At = FCString::Strchr(From, C)) { C = To[At - From]; }
		const TCHAR* Up = TEXT("!@#$%^&*()_+{}|:\"<>?");
		const TCHAR* Dn = TEXT("1234567890-=[]\\;',./");
		if (const TCHAR* At = FCString::Strchr(Up, C)) { C = Dn[At - Up]; bShift = true; }
		else if (C >= TEXT('A') && C <= TEXT('Z')) { bShift = true; }
		else { C = FChar::ToUpper(C); }
		return Tw.Keys.IndexOfByPredicate([C](const FTypeKey& K) { return K.C == C; });
	}
	const FVector ReplyFloor(-1.90, 1.80, 0.012), ReplyBed(-0.72, -1.88, 0.0);      // kapının dibi; yatağın köşesi (yüksekliği ReplyBedUp)
	constexpr double ReplyBedUp = 0.575;
	float ReplyWait = 10.f;                                                       // dakika; deneme kısaltır
	FA9Reply ReplyNow;
	bool bReplyHere = false;
	FVector TypeUe(const FVector& P) { return FVector(P.X, -P.Y, P.Z) * 100.0; }
}

bool AA9ExpeditionController::NearTypewriter() const
{
	if (!A9Rooms::InQuarters() || bTyping || !TypePart.Num()) { return false; }
	const FVector L = InTunnelFrame(WalkAt);
	const FVector2D P = A9Rooms::ToRoom(L.X, L.Y);
	return P.X > -1.72 && P.X < -0.55 && FMath::Abs(P.Y - TypeSpot.Y) < 0.62;
}

void AA9ExpeditionController::SitToType()
{
	if (!NearTypewriter()) { return; }
	bTyping = true;
	Tw.Queue.Reset(); Tw.LookX = Tw.LookY = 0.f; Tw.Pose = 0.f;
	if (!TypeInput) { TypeInput = CreateWidget<UA9TypeKeys>(GetWorld()->GetFirstPlayerController(), UA9TypeKeys::StaticClass()); }
	if (TypeInput) { TypeInput->Typed.Reset(); TypeInput->Pressed.Reset(); TypeInput->SetVisibility(ESlateVisibility::HitTestInvisible); if (!TypeInput->IsInViewport()) { TypeInput->AddToViewport(1); } }
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MD_Tik"), 0.8f, 0.6f);
	if (!TypeHum) { TypeHum = AddLoop(TEXT("/Game/Aether9/Expedition/Audio/SW_TE_Motor")); }
	UE_LOG(LogA9Type, Display, TEXT("[A9] DAKTILO basina gecildi: satir %d, sutun %d"), Tw.Row, Tw.Col);
}

void AA9ExpeditionController::StandFromType()
{
	if (!bTyping) { return; }
	bTyping = false;
	Tw.Queue.Reset();
	if (TypeInput) { TypeInput->RemoveFromParent(); TypeInput = nullptr; }
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { PC->SetInputMode(FInputModeGameOnly()); }
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_MD_Tik"), 0.8f, 0.5f);
}

/** Yeni mürekkebi halka dokuya basar; ilerideki satırları temizler. */
void AA9ExpeditionController::InkPaper()
{
	if (!TypeInk)
	{
		TypeInk = UKismetRenderingLibrary::CreateRenderTarget2D(this, InkW, InkH, RTF_R8, FLinearColor::Black, false);
		if (TypeInk) { TypeInk->AddressX = TA_Clamp; TypeInk->AddressY = TA_Wrap; TypeInk->Filter = TF_Bilinear; TypeInk->UpdateResource(); }
		TypeGlyph = LoadObject<UTexture2D>(nullptr, TEXT("/Game/Aether9/EarthSide/Textures/T_TE_Harf.T_TE_Harf"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!TypeGlyph) { UE_LOG(LogA9Type, Error, TEXT("[A9] EKSIK DOKU: T_TE_Harf")); }
		Tw.bWipe = true;
	}
	const int32 Ahead = Tw.Row + AheadRows;
	if (!TypeInk || !TypeGlyph || (!Tw.bWipe && !Tw.Fresh.Num() && Ahead <= Tw.Drawn)) { return; }
	UCanvas* Canvas = nullptr; FVector2D Size; FDrawToRenderTargetContext Ctx;
	UKismetRenderingLibrary::BeginDrawCanvasToRenderTarget(this, TypeInk, Canvas, Size, Ctx);
	if (Canvas)
	{
		auto Wipe = [&](double Y, double H) { FCanvasTileItem T(FVector2D(0.0, Y), FVector2D(InkW, H), FLinearColor::Black); T.BlendMode = SE_BLEND_Opaque; Canvas->DrawItem(T); };
		const double RowPx = InkH * RowH / RingH;
		if (Tw.bWipe) { Wipe(0.0, InkH); Tw.Drawn = Ahead; Tw.bWipe = false; }
		for (; Tw.Drawn < Ahead; ++Tw.Drawn)
		{
			const double Y = FMath::Fmod((Tw.Drawn + 1) * RowPx + 0.025 / RingH * InkH - RowPx * 0.80, static_cast<double>(InkH));
			Wipe(Y, RowPx + 1.0);
			if (Y + RowPx + 1.0 > InkH) { Wipe(0.0, Y + RowPx + 1.0 - InkH); }
		}
		const FString All(Glyphs);
		for (const FInk& K : Tw.Fresh)
		{
			int32 G = INDEX_NONE;
			if (!All.FindChar(K.C, G)) { continue; }
			// Hücre 64x96, taban çizgisi 66. noktada; 62 puntoluk harfin adımı 37,2 nokta = 2,54 mm.
			const double Scale = InkW * ColW / PaperW / 37.2, X = (0.5 + (LeftX + (K.Col + 0.5) * ColW) / PaperW) * InkW - 32.0 * Scale + FMath::FRandRange(-0.45, 0.45);
			double Y = FMath::Fmod((0.025 + K.Row * RowH) / RingH * InkH, static_cast<double>(InkH)) - 66.0 * Scale + FMath::FRandRange(-0.7, 0.7);
			const FVector2D U0((G % 32) / 32.0, (G / 32) / 10.0), U1 = U0 + FVector2D(1.0 / 32.0, 0.1);
			for (int32 Go = 0; Go < 2; ++Go, Y += Y < 0.0 ? InkH : -static_cast<double>(InkH))
			{
				FCanvasTileItem T(FVector2D(X, Y), TypeGlyph->GetResource(), FVector2D(64.0, 96.0) * Scale, U0, U1, FLinearColor(K.Force, K.Force, K.Force, 1.f));
				T.BlendMode = SE_BLEND_Additive;
				Canvas->DrawItem(T);
			}
		}
	}
	UKismetRenderingLibrary::EndDrawCanvasToRenderTarget(this, Ctx);
	Tw.Fresh.Reset();
}

/** Bir vuruş: harf, ara, geri ya da satır başı. */
void AA9ExpeditionController::StrikeKey(TCHAR C)
{
	const TCHAR* const Dir = TEXT("/Game/Aether9/Expedition/Audio/");
	bool bShift = false;
	const int32 Key = KeyOf(C, bShift);
	const int32 Slot = Tw.Press[0] <= Tw.Press[1] ? 0 : 1;
	if (Key >= 0) { Tw.Down[Slot] = Key; Tw.Press[Slot] = 1.f; }
	if (bShift) { Tw.Down[1 - Slot] = Tw.Keys.IndexOfByPredicate([](const FTypeKey& K) { return K.C == TEXT('\t'); }); Tw.Press[1 - Slot] = 1.f; }
	Tw.Wait = 0.066f;                                                             // saniyede 15 vuruş; kollar bundan hızlı dönmez
	if (C == TEXT('\b')) { Tw.Col = FMath::Max(0, Tw.Col - 1); PlayOne(*(FString(Dir) + TEXT("SW_TE_Bosluk")), 0.6f, 1.15f); return; }
	if (C == TEXT('\r'))
	{
		Tw.Return = 0.40f * FMath::Max(0.25f, Tw.Col / 72.f);
		Tw.Wait = Tw.Return + 0.10f; Tw.Col = 0; ++Tw.Row;
		PlayOne(*(FString(Dir) + TEXT("SW_TE_Satir")), 0.8f, FMath::FRandRange(0.98f, 1.03f));
		A9Gamepad::Kick(this, 0.35f, 0.10f, false);
		return;
	}
	if (Tw.Col >= Cols) { StrikeKey(TEXT('\r')); Tw.Queue.Insert(C, 0); return; }
	while (Tw.Page.Num() <= Tw.Row) { Tw.Page.Add(FString()); }
	FString& L = Tw.Page[Tw.Row];
	while (L.Len() <= Tw.Col) { L.AppendChar(TEXT(' ')); }
	if (C != TEXT(' '))
	{
		L[Tw.Col] = C; ++Tw.Letters;
		Tw.Hit = 0.f;
		Tw.Fresh.Add({ C, Tw.Col, Tw.Row, FMath::FRandRange(0.74f, 1.f) });
		PlayOne(*FString::Printf(TEXT("%sSW_TE_Vur_%d"), Dir, FMath::RandRange(0, 4)), FMath::FRandRange(0.62f, 0.80f), FMath::FRandRange(0.96f, 1.05f));
		A9Gamepad::Kick(this, 0.16f, 0.03f, false);
	}
	else { PlayOne(*(FString(Dir) + TEXT("SW_TE_Bosluk")), 0.75f, FMath::FRandRange(0.97f, 1.04f)); }
	if (++Tw.Col == BellCol) { PlayOne(*(FString(Dir) + TEXT("SW_TE_Zil")), 0.55f); }
}

/** Sayfayı koparır: metni kaydedilir, makineye temiz kâğıt gelir. */
void AA9ExpeditionController::TearLetter()
{
	FString Text;
	for (const FString& L : Tw.Page) { Text += L.TrimEnd() + LINE_TERMINATOR; }
	if (Text.TrimStartAndEnd().IsEmpty() || Tw.Tear >= 0.f) { return; }
	UE_LOG(LogA9Type, Display, TEXT("[A9] MEKTUP kopariliyor: %d harf, %d satir"), Tw.Letters, Tw.Page.Num());
	if (!A9Post::Send(Text)) { return; }                                          // yazılamadıysa sayfa makinede kalır, kaybolmaz
	Tw.Tear = 0.f;
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_TE_Yirt"), 0.8f);
	A9Gamepad::Kick(this, 0.5f, 0.25f);
}

void AA9ExpeditionController::TickTypewriter(float Dt)
{
	if (!A9Rooms::InQuarters())
	{
		if (bTyping) { StandFromType(); }
		TypePart.Reset();
		if (TypeHum) { TypeHum->SetVolumeMultiplier(0.001f); }
		return;
	}
	const FVector Here(TypeSpot.X, TypeSpot.Y, 0.0);
	const FRotator Face(0.0, TypeYaw, 0.0);
	if (!TypePart.Num())
	{
		LayKeys();
		for (const TCHAR* Name : { TEXT("SM_TE_Govde"), TEXT("SM_TE_Tus"), TEXT("SM_TE_Kafa"), TEXT("SM_TE_Vurucu"), TEXT("SM_TE_Kagit"), TEXT("SM_TE_Cam") })
		{
			UStaticMeshComponent* C = AddRoomPart(Name, Here, TypeYaw);
			if (!C) { UE_LOG(LogA9Type, Error, TEXT("[A9] EKSIK MODEL: %s"), Name); }
			else { C->SetCustomPrimitiveDataFloat(0, 1.f); }
			TypePart.Add(C);
		}
		bReplyHere = A9Post::Latest(ReplyNow, ReplyWait);
		ReplyPart = nullptr;
		if (bReplyHere)
		{
			ReplyPart = AddRoomPart(TEXT("SM_TE_Zarf"), ReplyNow.bRead ? ReplyBed + FVector(0.0, 0.0, ReplyBedUp) : ReplyFloor, ReplyNow.bRead ? 24.0 : -68.0);
			if (ReplyPart) { ReplyPart->SetCustomPrimitiveDataFloat(0, 1.f); } else { UE_LOG(LogA9Type, Error, TEXT("[A9] EKSIK MODEL: SM_TE_Zarf")); }
			UE_LOG(LogA9Type, Display, TEXT("[A9] ZARF %s: %s"), ReplyNow.bRead ? TEXT("yatakta") : TEXT("kapinin altinda"), *ReplyNow.Date);
		}
		InkPaper();
		if (UStaticMeshComponent* C = TypePart[TpPaper]) { if (UMaterialInstanceDynamic* M = C->CreateDynamicMaterialInstance(0)) { M->SetTextureParameterValue(TEXT("Murekkep"), TypeInk); } }
		if (UStaticMeshComponent* C = TypePart[TpGlass]) { C->SetTranslucentSortPriority(3); }
	}

	// ---- giriş: klavye harfleri işletim sisteminden, kumanda seçilen tuştan
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const bool bFree = bTyping && PC && !IsMenuUp();
	if (bFree)
	{
		if (TypeInput && !TypeInput->HasUserFocus(PC)) { TypeInput->SetUserFocus(PC); }
		if (TypeInput)
		{
			for (TCHAR C : TypeInput->Typed) { if (Tw.Queue.Num() < 24) { Tw.Queue.Add(C); } Tw.bPad = false; }
			TypeInput->Typed.Reset();
			const TArray<FKey> Now = MoveTemp(TypeInput->Pressed);
			TypeInput->Pressed.Reset();
			for (const FKey& K : Now)
			{
				Tw.bPad = false;
				if (K == EKeys::Enter) { Tw.Queue.Add(TEXT('\r')); }
				else if (K == EKeys::BackSpace || K == EKeys::Left) { Tw.Queue.Add(TEXT('\b')); }
				else if (K == EKeys::Right) { Tw.Col = FMath::Min(Cols - 1, Tw.Col + 1); }
				else if (K == EKeys::Tab) { TearLetter(); }
				else if (K == EKeys::Escape) { StandFromType(); return; }
			}
		}
		auto Pad = [&](const FKey& K) { return PC->WasInputKeyJustPressed(K); };
		FVector2D Push(PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftX), PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY));
		if (PC->IsInputKeyDown(EKeys::Gamepad_DPad_Left)) { Push.X = -1.0; } if (PC->IsInputKeyDown(EKeys::Gamepad_DPad_Right)) { Push.X = 1.0; }
		if (PC->IsInputKeyDown(EKeys::Gamepad_DPad_Up)) { Push.Y = 1.0; } if (PC->IsInputKeyDown(EKeys::Gamepad_DPad_Down)) { Push.Y = -1.0; }
		if (Push.GetAbsMax() < 0.45) { Tw.StickHold = 0.f; }
		else
		{
			Tw.bPad = true; Tw.StickHold -= Dt;
			if (Tw.StickHold <= 0.f)
			{
				Tw.StickHold = Tw.StickHold < -0.5f * Dt - 1.0e-4f ? 0.11f : 0.24f;
				const FTypeKey Now = Tw.Keys[Tw.Sel];
				const bool bAcross = FMath::Abs(Push.X) >= FMath::Abs(Push.Y);
				double Best = 1.0e9; int32 To = Tw.Sel;
				for (int32 i = 0; i < Tw.Keys.Num(); ++i)
				{
					const FTypeKey& K = Tw.Keys[i];
					const double Dx = K.X - Now.X; const int32 Dr = K.Row - Now.Row;
					if (i == Tw.Sel || (bAcross ? Dr != 0 || Dx * Push.X <= 0.0 : Dr != (Push.Y > 0.0 ? -1 : 1))) { continue; }
					if (FMath::Abs(Dx) < Best) { Best = FMath::Abs(Dx); To = i; }
				}
				if (To != Tw.Sel) { Tw.Sel = To; A9Gamepad::Kick(this, 0.07f, 0.02f, false); }
			}
		}
		if (Pad(EKeys::Gamepad_FaceButton_Bottom))
		{
			Tw.bPad = true;
			TCHAR C = Tw.Keys[Tw.Sel].C;
			const bool bUp = PC->IsInputKeyDown(EKeys::Gamepad_LeftShoulder) || PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftTriggerAxis) > 0.4f;
			if (C != TEXT('\t')) { if (!bUp) { C = FChar::ToLower(C); } Tw.Queue.Add(C); }
		}
		if (Pad(EKeys::Gamepad_FaceButton_Left)) { Tw.bPad = true; Tw.Queue.Add(TEXT('\b')); }
		if (Pad(EKeys::Gamepad_RightShoulder)) { Tw.bPad = true; Tw.Queue.Add(TEXT(' ')); }
		if (PC->WasInputKeyJustPressed(EKeys::Gamepad_RightTrigger)) { Tw.bPad = true; Tw.Queue.Add(TEXT('\r')); }
		if (Pad(EKeys::Gamepad_FaceButton_Top)) { TearLetter(); }
		if (Pad(EKeys::Gamepad_FaceButton_Right)) { StandFromType(); return; }
		if (UA9PadGuide::Wants(this))
		{
			UA9PadGuide::Offer(this, TEXT("Typewriter"), {
				{ { EKeys::Gamepad_LeftX }, TEXT(""), TEXT("Choose a key"), Tw.Letters < 3 },
				{ { EKeys::Gamepad_FaceButton_Bottom }, TEXT("A - Z"), TEXT("Type"), Tw.Letters < 3 },
				{ { EKeys::Gamepad_LeftShoulder }, TEXT("SHIFT"), TEXT("Capital letter") },
				{ { EKeys::Gamepad_RightShoulder }, TEXT("SPACE"), TEXT("Space") },
				{ { EKeys::Gamepad_RightTriggerAxis }, TEXT("ENTER"), TEXT("New line") },
				{ { EKeys::Gamepad_FaceButton_Left }, TEXT("BACKSPACE"), TEXT("Push back and type over") },
				{ { EKeys::Gamepad_FaceButton_Top }, TEXT("TAB"), Tw.Letters > 0 ? TEXT("Tear off the letter and keep it") : TEXT("") },
				{ { EKeys::Gamepad_FaceButton_Right }, TEXT("ESC"), TEXT("Stand up") } }, 2);
		}
	}

	// ---- makine
	Tw.Wait = FMath::Max(0.f, Tw.Wait - Dt);
	if (Tw.Queue.Num() && Tw.Wait <= 0.f && Tw.Tear < 0.f) { const TCHAR C = Tw.Queue[0]; Tw.Queue.RemoveAt(0); StrikeKey(C); }
	const float WantFeed = 0.025f + static_cast<float>(Tw.Row * RowH);
	if (Tw.Tear >= 0.f)
	{
		Tw.Tear += Dt;
		Tw.Feed = WantFeed + 0.62f * FMath::Square(FMath::Clamp(Tw.Tear / 0.55f, 0.f, 1.f));       // el kâğıdı yukarı çeker
		if (Tw.Tear > 0.62f) { Tw.Tear = -1.f; Tw.Page.Reset(); Tw.Fresh.Reset(); Tw.Row = Tw.Col = 0; Tw.Letters = 0; Tw.bWipe = true; Tw.Drawn = -1; Tw.Feed = 0.f; }
	}
	else { Tw.Feed = FMath::FInterpConstantTo(Tw.Feed, WantFeed, Dt, 0.055f); }
	Tw.Return = FMath::Max(0.f, Tw.Return - Dt);
	Tw.HeadX = FMath::FInterpConstantTo(Tw.HeadX, static_cast<float>(LeftX + (Tw.Col + 0.5) * ColW), Dt, Tw.Return > 0.f ? 0.46f : 0.12f);
	for (int32 i = 0; i < 2; ++i) { Tw.Press[i] = FMath::Max(0.f, Tw.Press[i] - Dt / 0.13f); if (Tw.Press[i] <= 0.f) { Tw.Down[i] = -1; } }
	if (Tw.Hit >= 0.f) { Tw.Hit += Dt; if (Tw.Hit > 0.11f) { Tw.Hit = -1.f; } }
	InkPaper();

	auto Place = [&](int32 P, const FVector& Local, const FQuat& Turn)
	{
		UStaticMeshComponent* C = TypePart.IsValidIndex(P) ? TypePart[P].Get() : nullptr;
		if (!C || !TypePart[TpBody]) { return; }
		const FTransform Base = TypePart[TpBody]->GetRelativeTransform();
		C->SetRelativeLocationAndRotation(Base.TransformPosition(TypeUe(Local)), Base.GetRotation() * Turn);
	};
	const FVector Head = StrikeAt + FVector(Tw.HeadX, 0.0, 0.0);
	Place(TpHead, Head, FQuat::Identity);
	// Kol yatağından kalkar (0-38 ms), merdaneye vurur, düşer. Yatağı baskı noktasının 5,5 cm önünde, 2,4 cm altında.
	const float Swing = Tw.Hit < 0.f ? 0.f : Tw.Hit < 0.038f ? Tw.Hit / 0.038f : FMath::Max(0.f, 1.f - (Tw.Hit - 0.038f) / 0.05f);
	const double Lie = FMath::DegreesToRadians(62.0) * (1.0 - Swing);
	const FVector Hinge(0.0, -0.055, -0.024);
	const FQuat Turn(FVector::ForwardVector, Lie);
	Place(TpBar, Head + Hinge + FVector(0.0, 0.055 * FMath::Cos(-Lie) - 0.024 * FMath::Sin(-Lie), 0.055 * FMath::Sin(-Lie) + 0.024 * FMath::Cos(-Lie)), Turn);
	if (UStaticMeshComponent* C = TypePart[TpBar]) { C->SetVisibility(Swing > 0.02f); }
	if (UStaticMeshComponent* C = TypePart[TpPaper]) { C->SetCustomPrimitiveDataFloat(1, Tw.Feed); }
	if (UStaticMeshComponent* C = TypePart[TpKeys])
	{
		for (int32 i = 0; i < 2; ++i)
		{
			C->SetCustomPrimitiveDataFloat(1 + i * 2, static_cast<float>(Tw.Down[i]));
			C->SetCustomPrimitiveDataFloat(2 + i * 2, 0.55f * FMath::Clamp(Tw.Press[i] * 1.9f, 0.f, 1.f));      // cm
		}
		C->SetCustomPrimitiveDataFloat(5, bTyping && Tw.bPad ? static_cast<float>(Tw.Sel) : -1.f);
	}
	if (TypeHum) { TypeHum->SetVolumeMultiplier(FMath::Max(0.001f, FMath::FInterpTo(TypeHum->VolumeMultiplier, bTyping ? 0.16f : 0.f, Dt, 4.f))); }

	// ---- göz: yazılan satıra bakar; kumandada tuşlar da görünsün diye biraz geri çekilir. Fare bakışı serbest bırakır.
	if (bTyping && TypePart[TpBody] && Camera)
	{
		Tw.Pose = FMath::FInterpTo(Tw.Pose, 1.f, Dt, 5.f);
		if (bFree)
		{
			float Mx = 0.f, My = 0.f; PC->GetInputMouseDelta(Mx, My);
			Tw.LookX = FMath::Clamp(Tw.LookX + Mx * 1.4f + 60.f * Dt * PC->GetInputAnalogKeyState(EKeys::Gamepad_RightX) * (FMath::Abs(PC->GetInputAnalogKeyState(EKeys::Gamepad_RightX)) > 0.15f), -35.f, 35.f);
			Tw.LookY = FMath::Clamp(Tw.LookY + My * 1.4f + 60.f * Dt * PC->GetInputAnalogKeyState(EKeys::Gamepad_RightY) * (FMath::Abs(PC->GetInputAnalogKeyState(EKeys::Gamepad_RightY)) > 0.15f), -45.f, 25.f);
			if (Tw.Queue.Num() || Tw.Hit >= 0.f) { Tw.LookX = FMath::FInterpTo(Tw.LookX, 0.f, Dt, 2.f); Tw.LookY = FMath::FInterpTo(Tw.LookY, 0.f, Dt, 2.f); }
		}
		const FTransform Base = TypePart[TpBody]->GetComponentTransform();
		const FVector Eye = Tw.bPad ? FVector(0.0, -0.60, 1.44) : FVector(Tw.HeadX * 0.22, -0.50, 1.385);
		const FVector Aim = Tw.bPad ? FVector(0.0, -0.10, 1.00) : FVector(Tw.HeadX * 0.30, 0.03, 1.118);
		const FVector From = Base.TransformPosition(TypeUe(Eye)), To = Base.TransformPosition(TypeUe(Aim));
		FRotator R = (To - From).Rotation();
		R.Yaw += Tw.LookX; R.Pitch = FMath::Clamp(R.Pitch + Tw.LookY, -80.0, 40.0);
		const FVector Was = Camera->GetComponentLocation();
		const float K = Tw.Pose;
		Camera->SetWorldLocationAndRotation(FMath::Lerp(Was, From, FMath::Max(K, 0.12f)), FQuat::Slerp(Camera->GetComponentQuat(), R.Quaternion(), FMath::Max(K, 0.12f)));
		Camera->SetFieldOfView(FMath::Lerp(78.f, Tw.bPad ? 74.f : 48.f, K));
	}
}

bool AA9ExpeditionController::IsReplyOpen() const { return ReplySheet && ReplySheet->IsOpen(); }

bool AA9ExpeditionController::NearReply() const
{
	if (!A9Rooms::InQuarters() || !bReplyHere || !ReplyPart || bTyping || IsReplyOpen()) { return false; }
	const FVector L = InTunnelFrame(WalkAt);
	return FVector2D::Distance(A9Rooms::ToRoom(L.X, L.Y), FVector2D(ReplyNow.bRead ? ReplyBed : ReplyFloor)) < (ReplyNow.bRead ? 0.62 : 0.80);
}

void AA9ExpeditionController::ReadReply(bool bOpen)
{
	if (bOpen)
	{
		if (!NearReply()) { return; }
		if (!ReplySheet) { ReplySheet = CreateWidget<UA9LetterWidget>(GetWorld()->GetFirstPlayerController(), UA9LetterWidget::StaticClass()); if (ReplySheet) { ReplySheet->AddToViewport(4); } }
		if (!ReplySheet) { return; }
		TArray<FString> Day;
		ReplyNow.Date.ParseIntoArray(Day, TEXT(" "));
		if (Day.Num() == 3) { Day[1] = A9Language::T(Day[1]); }
		ReplySheet->OpenReply(FString::Join(Day, TEXT(" ")), ReplyNow.Open, ReplyNow.Body, ReplyNow.Close, ReplyNow.Sign);
		PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_TE_Yirt"), 0.22f, 1.35f);
		return;
	}
	if (!IsReplyOpen()) { return; }
	ReplySheet->Close();
	A9Post::MarkRead(ReplyNow);
	ReplyNow.bRead = true;
	if (ReplyPart) { ReplyPart->SetRelativeLocation(A9Rooms::RoomUe(ReplyBed + FVector(0.0, 0.0, ReplyBedUp))); }
	PlayOne(TEXT("/Game/Aether9/Expedition/Audio/SW_TE_Yirt"), 0.10f, 1.8f);
}

/** Deneme: a9.Sefer yaz K (0 otur, 1 örnek metin, 2 kopar, 3 kalk, 4 kumanda duruşu). */
FString AA9ExpeditionController::TypeTest(int32 K)
{
	if (K == 0) { SitToType(); }
	if (K == 1) { for (TCHAR C : FString(TEXT("Dear Rosie,\r\rThe machine in my room types faster than I think.\rThat is not a big number.\r\rMom\u2019a s\u00f6yle: \u00e7ay g\u00fczel, \u0131\u015f\u0131k iyi, \u011f da var.\rR\u00f8dgr\u00f8d med fl\u00f8de, og \u00e6 og \u00e5.\r\r"))) { Tw.Queue.Add(C); } }
	if (K == 2) { TearLetter(); }
	if (K == 3) { StandFromType(); }
	if (K == 4) { Tw.bPad = true; }
	if (K == 5) { ReplyWait = 0.f; }
	return FString::Printf(TEXT("DAKTILO acik %d, satir %d sutun %d, harf %d, kuyruk %d, kagit %.3f, odak %d, parca %d, zarf %d okundu %d"), bTyping ? 1 : 0, Tw.Row, Tw.Col, Tw.Letters, Tw.Queue.Num(), Tw.Feed, TypeInput && TypeInput->HasUserFocus(GetWorld()->GetFirstPlayerController()) ? 1 : 0, TypePart.Num(), bReplyHere ? 1 : 0, ReplyNow.bRead ? 1 : 0);
}
