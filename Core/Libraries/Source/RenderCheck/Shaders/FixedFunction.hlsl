// FixedFunction.hlsl
// CHECK TOOL ONLY (core_render_check), never used by the game: a reproduction of the
// Direct3D 8 fixed-function pipeline. It shows exactly what the old picture looked
// like; the real Direct3D 11 renderer uses hand-written shaders in W3D terms instead.
//
// The W3D material pipeline of the D3D8 renderer, written out as shader code:
// two texture stages with the Direct3D texture-stage operations that
// DX8Wrapper::Apply_Shader selects, vertex specular, linear vertex fog and the
// alpha test. The CPU side (ShaderBits.cpp) fills the constants.
//
// The mode values are uniform for a draw call, so the branches cost nothing
// measurable on current GPUs (every pixel takes the same path).

// StageOp (ShaderBits.h) = D3DTEXTUREOP
#define OP_DISABLE                    1
#define OP_SELECTARG1                 2
#define OP_SELECTARG2                 3
#define OP_MODULATE                   4
#define OP_MODULATE2X                 5
#define OP_MODULATE4X                 6
#define OP_ADD                        7
#define OP_ADDSIGNED                  8
#define OP_ADDSIGNED2X                9
#define OP_SUBTRACT                   10
#define OP_ADDSMOOTH                  11
#define OP_BLENDDIFFUSEALPHA          12
#define OP_BLENDTEXTUREALPHA          13
#define OP_BLENDFACTORALPHA           14
#define OP_BLENDTEXTUREALPHAPM        15
#define OP_BLENDCURRENTALPHA          16
#define OP_PREMODULATE                17
#define OP_MODULATEALPHA_ADDCOLOR     18
#define OP_MODULATECOLOR_ADDALPHA     19
#define OP_MODULATEINVALPHA_ADDCOLOR  20
#define OP_MODULATEINVCOLOR_ADDALPHA  21
#define OP_BUMPENVMAP                 22
#define OP_BUMPENVMAPLUMINANCE        23
#define OP_DOTPRODUCT3                24
#define OP_MULTIPLYADD                25
#define OP_LERP                       26

// StageArg = D3DTA_*
#define ARG_DIFFUSE        0
#define ARG_CURRENT        1
#define ARG_TEXTURE        2
#define ARG_TFACTOR        3
#define ARG_SPECULAR       4
#define ARG_SELECTMASK     0x0f
#define ARG_COMPLEMENT     0x10
#define ARG_ALPHAREPLICATE 0x20

// D3DCMPFUNC
#define CMP_NEVER        1
#define CMP_LESS         2
#define CMP_EQUAL        3
#define CMP_LESSEQUAL    4
#define CMP_GREATER      5
#define CMP_NOTEQUAL     6
#define CMP_GREATEREQUAL 7

cbuffer Transform : register(b0)
{
	float4x4 worldView;
	float4x4 projection;
	float4x4 normalMatrix;
	float fogStart;
	float fogEnd;
	int rangeFog;         // D3DRS_RANGEFOGENABLE
	int pretransformed;   // XYZRHW vertex format
	float4 viewport;      // x, y, width, height in pixels
	int d3d8PixelCenters; // rasterise like Direct3D 8 (pixel centres on integers)
	int3 transformPad;
	int4 texCoordSize0;   // components of vertex texture coordinate sets 0..3
	int4 texCoordSize1;   // sets 4..7
};

// Lighting (Lighting.h). Light types are D3DLIGHTTYPE values.
#define LIGHT_POINT       1
#define LIGHT_SPOT        2
#define LIGHT_DIRECTIONAL 3
// Colour sources are D3DMATERIALCOLORSOURCE values.
#define SOURCE_MATERIAL 0
#define SOURCE_COLOR1   1
#define SOURCE_COLOR2   2

struct LightData
{
	float4 typeSpot;    // type, cos(theta/2), cos(phi/2), falloff
	float4 diffuse;
	float4 specular;
	float4 ambient;
	float4 position;    // camera space xyz, range
	float4 direction;   // camera space, direction the light travels
	float4 attenuation; // a0, a1, a2
};

