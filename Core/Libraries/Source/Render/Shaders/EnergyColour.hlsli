// EnergyColour.hlsli
// The colour of the player in the effects of energy (Shield, Dome, Rail, Ground). The game packs it into a whole
// number, 5 + 6 + 5 bits (GameClient/EnergyColour.h, packEnergyColour). Its strongest part is always 1.

float3 unpackEnergyColour(float packedColour)
{
	const uint c = (uint)(packedColour + 0.5f);
	return float3((c >> 11) & 31, (c >> 5) & 63, c & 31) / float3(31.0f, 63.0f, 31.0f);
}

/// Towards white where it is hottest, but it keeps a touch of the colour.
float3 heatEnergyColour(float3 colour, float white, float whitest)
{
	return lerp(colour, 1.0f, saturate(white) * whitest);
}
