// W3DMaterial.hlsl
// The material shader of the Direct3D 11 renderer, in W3D terms (Render/W3DMaterial.h):
// ShaderClass colour equation, VertexMaterialClass lighting, texture mappers, fog.
// No Direct3D 8 texture stages: every formula is written out as the original looks.
// Description and quirks: Plan/Material-Shader.md in the vault.
//
// The modes are the same for every pixel of a draw, so the branches are uniform.
// Only the alpha test is a compiled variant (ALPHA_TEST): a shader containing
// `discard` loses early depth writes even if it never discards.

// ShaderClass::PriGradientType
#define GRADIENT_DISABLE             0
#define GRADIENT_MODULATE            1
#define GRADIENT_ADD                 2
#define GRADIENT_BUMPENVMAP          3
#define GRADIENT_BUMPENVMAPLUMINANCE 4
#define GRADIENT_MODULATE2X          5

// ShaderClass::DetailColorFuncType
#define DETAILCOLOR_DISABLE          0
#define DETAILCOLOR_DETAIL           1
#define DETAILCOLOR_SCALE            2
#define DETAILCOLOR_INVSCALE         3
#define DETAILCOLOR_ADD              4
#define DETAILCOLOR_SUB              5
#define DETAILCOLOR_SUBR             6
#define DETAILCOLOR_BLEND            7
#define DETAILCOLOR_DETAILBLEND      8
#define DETAILCOLOR_ADDSIGNED        9
#define DETAILCOLOR_ADDSIGNED2X      10
#define DETAILCOLOR_SCALE2X          11
#define DETAILCOLOR_MODALPHAADDCOLOR 12

// ShaderClass::DetailAlphaFuncType
#define DETAILALPHA_DISABLE  0
#define DETAILALPHA_DETAIL   1
#define DETAILALPHA_SCALE    2
#define DETAILALPHA_INVSCALE 3

// RenderLightKind
#define LIGHT_DIRECTIONAL 0
#define LIGHT_POINT       1

// MaterialColorSource
#define SOURCE_MATERIAL 0
#define SOURCE_COLOR1   1
#define SOURCE_COLOR2   2

// MappingInput
#define INPUT_VERTEXUV    0
#define INPUT_NORMAL      1
#define INPUT_POSITION    2
#define INPUT_REFLECTION  3

struct Light
{
	float4 kindRange;   // kind, range
	float4 diffuse;
	float4 specular;
	float4 ambient;
	float4 position;    // camera space
	float4 direction;   // camera space, normalised, direction to the light (directional)
	float4 attenuation; // a0, a1, a2
};

cbuffer VertexConstants : register(b0)
{
	float4x4 worldView;
	float4x4 worldViewProjection; // made on the CPU (w3dMaterialConstants)
	float4x4 normalMatrix;
	float4x4 mapping0;
	float4x4 mapping1;
	int4 mappingInput;   // input0, uvSet0, input1, uvSet1
	int4 projected;      // stage 0, stage 1
	int4 lighting;       // on, lightCount, normalizeNormals, specular
	int4 colorSources;   // ambient, diffuse, emissive
	int4 vertexColors;   // has colour 1, has colour 2
	float4 fog;          // start, end
	float4 sceneAmbient;
	float4 materialAmbient;
	float4 materialDiffuse;  // rgb, opacity
	float4 materialSpecular; // rgb, shininess
	float4 materialEmissive;
	Light lights[4];
};

cbuffer PixelConstants : register(b1)
{
	int4 shading;        // primary gradient, detail colour, detail alpha, texturing
	int4 flags;          // has texture 0, has texture 1, add specular, fog
	float4 fogColor;
	float4 bumpMatrix;   // 00, 01, 10, 11
	float4 bumpLuminance; // scale, offset
	float4 alphaReference; // reference / 255: 0x60, lower while a mesh fades out
};

Texture2D texture0 : register(t0);
Texture2D texture1 : register(t1);
SamplerState sampler0 : register(s0);
SamplerState sampler1 : register(s1);

struct VSIn
{
	float4 position : POSITION;
	float3 normal   : NORMAL;   // missing attributes come from the defaults stream (Render/VertexFormat.h)
	float4 color1   : COLOR0;
	float4 color2   : COLOR1;
	float4 uv[8]    : TEXCOORD0;
};

struct VSOut
{
	float4 position : SV_Position;
	float4 diffuse  : COLOR0;   // lit diffuse colour (or vertex colour 1)
	float4 specular : COLOR1;   // lit specular colour (or vertex colour 2)
	float3 uv0      : TEXCOORD0; // u, v, q (q = 1 unless the mapping is projected)
	float3 uv1      : TEXCOORD1;
	float  fog      : FOG;      // 1 = no fog, 0 = fog colour
};

//-----------------------------------------------------------------------------
// Vertex shader: VertexMaterialClass lighting, texture mappers, fog
//-----------------------------------------------------------------------------

