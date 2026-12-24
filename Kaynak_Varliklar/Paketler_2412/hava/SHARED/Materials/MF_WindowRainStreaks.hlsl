// Aether9 UE5 Material Editor Custom Node: MF_WindowRainStreaks
// Inputs: UV (float2), Time (float), RainIntensity (float), WindX (float)
// Outputs: float3(NormalOffset.x, NormalOffset.y, WetMask)
float2 uv = UV * float2(12.0, 6.0);
uv.x += uv.y * WindX * 0.35;
float2 cell = floor(uv);
float2 f = frac(uv) - 0.5;
float n = frac(sin(dot(cell, float2(127.1, 311.7))) * 43758.5453);
float speed = 0.6 + n * 1.4;
float yDrop = frac(Time * speed + n) - 0.5;
float xDrop = sin(Time * 2.0 + n * 18.0) * 0.18;
float d = length((f - float2(xDrop, yDrop)) * float2(1.0, 1.9));
float dropMask = smoothstep(0.16, 0.03, d) * saturate(RainIntensity);
float trailMask = smoothstep(0.08, 0.01, abs(f.x - xDrop)) * smoothstep(0.45, 0.0, f.y - yDrop) * step(yDrop, f.y) * 0.35 * saturate(RainIntensity);
float2 normalOff = normalize((f - float2(xDrop, yDrop)) + 1e-4) * dropMask * 0.25;
return float3(normalOff, saturate(dropMask + trailMask));
