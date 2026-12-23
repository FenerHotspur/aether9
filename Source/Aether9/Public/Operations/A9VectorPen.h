// A9VectorPen.h
// Vektör çizim kalemi: tüp ekranın ışınlı çizgisi ve çizim masasının mürekkebi. Bütün çizgiler tek üçgen listesinde toplanır (tek çizim çağrısı).
#pragma once

#include "CoreMinimal.h"

class UCanvas;
struct FCanvasUVTri;

class AETHER9_API FA9VectorPen
{
public:
	/** Glow > 0: çizginin çevresinde ışıma (ekran). 0: mürekkep. */
	FA9VectorPen(float InScale, float InWidth, float InGlow) : Scale(InScale), Width(InWidth), Glow(InGlow) {}

	void Line(const FVector2D& A, const FVector2D& B, const FLinearColor& C, float W = 1.f);
	void Path(const TArray<FVector2D>& P, const FLinearColor& C, float W = 1.f, bool bClosed = false);
	void Dash(const FVector2D& A, const FVector2D& B, const FLinearColor& C, float On, float Off, float W = 1.f);
	void Circle(const FVector2D& O, float R, const FLinearColor& C, float W = 1.f, float From = 0.f, float To = 360.f);
	void Box(float X, float Y, float W, float H, const FLinearColor& C, float Thick = 1.f);
	void Fill(float X, float Y, float W, float H, const FLinearColor& C);
	void Quad(const FVector2D& A, const FVector2D& B, const FVector2D& C, const FVector2D& D, const FLinearColor& Ca, const FLinearColor& Cb);
	/** Size: büyük harf yüksekliği. Align 0 sol, 1 orta, 2 sağ. Shake: el yazısı titremesi. Dönüş: genişlik. */
	float Text(const FString& T, float X, float Y, float Size, const FLinearColor& C, int32 Align = 0, float W = 1.f, float Shake = 0.f);
	static float Wide(const FString& T, float Size);
	/** Sözcüklerden böler. Dönüş: bir sonraki satırın Y'si. */
	float Wrap(const FString& T, float X, float Y, float Room, float Size, float Step, const FLinearColor& C, float Shake = 0.f);
	/** Kâğıt gibi döndürülmüş yerel düzlem: sonraki çizimler O çevresinde döner. */
	void Push(const FVector2D& O, float Deg) { Origin = O; Cos = FMath::Cos(FMath::DegreesToRadians(Deg)); Sin = FMath::Sin(FMath::DegreesToRadians(Deg)); }
	void Pop() { Origin = FVector2D::ZeroVector; Cos = 1.f; Sin = 0.f; }
	void Flush(UCanvas* Canvas, bool bAdd);
	int32 Num() const;

private:
	FVector2D Map(const FVector2D& P) const { return (Origin + FVector2D(P.X * Cos - P.Y * Sin, P.X * Sin + P.Y * Cos)) * Scale; }
	void Tri(const FVector2D& A, const FVector2D& B, const FVector2D& C, const FLinearColor& Ca, const FLinearColor& Cb, const FLinearColor& Cc);
	void Strip(const FVector2D& A, const FVector2D& B, float Half, const FLinearColor& C);
	struct FV3 { FVector2D P[3]; FLinearColor C[3]; };
	TArray<FV3> List;
	float Scale, Width, Glow;
	FVector2D Origin = FVector2D::ZeroVector;
	float Cos = 1.f, Sin = 0.f;
};
