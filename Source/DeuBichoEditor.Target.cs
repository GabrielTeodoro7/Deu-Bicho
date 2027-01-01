using UnrealBuildTool;
public class DeuBichoEditorTarget : TargetRules {
 public DeuBichoEditorTarget(TargetInfo Target) : base(Target) {
 Type = TargetType.Editor; DefaultBuildSettings = BuildSettingsVersion.Latest; IncludeOrderVersion = EngineIncludeOrderVersion.Latest; ExtraModuleNames.Add("DeuBicho");
 }
}