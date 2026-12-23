// A9OpsBoard.h
// Duvardaki görev panosu: gerçek kayıttan çizilir (sıradaki görev, son hesap, takvim, kargo). Elle yazılmış görünür, içeriği uydurma değildir.
#pragma once

#include "CoreMinimal.h"

class FA9VectorPen;
struct FA9BaseRecord;

namespace A9OpsBoard
{
	constexpr float W = 1024.f, H = 576.f;
	struct FPhoto { float X, Y, Size, Deg; };
	/** Fotoğrafların yeri (doku kareleri bu sırayla). */
	AETHER9_API extern const FPhoto Photos[4];
	/** Fotoğraflardan önce: gölgeler. */
	AETHER9_API void Under(FA9VectorPen& P);
	AETHER9_API void Over(FA9VectorPen& P, const FA9BaseRecord& B);
	/** İçerik değişti mi: yalnız o zaman yeniden çizilir. */
	AETHER9_API uint32 Stamp(const FA9BaseRecord& B);
}