cbuffer Lighting : register(b2)
{
	int4 lightFlags;    // lighting, lightCount, normalizeNormals, specularEnable
	int4 colorSources;  // ambient, diffuse, emissive, specular
	int4 vertexFlags;   // hasDiffuse, hasSpecular, localViewer
	float4 globalAmbient;
	float4 materialDiffuse;
	float4 materialAmbient;
	float4 materialSpecular;
	float4 materialEmissive;
	float4 materialPower;
	LightData lights[4];
};

cbuffer Material : register(b1)
{
	int4 stage0c;      // stage 0 colour: op, arg1, arg2, arg0
	int4 stage0a;      // stage 0 alpha:  op, arg1, arg2, arg0
	int4 stage1c;
	int4 stage1a;
	int4 flags;        // alphaFunc (0 = off), fog, specular, texturing
	float alphaRef;
	int2 textureBound; // stage 0 / 1 has a texture
	float4 fogColor;
	float4 bumpMatrix;
	float2 bumpLuminance;
	float4 textureFactor;
	float4 unboundTexture;
};

// Texture coordinate generation and transform (TexCoords.h)
#define TCI_VERTEXUV    0
#define TCI_NORMAL      1
#define TCI_POSITION    2
#define TCI_REFLECTION  3

cbuffer TexCoords : register(b3)
{
	int4 texStage0;   // source, uvIndex, count, projected
	int4 texStage1;
	float4x4 texMatrix0;
	float4x4 texMatrix1;
	int4 texStage2;   // stages 2 and 3: for translated ps.1.1 pixel shaders (LegacyShader.h)
	int4 texStage3;
	float4x4 texMatrix2;
	float4x4 texMatrix3;
};

Texture2D texture0 : register(t0);
Texture2D texture1 : register(t1);
SamplerState sampler0 : register(s0);
SamplerState sampler1 : register(s1);

struct VSIn
{
	float4 position : POSITION;  // (x, y, z, 1), or (x, y, z, rhw) for pre-transformed vertices
	float3 normal   : NORMAL;    // missing attributes come from the defaults stream (VertexFormat.h)
	float4 diffuse  : COLOR0;
	float4 specular : COLOR1;
	float4 uv[8]    : TEXCOORD0;
};

struct VSOut
{
	float4 position : SV_Position;
	float4 diffuse  : COLOR0;
	float4 specular : COLOR1;
	float4 uv0      : TEXCOORD0;
	float4 uv1      : TEXCOORD1;
	float  fog      : FOG;
	float4 uv2      : TEXCOORD2; // stages 2 and 3 (translated pixel shaders, LegacyShader.h)
	float4 uv3      : TEXCOORD3;
};

/// Pixel shader input with D3DSHADE_FLAT: the colours of the first vertex of each
/// triangle (Direct3D 8 and Direct3D 11 both take the first one). Fog stays interpolated.
struct VSOutFlat
{
	float4 position : SV_Position;
	nointerpolation float4 diffuse  : COLOR0;
	nointerpolation float4 specular : COLOR1;
	float4 uv0      : TEXCOORD0;
	float4 uv1      : TEXCOORD1;
	float  fog      : FOG;
	float4 uv2      : TEXCOORD2;
	float4 uv3      : TEXCOORD3;
};

float4 materialColor(int source, float4 material, float4 color1, float4 color2)
{
	// A vertex colour the format does not contain falls back to the material colour.
	if (source == SOURCE_COLOR1 && vertexFlags.x != 0)
		return color1;
	if (source == SOURCE_COLOR2 && vertexFlags.y != 0)
		return color2;
	return material;
}

