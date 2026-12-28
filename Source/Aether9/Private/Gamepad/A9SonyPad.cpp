// A9SonyPad.cpp

#include "A9SonyPad.h"

#if PLATFORM_WINDOWS
#include "Windows/AllowWindowsPlatformTypes.h"
#include <windows.h>
#include <Xinput.h>
#include "Windows/HideWindowsPlatformTypes.h"
#endif

DEFINE_LOG_CATEGORY_STATIC(LogA9Sony, Log, All);

namespace A9Gamepad
{
	bool ParseSony(const uint8* R, int32 Bytes, uint16 Product, FA9SonyState& S)
	{
		if (!R || Bytes < 10) { return false; }
		const bool bSense = Product == 0x0CE6 || Product == 0x0DF2;
		const uint8* D = nullptr;   // eksenlerin başı
		bool bWide = false;         // DualSense uzun düzeni: tetikler düğmelerden önce
		if (R[0] == 0x01) { D = R + 1; bWide = bSense && Bytes == 64; }
		else if (R[0] == 0x31 && bSense && Bytes >= 12) { D = R + 2; bWide = true; }
		else if (R[0] == 0x11 && !bSense && Bytes >= 12) { D = R + 3; }
		else { return false; }
		auto Stick = [](uint8 V) { return FMath::Clamp((static_cast<float>(V) - 127.5f) / 127.5f, -1.f, 1.f); };
		S.Axis[0] = Stick(D[0]); S.Axis[1] = -Stick(D[1]); S.Axis[2] = Stick(D[2]); S.Axis[3] = -Stick(D[3]);
		const uint8* B = bWide ? D + 7 : D + 4;
		S.Axis[4] = (bWide ? D[4] : D[7]) / 255.f;
		S.Axis[5] = (bWide ? D[5] : D[8]) / 255.f;
		uint32 M = 0;
		auto Put = [&M](EButton K, bool bOn) { if (bOn) { M |= 1u << K; } };
		const uint8 Hat = B[0] & 0x0F;
		Put(DUp, Hat == 7 || Hat == 0 || Hat == 1); Put(DRight, Hat >= 1 && Hat <= 3); Put(DDown, Hat >= 3 && Hat <= 5); Put(DLeft, Hat >= 5 && Hat <= 7);
		Put(FaceLeft, (B[0] & 0x10) != 0); Put(FaceDown, (B[0] & 0x20) != 0); Put(FaceRight, (B[0] & 0x40) != 0); Put(FaceUp, (B[0] & 0x80) != 0);
		Put(L1, (B[1] & 0x01) != 0); Put(R1, (B[1] & 0x02) != 0); Put(Share, (B[1] & 0x10) != 0); Put(Options, (B[1] & 0x20) != 0); Put(L3, (B[1] & 0x40) != 0); Put(R3, (B[1] & 0x80) != 0);
		Put(L2, S.Axis[4] > 0.12f); Put(R2, S.Axis[5] > 0.12f);
		S.Buttons = M;
		return true;
	}
}

#if PLATFORM_WINDOWS

namespace
{
	bool AnyXInput()
	{
		using FGet = DWORD(WINAPI*)(DWORD, XINPUT_STATE*);
		static FGet Get = []() -> FGet
		{
			const HMODULE L = ::LoadLibraryW(L"xinput1_4.dll");
			return L ? reinterpret_cast<FGet>(reinterpret_cast<void*>(::GetProcAddress(L, "XInputGetState"))) : nullptr;
		}();
		if (!Get) { return false; }
		for (DWORD i = 0; i < 4; ++i) { XINPUT_STATE S; FMemory::Memzero(S); if (Get(i, &S) == ERROR_SUCCESS) { return true; } }
		return false;
	}
}

bool FA9SonyPad::Scan()
{
	UINT Num = 0;
	if (::GetRawInputDeviceList(nullptr, &Num, sizeof(RAWINPUTDEVICELIST)) != 0 || Num == 0) { Close(); return false; }
	TArray<RAWINPUTDEVICELIST> List;
	List.SetNumZeroed(static_cast<int32>(Num) + 4);
	Num = static_cast<UINT>(List.Num());
	const UINT Got = ::GetRawInputDeviceList(List.GetData(), &Num, sizeof(RAWINPUTDEVICELIST));
	if (Got == static_cast<UINT>(-1)) { return Device != nullptr; }
	for (UINT i = 0; i < Got; ++i)
	{
		if (List[i].dwType != RIM_TYPEHID) { continue; }
		RID_DEVICE_INFO Info;
		FMemory::Memzero(Info);
		Info.cbSize = sizeof(Info);
		UINT Size = sizeof(Info);
		if (static_cast<int32>(::GetRawInputDeviceInfoW(List[i].hDevice, RIDI_DEVICEINFO, &Info, &Size)) <= 0) { continue; }
		const uint16 P = static_cast<uint16>(Info.hid.dwProductId);
		if (Info.hid.dwVendorId != 0x054C || Info.hid.usUsagePage != 1 || Info.hid.usUsage != 5) { continue; }
		if (P != 0x05C4 && P != 0x09CC && P != 0x0CE6 && P != 0x0DF2) { continue; }
		Product = P;
		if (Device) { return true; }
		static const bool bTest = FParse::Param(FCommandLine::Get(), TEXT("A9TestKayit")); if (bTest) { return true; }      // sınama penceresinde sanal el sürer; masadaki gerçek kumanda ölçüme karışmaz (28 Aralık 22:07)
		if (AnyXInput()) { return true; }   // sanal ya da gerçek Xbox kumandası var: yalnız düğme adları değişir
		WCHAR Path[512] = {};
		UINT Chars = 511;
		if (static_cast<int32>(::GetRawInputDeviceInfoW(List[i].hDevice, RIDI_DEVICENAME, Path, &Chars)) <= 0) { return true; }
		HANDLE H = ::CreateFileW(Path, GENERIC_READ | GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING, FILE_FLAG_OVERLAPPED, nullptr);
		if (H == INVALID_HANDLE_VALUE) { return true; }
		Device = H;
		OVERLAPPED* R = new OVERLAPPED(); R->hEvent = ::CreateEventW(nullptr, 1, 0, nullptr); ReadState = R;
		OVERLAPPED* W = new OVERLAPPED(); W->hEvent = ::CreateEventW(nullptr, 1, 0, nullptr); WriteState = W;
		UE_LOG(LogA9Sony, Display, TEXT("[A9] Sony kumandası açıldı (%04X)"), P);
		return true;
	}
	Close();
	return false;
}

