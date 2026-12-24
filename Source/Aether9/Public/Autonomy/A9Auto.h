// A9Auto.h
// Otonom üs: işleri bulur, önem sırasına koyar, uygun kişiye ya da makineye verir ve sonucu üssün gerçek kurallarıyla işler.
// Yeni bir ekonomi kurmaz: onarım, bakım, kayıt, sipariş ve deney için A9Base, A9Geo ve A9Lab'ın kendi işlevlerini çağırır.
#pragma once

#include "CoreMinimal.h"
#include "Autonomy/A9AutoRecord.h"

struct FA9BaseRecord;

namespace A9Auto
{
	enum EWorker : int32 { Engineer, Doctor, Geologist, Carrier, Scout, Control, WorkerCount };
	enum EJob : uint8 { Repair, Service, CheckIn, Unload, Unpack, Cable, Commission, Order, Place, LabStart, LabRead, Survey, Field, HandOver, Analyse, Tubes, Flight, Inspect, Study, JobCount };
	enum EGoal : uint8 { KeepRunning, Expand, Science, Stores, GoalCount };
	enum ELimit : uint8 { NoOrders = 1, NoBuilding = 2, NoField = 4, NoLab = 8 };

	AETHER9_API bool IsOn(const FA9BaseRecord& B);
	/** 0 iş saati; 1 öğün, 2 kendi zamanı, 4 uyku. Hours: üs saati (panodaki saat). Üs evi de bunu kullanır. */
	AETHER9_API uint8 ShiftOf(int32 Person, double Hours);
	AETHER9_API const TCHAR* WorkerName(int32 W);
	AETHER9_API const TCHAR* GoalName(int32 G);
	/** Görevin kısa adı ve gerekçesi. */
	AETHER9_API FString Title(const FA9BaseRecord& B, const FA9AutoTask& T);
	AETHER9_API FString Reason(const FA9BaseRecord& B, const FA9AutoTask& T);
	/** Çalışan şimdi ne yapıyor (bir satır). */
	AETHER9_API FString Doing(const FA9BaseRecord& B, int32 W);
	/** Mürettebatın son işi hakkında tek cümlesi; bir kez söylenir. Boş: anlatacak bir şey yok. */
	AETHER9_API FString Tale(FA9BaseRecord& B, int32 W);
	/** Çalışanın gideceği yapı; -1: yok. */
	AETHER9_API int32 PlaceOf(const FA9BaseRecord& B, int32 W);
	AETHER9_API const FA9AutoTask* TaskOf(const FA9BaseRecord& B, int32 W);

	AETHER9_API void Tick(FA9BaseRecord& B, float Hours, TArray<FString>& Out);
	/** Üs sahnesi kapalıyken kargo aracını bilgisayar indirir. false: oyuncu bekleniyor. */
	AETHER9_API bool AutoLand(FA9BaseRecord& B);

	// ---- oyuncu
	AETHER9_API void SetMode(FA9BaseRecord& B, uint8 Mode);
	AETHER9_API void Cancel(FA9BaseRecord& B, int32 TaskId);
	AETHER9_API void First(FA9BaseRecord& B, int32 TaskId);
	AETHER9_API bool SelfTest(FString& Out);
	/** Direktifin A-G senaryoları: oyuncu hiçbir şey yapmaz, sonuç kayıttan okunur. */
	AETHER9_API bool Scenarios(FString& Out);
}
