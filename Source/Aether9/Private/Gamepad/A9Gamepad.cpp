// A9Gamepad.cpp

#include "Gamepad/A9Gamepad.h"

#include "A9SonyPad.h"
#include "Components/PrimitiveComponent.h"
#include "Core/Aether9CVars.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Framework/Application/IInputProcessor.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Language/A9Language.h"
#include "Misc/App.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/CoreDelegates.h"
#include "Spacecraft/CautionWarningComponent.h"
#include "Spacecraft/SpacecraftActor.h"
#include "Spacecraft/SpacecraftFlightComponent.h"
#include "UI/A9MenuSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogA9Gamepad, Log, All);

namespace
{
	TAutoConsoleVariable<int32> CVarNames(TEXT("a9.PadAdlari"), 0, TEXT("Düğme adları: 0 kendisi bulur, 1 Xbox, 2 PlayStation."));
	TAutoConsoleVariable<int32> CVarTrace(TEXT("a9.PadIz"), 0, TEXT("Test: her titreşim vuruşunu günlüğe yazar."));
	TAutoConsoleVariable<int32> CVarRumble(TEXT("a9.PadTitresim"), 100, TEXT("Titreşim (%), 0 = kapalı."));
	TAutoConsoleVariable<int32> CVarSwap(TEXT("a9.PadTers"), 0, TEXT("1 = sol ve sağ çubuk yer değiştirir."));
	TAutoConsoleVariable<int32> CVarInner(TEXT("a9.PadOluBolge"), 12, TEXT("İç ölü bölge (%)."));
	TAutoConsoleVariable<int32> CVarOuter(TEXT("a9.PadDisBolge"), 5, TEXT("Dış ölü bölge (%): bu kadar kala tam değer."));
	TAutoConsoleVariable<int32> CVarFlightCurve(TEXT("a9.PadUcusEgri"), 1, TEXT("Sol çubuk tepkisi: 0 doğrusal, 1 yumuşak, 2 çok yumuşak."));
	TAutoConsoleVariable<int32> CVarLookCurve(TEXT("a9.PadBakisEgri"), 2, TEXT("Sağ çubuk tepkisi: 0 doğrusal, 1 yumuşak, 2 çok yumuşak."));
	TAutoConsoleVariable<int32> CVarLookX(TEXT("a9.PadBakisX"), 100, TEXT("Kumandayla yatay bakış hızı (%)."));
	TAutoConsoleVariable<int32> CVarLookY(TEXT("a9.PadBakisY"), 100, TEXT("Kumandayla dikey bakış hızı (%)."));
	TAutoConsoleVariable<int32> CVarInvertY(TEXT("a9.PadBakisTers"), 0, TEXT("1 = kumandada dikey bakış ters."));
	TAutoConsoleVariable<int32> CVarInvertX(TEXT("a9.PadBakisTersX"), 0, TEXT("1 = kumandada yatay bakış ters."));
	TAutoConsoleVariable<int32> CVarCross(TEXT("a9.PadBakisKacak"), 24, TEXT("Yana bakarken dikeye (ve tersine) kaçan payın yok sayılan bölümü (%)."));
	TAutoConsoleVariable<int32> CVarRest(TEXT("a9.PadKendiOrtala"), 1, TEXT("1 = bırakılmış çubuğun kaymış ortası kendiliğinden öğrenilir."));
	TAutoConsoleVariable<int32> CVarSmooth(TEXT("a9.PadYumusatma"), 0, TEXT("Yumuşatma: 0 kapalı, 1 hafif (20 ms), 2 orta (45 ms)."));
	TAutoConsoleVariable<int32> CVarTrigLow(TEXT("a9.PadTetikBas"), 4, TEXT("Tetiğin başladığı yer (%)."));
	TAutoConsoleVariable<int32> CVarTrigHigh(TEXT("a9.PadTetikSon"), 95, TEXT("Tetiğin tam sayıldığı yer (%)."));
	TAutoConsoleVariable<int32> CVarControl(TEXT("a9.UcusKontrol"), 0, TEXT("Uçuş kumandası: 0 uçuş modeline göre, 1 yardımlı, 2 gerçekçi, 3 hassas."));
	TAutoConsoleVariable<int32> CVarThruster(TEXT("a9.IticiTepki"), 100, TEXT("Yön iticilerinin tepkisi (%)."));

	const TCHAR* PadSection = TEXT("Aether9.Gamepad");
	bool GPad = false, GPlayStation = false;
	FVector2f GCenter[2] = { FVector2f::ZeroVector, FVector2f::ZeroVector };
	const FKey StickKeys[2][2] = { { EKeys::Gamepad_LeftX, EKeys::Gamepad_LeftY }, { EKeys::Gamepad_RightX, EKeys::Gamepad_RightY } };

	float Pct(const TAutoConsoleVariable<int32>& V) { return V.GetValueOnAnyThread() * 0.01f; }
	float CurveOf(int32 I) { return I <= 0 ? 1.f : (I == 1 ? 1.5f : 2.1f); }

	FA9StickTune TuneFor(int32 Role)   // 0 uçuş / yürüyüş, 1 bakış
	{
		FA9StickTune T;
		T.Inner = FMath::Clamp(Pct(CVarInner), 0.f, 0.5f);
		T.Outer = FMath::Clamp(Pct(CVarOuter), 0.f, 0.4f);
		T.Power = CurveOf((Role ? CVarLookCurve : CVarFlightCurve).GetValueOnAnyThread());
		if (Role) { T.Cross = FMath::Clamp(Pct(CVarCross), 0.f, 0.5f); }
		if (Role) { T.Speed = FVector2f(Pct(CVarLookX), Pct(CVarLookY)); T.bInvertY = CVarInvertY.GetValueOnAnyThread() != 0; T.bInvertX = CVarInvertX.GetValueOnAnyThread() != 0; }
		return T;
	}
}

