// Aether9 SHADOWLINE-14 UE5 Material Editor Custom Node: MF_Lunar_CryoFrost_PSR
// Purpose: Blends matte lunar regolith into subtle glittering water-ice frost crystals inside 30-50 K PSRs.
// Inputs:
//   RegolithColor  (float3) - Base gray regolith albedo
//   FrostNoise     (float)  - High-frequency crystal sparkle noise (0..1)
//   ShadowMask     (float)  - 0..1 (1.0 inside permanently shadowed crater floor)
//   ViewDirWS      (float3) - Normalized view direction
//   LightDirWS     (float3) - Normalized rover headlight direction
// Output: float4(AlbedoRGB, Roughness)

float frostCoverage = saturate(ShadowMask) * smoothstep(0.42, 0.85, FrostNoise);
float3 iceColor = float3(0.76, 0.82, 0.88);
float3 finalColor = lerp(RegolithColor, iceColor, frostCoverage * 0.55);

// Tiny specular glints when headlight aligns closely with ice micro-facets
float glint = pow(saturate(dot(normalize(ViewDirWS), normalize(LightDirWS))), 24.0) * frostCoverage;
float finalRough = lerp(0.92, 0.24, saturate(frostCoverage * 0.75 + glint));
return float4(finalColor, finalRough);
