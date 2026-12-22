using UnrealBuildTool;
public class DeuBichoTarget : TargetRules {
 public DeuBichoTarget(TargetInfo Target) : base(Target) {
 Type = TargetType.Game; DefaultBuildSettings = BuildSettingsVersion.Latest; IncludeOrderVersion = EngineIncludeOrderVersion.Latest; ExtraModuleNames.Add("DeuBicho");
 }
}