/// Direct3D fixed-function vertex lighting ("Mathematics of Lighting"), in camera space.
void lightVertex(float3 P, float3 N, float4 color1, float4 color2, out float4 diffuseOut, out float4 specularOut)
{
	const float4 Ca = materialColor(colorSources.x, materialAmbient, color1, color2);
	const float4 Cd = materialColor(colorSources.y, materialDiffuse, color1, color2);
	const float4 Ce = materialColor(colorSources.z, materialEmissive, color1, color2);
	const float4 Cs = materialColor(colorSources.w, materialSpecular, color1, color2);
	const float3 V = vertexFlags.z != 0 ? normalize(-P) : float3(0, 0, -1);

	float3 ambient = 0, diffuse = 0, specular = 0;
	for (int i = 0; i < lightFlags.y; ++i)
	{
		const LightData light = lights[i];
		const int type = (int)light.typeSpot.x;
		float3 L;
		float atten = 1.0f;
		if (type == LIGHT_DIRECTIONAL)
		{
			L = -light.direction.xyz;
		}
		else
		{
			const float3 toLight = light.position.xyz - P;
			const float d = length(toLight);
			if (d > light.position.w)
				continue; // outside range: no contribution, ambient included
			L = toLight / d;
			atten = 1.0f / (light.attenuation.x + light.attenuation.y * d + light.attenuation.z * d * d);
			if (type == LIGHT_SPOT)
			{
				const float rho = dot(-light.direction.xyz, L);
				if (rho <= light.typeSpot.z)
					atten = 0.0f;
				else if (rho <= light.typeSpot.y)
					atten *= pow(saturate((rho - light.typeSpot.z) / (light.typeSpot.y - light.typeSpot.z)), light.typeSpot.w);
			}
		}
		ambient += light.ambient.rgb * atten;
		const float NdotL = dot(N, L);
		if (NdotL > 0.0f)
		{
			diffuse += light.diffuse.rgb * (NdotL * atten);
			if (lightFlags.w != 0)
			{
				const float3 H = normalize(V + L);
				const float NdotH = dot(N, H);
				if (NdotH > 0.0f)
					specular += light.specular.rgb * (pow(abs(NdotH), materialPower.x) * atten);
			}
		}
	}
	diffuseOut = float4(saturate(Ce.rgb + Ca.rgb * (globalAmbient.rgb + ambient) + Cd.rgb * diffuse), Cd.a);
	specularOut = float4(saturate(Cs.rgb * specular), Cs.a);
}

/// Texture coordinate set `index` of the vertex, padded the Direct3D way: the
/// component after the last one present is 1, the rest 0. So (u, v) becomes
/// (u, v, 1, 0) and a 2D texture matrix keeps its offset in the third row.
float4 vertexTexCoord(VSIn input, int index)
{
	const float4 t = input.uv[index];
	const int size = index < 4 ? texCoordSize0[index] : texCoordSize1[index - 4];
	if (size == 1)
		return float4(t.x, 1.0f, 0.0f, 0.0f);
	if (size == 2)
		return float4(t.xy, 1.0f, 0.0f);
	if (size == 3)
		return float4(t.xyz, 1.0f);
	return t;
}

/// D3DTSS_TEXCOORDINDEX: where the texture coordinate comes from (camera space for generated ones).
float4 texCoordSource(int4 stage, VSIn input, float3 P, float3 N)
{
	if (stage.x == TCI_NORMAL)
		return float4(N, 1.0f);
	if (stage.x == TCI_POSITION)
		return float4(P, 1.0f);
	if (stage.x == TCI_REFLECTION)
	{
		const float3 E = vertexFlags.z != 0 ? normalize(P) : float3(0, 0, 1);
		return float4(E - 2.0f * dot(N, E) * N, 1.0f);
	}
	return vertexTexCoord(input, stage.y);
}

/// What reaches the pixel shader: only the components the stage outputs (COUNTn, else
/// the size of the vertex set, 3 for generated coordinates); the others are 0, the
/// fourth 1. ps.1.x texcoord shows them (materialtest --scene shaders, texcoord.pso).
float4 texCoordOutput(int4 stage, float4 tc)
{
	const int count = stage.z != 0 ? stage.z
		: stage.x != TCI_VERTEXUV ? 3
		: stage.y < 4 ? texCoordSize0[stage.y] : texCoordSize1[stage.y - 4];
	return float4(tc.x, count > 1 ? tc.y : 0.0f, count > 2 ? tc.z : 0.0f, count > 3 ? tc.w : 1.0f);
}

