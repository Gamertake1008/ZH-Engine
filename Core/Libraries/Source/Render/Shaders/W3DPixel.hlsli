// W3DPixel.hlsli
// What every pixel of the material shader (W3DMaterial.hlsl) and of the effects drawn over
// a W3D material gets after its colour: the alpha test and the fog of the applied ShaderClass
// (DX8Wrapper::Apply_Shader). The constants are filled by w3dMaterialConstants.

cbuffer PixelConstants : register(b1)
{
	int4 shading;        // primary gradient, detail colour, detail alpha, texturing
	int4 flags;          // has texture 0, has texture 1, add specular, fog
	float4 fogColor;
	float4 bumpMatrix;   // 00, 01, 10, 11
	float4 bumpLuminance; // scale, offset
	float4 alphaReference; // reference / 255: 0x60, lower while a mesh fades out; compare in 8 bits (1) or as float (0)
	int4 trilinear;      // stage 0, stage 1: MIPFILTER LINEAR, mixed in sampleStage
	int4 coloring;       // x: stage 0 selects the texture factor (WW3D::Enable_Coloring)
	float4 textureFactor; // TEXTUREFACTOR
	float4 missingTexture; // what stage 1 reads without texture: alpha 0 on AMD, 1 on NVIDIA (render::missingTextureAlpha)
};

/// The alpha test of DX8Wrapper::Apply_Shader: a pixel passes when alpha >= reference. How
/// exactly Direct3D 8 compares depends on the card (render::alphaTestIn8Bits): on NVIDIA as
/// the 8 bits it would write, on AMD more exactly, as the float.
bool alphaTestDrops(float alpha)
{
	bool drops = alpha < alphaReference.x;
	[branch] if (alphaReference.y != 0.0)
		drops = round(saturate(alpha) * 255.0) < round(alphaReference.x * 255.0);
	return drops;
}

/// A texture stage read as Direct3D 8 read it. With MIPFILTER LINEAR (trilinear) the two
/// mip levels around the level of detail are each filtered by the sampler (MINFILTER) and
/// mixed here by the fraction of the level of detail. The Direct3D 11 driver mixes them
/// with a shortened blend on AMD (one level only near whole levels, steeper in between);
/// Direct3D 8 mixed linearly. materialtest --scene mipfilter shows both. Only on AMD
/// (render::mixLevelsInShader): elsewhere mixLevels is 0 and the sampler mixes.
/// Magnified (level of detail <= 0) the sampler reads as it is (MAGFILTER).
float4 sampleStage(Texture2D t, SamplerState s, float2 uv, int mixLevels)
{
	float4 result;
	[branch] if (mixLevels != 0)
	{
		const float lod = t.CalculateLevelOfDetailUnclamped(s, uv);
		uint width, height, levels;
		t.GetDimensions(0, width, height, levels);
		const float last = float(levels - 1);
		const float l = clamp(lod, 0.0f, last);
		const float l0 = floor(l);
		if (lod > 0.0f)
			result = lerp(t.SampleLevel(s, uv, l0), t.SampleLevel(s, uv, min(l0 + 1.0f, last)), l - l0);
		else
			result = t.Sample(s, uv);
	}
	else
	{
		result = t.Sample(s, uv);
	}
	return result;
}

/// Linear fog: fog = 1 keeps the colour, 0 is the fog colour.
float3 applyFog(float3 rgb, float fogFactor)
{
	if (flags.w != 0)
		return lerp(fogColor.rgb, rgb, fogFactor);
	return rgb;
}
