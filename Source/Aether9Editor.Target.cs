// Aether9Editor.Target.cs — editör hedefi

using UnrealBuildTool;
using System.Collections.Generic;

public class Aether9EditorTarget : TargetRules
{
	public Aether9EditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Aether9");
	}
}