/// A material colour from the material or a vertex colour. A vertex colour the
/// format does not contain falls back to the material colour.
float4 materialColor(int source, float4 material, float4 color1, float4 color2)
{
	if (source == SOURCE_COLOR1 && vertexColors.x != 0)
		return color1;
	if (source == SOURCE_COLOR2 && vertexColors.y != 0)
		return color2;
	return material;
}

/// Lighting in camera space. The viewer is local (P is the vector from the eye).
void lightVertex(float3 P, float3 N, float4 color1, float4 color2, out float4 diffuseOut, out float4 specularOut)
{
	const float4 Ca = materialColor(colorSources.x, materialAmbient, color1, color2);
	const float4 Cd = materialColor(colorSources.y, materialDiffuse, color1, color2);
	const float4 Ce = materialColor(colorSources.z, materialEmissive, color1, color2);
	const float3 V = normalize(-P);

	float3 ambient = 0, diffuse = 0, specular = 0;
	for (int i = 0; i < lighting.y; ++i)
	{
		const Light light = lights[i];
		float3 L;
		float atten = 1.0f;
		if ((int)light.kindRange.x == LIGHT_DIRECTIONAL)
		{
			L = light.direction.xyz;
		}
		else
		{
			const float3 toLight = light.position.xyz - P;
			const float d = length(toLight);
			if (d > light.kindRange.y)
				continue; // beyond the range: nothing, not even the ambient part
			L = toLight / d;
			atten = 1.0f / (light.attenuation.x + light.attenuation.y * d + light.attenuation.z * d * d);
		}
		ambient += light.ambient.rgb * atten;
		const float NdotL = dot(N, L);
		if (NdotL > 0.0f)
		{
			diffuse += light.diffuse.rgb * (NdotL * atten);
			if (lighting.w != 0)
			{
				const float3 H = normalize(V + L);
				const float NdotH = dot(N, H);
				if (NdotH > 0.0f)
					specular += light.specular.rgb * (pow(abs(NdotH), materialSpecular.w) * atten);
			}
		}
	}
	diffuseOut = float4(saturate(Ce.rgb + Ca.rgb * (sceneAmbient.rgb + ambient) + Cd.rgb * diffuse), Cd.a);
	specularOut = float4(saturate(materialSpecular.rgb * specular), 1.0f);
}

/// Texture mapper: input (vertex UV or a camera-space vector) times the mapper matrix.
float3 mapTexture(int input, int uvSet, int isProjected, float4x4 m, VSIn vin, float3 P, float3 N)
{
	float4 source;
	if (input == INPUT_NORMAL)
		source = float4(N, 1.0f);
	else if (input == INPUT_POSITION)
		source = float4(P, 1.0f);
	else if (input == INPUT_REFLECTION)
	{
		const float3 E = normalize(P);
		source = float4(E - 2.0f * dot(N, E) * N, 1.0f);
	}
	else
		source = float4(vin.uv[uvSet].xy, 1.0f, 0.0f); // offset of a 2D mapper matrix is in its third row
	const float4 mapped = mul(source, m);
	return float3(mapped.xy, isProjected != 0 ? mapped.z : 1.0f);
}

VSOut vsMain(VSIn vin)
{
	VSOut o;
	const float4 viewPos = mul(float4(vin.position.xyz, 1.0f), worldView);
	o.position = mul(float4(vin.position.xyz, 1.0f), worldViewProjection);

	float3 N = mul(vin.normal, (float3x3)normalMatrix);
	if (lighting.z != 0)
		N = normalize(N);

	if (lighting.x != 0)
		lightVertex(viewPos.xyz, N, vin.color1, vin.color2, o.diffuse, o.specular);
	else
	{
		o.diffuse = vin.color1;
		o.specular = vin.color2;
	}

	o.uv0 = mapTexture(mappingInput.x, mappingInput.y, projected.x, mapping0, vin, viewPos.xyz, N);
	o.uv1 = mapTexture(mappingInput.z, mappingInput.w, projected.y, mapping1, vin, viewPos.xyz, N);

	// Linear fog by the distance to the camera.
	o.fog = saturate((fog.y - length(viewPos.xyz)) / (fog.y - fog.x));
	return o;
}

//-----------------------------------------------------------------------------
// Pixel shader: ShaderClass colour equation
//-----------------------------------------------------------------------------

/// Primary gradient with texture 0 (T) and the vertex diffuse colour (D).
float4 primaryGradient(int gradient, float4 T, float4 D)
{
	if (gradient == GRADIENT_DISABLE)
		return T;
	if (gradient == GRADIENT_ADD)
		return float4(saturate(T.rgb + D.rgb), T.a * D.a);
	if (gradient == GRADIENT_MODULATE2X)
		return float4(saturate(2.0f * T.rgb * D.rgb), T.a * D.a);
	if (gradient == GRADIENT_BUMPENVMAP || gradient == GRADIENT_BUMPENVMAPLUMINANCE)
		return float4(D.rgb, 1.0f); // texture 0 only moves the detail coordinates
	return T * D; // MODULATE, also every invalid value
}

