using UnrealBuildTool;
public class DeuBicho : ModuleRules {
 public DeuBicho(ReadOnlyTargetRules Target) : base(Target) {
 PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
 PublicDependencyModuleNames.AddRange(new string[] {"Core","CoreUObject","Engine","InputCore","AIModule","NavigationSystem","EnhancedInput","Slate","SlateCore", "PhysicsCore", "ImageCore","Voice","MediaAssets", "AudioMixer","Sockets","HairStrandsCore"});
 PrivateDependencyModuleNames.AddRange(new string[] {"RenderCore","RHI","MeshDescription","DataflowCore","DataflowEngine","Niagara"}); // what the headers of the hair plugin pull in
 if (Target.bBuildEditor) PrivateDependencyModuleNames.Add("AssetRegistry"); // MartFur::Grow
 }
}