/// D3DTSS_TEXTURETRANSFORMFLAGS COUNTn: multiply by the texture matrix.
float4 texCoordTransform(int4 stage, float4 tc, float4x4 m)
{
	return texCoordOutput(stage, stage.z != 0 ? mul(tc, m) : tc);
}

/// D3DTTFF_PROJECTED: divide by the last used component, per pixel.
float2 texCoordProject(int4 stage, float4 tc)
{
	if (stage.w == 0)
		return tc.xy;
	const float q = stage.z == 4 ? tc.w : stage.z == 3 ? tc.z : tc.y;
	return tc.xy / q;
}

VSOut vsMain(VSIn input)
{
	VSOut output;
	if (pretransformed != 0)
	{
		// XYZRHW: position in viewport pixels, z is the final depth, no lighting, no
		// coordinate generation and no texture matrix (verified against Direct3D 8).
		// Fog comes from the specular alpha (vertex fog).
		const float w = input.position.w != 0.0f ? 1.0f / input.position.w : 1.0f;
		const float2 pixel = input.position.xy + (d3d8PixelCenters != 0 ? 0.5f : 0.0f) - viewport.xy;
		const float2 ndc = float2(pixel.x / viewport.z * 2.0f - 1.0f, 1.0f - pixel.y / viewport.w * 2.0f);
		output.position = float4(ndc, input.position.z, 1.0f) * w;
		output.diffuse = input.diffuse;
		output.specular = input.specular;
		output.uv0 = texCoordOutput(texStage0, vertexTexCoord(input, texStage0.y));
		output.uv1 = texCoordOutput(texStage1, vertexTexCoord(input, texStage1.y));
		output.uv2 = texCoordOutput(texStage2, vertexTexCoord(input, texStage2.y));
		output.uv3 = texCoordOutput(texStage3, vertexTexCoord(input, texStage3.y));
		output.fog = input.specular.a;
		return output;
	}

	float4 viewPos = mul(float4(input.position.xyz, 1.0f), worldView);
	output.position = mul(viewPos, projection);
	// Direct3D 8 samples pixels at integer coordinates: move the image half a pixel
	// right and down so the same pixels are covered and interpolated identically.
	if (d3d8PixelCenters != 0)
		output.position.xy += float2(1.0f / viewport.z, -1.0f / viewport.w) * output.position.w;

	// Vertex formats without colours: Direct3D uses white diffuse and black specular.
	const float4 color1 = vertexFlags.x != 0 ? input.diffuse : float4(1, 1, 1, 1);
	const float4 color2 = vertexFlags.y != 0 ? input.specular : float4(0, 0, 0, 0);
	float3 N = mul(input.normal, (float3x3)normalMatrix);
	if (lightFlags.z != 0)
		N = normalize(N);
	if (lightFlags.x != 0)
	{
		lightVertex(viewPos.xyz, N, color1, color2, output.diffuse, output.specular);
	}
	else
	{
		output.diffuse = color1;
		output.specular = color2;
	}
	output.uv0 = texCoordTransform(texStage0, texCoordSource(texStage0, input, viewPos.xyz, N), texMatrix0);
	output.uv1 = texCoordTransform(texStage1, texCoordSource(texStage1, input, viewPos.xyz, N), texMatrix1);
	output.uv2 = texCoordTransform(texStage2, texCoordSource(texStage2, input, viewPos.xyz, N), texMatrix2);
	output.uv3 = texCoordTransform(texStage3, texCoordSource(texStage3, input, viewPos.xyz, N), texMatrix3);
	// D3D8 linear vertex fog (D3DRS_FOGVERTEXMODE = LINEAR): camera-space z, or the
	// distance to the eye with D3DRS_RANGEFOGENABLE (DX8Wrapper turns it on when supported).
	const float fogDistance = rangeFog != 0 ? length(viewPos.xyz) : viewPos.z;
	output.fog = saturate((fogEnd - fogDistance) / (fogEnd - fogStart));
	return output;
}