/// Detail colour: L = colour so far, O = detail texture. As DX8Wrapper::Apply_Shader computes
/// it (SUB, SUBR and BLEND differ from the comments in shader.h).
float3 detailColor(int func, float4 L, float4 O)
{
	float3 r;
	if (func == DETAILCOLOR_DETAIL)                r = O.rgb;
	else if (func == DETAILCOLOR_SCALE)            r = O.rgb * L.rgb;
	else if (func == DETAILCOLOR_INVSCALE)         r = O.rgb + L.rgb - O.rgb * L.rgb;
	else if (func == DETAILCOLOR_ADD)              r = O.rgb + L.rgb;
	else if (func == DETAILCOLOR_SUB)              r = O.rgb - L.rgb;
	else if (func == DETAILCOLOR_SUBR)             r = L.rgb - O.rgb;
	else if (func == DETAILCOLOR_BLEND)            r = lerp(L.rgb, O.rgb, O.a);
	else if (func == DETAILCOLOR_DETAILBLEND)      r = lerp(L.rgb, O.rgb, L.a);
	else if (func == DETAILCOLOR_ADDSIGNED)        r = O.rgb + L.rgb - 0.5f;
	else if (func == DETAILCOLOR_ADDSIGNED2X)      r = (O.rgb + L.rgb - 0.5f) * 2.0f;
	else if (func == DETAILCOLOR_SCALE2X)          r = O.rgb * L.rgb * 2.0f;
	else /* DETAILCOLOR_MODALPHAADDCOLOR */        r = L.rgb + L.a * O.rgb;
	return saturate(r);
}

float detailAlpha(int func, float4 L, float4 O)
{
	float r;
	if (func == DETAILALPHA_DETAIL)     r = O.a;
	else if (func == DETAILALPHA_SCALE) r = O.a * L.a;
	else /* DETAILALPHA_INVSCALE */     r = O.a + L.a - O.a * L.a;
	return saturate(r);
}

/// Missing textures (measured on Direct3D 8, see Wissen/D3D8-Verhalten in the vault):
///  - no texture 0: the result is the diffuse colour, the detail is skipped;
///    except with bump: the bump part stays on and moves the detail by 0;
///  - no texture 1 with a detail colour: the detail is skipped;
///  - no texture 1 with only a detail alpha: the detail texture reads as 0.
float4 shade(VSOut pin)
{
	const float4 D = pin.diffuse;
	const int gradient = shading.x;
	const int colorFunc = shading.y;
	const int alphaFunc = shading.z;
	const bool bump = gradient == GRADIENT_BUMPENVMAP || gradient == GRADIENT_BUMPENVMAPLUMINANCE;

	float4 result = D;
	if (shading.w != 0 && (flags.x != 0 || bump))
	{
		const float4 T0 = flags.x != 0 ? texture0.Sample(sampler0, pin.uv0.xy / pin.uv0.z) : 0.0f;
		float2 uv1 = pin.uv1.xy / pin.uv1.z;
		float luminance = 1.0f;
		if (bump)
		{
			// Texture 0 holds signed du/dv: they move the detail coordinates.
			uv1 += float2(T0.r * bumpMatrix.x + T0.g * bumpMatrix.z, T0.r * bumpMatrix.y + T0.g * bumpMatrix.w);
			if (gradient == GRADIENT_BUMPENVMAPLUMINANCE)
				luminance = saturate(T0.b * bumpLuminance.x + bumpLuminance.y);
		}
		result = primaryGradient(gradient, T0, D);

		const bool colorOn = colorFunc >= DETAILCOLOR_DETAIL && colorFunc <= DETAILCOLOR_MODALPHAADDCOLOR;
		const bool alphaOn = alphaFunc >= DETAILALPHA_DETAIL && alphaFunc <= DETAILALPHA_INVSCALE;
		if ((colorOn && flags.y != 0) || (!colorOn && alphaOn))
		{
			float4 O = 0.0f;
			if (flags.y != 0)
			{
				O = texture1.Sample(sampler1, uv1);
				O.rgb *= luminance;
			}
			const float4 L = result;
			result = float4(colorOn ? detailColor(colorFunc, L, O) : L.rgb, alphaOn ? detailAlpha(alphaFunc, L, O) : L.a);
		}
	}

#ifdef ALPHA_TEST
	// Alpha test of DX8Wrapper::Apply_Shader: pass when alpha >= reference.
	if (result.a < alphaReference.x)
		discard;
#endif

	// Secondary gradient: the specular colour is added after the texture work, before fog.
	if (flags.z != 0)
		result.rgb = saturate(result.rgb + pin.specular.rgb);

	if (flags.w != 0)
		result.rgb = lerp(fogColor.rgb, result.rgb, pin.fog);

	return result;
}

float4 psMain(VSOut pin) : SV_Target
{
	return shade(pin);
}
