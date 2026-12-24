// W3DVertex.hlsli
// The vertex part of the material shader (W3DMaterial.hlsl): VertexMaterialClass lighting,
// texture mappers and fog, in W3D terms (Render/W3DMaterial.h). The effects that draw over
// the W3D material and shader the caller set (terrain, roads ...) take their vertex colour,
// texture coordinates and fog from here too, so they light and fog as the material does.
// Description and quirks: Plan/Material-Shader.md in the vault.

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
	int4 projected;      // projected stage 0, stage 1; transformed stage 0, stage 1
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

struct VSIn
{
	float4 position : POSITION;
	float3 normal   : NORMAL;   // missing attributes come from the defaults stream (Render/VertexFormat.h)
	float4 color1   : COLOR0;
	float4 color2   : COLOR1;
	float4 uv[8]    : TEXCOORD0;
};

// Skins (Render/W3DMaterial.h SkinConstants): the vertices of a skin stay on the graphics card as
// the model holds them; uv set 2 holds the bone each hangs on. skinInfo.x = 0 (all other draws):
// the vertex goes through as it is.
#define MAX_SKIN_BONES 256
cbuffer SkinConstants : register(b8)
{
	float4 skinInfo;                      // x: 1 = the draw is a skin
	float4 skinBones[MAX_SKIN_BONES * 3]; // the rows of each bone's matrix, to world space
};

/// The vertex where its bone puts it (Write_Deformed_Skin in meshrenderer.cpp does the same on the CPU).
VSIn skinVertex(VSIn vin)
{
	[branch] if (skinInfo.x != 0.0f)
	{
		const int row = (int)(vin.uv[2].x + 0.5f) * 3;
		const float4 p = float4(vin.position.xyz, 1.0f);
		const float3 n = vin.normal;
		vin.position.xyz = float3(dot(skinBones[row], p), dot(skinBones[row + 1], p), dot(skinBones[row + 2], p));
		vin.normal = float3(dot(skinBones[row].xyz, n), dot(skinBones[row + 1].xyz, n), dot(skinBones[row + 2].xyz, n));
	}
	return vin;
}

/// What the vertex part gives each vertex.
struct W3DVertex
{
	float4 position; // clip space
	float3 viewPos;  // camera space (the effects' projected layers map from it)
	float4 diffuse;  // lit diffuse colour (or vertex colour 1)
	float4 specular; // lit specular colour (or vertex colour 2)
	float3 uv0;      // u, v, q of stage 0 (q = 1 unless the mapping is projected)
	float3 uv1;      // of stage 1
	float  fog;      // 1 = no fog, 0 = fog colour
};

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
float3 mapTexture(int input, int uvSet, int isProjected, int isTransformed, float4x4 m, VSIn vin, float3 P, float3 N)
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
	// Without a texture transform the coordinates go through as they are: a multiplication by
	// the identity would spread a NaN of one coordinate to the other (NaN * 0).
	if (isTransformed == 0)
		return float3(source.xy, 1.0f);
	const float4 mapped = mul(source, m);
	return float3(mapped.xy, isProjected != 0 ? mapped.z : 1.0f);
}

/// The vertex as the material lights, maps and fogs it.
W3DVertex w3dVertex(VSIn vin)
{
	W3DVertex o;
	const float4 viewPos = mul(float4(vin.position.xyz, 1.0f), worldView);
	o.position = mul(float4(vin.position.xyz, 1.0f), worldViewProjection);
	o.viewPos = viewPos.xyz;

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

	o.uv0 = mapTexture(mappingInput.x, mappingInput.y, projected.x, projected.z, mapping0, vin, viewPos.xyz, N);
	o.uv1 = mapTexture(mappingInput.z, mappingInput.w, projected.y, projected.w, mapping1, vin, viewPos.xyz, N);

	// Linear fog by the distance to the camera.
	o.fog = saturate((fog.y - length(viewPos.xyz)) / (fog.y - fog.x));
	return o;
}