// ---------------------------------------------------------------------------
// Hesap
// ---------------------------------------------------------------------------

namespace A9Gamepad
{
	FVector2f Shape(const FVector2f& Raw, const FA9StickTune& T)
	{
		const FVector2f V = Raw - T.Center;
		const float Mag = V.Size();
		const float Top = FMath::Max(1.f - T.Outer, T.Inner + 0.05f);
		if (!FMath::IsFinite(Mag) || Mag <= T.Inner) { return FVector2f::ZeroVector; }
		const float Out = FMath::Pow(FMath::Clamp((Mag - T.Inner) / (Top - T.Inner), 0.f, 1.f), FMath::Max(T.Power, 0.2f));
		// Başparmak düz itemez: küçük eksen, büyük eksenin Cross payından azsa yoktur; üstünde sıçramasız başlar, 45 derecede tam değerindedir.
		FVector2f Dir = V;
		if (T.Cross > 0.f)
		{
			const int32 Small = FMath::Abs(V.X) < FMath::Abs(V.Y) ? 0 : 1;
			const float Big = FMath::Abs(V[1 - Small]);
			Dir[Small] = FMath::Sign(V[Small]) * FMath::Max(0.f, FMath::Abs(V[Small]) - T.Cross * Big) / (1.f - T.Cross);
		}
		FVector2f R = Dir.GetSafeNormal() * Out * T.Speed;
		if (T.bInvertX) { R.X = -R.X; }
		if (T.bInvertY) { R.Y = -R.Y; }
		return R;
	}

	float Unshape(float Want)
	{
		const FA9StickTune T = TuneFor(0); const float W = FMath::Clamp(FMath::Abs(Want), 0.f, 1.f), Top = FMath::Max(1.f - T.Outer, T.Inner + 0.05f);
		return W < 0.004f ? 0.f : FMath::Sign(Want) * (T.Inner + (Top - T.Inner) * FMath::Pow(W, 1.f / FMath::Max(T.Power, 0.2f)));
	}
	float ShapeTrigger(float Raw, float Start, float End) { return FMath::Clamp((Raw - Start) / FMath::Max(End - Start, 0.05f), 0.f, 1.f); }

	float LookSignX() { return CVarInvertX.GetValueOnAnyThread() != 0 ? -1.f : 1.f; }

	bool IsPadActive() { return GPad; }
	bool IsPlayStation()
	{
		const int32 N = CVarNames.GetValueOnAnyThread();
		return N == 2 || (N == 0 && GPlayStation);
	}

	int32 FlightControl()
	{
		const int32 C = CVarControl.GetValueOnAnyThread();
		return C >= 1 && C <= 3 ? C : (Aether9CVars::IsEasyMode() ? 1 : 2);
	}
	bool IsTiltCommand() { return FlightControl() == 1 || Aether9CVars::IsSimpleMode(); }
	float RotationScale() { return (FlightControl() == 3 ? 0.35f : 1.f) * FMath::Clamp(Pct(CVarThruster), 0.3f, 1.5f); }
	float ThrottleScale() { return FlightControl() == 3 ? 0.4f : 1.f; }
	float TranslationScale() { return FlightControl() == 3 ? 0.4f : 1.f; }

	namespace
	{
		struct FSwap { const TCHAR* From; const TCHAR* To; };
		// Klavye yazısı -> kumanda (Xbox adıyla). Uzun olan önce. Özel durumlar genel kuraldan önce gelir.
		const FSwap Swaps[] = {
			{ TEXT("E: GO BACK INSIDE"), TEXT("B: GO BACK INSIDE") }, { TEXT("Z: Wipe the visor"), TEXT("Press right stick: Wipe the visor") },
			{ TEXT("Up / Down: slower / faster"), TEXT("LT / RT: slower / faster") },
			{ TEXT("Q / R:"), TEXT("LB / RB:") },
			{ TEXT("B: close"), TEXT("D-pad left: close") }, { TEXT("B: Base board"), TEXT("D-pad left: Base board") },
			{ TEXT("A / D: Other chair"), TEXT("X: Other chair") }, { TEXT("J: World radio"), TEXT("Hold View: World radio") }, { TEXT("L: Lights"), TEXT("Y: Lights") },
			{ TEXT("F: fly it yourself"), TEXT("X: fly it yourself") },
			{ TEXT("M: VISIT THE STATION"), TEXT("D-PAD DOWN: VISIT THE STATION") }, { TEXT("P: AUTOPILOT"), TEXT("D-PAD RIGHT: AUTOPILOT") },
			{ TEXT("HOLD W: HEAT"), TEXT("LEFT STICK UP: HEAT") }, { TEXT("HOLD W:"), TEXT("LEFT STICK UP:") }, { TEXT("HOLD S:"), TEXT("LEFT STICK DOWN:") },
			{ TEXT("W / S: FOLLOW"), TEXT("LEFT STICK: FOLLOW") },
			{ TEXT("W A S D:"), TEXT("Left stick:") }, { TEXT("A / D:"), TEXT("Left stick:") }, { TEXT("W / S:"), TEXT("Left stick:") }, { TEXT("  A / D"), TEXT("  LEFT STICK") },
			{ TEXT("LEFT RIGHT: CHANGE, SHIFT x10"), TEXT("D-PAD: CHANGE, LB x10") }, { TEXT("LEFT RIGHT:"), TEXT("D-PAD LEFT RIGHT:") }, { TEXT("UP DOWN:"), TEXT("D-PAD UP DOWN:") },
			{ TEXT("Up / Down:"), TEXT("D-pad:") }, { TEXT("Left / Right:"), TEXT("D-pad:") }, { TEXT("Arrows:"), TEXT("D-pad:") },
			{ TEXT("E or Enter:"), TEXT("A:") }, { TEXT("Q or Backspace:"), TEXT("B:") }, { TEXT("X or Delete:"), TEXT("X:") }, { TEXT("E or Q:"), TEXT("A or B:") },
			{ TEXT("BACKSPACE:"), TEXT("B:") }, { TEXT("ENTER:"), TEXT("A:") }, { TEXT("Enter:"), TEXT("A:") }, { TEXT("Esc:"), TEXT("B:") }, { TEXT("TAB:"), TEXT("RB:") },
			{ TEXT("SHIFT:"), TEXT("RT:") }, { TEXT("CTRL:"), TEXT("LT:") }, { TEXT("H:"), TEXT("Y:") }, { TEXT("M:"), TEXT("X:") }, { TEXT("E:"), TEXT("A:") }, { TEXT("Q:"), TEXT("B:") } };
		const FSwap Sony[] = { { TEXT("RT"), TEXT("R2") }, { TEXT("LT"), TEXT("L2") }, { TEXT("RB"), TEXT("R1") }, { TEXT("LB"), TEXT("L1") },
			{ TEXT("View"), TEXT("Create") }, { TEXT("Menu"), TEXT("Options") },
			{ TEXT("A"), TEXT("Cross") }, { TEXT("B"), TEXT("Circle") }, { TEXT("X"), TEXT("Square") }, { TEXT("Y"), TEXT("Triangle") } };