bool FA9SonyPad::StartRead()
{
	OVERLAPPED* O = static_cast<OVERLAPPED*>(ReadState);
	::ResetEvent(O->hEvent);
	if (::ReadFile(static_cast<HANDLE>(Device), Buffer, sizeof(Buffer), nullptr, O) || ::GetLastError() == ERROR_IO_PENDING) { bPending = true; return true; }
	Close();
	return false;
}

bool FA9SonyPad::Poll(FA9SonyState& Out)
{
	if (!Device) { return false; }
	bool bNew = false;
	for (int32 i = 0; i < 16; ++i)   // kuyruktaki eski raporları atla, sonuncuyu kullan
	{
		if (!bPending && !StartRead()) { return bNew; }
		DWORD Bytes = 0;
		if (!::GetOverlappedResult(static_cast<HANDLE>(Device), static_cast<OVERLAPPED*>(ReadState), &Bytes, 0))
		{
			if (::GetLastError() != ERROR_IO_INCOMPLETE) { Close(); }
			return bNew;
		}
		bPending = false;
		bUsb = Bytes == 64;
		if (A9Gamepad::ParseSony(Buffer, static_cast<int32>(Bytes), Product, Out)) { bNew = true; }
	}
	return bNew;
}

bool FA9SonyPad::Send(const A9Haptic::FOut& Out)
{
	if (!Device || !bUsb) { return true; }   // Bluetooth raporu ek denetim kodu ister; desteklenmiyor
	OVERLAPPED* O = static_cast<OVERLAPPED*>(WriteState);
	DWORD Done = 0;
	if (bWriting && !::GetOverlappedResult(static_cast<HANDLE>(Device), O, &Done, 0) && ::GetLastError() == ERROR_IO_INCOMPLETE) { return false; }
	FMemory::Memzero(Out48);
	const uint8 H = static_cast<uint8>(FMath::Clamp(Out.Heavy, 0.f, 1.f) * 255.f), L = static_cast<uint8>(FMath::Clamp(Out.Light, 0.f, 1.f) * 255.f);
	DWORD Size = 48;
	if (Product == 0x0CE6 || Product == 0x0DF2) { Out48[0] = 0x02; Out48[1] = 0x03 | 0x04 | 0x08; Out48[3] = L; Out48[4] = H; A9Haptic::Encode(Out.R, Out48 + 11); A9Haptic::Encode(Out.L, Out48 + 22); if (Product == 0x0DF2) { Size = 64; } }
	else { Out48[0] = 0x05; Out48[1] = 0x01; Out48[4] = L; Out48[5] = H; Size = 32; }
	::ResetEvent(O->hEvent);
	bWriting = ::WriteFile(static_cast<HANDLE>(Device), Out48, Size, nullptr, O) || ::GetLastError() == ERROR_IO_PENDING;
	return true;
}

void FA9SonyPad::Close()
{
	if (!Device) { return; }
	OVERLAPPED* R = static_cast<OVERLAPPED*>(ReadState);
	OVERLAPPED* W = static_cast<OVERLAPPED*>(WriteState);
	::CancelIoEx(static_cast<HANDLE>(Device), nullptr);
	DWORD Done = 0;
	if (bPending) { ::GetOverlappedResult(static_cast<HANDLE>(Device), R, &Done, 1); }
	if (bWriting) { ::GetOverlappedResult(static_cast<HANDLE>(Device), W, &Done, 1); }
	bWriting = false; Send(A9Haptic::FOut()); if (bWriting && !::GetOverlappedResultEx(static_cast<HANDLE>(Device), W, &Done, 60, 0)) { ::CancelIoEx(static_cast<HANDLE>(Device), nullptr); ::GetOverlappedResult(static_cast<HANDLE>(Device), W, &Done, 1); }      // kumanda titrerken bırakılmaz
	::CloseHandle(static_cast<HANDLE>(Device));
	::CloseHandle(R->hEvent); ::CloseHandle(W->hEvent);
	delete R; delete W;
	Device = nullptr; ReadState = nullptr; WriteState = nullptr; bPending = false; bWriting = false;
	UE_LOG(LogA9Sony, Display, TEXT("[A9] Sony kumandası kapandı"));
}

#else

bool FA9SonyPad::Scan() { return false; }
bool FA9SonyPad::StartRead() { return false; }
bool FA9SonyPad::Poll(FA9SonyState&) { return false; }
bool FA9SonyPad::Send(const A9Haptic::FOut&) { return true; }
void FA9SonyPad::Close() {}

#endif
