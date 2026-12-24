// Aether9 UE5 Material Editor Custom Node: MF_ProgressiveDustAccumulation
// Inputs: WorldNormal (float3), DustMaskSample (float), SurfaceAccumulation (float), DustColor (float3), BaseColor (float3)
// Outputs: float4(BlendedColor.rgb, RoughnessOverride)
float upFacing = saturate(dot(normalize(WorldNormal), float3(0.0, 0.0, 1.0)));
float deposit = saturate(upFacing * SurfaceAccumulation * (0.45 + 0.85 * DustMaskSample));
float3 outColor = lerp(BaseColor, DustColor, deposit);
float outRough = lerp(0.28, 0.92, deposit); // Smooth glass/solar cell -> matte oxide/regolith dust
return float4(outColor, outRough);