		FString Scan(const FString& In, TConstArrayView<FSwap> Table, bool bWords)
		{
			FString Out;
			Out.Reserve(In.Len() + 24);
			int32 i = 0;
			while (i < In.Len())
			{
				bool bHit = false;
				if (i == 0 || !FChar::IsAlnum(In[i - 1]))
				{
					for (const FSwap& S : Table)
					{
						const int32 L = FCString::Strlen(S.From);
						if (i + L > In.Len() || FCString::Strncmp(*In + i, S.From, L) != 0) { continue; }
						if (bWords)
						{
							// Tek harf bir düğme mi, yoksa cümlenin içinde bir sözcük mü? Düğmeden sonra iki nokta, ayraç, iki boşluk ya da "or / to use" gelir.
							const FString Rest = In.Mid(i + L);
							if (!Rest.IsEmpty() && FChar::IsAlnum(Rest[0])) { continue; }
							if (L == 1 || FChar::IsLower(S.From[1]))
							{
								const bool bButton = Rest.IsEmpty() || Rest[0] == TEXT(':') || Rest[0] == TEXT(',') || Rest.StartsWith(TEXT("  ")) || Rest.StartsWith(TEXT(" / "))
									|| Rest.StartsWith(TEXT(" or ")) || Rest.StartsWith(TEXT(" to ")) || Rest.StartsWith(TEXT(" for ")) || Rest.StartsWith(TEXT(" BUTTON"), ESearchCase::CaseSensitive) || Rest.StartsWith(TEXT(" FOR "), ESearchCase::CaseSensitive);
								if (!bButton) { continue; }
							}
						}
						Out += S.To;
						i += L;
						bHit = true;
						break;
					}
				}
				if (!bHit) { Out.AppendChar(In[i++]); }
			}
			return Out;
		}
	}

	FString PromptAs(const FString& Text, bool bPad, bool bPlayStation)
	{
		if (!bPad || Text.IsEmpty()) { return Text; }
		const FString P = Scan(Text, Swaps, false);
		return bPlayStation ? Scan(P, Sony, true) : P;
	}
	// Önce çeviri, sonra Sony adları: sözlük "A: ..." satırlarını bilir, "Cross: ..." satırlarını bilmez.
	FString Prompt(const FString& Text) { return IsPadActive() && IsPlayStation() ? Names(A9Language::T(PromptAs(Text, true, false))) : PromptAs(Text, IsPadActive(), false); }
	FString Names(const FString& Text) { return IsPlayStation() ? Scan(Text, Sony, true) : Text; }

	void Kick(const UObject* Context, float Strength, float Seconds, bool bHeavy)
	{
		const float S = FMath::Clamp(Strength * Pct(CVarRumble), 0.f, 1.f);
		const UWorld* W = Context ? Context->GetWorld() : nullptr;
		APlayerController* PC = W ? W->GetFirstPlayerController() : nullptr;
		if (!PC || S < 0.01f || !GPad) { return; }
		if (CVarTrace.GetValueOnGameThread()) { UE_LOG(LogA9Gamepad, Display, TEXT("[A9] TITRESIM %.2f %.2f sn %s"), S, Seconds, *GetNameSafe(Context)); }
		if (UA9GamepadSubsystem* G = W->GetGameInstance() ? W->GetGameInstance()->GetSubsystem<UA9GamepadSubsystem>() : nullptr) { ++G->NumKicks; G->LastKick = S; G->Knock(S, Seconds, bHeavy); }
	}

	void SetHum(const UObject* Context, float Level)
	{
		const UWorld* W = Context ? Context->GetWorld() : nullptr;
		if (UA9GamepadSubsystem* G = W && W->GetGameInstance() ? W->GetGameInstance()->GetSubsystem<UA9GamepadSubsystem>() : nullptr) { G->SetHum(Level); }
	}

