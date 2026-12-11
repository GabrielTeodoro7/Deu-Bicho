using UnrealBuildTool;
public class DeuBichoTarget : TargetRules {
 public DeuBichoTarget(TargetInfo Target) : base(Target) {
 Type = TargetType.Game; DefaultBuildSettings = BuildSettingsVersion.V5; ExtraModuleNames.Add("DeuBicho");
 }
}