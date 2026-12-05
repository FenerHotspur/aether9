// Aether9.Target.cs — oyun hedefi

using UnrealBuildTool;
using System.Collections.Generic;

public class Aether9Target : TargetRules
{
	public Aether9Target(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Aether9");
	}
}