	// ---- Ayarlar ----
	TConstArrayView<FSetting> Settings()
	{
		static const FSetting List[] = {
			{ TEXT("a9.PadAdlari"), TEXT("ButtonNames"), 0, 2, 1, { TEXT("Automatic"), TEXT("Xbox"), TEXT("PlayStation") } },
			{ TEXT("a9.PadTitresim"), TEXT("Vibration"), 0, 150, 50, {} },
			{ TEXT("a9.PadTers"), TEXT("SwapSticks"), 0, 1, 1, { TEXT("Standard"), TEXT("Swapped") } },
			{ TEXT("a9.PadOluBolge"), TEXT("InnerDeadZone"), 2, 40, 2, {} },
			{ TEXT("a9.PadDisBolge"), TEXT("OuterDeadZone"), 0, 25, 5, {} },
			{ TEXT("a9.PadUcusEgri"), TEXT("FlightCurve"), 0, 2, 1, { TEXT("Direct"), TEXT("Soft"), TEXT("Very soft") } },
			{ TEXT("a9.PadBakisEgri"), TEXT("LookCurve"), 0, 2, 1, { TEXT("Direct"), TEXT("Soft"), TEXT("Very soft") } },
			{ TEXT("a9.PadBakisX"), TEXT("LookSpeedX"), 25, 200, 25, {} },
			{ TEXT("a9.PadBakisY"), TEXT("LookSpeedY"), 25, 200, 25, {} },
			{ TEXT("a9.PadBakisTers"), TEXT("InvertLook"), 0, 1, 1, { TEXT("Off"), TEXT("On") } },
			{ TEXT("a9.PadBakisTersX"), TEXT("InvertLookX"), 0, 1, 1, { TEXT("Off"), TEXT("On") } },
			{ TEXT("a9.PadYumusatma"), TEXT("Smoothing"), 0, 2, 1, { TEXT("Off"), TEXT("Light"), TEXT("Medium") } },
			{ TEXT("a9.PadTetikBas"), TEXT("TriggerStart"), 0, 40, 4, {} },
			{ TEXT("a9.PadTetikSon"), TEXT("TriggerEnd"), 60, 100, 5, {} },
			{ TEXT("a9.UcusKontrol"), TEXT("FlightControl"), 0, 3, 1, { TEXT("By Flight Model"), TEXT("Assisted"), TEXT("Realistic"), TEXT("Precision") } },
			{ TEXT("a9.IticiTepki"), TEXT("ThrusterResponse"), 50, 150, 25, {} } };
		return List;
	}

	FString Label(int32 Which)
	{
		const FSetting& S = Settings()[FMath::Clamp(Which, 0, Settings().Num() - 1)];
		const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(S.CVar);
		const int32 N = FMath::Clamp(V ? V->GetInt() : S.Low, S.Low, S.High);
		if (S.Names[0]) { return S.Names[N]; }
		if (Which == 1) { return N <= 0 ? TEXT("Off") : (N <= 50 ? TEXT("Low") : (N <= 100 ? TEXT("Normal") : TEXT("Strong"))); }
		return FString::Printf(TEXT("%d%%"), N);
	}

	void Cycle(int32 Which, int32 Direction)
	{
		const FSetting& S = Settings()[FMath::Clamp(Which, 0, Settings().Num() - 1)];
		IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(S.CVar);
		if (!V) { return; }
		int32 N = V->GetInt() + (Direction >= 0 ? S.Step : -S.Step);
		if (S.Names[0]) { const int32 Count = S.High - S.Low + 1; N = S.Low + ((N - S.Low) % Count + Count) % Count; }
		if (Which == 1) { N = FMath::RoundToInt(N / 50.f) * 50; if (N > S.High) { N = 0; } else if (N < 0) { N = S.High; } }      // Kapalı, Az, Normal, Çok
		V->Set(FMath::Clamp(N, S.Low, S.High), ECVF_SetByConsole);
		SaveSettings();
	}

	void LoadSettings()
	{
		if (GIsEditor || !GConfig) { return; }
		for (const FSetting& S : Settings())
		{
			int32 N = 0;
			IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(S.CVar);
			if (V && GConfig->GetInt(PadSection, S.Key, N, GGameUserSettingsIni)) { V->Set(FMath::Clamp(N, S.Low, S.High), ECVF_SetByGameSetting); }
		}
		static const TCHAR* const Axis[4] = { TEXT("CenterLX"), TEXT("CenterLY"), TEXT("CenterRX"), TEXT("CenterRY") };
		for (int32 i = 0; i < 4; ++i)
		{
			float F = 0.f;
			if (GConfig->GetFloat(PadSection, Axis[i], F, GGameUserSettingsIni) && FMath::IsFinite(F)) { GCenter[i / 2][i % 2] = FMath::Clamp(F, -0.3f, 0.3f); }
		}
	}

	void SaveSettings()
	{
		if (GIsEditor || !GConfig) { return; }
		for (const FSetting& S : Settings()) { if (const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(S.CVar)) { GConfig->SetInt(PadSection, S.Key, V->GetInt(), GGameUserSettingsIni); } }
		GConfig->SetFloat(PadSection, TEXT("CenterLX"), GCenter[0].X, GGameUserSettingsIni);
		GConfig->SetFloat(PadSection, TEXT("CenterLY"), GCenter[0].Y, GGameUserSettingsIni);
		GConfig->SetFloat(PadSection, TEXT("CenterRX"), GCenter[1].X, GGameUserSettingsIni);
		GConfig->SetFloat(PadSection, TEXT("CenterRY"), GCenter[1].Y, GGameUserSettingsIni);
		GConfig->Flush(false, GGameUserSettingsIni);
	}
}

// ---------------------------------------------------------------------------
// Slate girdi süzgeci
// ---------------------------------------------------------------------------

