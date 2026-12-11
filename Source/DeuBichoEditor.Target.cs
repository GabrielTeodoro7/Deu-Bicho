using UnrealBuildTool;
public class DeuBichoEditorTarget : TargetRules {
 public DeuBichoEditorTarget(TargetInfo Target) : base(Target) {
 Type = TargetType.Editor; DefaultBuildSettings = BuildSettingsVersion.V5; ExtraModuleNames.Add("DeuBicho");
 }
}