/// D3DTA_* argument: selector, then COMPLEMENT, then ALPHAREPLICATE.
float4 stageArg(int arg, float4 diffuse, float4 current, float4 tex, float4 specular)
{
	const int select = arg & ARG_SELECTMASK;
	float4 v;
	if (select == ARG_TEXTURE)       v = tex;
	else if (select == ARG_CURRENT)  v = current;
	else if (select == ARG_TFACTOR)  v = textureFactor;
	else if (select == ARG_SPECULAR) v = specular;
	else                             v = diffuse;
	if (arg & ARG_COMPLEMENT)
		v = 1.0f - v;
	if (arg & ARG_ALPHAREPLICATE)
		v = v.aaaa;
	return v;
}

/// One texture-stage operation as defined by Direct3D (D3DTEXTUREOP).
/// rgb and alpha are evaluated with the same function, each with its own arguments.
float4 stageOp(int op, float4 a0, float4 a1, float4 a2, float4 diffuse, float4 current, float4 tex)
{
	float4 r;
	if (op == OP_SELECTARG1)                   r = a1;
	else if (op == OP_SELECTARG2)              r = a2;
	else if (op == OP_MODULATE)                r = a1 * a2;
	else if (op == OP_MODULATE2X)              r = a1 * a2 * 2.0f;
	else if (op == OP_MODULATE4X)              r = a1 * a2 * 4.0f;
	else if (op == OP_ADD)                     r = a1 + a2;
	else if (op == OP_ADDSIGNED)               r = a1 + a2 - 0.5f;
	else if (op == OP_ADDSIGNED2X)             r = (a1 + a2 - 0.5f) * 2.0f;
	else if (op == OP_SUBTRACT)                r = a1 - a2;
	else if (op == OP_ADDSMOOTH)               r = a1 + a2 - a1 * a2;
	else if (op == OP_BLENDDIFFUSEALPHA)       r = lerp(a2, a1, diffuse.a);
	else if (op == OP_BLENDTEXTUREALPHA)       r = lerp(a2, a1, tex.a);
	else if (op == OP_BLENDFACTORALPHA)        r = lerp(a2, a1, textureFactor.a);
	else if (op == OP_BLENDTEXTUREALPHAPM)     r = a1 + a2 * (1.0f - tex.a);
	else if (op == OP_BLENDCURRENTALPHA)       r = lerp(a2, a1, current.a);
	else if (op == OP_MODULATEALPHA_ADDCOLOR)  r = float4(a1.rgb + a1.a * a2.rgb, a1.a);
	else if (op == OP_MODULATECOLOR_ADDALPHA)  r = float4(a1.rgb * a2.rgb + a1.a, a1.a);
	else if (op == OP_MODULATEINVALPHA_ADDCOLOR) r = float4((1.0f - a1.a) * a2.rgb + a1.rgb, a1.a);
	else if (op == OP_MODULATEINVCOLOR_ADDALPHA) r = float4((1.0f - a1.rgb) * a2.rgb + a1.a, a1.a);
	else if (op == OP_DOTPRODUCT3)             r = 4.0f * dot(a1.rgb - 0.5f, a2.rgb - 0.5f);
	else if (op == OP_MULTIPLYADD)             r = a0 + a1 * a2;
	else if (op == OP_LERP)                    r = a0 * a1 + (1.0f - a0) * a2;
	else                                       r = current; // DISABLE, PREMODULATE and bump ops pass the current colour on
	return saturate(r);
}

