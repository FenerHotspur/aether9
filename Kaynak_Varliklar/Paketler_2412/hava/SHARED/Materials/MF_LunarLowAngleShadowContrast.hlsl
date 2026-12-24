// Aether9 UE5 Material Editor Custom Node: MF_LunarLowAngleShadowContrast
// Airless lunar surface helper: suppresses ambient sky-fill assumptions and boosts low-angle back-scattering rim
// Inputs: NormalWS (float3), ViewDirWS (float3), SunDirWS (float3), Roughness (float)
// Outputs: float (OppositionSurgeFactor)
float cosPhase = saturate(dot(normalize(ViewDirWS), normalize(SunDirWS)));
// Seeliger / Hapke-inspired opposition surge approximation for fine lunar regolith (45-100 um)
float opposition = 1.0 + 0.65 * pow(cosPhase, 12.0) * saturate(Roughness);
return opposition;