class FA9PadProcessor : public IInputProcessor
{
public:
	FVector2f Raw[2] = { FVector2f::ZeroVector, FVector2f::ZeroVector };   // aygıttan gelen
	FVector2f Sent[2] = { FVector2f::ZeroVector, FVector2f::ZeroVector };  // oyuna verilen
	FVector2f Now[2] = { FVector2f::ZeroVector, FVector2f::ZeroVector };
	FVector2f RestRaw[2] = { FVector2f::ZeroVector, FVector2f::ZeroVector };
	float RestFor[2] = { 0.f, 0.f };
	float TrigSent[2] = { 0.f, 0.f };
	float CalLeft = -1.f;
	int32 CalCount = 0;
	FVector2f CalSum[2] = { FVector2f::ZeroVector, FVector2f::ZeroVector };
	FA9SonyPad Sony;
	FA9SonyState SonyNow;
	bool bSony = false;
	int32 NumEvents = 0;

	virtual const TCHAR* GetDebugName() const override { return TEXT("A9Gamepad"); }

	virtual bool HandleAnalogInputEvent(FSlateApplication& App, const FAnalogInputEvent& E) override
	{
		if (bEmitting) { return false; }
		const FKey K = E.GetKey();
		for (int32 T = 0; T < 2; ++T)
		{
			if (K != (T ? EKeys::Gamepad_RightTriggerAxis : EKeys::Gamepad_LeftTriggerAxis)) { continue; }
			const float V = A9Gamepad::ShapeTrigger(E.GetAnalogValue(), Pct(CVarTrigLow), Pct(CVarTrigHigh));
			if (V > 0.2f) { GPad = true; }
			++NumEvents;
			Emit(App, K, V, E.GetUserIndex(), E.GetInputDeviceId());
			TrigSent[T] = V;
			return true;
		}
		for (int32 S = 0; S < 2; ++S)
		{
			for (int32 A = 0; A < 2; ++A)
			{
				if (K != StickKeys[S][A]) { continue; }
				Raw[S][A] = E.GetAnalogValue();
				User = E.GetUserIndex();
				Id = E.GetInputDeviceId();
				++NumEvents;
				if (Raw[S].Size() > 0.45f) { GPad = true; }
				Resolve(App, S, 0.f, A);
				return true;
			}
		}
		return false;
	}

	virtual bool HandleKeyDownEvent(FSlateApplication&, const FKeyEvent& E) override { GPad = E.GetKey().IsGamepadKey(); return false; }
	virtual bool HandleMouseButtonDownEvent(FSlateApplication&, const FPointerEvent&) override { GPad = false; return false; }

	virtual void Tick(const float Dt, FSlateApplication& App, TSharedRef<ICursor>) override
	{
		if (CalLeft > 0.f)
		{
			CalLeft -= Dt;
			++CalCount;
			for (int32 S = 0; S < 2; ++S) { CalSum[S] += Raw[S]; }
			if (CalLeft <= 0.f && CalCount > 0)
			{
				for (int32 S = 0; S < 2; ++S)
				{
					const FVector2f M = CalSum[S] / static_cast<float>(CalCount);
					// Çubuk tutuluyorsa orta nokta sayılmaz: en çok 0,3 kabul edilir.
					if (M.Size() < 0.3f) { GCenter[S] = M; }
				}
				A9Gamepad::SaveSettings();
				UE_LOG(LogA9Gamepad, Display, TEXT("[A9] Çubuk ortası: sol %.3f %.3f sağ %.3f %.3f"), GCenter[0].X, GCenter[0].Y, GCenter[1].X, GCenter[1].Y);
			}
		}
		// Eskimiş çubuk bırakılınca tam ortaya dönmez. Elde tutulan çubuk hep biraz titrer; kıpırtısız ve ortaya yakın duran çubuk bırakılmıştır: ortası odur.
		if (CVarRest.GetValueOnGameThread() != 0 && CalLeft <= 0.f)
		{
			for (int32 S = 0; S < 2; ++S)
			{
				const bool bRest = Raw[S].Size() < 0.24f && (Raw[S] - RestRaw[S]).Size() < 0.004f;
				RestFor[S] = bRest ? RestFor[S] + Dt : 0.f;
				RestRaw[S] = Raw[S];
				if (RestFor[S] > 1.f) { GCenter[S] += (Raw[S] - GCenter[S]) * (1.f - FMath::Exp(-Dt * 4.f)); }
			}
		}
		// Yumuşatma sürerken değer her kare ilerler (çubuk bırakıldığında yeni olay gelmez).
		for (int32 S = 0; S < 2; ++S) { if (!(Now[S] - Target(S)).IsNearlyZero(0.001f) || Sent[S] != Now[S]) { Resolve(App, S, Dt, -1); } }
	}

	/** Sony kumandası: yeni rapordaki farkları Slate'e, gerçek bir Xbox kumandası gibi verir. */
	void PumpSony(FSlateApplication& App, float Dt)
	{
		if (!Sony.IsOpen()) { if (SonyNow.Buttons) { Send(App, FA9SonyState()); } return; }
		FA9SonyState N = SonyNow;
		if (Sony.Poll(N)) { Send(App, N); }
	}

