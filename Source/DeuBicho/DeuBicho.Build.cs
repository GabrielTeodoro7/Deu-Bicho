using UnrealBuildTool;
public class DeuBicho : ModuleRules {
 public DeuBicho(ReadOnlyTargetRules Target) : base(Target) {
 PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
 PublicDependencyModuleNames.AddRange(new string[] {"Core","CoreUObject","Engine","InputCore","AIModule","NavigationSystem","EnhancedInput","Slate","SlateCore", "PhysicsCore", "ImageCore","Voice","Sockets"});
 }
}