/// Colour and alpha of one stage. DOTPRODUCT3 in the colour op also writes alpha.
/// disabledAlpha: the alpha of ALPHAOP DISABLE next to an active colour op. Direct3D 8
/// passes the current alpha on in stage 1 and up, but gives 1 in stage 0 (measured,
/// materialtest --scene drawstates).
float4 evalStage(int4 c, int4 a, float4 diffuse, float4 current, float4 tex, float4 specular, float disabledAlpha)
{
	const float4 col = stageOp(c.x, stageArg(c.w, diffuse, current, tex, specular), stageArg(c.y, diffuse, current, tex, specular),
		stageArg(c.z, diffuse, current, tex, specular), diffuse, current, tex);
	if (c.x == OP_DOTPRODUCT3)
		return col;
	float alpha = disabledAlpha;
	if (a.x != OP_DISABLE)
		alpha = stageOp(a.x, stageArg(a.w, diffuse, current, tex, specular), stageArg(a.y, diffuse, current, tex, specular),
			stageArg(a.z, diffuse, current, tex, specular), diffuse, current, tex).a;
	return float4(col.rgb, alpha);
}

bool alphaTestPasses(int func, float alpha)
{
	if (func == CMP_NEVER)        return false;
	if (func == CMP_LESS)         return alpha < alphaRef;
	if (func == CMP_EQUAL)        return alpha == alphaRef;
	if (func == CMP_LESSEQUAL)    return alpha <= alphaRef;
	if (func == CMP_GREATER)      return alpha > alphaRef;
	if (func == CMP_NOTEQUAL)     return alpha != alphaRef;
	if (func == CMP_GREATEREQUAL) return alpha >= alphaRef;
	return true;
}

float4 shade(VSOut input)
{
	const float4 diffuse = input.diffuse;
	const float4 specular = input.specular;
	float4 current = diffuse;

	// Stage 0. COLOROP DISABLE on stage 0 turns texturing off: the result is the diffuse colour.
	const float2 uv0 = texCoordProject(texStage0, input.uv0);
	float2 uv1 = texCoordProject(texStage1, input.uv1);
	float luminance = 1.0f;
	if (stage0c.x != OP_DISABLE)
	{
		const float4 tex0 = textureBound.x != 0 ? texture0.Sample(sampler0, uv0) : unboundTexture;
		const int op0 = stage0c.x;
		if (op0 == OP_BUMPENVMAP || op0 == OP_BUMPENVMAPLUMINANCE)
		{
			// Signed du/dv (V8U8 -> R8G8_SNORM texture) perturb the next stage's coordinates.
			const float2 duv = tex0.rg;
			uv1 += float2(duv.x * bumpMatrix.x + duv.y * bumpMatrix.z, duv.x * bumpMatrix.y + duv.y * bumpMatrix.w);
			if (op0 == OP_BUMPENVMAPLUMINANCE)
				luminance = saturate(tex0.b * bumpLuminance.x + bumpLuminance.y);
		}
		current = evalStage(stage0c, stage0a, diffuse, current, tex0, specular, 1.0f);

		// Stage 1 (only reachable when stage 0 is active).
		if (stage1c.x != OP_DISABLE)
		{
			float4 tex1 = textureBound.y != 0 ? texture1.Sample(sampler1, uv1) : unboundTexture;
			tex1.rgb *= luminance;
			current = evalStage(stage1c, stage1a, diffuse, current, tex1, specular, current.a);
		}
	}

	if (flags.x != 0 && !alphaTestPasses(flags.x, current.a))
		discard;

	// Specular is added after the texture stages, before fog (D3DRS_SPECULARENABLE).
	if (flags.z != 0)
		current.rgb = saturate(current.rgb + specular.rgb);

	if (flags.y != 0)
		current.rgb = lerp(fogColor.rgb, current.rgb, input.fog);

	return current;
}

float4 psMain(VSOut input) : SV_Target
{
	return shade(input);
}

float4 psMainFlat(VSOutFlat input) : SV_Target
{
	VSOut v;
	v.position = input.position;
	v.diffuse = input.diffuse;
	v.specular = input.specular;
	v.uv0 = input.uv0;
	v.uv1 = input.uv1;
	v.fog = input.fog;
	v.uv2 = input.uv2;
	v.uv3 = input.uv3;
	return shade(v);
}