	void Send(FSlateApplication& App, const FA9SonyState& N)
	{
		static const FGamepadKeyNames::Type Keys[A9Gamepad::ButtonCount] = {
			FGamepadKeyNames::FaceButtonBottom, FGamepadKeyNames::FaceButtonRight, FGamepadKeyNames::FaceButtonLeft, FGamepadKeyNames::FaceButtonTop,
			FGamepadKeyNames::LeftShoulder, FGamepadKeyNames::RightShoulder, FGamepadKeyNames::LeftTriggerThreshold, FGamepadKeyNames::RightTriggerThreshold,
			FGamepadKeyNames::SpecialLeft, FGamepadKeyNames::SpecialRight, FGamepadKeyNames::LeftThumb, FGamepadKeyNames::RightThumb,
			FGamepadKeyNames::DPadUp, FGamepadKeyNames::DPadDown, FGamepadKeyNames::DPadLeft, FGamepadKeyNames::DPadRight };
		static const FGamepadKeyNames::Type Axes[6] = { FGamepadKeyNames::LeftAnalogX, FGamepadKeyNames::LeftAnalogY, FGamepadKeyNames::RightAnalogX, FGamepadKeyNames::RightAnalogY,
			FGamepadKeyNames::LeftTriggerAnalog, FGamepadKeyNames::RightTriggerAnalog };
		IPlatformInputDeviceMapper& Mapper = IPlatformInputDeviceMapper::Get();
		const FPlatformUserId U = Mapper.GetPrimaryPlatformUser();
		const FInputDeviceId Dev = Mapper.GetDefaultInputDevice();
		for (int32 i = 0; i < 6; ++i) { if (N.Axis[i] != SonyNow.Axis[i] || FMath::Abs(N.Axis[i]) > 0.05f) { App.OnControllerAnalog(Axes[i], U, Dev, N.Axis[i]); } }
		const uint32 Diff = N.Buttons ^ SonyNow.Buttons;
		for (int32 i = 0; i < A9Gamepad::ButtonCount; ++i)
		{
			if (!(Diff & (1u << i))) { continue; }
			if (N.Buttons & (1u << i)) { App.OnControllerButtonPressed(Keys[i], U, Dev, false); } else { App.OnControllerButtonReleased(Keys[i], U, Dev, false); }
		}
		SonyNow = N;
	}

private:
	FVector2f Target(int32 S) const
	{
		const int32 Role = CVarSwap.GetValueOnAnyThread() ? 1 - S : S;
		FA9StickTune T = TuneFor(Role);
		T.Center = GCenter[S];
		return A9Gamepad::Shape(Raw[S], T);
	}

	/**
	 * Only >= 0: gelen olay hangi eksense yalnız o gönderilir. Motor aynı karede gelen değerlerin ortalamasını alır: X olayında Y'nin eski değeri de gönderilince,
	 * bırakılan çubuk (eski + 0) / 2 değerinde takılı kalıyor ve bakış kendi kendine kayıyordu (25 Aralık 2026, a9.BakisTest).
	 */
	void Resolve(FSlateApplication& App, int32 S, float Dt, int32 Only)
	{
		const FVector2f Want = Target(S);
		const int32 Mode = CVarSmooth.GetValueOnAnyThread();
		if (Mode <= 0) { Now[S] = Want; }
		else if (Dt > 0.f) { Now[S] += (Want - Now[S]) * (1.f - FMath::Exp(-Dt / (Mode == 1 ? 0.020f : 0.045f))); if ((Now[S] - Want).IsNearlyZero(0.002f)) { Now[S] = Want; } }
		const int32 Role = CVarSwap.GetValueOnAnyThread() ? 1 - S : S;
		for (int32 A = 0; A < 2; ++A)
		{
			if ((Only >= 0 && A != Only) || (Now[S][A] == Sent[S][A] && FMath::Abs(Now[S][A]) < 0.001f)) { continue; }
			Sent[S][A] = Now[S][A];
			Emit(App, StickKeys[Role][A], Now[S][A], User, Id);
		}
	}

	void Emit(FSlateApplication& App, const FKey& K, float V, int32 InUser, FInputDeviceId Dev)
	{
		TGuardValue<bool> Guard(bEmitting, true);
		// Motorun görüntü penceresi Gamepad_RightY'yi işaret değiştirerek verir (yukarı = eksi). Oyunda her yerde yukarı artıdır: burada geri çevrilir.
		const FAnalogInputEvent Out(K, App.GetModifierKeys(), Dev, false, 0, 0, K == EKeys::Gamepad_RightY ? -V : V, InUser);
		App.ProcessAnalogInputEvent(Out);
	}

	bool bEmitting = false;
	int32 User = 0;
	FInputDeviceId Id = FInputDeviceId::CreateFromInternalId(0);
};

// ---------------------------------------------------------------------------
// Alt sistem
// ---------------------------------------------------------------------------

void UA9GamepadSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	if (!FSlateApplication::IsInitialized()) { return; }
	A9Gamepad::LoadSettings();
	GPad = FSlateApplication::Get().IsGamepadAttached();
	Processor = MakeShared<FA9PadProcessor>();
	FSlateApplication::Get().RegisterInputPreProcessor(Processor);
	FrameHandle = FCoreDelegates::OnBeginFrame.AddWeakLambda(this, [this]() { if (Processor && FSlateApplication::IsInitialized()) { Processor->PumpSony(FSlateApplication::Get(), static_cast<float>(FApp::GetDeltaTime())); } });
	LostHandle = IPlatformInputDeviceMapper::Get().GetOnInputDeviceConnectionChange().AddWeakLambda(this, [this](EInputDeviceConnectionState State, FPlatformUserId, FInputDeviceId)
	{
		if (State == EInputDeviceConnectionState::Disconnected) { PadLost(); }
		Rescan = 0.f;
	});
}

void UA9GamepadSubsystem::Deinitialize()
{
	if (Processor && FSlateApplication::IsInitialized()) { FSlateApplication::Get().UnregisterInputPreProcessor(Processor); }
	Processor.Reset();
	FCoreDelegates::OnBeginFrame.Remove(FrameHandle);
	IPlatformInputDeviceMapper::Get().GetOnInputDeviceConnectionChange().Remove(LostHandle);
	Super::Deinitialize();
}

