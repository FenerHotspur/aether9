// A9EditorPropertyTools.cpp

#include "EarthReturn/A9EditorPropertyTools.h"

#include "NiagaraSystem.h"
#include "UObject/UObjectHash.h"
#include "UObject/UnrealType.h"

TArray<FString> UA9EditorPropertyTools::DescribeObject(UObject* Object, bool bOnlyChanged)
{
	TArray<FString> Out;
#if WITH_EDITOR
	if (!Object) { return Out; }
	const UObject* Def = Object->GetClass()->GetDefaultObject();
	for (TFieldIterator<FProperty> It(Object->GetClass()); It; ++It)
	{
		if (bOnlyChanged && It->Identical_InContainer(Object, Def)) { continue; }
		FString V;
		It->ExportTextItem_InContainer(V, Object, nullptr, Object, PPF_None);
		Out.Add(FString::Printf(TEXT("%s (%s) = %s"), *It->GetName(), *It->GetCPPType(), *V.Left(1500)));
	}
#endif
	return Out;
}

TArray<UObject*> UA9EditorPropertyTools::GetSubObjects(UObject* Object)
{
	TArray<UObject*> Out;
#if WITH_EDITOR
	if (Object) { GetObjectsWithOuter(Object, Out, true); }
#endif
	return Out;
}

FString UA9EditorPropertyTools::GetPropertyText(UObject* Object, const FString& PropertyName)
{
	FString V;
#if WITH_EDITOR
	if (const FProperty* P = Object ? Object->GetClass()->FindPropertyByName(*PropertyName) : nullptr)
	{
		P->ExportTextItem_InContainer(V, Object, nullptr, Object, PPF_None);
	}
#endif
	return V;
}

bool UA9EditorPropertyTools::SetPropertyText(UObject* Object, const FString& PropertyName, const FString& Value)
{
#if WITH_EDITOR
	FProperty* P = Object ? Object->GetClass()->FindPropertyByName(*PropertyName) : nullptr;
	if (!P) { return false; }
	Object->Modify();
	Object->PreEditChange(P);
	const bool bOk = P->ImportText_InContainer(*Value, Object, Object, PPF_None) != nullptr;
	FPropertyChangedEvent Event(P, EPropertyChangeType::ValueSet);
	Object->PostEditChangeProperty(Event);
	Object->MarkPackageDirty();
	return bOk;
#else
	return false;
#endif
}

bool UA9EditorPropertyTools::CompileNiagara(UObject* System)
{
#if WITH_EDITOR
	if (UNiagaraSystem* S = Cast<UNiagaraSystem>(System))
	{
		S->RequestCompile(true);
		S->WaitForCompilationComplete(true, false);
		S->MarkPackageDirty();
		return S->IsValid();
	}
#endif
	return false;
}
