// Aether9 Mars Master Surface Shader Snippet (UE5 Custom Node / HLSL)
// Blends exposed basalt bedrock on steep slopes with wind-deposited ochre dust on flats.
// Designed for single-pass ALU efficiency on AMD RX 560X 4GB (no parallax occlusion loop).

float3 BlendMartianDust(
    float3 RockAlbedo,
    float3 DustAlbedo,
    float3 WorldNormal,
    float DustCoverage,    // 0.0 - 1.0 material instance parameter
    float SlopeSharpness   // typical: 6.0 - 12.0
)
{
    float upDot = saturate(WorldNormal.z); // UE5 Z-up
    float slopeMask = pow(upDot, SlopeSharpness);
    float mask = saturate(slopeMask * DustCoverage * 1.35);
    return lerp(RockAlbedo, DustAlbedo, mask);
}