void UA9GamepadSubsystem::Calibrate()
{
	if (!Processor) { return; }
	Processor->CalLeft = 1.f;
	Processor->CalCount = 0;
	Processor->CalSum[0] = Processor->CalSum[1] = FVector2f::ZeroVector;
}

float UA9GamepadSubsystem::CalibrationLeft() const { return Processor ? FMath::Max(Processor->CalLeft, 0.f) : 0.f; }

void UA9GamepadSubsystem::PadLost()
{
	UWorld* W = GetWorld();
	UA9MenuSubsystem* Menu = W ? W->GetSubsystem<UA9MenuSubsystem>() : nullptr;
	if (!GPad || !Menu || Menu->IsMenuOpen() || !Menu->CanPause()) { return; }
	++NumLost;
	UE_LOG(LogA9Gamepad, Display, TEXT("[A9] Kumanda koptu: oyun durduruldu"));
	Menu->ShowMenu(true);
}

void UA9GamepadSubsystem::Knock(float Strength, float Seconds, bool bHeavy)
{
	if (Knocks.Num() > 11) { Knocks.RemoveAt(0); }
	Knocks.Add({ Strength, FMath::Max(Seconds, 0.03f), FMath::Max(Seconds, 0.03f), bHeavy });
}

void UA9GamepadSubsystem::Mix(float Dt)
{
	// Eskiden her vuruş kumandaya kendisi yazıyordu: yenisi eskisini kesiyor, sürekli titreşim saniyede sekiz ayrı vuruşa bölünüyor ve en yüksek değerinde takılı kalıyordu (sahip, 28 Aralık 22:10).
	UWorld* W = GetWorld(); const UA9MenuSubsystem* Menu = W && W->IsGameWorld() ? W->GetSubsystem<UA9MenuSubsystem>() : nullptr;
	const bool bOff = !W || !W->IsGameWorld() || W->IsPaused() || !GPad || (Menu && Menu->IsMenuOpen());
	HumFor -= Dt; if (HumFor <= 0.f || bOff) { HumWant = 0.f; }
	Hum = FMath::FInterpTo(Hum, HumWant, Dt, HumWant > Hum ? 14.f : 9.f); if (Hum < 0.02f && HumWant <= 0.f) { Hum = 0.f; }
	const float Scale = FMath::Clamp(Pct(CVarRumble), 0.f, 1.5f);
	float Heavy = Scale * 0.42f * FMath::Max(Hum - 0.22f, 0.f), Light = Hum > 0.03f ? Scale * (0.03f + 0.34f * Hum) : 0.f;
	for (int32 i = Knocks.Num() - 1; i >= 0; --i)
	{
		FKnock& K = Knocks[i]; const float E = K.Strength * FMath::Min(1.f, 1.6f * K.Left / K.Long);      // vuruş birden gelir, sonunda söner
		if (K.bHeavy) { Heavy = FMath::Max(Heavy, E); Light = FMath::Max(Light, 0.45f * E); } else { Light = FMath::Max(Light, E); }
		K.Left -= Dt; if (K.Left <= 0.f) { Knocks.RemoveAt(i); }
	}
	if (bOff) { Knocks.Reset(); Heavy = Light = 0.f; }
	Heavy = Heavy < 0.03f ? 0.f : FMath::Min(Heavy, 1.f); Light = Light < 0.03f ? 0.f : FMath::Min(Light, 1.f);
	SentFor += Dt;
	const bool bStop = Heavy + Light <= 0.f && SentHeavy + SentLight > 0.f;
	if (Processor && Processor->Sony.IsOpen())
	{
		if (bStop || FMath::Abs(Heavy - SentHeavy) > 0.012f || FMath::Abs(Light - SentLight) > 0.012f || (SentFor > 1.f && Heavy + Light > 0.f)) { if (Processor->Sony.Rumble(Heavy, Light)) { SentHeavy = Heavy; SentLight = Light; SentFor = 0.f; } }
		return;
	}
	SentHeavy = Heavy; SentLight = Light;
	APlayerController* PC = !bOff && W ? W->GetFirstPlayerController() : nullptr; if (!PC) { return; }
	const float Hold = Dt * 1.5f + 0.01f;      // bir sonraki kareye kadar; üst üste gelenlerin en güçlüsü duyulur
	if (Heavy > 0.f) { PC->PlayDynamicForceFeedback(Heavy, Hold, true, false, true, false); }
	if (Light > 0.f) { PC->PlayDynamicForceFeedback(Light, Hold, false, true, false, true); }
}

bool UA9GamepadSubsystem::TestSony(const uint8* Report, int32 Bytes, uint16 Product)
{
	FA9SonyState S;
	if (!Processor || !FSlateApplication::IsInitialized() || !A9Gamepad::ParseSony(Report, Bytes, Product, S)) { return false; }
	Processor->Send(FSlateApplication::Get(), S);
	return true;
}

void UA9GamepadSubsystem::Tick(float)
{
	const float Dt = FMath::Min(static_cast<float>(FApp::GetDeltaTime()), 0.1f);
	Rescan -= Dt;
	if (Rescan <= 0.f && Processor)
	{
		Rescan = 3.f;
		const bool bWas = Processor->Sony.IsOpen();
		GPlayStation = Processor->Sony.Scan();
		if (!bWas && Processor->Sony.IsOpen()) { GPad = true; }
		if (bWas && !Processor->Sony.IsOpen()) { PadLost(); }
	}
	Feel(Dt); Mix(Dt);
	if (CVarTrace.GetValueOnGameThread() && (TraceIn -= Dt) <= 0.f) { TraceIn = 0.25f; UE_LOG(LogA9Gamepad, Display, TEXT("[A9] TITRESIM cikis agir %.2f hafif %.2f surekli %.2f vurus %d"), SentHeavy, SentLight, Hum, Knocks.Num()); }
}

