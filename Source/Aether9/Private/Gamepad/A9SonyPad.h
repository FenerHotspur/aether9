// A9SonyPad.h
// DualShock 4 ve DualSense'i Windows'tan doğrudan okur (XInput bu kumandaları görmez). Yalnız hiç XInput kumandası
// bağlı değilken çalışır; Steam Input ya da DS4Windows sanal bir Xbox kumandası açtıysa çift girdi olmaz.
#pragma once

#include "Gamepad/A9Gamepad.h"
#include "Haptics/A9HapticCore.h"

class FA9SonyPad
{
public:
	~FA9SonyPad() { Close(); }
	/** Bağlı aygıtları tarar. Dönüş: bir Sony kumandası takılı mı? */
	bool Scan();
	/** Yeni rapor geldiyse durumu doldurur. */
	bool Poll(FA9SonyState& Out);
	/** Yazıldıysa true. Önceki yazma sürüyorsa false: çağıran bir sonraki karede yeniden dener (dur komutu kaybolmaz). */
	bool Send(const A9Haptic::FOut& Out);
	/** Tetiklerinin direnci ayarlanabilen kumanda (DualSense, DualSense Edge) ve USB ile bağlı. */
	bool HasTriggers() const { return Device && bUsb && (Product == 0x0CE6 || Product == 0x0DF2); }
	bool IsOpen() const { return Device != nullptr; }
	bool IsUsb() const { return bUsb; }
	uint16 GetProduct() const { return Product; }
	void Close();

private:
	bool StartRead();
	void* Device = nullptr;
	void* ReadState = nullptr;    // OVERLAPPED
	void* WriteState = nullptr;
	uint8 Buffer[100] = {};
	uint8 Out48[64] = {};
	bool bPending = false, bUsb = false, bWriting = false;
	uint16 Product = 0;
};