void UA9GamepadSubsystem::Feel(float Dt)
{
	UWorld* W = GetWorld();
	if (!W || !W->IsGameWorld() || W->IsPaused()) { return; }
	const UA9MenuSubsystem* Menu = W->GetSubsystem<UA9MenuSubsystem>();
	if (Menu && Menu->IsMenuOpen()) { return; }
	if (!Craft.IsValid()) { const APlayerController* PC = W->GetFirstPlayerController(); Craft = PC && PC->GetPawn() ? ASpacecraftActor::FindOwningSpacecraft(PC->GetPawn()) : nullptr; bWasLanded = !Craft.IsValid() || Craft->HasLanded(); bWasAlarm = false; }
	const ASpacecraftActor* C = Craft.Get();
	const USpacecraftFlightComponent* F = C ? C->FindComponentByClass<USpacecraftFlightComponent>() : nullptr;
	if (!F) { return; }
	// Ana motor: ateşlemede bir vuruş, sonra itkiyle büyüyen hafif titreşim.
	const float Thrust = F->GetActualThrottle();
	if (Thrust > 0.02f && WasThrust <= 0.02f) { A9Gamepad::Kick(this, 0.6f, 0.35f); }
	if (Thrust > 0.02f) { SetHum(0.10f + 0.45f * Thrust); }
	// Küçük iticiler: her ateşlemede tek kısa vuruş. Basılı tutulurken sürekli titremez (sahibin isteği, 25 Aralık 2026).
	const float Rcs = F->GetRCSActivity();
	RcsQuiet += Dt;
	if (Rcs > 0.35f && !bWasRcs && RcsQuiet > 0.5f && Thrust <= 0.02f && !C->HasLanded()) { A9Gamepad::Kick(this, 0.10f, 0.05f, false); }
	bWasRcs = Rcs > 0.2f;
	if (bWasRcs) { RcsQuiet = 0.f; }
	WasThrust = Thrust;
	// Temas: vuruş, son düşey hızla büyür.
	const float Sink = FMath::Max(-static_cast<float>(C->GetVelocity().Z) * 0.01f, 0.f);
	if (C->HasLanded() && !bWasLanded) { A9Gamepad::Kick(this, FMath::Clamp(0.25f + WasSink * 0.22f, 0.f, 1.f), 0.22f + FMath::Min(WasSink, 3.f) * 0.08f); }
	bWasLanded = C->HasLanded();
	WasSink = FMath::Max(Sink, WasSink - Dt * 8.f);
	const UCautionWarningComponent* CW = Craft->GetCautionWarningComponent();
	const bool bAlarm = CW && CW->IsMasterAlarmActive();
	if (bAlarm && !bWasAlarm) { A9Gamepad::Kick(this, 0.7f, 0.4f); }
	bWasAlarm = bAlarm;
}

FString UA9GamepadSubsystem::Report() const
{
	const ASpacecraftActor* Ship = Craft.Get();
	const float Lean = Ship ? FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(Ship->GetActorUpVector().Z, -1.0, 1.0))) : 0.f;
	const UPrimitiveComponent* Hull = Ship ? Cast<UPrimitiveComponent>(Ship->GetRootComponent()) : nullptr;
	return FString::Printf(TEXT("egim %.1f donus %.2f der/s gaz kolu %.2f | "), Lean, Hull ? Hull->GetPhysicsAngularVelocityInDegrees().Size() : 0.0, Ship ? Ship->GetThrottleLever() : 0.f) + FString::Printf(TEXT("etkin %d ps %d sony %d | sol %.3f %.3f -> %.3f %.3f | sag %.3f %.3f -> %.3f %.3f | tetik %.2f %.2f | olay %d titresim %d son %.2f kopma %d | ucus %d donus %.2f gaz %.2f"),
		GPad ? 1 : 0, A9Gamepad::IsPlayStation() ? 1 : 0, Processor && Processor->Sony.IsOpen() ? 1 : 0,
		Processor ? Processor->Raw[0].X : 0.f, Processor ? Processor->Raw[0].Y : 0.f, Processor ? Processor->Now[0].X : 0.f, Processor ? Processor->Now[0].Y : 0.f,
		Processor ? Processor->Raw[1].X : 0.f, Processor ? Processor->Raw[1].Y : 0.f, Processor ? Processor->Now[1].X : 0.f, Processor ? Processor->Now[1].Y : 0.f,
		Processor ? Processor->TrigSent[0] : 0.f, Processor ? Processor->TrigSent[1] : 0.f, Processor ? Processor->NumEvents : 0, NumKicks, LastKick, NumLost,
		A9Gamepad::FlightControl(), A9Gamepad::RotationScale(), A9Gamepad::ThrottleScale());
}

static FAutoConsoleCommandWithWorldAndArgs CmdA9Kumanda(TEXT("a9.Kumanda"), TEXT("Test: a9.Kumanda durum | orta | koptu"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& A, UWorld* W)
	{
		UA9GamepadSubsystem* G = W && W->GetGameInstance() ? W->GetGameInstance()->GetSubsystem<UA9GamepadSubsystem>() : nullptr;
		if (!G) { return; }
		if (A.Num() && A[0] == TEXT("orta")) { G->Calibrate(); }
		else if (A.Num() && A[0] == TEXT("koptu")) { G->PadLost(); }
		UE_LOG(LogA9Gamepad, Display, TEXT("[A9] KUMANDA %s"), *G->Report());
	}));
