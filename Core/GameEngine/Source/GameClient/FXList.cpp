/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2025 Electronic Arts Inc.
**
**	This program is free software: you can redistribute it and/or modify
**	it under the terms of the GNU General Public License as published by
**	the Free Software Foundation, either version 3 of the License, or
**	(at your option) any later version.
**
**	This program is distributed in the hope that it will be useful,
**	but WITHOUT ANY WARRANTY; without even the implied warranty of
**	MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
**	GNU General Public License for more details.
**
**	You should have received a copy of the GNU General Public License
**	along with this program.  If not, see <http://www.gnu.org/licenses/>.
*/

////////////////////////////////////////////////////////////////////////////////
//																																						//
//  (c) 2001-2003 Electronic Arts Inc.																				//
//																																						//
////////////////////////////////////////////////////////////////////////////////

// FILE: FXList.cpp ///////////////////////////////////////////////////////////////////////////////
// Author: Steven Johnson, December 2001
// Desc:   FXList descriptions
///////////////////////////////////////////////////////////////////////////////////////////////////

// INCLUDES ///////////////////////////////////////////////////////////////////////////////////////
#include "PreRTS.h"	// This must go first in EVERY cpp file in the GameEngine

#include "GameClient/FXList.h"

#include "Common/DrawModule.h"
#include "Common/GameAudio.h"
#include "Common/GameUtility.h"
#include "Common/GlobalData.h"
#include "Common/INI.h"
#include "Common/Player.h"
#include "Common/PlayerList.h"
#include "Common/RandomValue.h"
#include "Common/ThingTemplate.h"
#include "Common/ThingFactory.h"

#if RTS_ZEROHOUR
#include "GameLogic/Dome.h"
#include "GameClient/LightningEffects.h"
#endif
#include "GameLogic/Object.h"
#include "GameLogic/GameLogic.h"
#include "GameLogic/TerrainLogic.h"
#include "GameClient/Display.h"
#include "GameClient/GameClient.h"
#include "GameClient/Drawable.h"
#include "GameClient/EnergyColour.h"
#include "GameClient/ParticleSys.h"
#include "GameLogic/PartitionManager.h"

///////////////////////////////////////////////////////////////////////////////////////////////////
// PUBLIC DATA ////////////////////////////////////////////////////////////////////////////////////
///////////////////////////////////////////////////////////////////////////////////////////////////


FXListStore *TheFXListStore = nullptr;					///< the FXList store definition

const RGBColor *FXPlayerColour::s_current = nullptr;

FXPlayerColour::FXPlayerColour(const Object *object) : m_before(s_current)
{
	if (object == nullptr)
		return;
	m_colour = getEnergyColour(object->getIndicatorColor());
	s_current = &m_colour;
}

/// The colour of a PlayerColored nugget: its own, times the one of the player.
static RGBColor inPlayerColour(const RGBColor& own, Bool playerColored)
{
	RGBColor c = own;
	const RGBColor *player = playerColored ? FXPlayerColour::get() : nullptr;
	if (player)
	{
		c.red *= player->red;
		c.green *= player->green;
		c.blue *= player->blue;
	}
	return c;
}

//-------------------------------------------------------------------------------------------------
static void adjustVector(Coord3D *vec, const Matrix3D* mtx)
{
	if (mtx)
	{
		Vector3 vectmp;
		vectmp.X = vec->x;
		vectmp.Y = vec->y;
		vectmp.Z = vec->z;
		vectmp = mtx->Rotate_Vector(vectmp);
		vec->x = vectmp.X;
		vec->y = vectmp.Y;
		vec->z = vectmp.Z;
	}
}

///////////////////////////////////////////////////////////////////////////////////////////////////
// PRIVATE CLASSES ///////////////////////////////////////////////////////////////////////////////////
///////////////////////////////////////////////////////////////////////////////////////////////////

//-------------------------------------------------------------------------------------------------
void FXNugget::doFXObj(const Object* primary, const Object* secondary) const
{
	const Coord3D* p = primary ? primary->getPosition() : nullptr;
	const Matrix3D* mtx = primary ? primary->getTransformMatrix() : nullptr;
	const Real speed = 0.0f;	// yes, that's right -- NOT the object's speed.
	const Coord3D* s = secondary ? secondary->getPosition() : nullptr;
	doFXPos(p, mtx, speed, s);
}

//-------------------------------------------------------------------------------------------------
class SoundFXNugget : public FXNugget
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE(SoundFXNugget, "SoundFXNugget")

public:

	virtual void doFXPos(const Coord3D *primary, const Matrix3D* /*primaryMtx*/, const Real /*primarySpeed*/, const Coord3D * /*secondary*/, const Real /*overrideRadius*/ ) const override
	{
		AudioEventRTS sound(m_soundName);

		if (primary)
		{
			sound.setPosition(primary);
		}

		TheAudio->addAudioEvent(&sound);
	}

	virtual void doFXObj(const Object* primary, const Object* secondary = nullptr) const override
	{
		AudioEventRTS sound(m_soundName);
		if (primary)
		{
			sound.setPlayerIndex(primary->getControllingPlayer()->getPlayerIndex());
			sound.setPosition(primary->getPosition());
		}

		TheAudio->addAudioEvent(&sound);
	}


	static void parse(INI *ini, void *instance, void* /*store*/, const void* /*userData*/)
	{
		static const FieldParse myFieldParse[] =
		{
			{ "Name",									INI::parseAsciiString,	nullptr, offsetof( SoundFXNugget, m_soundName ) },
			{ nullptr, nullptr, nullptr, 0 }
		};

		SoundFXNugget* nugget = newInstance(SoundFXNugget);
		ini->initFromINI(nugget, myFieldParse);
		((FXList*)instance)->addFXNugget(nugget);
	}

private:
	AsciiString		m_soundName;
};
EMPTY_DTOR(SoundFXNugget)

//-------------------------------------------------------------------------------------------------
static Real calcDist(const Coord3D& src, const Coord3D& dst)
{
  Real dx = dst.x - src.x;
  Real dy = dst.y - src.y;
  Real dz = dst.z - src.z;
  return sqrt(dx*dx + dy*dy + dz*dz);
}

//-------------------------------------------------------------------------------------------------
class TracerFXNugget : public FXNugget
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE(TracerFXNugget, "TracerFXNugget")
public:

	TracerFXNugget()
	{
		m_tracerName.set("GenericTracer");
    m_boneName.clear();
    m_speed = 0.0f; // means "use passed-in speed"
    m_decayAt = 1.0f;
		m_length = 10.0f;
		m_width = 1.0f;
		m_color.red = m_color.green = m_color.blue = 1.0f;
		m_probability = 1.0f;
		m_playerColored = FALSE;
	}

	virtual void doFXPos(const Coord3D *primary, const Matrix3D* primaryMtx, const Real primarySpeed, const Coord3D *secondary, const Real /*overrideRadius*/ ) const override
	{
		if (m_probability <= GameClientRandomValueReal(0, 1))
			return;

		if (primary && secondary)
		{
			Drawable *tracer = TheThingFactory->newDrawable(TheThingFactory->findTemplate(m_tracerName));
			if(!tracer)
				return;

			//Kris -- Redid this section Sept 18, 2002
			//Calculate tracer orientations to face from primary to secondary position. This
			//should be the direction that the projectile is being fired towards. It doesn't make
			//sense that the old stuff made use of the muzzle fx bone orientation (because it's a
			//subobject). It had other problems because of elevation variations the tracers would
			//stay on the ground.
			//tracer->setTransformMatrix(primaryMtx);
			Matrix3D tracerMtx;
			Vector3 pos( primary->x, primary->y, primary->z );
			Vector3 dir( secondary->x - primary->x, secondary->y - primary->y, secondary->z - primary->z );
			dir.Normalize(); //This is fantastically crucial for calling buildTransformMatrix!!!!!
			tracerMtx.buildTransformMatrix( pos, dir );
			tracer->setTransformMatrix( &tracerMtx );
			tracer->setPosition(primary);

			Real speed = m_speed;
			if (speed == 0.0f)
			{
				speed = primarySpeed;
			}

			TracerDrawInterface* tdi = nullptr;
			for (DrawModule** d = tracer->getDrawModules(); *d; ++d)
			{
				if ((tdi = (*d)->getTracerDrawInterface()) != nullptr)
				{
					tdi->setTracerParms(speed, m_length, m_width, inPlayerColour(m_color, m_playerColored), 1.0f);
				}
			}

			// estimate how long it will take us to get to the destination
			Real dist = calcDist(*primary, *secondary) - m_length;
			Real frames = (dist >= 0.0f && speed >= 0.0f) ? (dist / speed) : 1;
			Int framesAdjusted = REAL_TO_INT_CEIL(frames * m_decayAt);
			tracer->setExpirationDate(TheGameLogic->getFrame() + framesAdjusted);
		}
		else
		{
			DEBUG_CRASH(("You must have a primary and secondary source for this effect"));
		}
	}

	static void parse(INI *ini, void *instance, void* /*store*/, const void* /*userData*/)
	{
		static const FieldParse myFieldParse[] =
		{
			{ "TracerName",			INI::parseAsciiString,			nullptr, offsetof( TracerFXNugget, m_tracerName ) },
			{ "BoneName",				INI::parseAsciiString,			nullptr, offsetof( TracerFXNugget, m_boneName ) },
      { "Speed",          INI::parseVelocityReal,     nullptr, offsetof( TracerFXNugget, m_speed ) },
      { "DecayAt",        INI::parseReal,             nullptr, offsetof( TracerFXNugget, m_decayAt ) },
      { "Length",					INI::parseReal,             nullptr, offsetof( TracerFXNugget, m_length ) },
      { "Width",					INI::parseReal,             nullptr, offsetof( TracerFXNugget, m_width ) },
      { "Color",					INI::parseRGBColor,					nullptr, offsetof( TracerFXNugget, m_color ) },
      { "Probability",		INI::parseReal,             nullptr, offsetof( TracerFXNugget, m_probability ) },
			{ "PlayerColored",	INI::parseBool,             nullptr, offsetof( TracerFXNugget, m_playerColored ) },
			{ nullptr, nullptr, nullptr, 0 }
		};

		TracerFXNugget* nugget = newInstance( TracerFXNugget );
		ini->initFromINI(nugget, myFieldParse);
		((FXList*)instance)->addFXNugget(nugget);
	}

private:
	AsciiString			m_tracerName;
  AsciiString     m_boneName;
  Real            m_speed;
  Real            m_decayAt;
	Real						m_length;
	Real						m_width;
	RGBColor				m_color;
	Real						m_probability;
	Bool						m_playerColored;
};
EMPTY_DTOR(TracerFXNugget)

//-------------------------------------------------------------------------------------------------
class RayEffectFXNugget : public FXNugget
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE(RayEffectFXNugget, "RayEffectFXNugget")
public:

	RayEffectFXNugget()
	{
		m_templateName.clear();
		m_primaryOffset.x = m_primaryOffset.y = m_primaryOffset.z = 0;
		m_secondaryOffset.x = m_secondaryOffset.y = m_secondaryOffset.z = 0;
	}

	virtual void doFXPos(const Coord3D *primary, const Matrix3D* /*primaryMtx*/, const Real /*primarySpeed*/, const Coord3D * secondary, const Real /*overrideRadius*/ ) const override
	{
		const ThingTemplate* tmpl = TheThingFactory->findTemplate(m_templateName);
		DEBUG_ASSERTCRASH(tmpl, ("RayEffect %s not found",m_templateName.str()));
		if (primary && secondary && tmpl)
		{
			Coord3D sourcePos = *primary;
			sourcePos.x += m_primaryOffset.x;
			sourcePos.y += m_primaryOffset.y;
			sourcePos.z += m_primaryOffset.z;

			Coord3D targetPos = *secondary;
			targetPos.x += m_secondaryOffset.x;
			targetPos.y += m_secondaryOffset.y;
			targetPos.z += m_secondaryOffset.z;

			TheGameClient->createRayEffectByTemplate(&sourcePos, &targetPos, tmpl);
		}
		else
		{
			DEBUG_CRASH(("You must have a primary AND secondary source for this effect"));
		}
	}

	static void parse(INI *ini, void *instance, void* /*store*/, const void* /*userData*/)
	{
		static const FieldParse myFieldParse[] =
		{
			{ "Name",									INI::parseAsciiString,			nullptr, offsetof( RayEffectFXNugget, m_templateName ) },
			{ "PrimaryOffset",				INI::parseCoord3D,					nullptr, offsetof( RayEffectFXNugget, m_primaryOffset ) },
			{ "SecondaryOffset",			INI::parseCoord3D,					nullptr, offsetof( RayEffectFXNugget, m_secondaryOffset ) },
			{ nullptr, nullptr, nullptr, 0 }
		};

		RayEffectFXNugget* nugget = newInstance( RayEffectFXNugget );
		ini->initFromINI(nugget, myFieldParse);
		((FXList*)instance)->addFXNugget(nugget);
	}

private:
	AsciiString			m_templateName;
	Coord3D					m_primaryOffset;
	Coord3D					m_secondaryOffset;
};
EMPTY_DTOR(RayEffectFXNugget)

//-------------------------------------------------------------------------------------------------
class LightPulseFXNugget : public FXNugget
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE(LightPulseFXNugget, "LightPulseFXNugget")
public:

	LightPulseFXNugget() : m_radius(0), m_increaseFrames(0), m_decreaseFrames(0), m_boundingCirclePct(0), m_playerColored(FALSE)
	{
		m_color.red = m_color.green = m_color.blue = 0;
	}

	virtual void addToLightInfo(FXLightInfo &info) const override { info.hasLightPulse = TRUE; }

	// TheSuperHackers @feature Judgement 18/12/2026 Explosion lights (Grafik B6): the game's own light pulses
	// reach a quarter further and fade half again as long. Off: as before.
	static Real lightPulseRadiusScale() { return TheGlobalData->m_useExplosionLights ? 1.25f : 1.0f; }
	UnsignedInt decreaseFrames() const { return TheGlobalData->m_useExplosionLights ? m_decreaseFrames * 3 / 2 : m_decreaseFrames; }

	virtual void doFXObj(const Object* primary, const Object* /*secondary*/) const override
	{
		if (primary)
		{
			Real radius = m_radius;

			if (m_boundingCirclePct > 0)
				radius = (primary->getGeometryInfo().getBoundingCircleRadius() * m_boundingCirclePct);

			const RGBColor color = inPlayerColour(m_color, m_playerColored);
			TheDisplay->createLightPulse(primary->getPosition(), &color, 1, radius * lightPulseRadiusScale(), m_increaseFrames, decreaseFrames());
		}
		else
		{
			DEBUG_CRASH(("You must have a primary source for this effect"));
		}
	}

	virtual void doFXPos(const Coord3D *primary, const Matrix3D* /*primaryMtx*/, const Real /*primarySpeed*/, const Coord3D * /*secondary*/, const Real /*overrideRadius*/ ) const override
	{
		if (primary)
		{
			const RGBColor color = inPlayerColour(m_color, m_playerColored);
			TheDisplay->createLightPulse(primary, &color, 1, m_radius * lightPulseRadiusScale(), m_increaseFrames, decreaseFrames());
		}
		else
		{
			DEBUG_CRASH(("You must have a primary source for this effect"));
		}
	}

	static void parse(INI *ini, void *instance, void* /*store*/, const void* /*userData*/)
	{
		static const FieldParse myFieldParse[] =
		{
			{ "Color",						INI::parseRGBColor,								nullptr, offsetof( LightPulseFXNugget, m_color ) },
			{ "Radius",						INI::parseReal,										nullptr, offsetof( LightPulseFXNugget, m_radius ) },
			{ "RadiusAsPercentOfObjectSize",		INI::parsePercentToReal,	nullptr, offsetof( LightPulseFXNugget, m_boundingCirclePct ) },
			{ "IncreaseTime",			INI::parseDurationUnsignedInt,	nullptr, offsetof( LightPulseFXNugget, m_increaseFrames ) },
			{ "DecreaseTime",			INI::parseDurationUnsignedInt,	nullptr, offsetof( LightPulseFXNugget, m_decreaseFrames ) },
			{ "PlayerColored",		INI::parseBool,										nullptr, offsetof( LightPulseFXNugget, m_playerColored ) },
			{ nullptr, nullptr, nullptr, 0 }
		};

		LightPulseFXNugget* nugget = newInstance( LightPulseFXNugget );
		ini->initFromINI(nugget, myFieldParse);
		((FXList*)instance)->addFXNugget(nugget);
	}

private:
	RGBColor			m_color;
	Real					m_radius;
	Real					m_boundingCirclePct;
	UnsignedInt		m_increaseFrames;
	UnsignedInt		m_decreaseFrames;
	Bool					m_playerColored;
};
EMPTY_DTOR(LightPulseFXNugget)

//-------------------------------------------------------------------------------------------------
class ViewShakeFXNugget : public FXNugget
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE(ViewShakeFXNugget, "ViewShakeFXNugget")
public:

	ViewShakeFXNugget() : m_shake(View::SHAKE_NORMAL)
	{
	}

	virtual void addToLightInfo(FXLightInfo &info) const override
	{
		if ((Int)m_shake > info.shake)
			info.shake = (Int)m_shake;
	}

	virtual void doFXPos(const Coord3D *primary, const Matrix3D* /*primaryMtx*/, const Real /*primarySpeed*/, const Coord3D * /*secondary*/, const Real /*overrideRadius*/ ) const override
	{
		if (primary)
		{
			if (TheTacticalView)
			{
				TheTacticalView->shake(primary, m_shake);
				// TheSuperHackers @feature Kollege 16/12/2026 A shockwave where the explosion shakes the view.
				TheTacticalView->addShockwave(primary, m_shake);
			}
		}
		else
		{
			DEBUG_CRASH(("You must have a primary source for this effect"));
		}
	}

	static void parse(INI *ini, void *instance, void* /*store*/, const void* /*userData*/)
	{
		static const FieldParse myFieldParse[] =
		{
			{ "Type",				parseShakeType,								nullptr, offsetof( ViewShakeFXNugget, m_shake ) },
			{ nullptr, nullptr, nullptr, 0 }
		};

		ViewShakeFXNugget* nugget = newInstance( ViewShakeFXNugget );
		ini->initFromINI(nugget, myFieldParse);
		((FXList*)instance)->addFXNugget(nugget);
	}

protected:
	static void parseShakeType( INI* ini, void *instance, void *store, const void* /*userData*/ )
	{
		static const LookupListRec shakeTypeNames[] =
		{
			{ "SUBTLE", View::SHAKE_SUBTLE },
			{ "NORMAL", View::SHAKE_NORMAL },
			{ "STRONG", View::SHAKE_STRONG },
			{ "SEVERE", View::SHAKE_SEVERE },
			{ "CINE_EXTREME", View::SHAKE_CINE_EXTREME },
			{ "CINE_INSANE",  View::SHAKE_CINE_INSANE },
			{ nullptr, 0 }
		};
		static_assert(ARRAY_SIZE(shakeTypeNames) == View::SHAKE_COUNT + 1, "Incorrect array size");

		*(Int *)store = INI::scanLookupList(ini->getNextToken(), shakeTypeNames);
	}

private:
	View::CameraShakeType m_shake;

};
EMPTY_DTOR(ViewShakeFXNugget)

//-------------------------------------------------------------------------------------------------
class TerrainScorchFXNugget : public FXNugget
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE(TerrainScorchFXNugget, "TerrainScorchFXNugget")
public:

	TerrainScorchFXNugget() : m_scorch(-1), m_radius(0)
	{
	}

	virtual void addToLightInfo(FXLightInfo &info) const override
	{
		info.hasScorch = TRUE;
		info.scorchRadius = max(info.scorchRadius, m_radius);
	}

	virtual void doFXPos(const Coord3D *primary, const Matrix3D* /*primaryMtx*/, const Real /*primarySpeed*/, const Coord3D * /*secondary*/, const Real /*overrideRadius*/ ) const override
	{
		if (primary)
		{
#if RTS_ZEROHOUR
			if (TheDomes && TheDomes->isUpAtHull(primary))
				return;
#endif
			Int scorch = m_scorch;
			if (scorch < 0)
			{
				scorch = GameClientRandomValue( SCORCH_1, SCORCH_4 );
			}
			TheGameClient->addScorch(primary, m_radius, (Scorches)scorch);
		}
		else
		{
			DEBUG_CRASH(("You must have a primary source for this effect"));
		}
	}

	static void parse(INI *ini, void *instance, void* /*store*/, const void* /*userData*/)
	{
		static const FieldParse myFieldParse[] =
		{
			{ "Type",				parseScorchType,			nullptr, offsetof( TerrainScorchFXNugget, m_scorch ) },
			{ "Radius",			INI::parseReal,				nullptr, offsetof( TerrainScorchFXNugget, m_radius ) },
			{ nullptr, nullptr, nullptr, 0 }
		};

		TerrainScorchFXNugget* nugget = newInstance( TerrainScorchFXNugget );
		ini->initFromINI(nugget, myFieldParse);
		((FXList*)instance)->addFXNugget(nugget);
	}

protected:

	static void parseScorchType( INI* ini, void *instance, void *store, const void* /*userData*/ )
	{
		static const LookupListRec scorchTypeNames[] =
		{
			{ "SCORCH_1",				SCORCH_1 },
			{ "SCORCH_2",				SCORCH_2 },
			{ "SCORCH_3",				SCORCH_3 },
			{ "SCORCH_4",				SCORCH_4 },
			{ "SHADOW_SCORCH",	SHADOW_SCORCH },
			{ "RANDOM",					-1 },
			{ nullptr, 0 }
		};
		static_assert(ARRAY_SIZE(scorchTypeNames) == SCORCH_COUNT + 2, "Incorrect array size");

		*(Int *)store = INI::scanLookupList(ini->getNextToken(), scorchTypeNames);
	}

private:
	Int		m_scorch;
	Real	m_radius;
};
EMPTY_DTOR(TerrainScorchFXNugget)

//-------------------------------------------------------------------------------------------------
class ParticleSystemFXNugget : public FXNugget
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE(ParticleSystemFXNugget, "ParticleSystemFXNugget")
public:

	ParticleSystemFXNugget()
	{
		m_name.clear();
		m_count = 1;
		m_radius.setRange(0, 0, GameClientRandomVariable::CONSTANT);
		m_height.setRange(0, 0, GameClientRandomVariable::CONSTANT);
		// -1 means "don't mess with it, just accept the particle-system's defaults"
		m_delay.setRange(-1, -1, GameClientRandomVariable::CONSTANT);
		m_offset.x = m_offset.y = m_offset.z = 0;
		m_orientToObject = false;
		m_attachToObject = false;
		m_createAtGroundHeight = FALSE;
		m_useCallersRadius = FALSE;
		m_rotateX = m_rotateY = m_rotateZ = 0;
	}

	virtual void doFXPos(const Coord3D *primary, const Matrix3D* primaryMtx, const Real /*primarySpeed*/, const Coord3D * /*secondary*/, const Real overrideRadius ) const override
	{
		if (primary)
		{
			reallyDoFX(primary, primaryMtx, nullptr, overrideRadius);
		}
		else
		{
			DEBUG_CRASH(("You must have a primary source for this effect"));
		}
	}

	virtual void doFXObj(const Object* primary, const Object* secondary) const override
	{
		if (primary)
		{

			if (m_ricochet && secondary)
			{
				// HERE WE MUST BUILD A MATRIX WHICH WILL ORIENT THE NEW PARTICLE SYSTEM TO FACE AWAY FROM THE SECONDARY OBJECT
				// THE RESULT SHOULD LOOK LIKE THE DIRECTION OF THE "ATTACK" IS CARRIED THROUGH LIKE A RICOCHET
				Real deltaX = primary->getPosition()->x - secondary->getPosition()->x;
				Real deltaY = primary->getPosition()->y - secondary->getPosition()->y;
				Real aimingAngle = atan2(deltaY, deltaX);
				Matrix3D aimingMatrix(1);
				aimingMatrix.Rotate_Z( aimingAngle );

				reallyDoFX(primary->getPosition(), &aimingMatrix, primary, 0.0f);
			}
			else
				// if we have an object, then adjust the offset and direction by the object's transformation
				// matrix, so that (say) an offset of +10 in the z axis "follows" the orientation of the object.
				reallyDoFX(primary->getPosition(), primary->getTransformMatrix(), primary, 0.0f);
		}
		else
		{
			DEBUG_CRASH(("You must have a primary source for this effect"));
		}
	}

	static void parse(INI *ini, void *instance, void* /*store*/, const void* /*userData*/)
	{
		static const FieldParse myFieldParse[] =
		{
			{ "Name",									INI::parseAsciiString,			nullptr, offsetof( ParticleSystemFXNugget, m_name ) },
			{ "Count",								INI::parseInt,							nullptr, offsetof( ParticleSystemFXNugget, m_count ) },
			{ "Offset",								INI::parseCoord3D,					nullptr, offsetof( ParticleSystemFXNugget, m_offset ) },
			{ "Radius",								INI::parseGameClientRandomVariable,		nullptr, offsetof( ParticleSystemFXNugget, m_radius ) },
			{ "Height",								INI::parseGameClientRandomVariable,		nullptr, offsetof( ParticleSystemFXNugget, m_height ) },
			{ "InitialDelay",					INI::parseGameClientRandomVariable,		nullptr, offsetof( ParticleSystemFXNugget, m_delay ) },
			{ "RotateX",							INI::parseAngleReal,				nullptr, offsetof( ParticleSystemFXNugget, m_rotateX ) },
			{ "RotateY",							INI::parseAngleReal,				nullptr, offsetof( ParticleSystemFXNugget, m_rotateY ) },
			{ "RotateZ",							INI::parseAngleReal,				nullptr, offsetof( ParticleSystemFXNugget, m_rotateZ ) },
			{ "OrientToObject",				INI::parseBool,							nullptr, offsetof( ParticleSystemFXNugget, m_orientToObject ) },
			{ "Ricochet",				      INI::parseBool,							nullptr, offsetof( ParticleSystemFXNugget, m_ricochet ) },
			{ "AttachToObject",				INI::parseBool,							nullptr, offsetof( ParticleSystemFXNugget, m_attachToObject ) },
			{ "CreateAtGroundHeight",	INI::parseBool,							nullptr, offsetof( ParticleSystemFXNugget, m_createAtGroundHeight ) },
			{ "UseCallersRadius",			INI::parseBool,							nullptr, offsetof( ParticleSystemFXNugget, m_useCallersRadius ) },
			{ nullptr, nullptr, nullptr, 0 }
		};

		ParticleSystemFXNugget* nugget = newInstance( ParticleSystemFXNugget );
		ini->initFromINI(nugget, myFieldParse);
		((FXList*)instance)->addFXNugget(nugget);
	}

	// Explosion lights (Grafik B6): an additive system (fire, flash) counts; the most colourful one gives
	// the light its colour, the mean of its non-black colour keys, normalised to the brightest channel (many
	// are white and take their colour from the texture; FXList::prepareExplosionLight makes those fire orange).
	virtual void addToLightInfo(FXLightInfo &info) const override
	{
		const ParticleSystemTemplate *tmp = TheParticleSystemManager ? TheParticleSystemManager->findTemplate(m_name) : nullptr;
		if (tmp == nullptr || !tmp->isAdditive())
			return;
		if (tmp->isPlayerColored())
			info.playerColored = TRUE;
		Real r = 0, g = 0, b = 0;
		Int keys = 0;
		for (Int k = 0; k < MAX_KEYFRAMES; ++k)
		{
			const RGBColor &c = tmp->getColorKey(k).color;
			if (k > 0 && tmp->getColorKey(k).frame == 0)
				break;
			if (c.red + c.green + c.blue < 0.05f)
				continue;
			r += c.red; g += c.green; b += c.blue; ++keys;
		}
		const Real top = max(r, max(g, b));
		if (keys == 0 || top <= 0.0f)
			return;
		++info.additiveSystems;
		const Real saturation = (top - min(r, min(g, b))) / top;
		if (saturation > info.saturation)
		{
			info.saturation = saturation;
			info.red = r / top; info.green = g / top; info.blue = b / top;
		}
	}

protected:

	void reallyDoFX(const Coord3D *primary, const Matrix3D* mtx, const Object* thingToAttachTo, Real overrideRadius ) const
	{
		Coord3D offset = m_offset;
		if (mtx)
		{
			adjustVector(&offset, mtx);
		}

		const ParticleSystemTemplate *tmp = TheParticleSystemManager->findTemplate(m_name);
		DEBUG_ASSERTCRASH(TheParticleSystemManager->isDummy() || tmp, ("ParticleSystem %s not found",m_name.str()));
		if (tmp)
		{
			for (Int i = 0; i < m_count; i++ )
			{
				ParticleSystem *sys = TheParticleSystemManager->createParticleSystem(tmp);
				if (sys)
				{
					Coord3D newPos;
					Real radius = m_radius.getValue();
					Real angle = GameClientRandomValueReal( 0.0f, 2.0f * PI );

					newPos.x = primary->x + offset.x + radius * cos(angle);
					newPos.y = primary->y + offset.y + radius * sin(angle);
					newPos.z = primary->z + offset.z;
					if( m_createAtGroundHeight && TheTerrainLogic )
					{
						//old way:
						//newPos.z = TheTerrainLogic->getGrsoundHeight( newPos.x, newPos.y ) + 1;// The plus one prevents scissoring with terrain

						//new way: now we allow bridges in the GroundHeight.
						PathfindLayerEnum layer = TheTerrainLogic->getLayerForDestination(&newPos);
						newPos.z = TheTerrainLogic->getLayerHeight( newPos.x, newPos.y, layer );
					}
					else
						newPos.z += m_height.getValue();


					if (m_orientToObject && mtx)
					{
						sys->setLocalTransform(mtx);
					}
					if (m_rotateX != 0.0f)
						sys->rotateLocalTransformX(m_rotateX);
					if (m_rotateY != 0.0f)
						sys->rotateLocalTransformY(m_rotateY);
					if (m_rotateZ != 0.0f)
						sys->rotateLocalTransformZ(m_rotateZ);

					if (m_attachToObject && thingToAttachTo)
						sys->attachToObject(thingToAttachTo);
					else
						sys->setPosition( &newPos );

					Real delayInMsec = m_delay.getValue();
					if (delayInMsec >= 0.0f)
					{
						UnsignedInt delayInFrames = REAL_TO_INT_CEIL(ConvertDurationFromMsecsToFrames(delayInMsec));
						sys->setInitialDelay(delayInFrames);
					}

					if( m_useCallersRadius  &&  overrideRadius )
					{
						ParticleSystemInfo::EmissionVolumeType type = sys->getEmisionVolumeType();

						if( type == ParticleSystemInfo::EmissionVolumeType::SPHERE )
							sys->setEmissionVolumeSphereRadius( overrideRadius );
						else if( type == ParticleSystemInfo::EmissionVolumeType::CYLINDER )
							sys->setEmissionVolumeCylinderRadius( overrideRadius );
					}
				}
			}
		}
	}


private:
	AsciiString			m_name;
	Int							m_count;
	Coord3D					m_offset;
	GameClientRandomVariable	m_radius;
	GameClientRandomVariable	m_height;
	GameClientRandomVariable	m_delay;
	Real						m_rotateX, m_rotateY, m_rotateZ;
	Bool						m_orientToObject;
	Bool						m_attachToObject;
	Bool						m_createAtGroundHeight;
	Bool						m_useCallersRadius;
	Bool						m_ricochet;
};
EMPTY_DTOR(ParticleSystemFXNugget)

//-------------------------------------------------------------------------------------------------
class FXListAtBonePosFXNugget : public FXNugget
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE(FXListAtBonePosFXNugget, "FXListAtBonePosFXNugget")
public:

	FXListAtBonePosFXNugget()
	{
		m_fx = nullptr;
    m_boneName.clear();
    m_orientToBone = true;
	}

	virtual void doFXPos(const Coord3D *primary, const Matrix3D* primaryMtx, const Real /*primarySpeed*/, const Coord3D * /*secondary*/, const Real /*overrideRadius*/ ) const override
	{
		DEBUG_CRASH(("You must use the object form for this effect"));
	}

	virtual void doFXObj(const Object* primary, const Object* /*secondary*/) const override
	{
		if (primary)
		{
      // first, try the unadorned name.
			doFxAtBones(primary, 0);

      // then, try the 01,02,03...etc names.
			doFxAtBones(primary, 1);
		}
		else
		{
			DEBUG_CRASH(("You must have a primary source for this effect"));
		}
	}

	static void parse(INI *ini, void *instance, void* /*store*/, const void* /*userData*/)
	{
		static const FieldParse myFieldParse[] =
		{
			{ "FX",								  	INI::parseFXList,			    nullptr, offsetof( FXListAtBonePosFXNugget, m_fx ) },
			{ "BoneName",							INI::parseAsciiString,		nullptr, offsetof( FXListAtBonePosFXNugget, m_boneName ) },
			{ "OrientToBone",					INI::parseBool,					  nullptr, offsetof( FXListAtBonePosFXNugget, m_orientToBone ) },
			{ nullptr, nullptr, nullptr, 0 }
		};

		FXListAtBonePosFXNugget* nugget = newInstance( FXListAtBonePosFXNugget );
		ini->initFromINI(nugget, myFieldParse);
		((FXList*)instance)->addFXNugget(nugget);
	}

protected:

	void doFxAtBones(const Object* obj, Int start) const
	{
    Coord3D bonePos[MAX_BONE_POINTS];
    Matrix3D boneMtx[MAX_BONE_POINTS];

    Drawable* draw = obj->getDrawable();
		if (draw)
		{
			// yes, BONEPOS_CURRENT_CLIENT_ONLY -- this is client-only, so should be safe to do.
			Int count = draw->getCurrentClientBonePositions(m_boneName.str(), start, bonePos, boneMtx, MAX_BONE_POINTS);
			for (Int i = 0; i < count; ++i)
			{
				Coord3D p;
				Matrix3D m;
				obj->convertBonePosToWorldPos(&bonePos[i], &boneMtx[i], &p, &m);
				FXList::doFXPos(m_fx, &p, &m, 0.0f, nullptr, 0.0f);
			}
		}
	}

private:

	enum { MAX_BONE_POINTS = 40 };

	const FXList*		m_fx;
  AsciiString     m_boneName;
  Bool            m_orientToBone;
};
EMPTY_DTOR(FXListAtBonePosFXNugget)

//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------

/** Judgement 23/12/2026: a bolt from the first place to the second one, or out of the sky. Drawing only. */
class LightningFXNugget : public FXNugget
{
	MEMORY_POOL_GLUE_WITH_USERLOOKUP_CREATE(LightningFXNugget, "LightningFXNugget")
public:

	LightningFXNugget() : m_width(1.0f), m_branches(3), m_frames(9), m_skyHeight(0.0f), m_spread(0.0f), m_count(1)
	{
		m_color.red = 0.35f;
		m_color.green = 0.7f;
		m_color.blue = 1.0f;
	}

	virtual void doFXObj(const Object* primary, const Object* secondary) const override
	{
		if (primary)
			strike(primary->getPosition(), secondary ? secondary->getPosition() : nullptr);
	}

	virtual void doFXPos(const Coord3D *primary, const Matrix3D* /*primaryMtx*/, const Real /*primarySpeed*/, const Coord3D *secondary, const Real /*overrideRadius*/ ) const override
	{
		if (primary)
			strike(primary, secondary);
	}

	static void parse(INI *ini, void *instance, void* /*store*/, const void* /*userData*/)
	{
		static const FieldParse myFieldParse[] =
		{
			{ "Color",				INI::parseRGBColor,							nullptr, offsetof( LightningFXNugget, m_color ) },
			{ "Width",				INI::parseReal,									nullptr, offsetof( LightningFXNugget, m_width ) },
			{ "Branches",			INI::parseInt,									nullptr, offsetof( LightningFXNugget, m_branches ) },
			{ "Lifetime",			INI::parseDurationUnsignedInt,	nullptr, offsetof( LightningFXNugget, m_frames ) },
			{ "SkyHeight",		INI::parseReal,									nullptr, offsetof( LightningFXNugget, m_skyHeight ) },
			{ "Spread",				INI::parseReal,									nullptr, offsetof( LightningFXNugget, m_spread ) },
			{ "Count",				INI::parseInt,									nullptr, offsetof( LightningFXNugget, m_count ) },
			{ nullptr, nullptr, nullptr, 0 }
		};

		LightningFXNugget* nugget = newInstance( LightningFXNugget );
		ini->initFromINI(nugget, myFieldParse);
		((FXList*)instance)->addFXNugget(nugget);
	}

private:

	void strike(const Coord3D *primary, const Coord3D *secondary) const
	{
		if (!TheLightningEffects || (m_skyHeight <= 0.0f && !secondary))
			return;
		for (Int i = 0; i < m_count; ++i)
		{
			LightningBolt bolt;
			bolt.start = *primary;
			bolt.end = m_skyHeight > 0.0f ? *primary : *secondary;
			if (m_spread > 0.0f)
			{
				bolt.end.x += GameClientRandomValueReal(-m_spread, m_spread);
				bolt.end.y += GameClientRandomValueReal(-m_spread, m_spread);
			}
			if (m_skyHeight > 0.0f)
			{
				bolt.start.x += GameClientRandomValueReal(-0.2f, 0.2f) * m_skyHeight;
				bolt.start.y += GameClientRandomValueReal(-0.2f, 0.2f) * m_skyHeight;
				bolt.start.z += m_skyHeight;
			}
			bolt.width = m_width;
			bolt.branches = m_branches;
			bolt.frames = m_frames;
			bolt.colour = m_color;
			TheLightningEffects->reportBolt(bolt);
		}
	}

	RGBColor		m_color;
	Real				m_width;
	Int					m_branches;
	UnsignedInt	m_frames;
	Real				m_skyHeight;		///< not 0: out of the sky, from this height
	Real				m_spread;
	Int					m_count;
};
EMPTY_DTOR(LightningFXNugget)

//-------------------------------------------------------------------------------------------------
static const FieldParse TheFXListFieldParse[] =
{
	{ "Sound",											SoundFXNugget::parse, nullptr, 0},
	{ "RayEffect",									RayEffectFXNugget::parse, nullptr, 0},
	{ "Tracer",											TracerFXNugget::parse, nullptr, 0},
	{ "LightPulse",									LightPulseFXNugget::parse, nullptr, 0},
	{ "Lightning",									LightningFXNugget::parse, nullptr, 0},
	{ "ViewShake",									ViewShakeFXNugget::parse, nullptr, 0},
	{ "TerrainScorch",							TerrainScorchFXNugget::parse, nullptr, 0},
	{ "ParticleSystem",							ParticleSystemFXNugget::parse, nullptr, 0},
	{ "FXListAtBonePos",						FXListAtBonePosFXNugget::parse, nullptr, 0},
	{ nullptr, nullptr, nullptr, 0 }
};

//-------------------------------------------------------------------------------------------------
FXList::FXList() :
	m_explosionName(FALSE),
	m_noCraterName(FALSE),
	m_craterRadius(0.0f),
	m_lightReady(FALSE),
	m_autoLight(FALSE),
	m_playerColored(FALSE),
	m_sparks(FALSE),
	m_sparkScale(1.0f),
	m_autoLightRadius(0.0f),
	m_autoLightFrames(0),
	m_autoLightRed(0.0f), m_autoLightGreen(0.0f), m_autoLightBlue(0.0f)
{
}

//-------------------------------------------------------------------------------------------------
// TheSuperHackers @feature Judgement 18/12/2026 Explosion lights (Grafik B6): an explosion that has no light
// pulse of its own (most of them: 148 of the original FXLists) gets one. Which: the list draws an additive
// particle system (fire, flash) and shakes the view, leaves a scorch mark or is named a detonation,
// explosion, death or impact. Size and length from the strongest shake; colour from its fire (white fire
// becomes orange, toxin stays green, EMP blue). Drawing only: the light is a client object (W3DDynamicLight),
// nothing of the logic is read or changed, no random value is drawn.
void FXList::prepareExplosionLight() const
{
	m_lightReady = TRUE;
	m_autoLight = FALSE;
	m_sparks = FALSE;
	m_craterRadius = 0.0f;

	FXLightInfo info;
	info.hasLightPulse = FALSE;
	info.hasScorch = FALSE;
	info.scorchRadius = 0.0f;
	info.shake = -1;
	info.playerColored = FALSE;
	info.additiveSystems = 0;
	info.saturation = 0.0f;
	info.red = info.green = info.blue = 0.0f;
	for (FXNuggetList::const_iterator it = m_nuggets.begin(); it != m_nuggets.end(); ++it)
	{
		(*it)->addToLightInfo(info);
	}
	m_playerColored = info.playerColored;
	// Green or blue (toxin, EMP, lasers) keeps its colour; warm, white or grey is fire (white keys take
	// their colour from the texture), and so is a list without fire: a strong fire orange, which also stays
	// orange against blue night.
	Real r = info.red, g = info.green, b = info.blue;
	const Bool fire = info.additiveSystems == 0 || info.saturation < 0.25f || (r >= g && r >= b);
	if (fire)
	{
		r = 1.0f; g = 0.5f; b = 0.12f;
	}
	m_autoLightRed = r;
	m_autoLightGreen = g;
	m_autoLightBlue = b;

	// Sparks and embers (Grafik B7): fire explosions only (no orange sparks from toxin or EMP), as below,
	// and also those with an own light pulse when they scorch or are named so (a light pulse with only a
	// shake is a muzzle flash: no sparks from the barrel). A small plasma hit in the player's colour leaves
	// no orange embers either (the Hagel throws 24 of them next to each other).
	const Bool smallPlasma = info.playerColored && info.hasScorch && info.scorchRadius < 12.0f;
	if (fire && !smallPlasma && info.additiveSystems > 0
		&& (info.hasScorch || m_explosionName || (info.shake >= 0 && !info.hasLightPulse)))
	{
		static const Real sparkScale[] = { 0.6f, 0.8f, 1.0f, 1.3f, 1.7f, 2.2f, 2.8f };
		m_sparks = TRUE;
		m_sparkScale = sparkScale[min(info.shake + 1, (Int)ARRAY_SIZE(sparkScale) - 1)];
	}

	// Craters (Grafik B12): every list that scorches the ground, but fire (napalm, molotov) and the
	// disarming of mines; as wide as the scorch, whose soot lies around the bowl.
	if (info.hasScorch && !m_noCraterName && info.scorchRadius >= 12.0f)
		m_craterRadius = clamp(10.0f, info.scorchRadius, 130.0f);

	if (info.hasLightPulse || info.additiveSystems == 0)
		return;
	if (info.shake < 0 && !info.hasScorch && !m_explosionName)
		return;

	// radius (world units) and fade (seconds) by the strongest shake: none, subtle, normal, strong, severe,
	// cine extreme, cine insane
	static const Real radius[] = { 60.0f, 70.0f, 90.0f, 130.0f, 180.0f, 250.0f, 320.0f };
	static const Real seconds[] = { 0.5f, 0.6f, 0.7f, 0.9f, 1.2f, 1.8f, 2.4f };
	const Int index = min(info.shake + 1, (Int)ARRAY_SIZE(radius) - 1);
	m_autoLightRadius = radius[index];
	m_autoLightFrames = (UnsignedInt)(seconds[index] * (Real)LOGICFRAMES_PER_SECOND);
	m_autoLight = TRUE;
}

//-------------------------------------------------------------------------------------------------
// TheSuperHackers @feature Judgement 18/12/2026 Sparks and embers (Grafik B7): an explosion throws a shower
// of glowing sparks; near the ground it leaves glowing bits lying for a few seconds and embers rising
// above. Amount and size by its strength. The systems live in JudgementDaten.big
// (ParticleSystem/Explosionen.ini); without it nothing happens. Client particles and client random
// numbers only, nothing the logic reads.
static void spawnExplosionSystem(const char *name, const Coord3D *pos, Real count, Real size, Real radius)
{
	const ParticleSystemTemplate *tmpl = TheParticleSystemManager->findTemplate(name);
	if (tmpl == nullptr)
		return;
	ParticleSystem *sys = TheParticleSystemManager->createParticleSystem(tmpl);
	if (sys == nullptr)
		return;
	sys->setPosition(pos);
	sys->setBurstCountMultiplier(count);
	sys->setSizeMultiplier(size);
	if (radius > 0.0f)
		sys->setEmissionVolumeCylinderRadius(radius);
}

void FXList::doExplosionSparks(const Coord3D *pos) const
{
	if (pos == nullptr || TheGlobalData == nullptr || !TheGlobalData->m_useExplosionSparks || TheParticleSystemManager == nullptr)
		return;
	if (!m_lightReady)
		prepareExplosionLight();
	if (!m_sparks)
		return;
	const Real s = m_sparkScale;
	spawnExplosionSystem("JGBlastSparks", pos, s, 0.8f + 0.2f * s, 0.0f);
	// glow on the ground only where the blast is on the ground (not aircraft in the sky)
	if (TheTerrainLogic && pos->z - TheTerrainLogic->getGroundHeight(pos->x, pos->y) < 6.0f)
	{
		Coord3D ground = *pos;
		ground.z = TheTerrainLogic->getGroundHeight(pos->x, pos->y) + 0.3f;
		spawnExplosionSystem("JGBlastGroundEmbers", &ground, s, 1.0f, 8.0f * s);
		spawnExplosionSystem("JGBlastGroundGlow", &ground, 1.0f, s, 0.0f);
		spawnExplosionSystem("JGBlastRisingEmbers", &ground, s, 1.0f, 5.0f * s);
	}
}

//-------------------------------------------------------------------------------------------------
// TheSuperHackers @feature Judgement 18/12/2026 Craters (Grafik B12): an explosion on the ground that scorches
// it also leaves a crater, one of the marks 6..8 of the scorch atlas (EXScorch01), which only the HD file in
// EffectsHDZH.big draws (scripts/renderer/effecthd/brandflecken.py); without HdEffects nothing is added.
// Laid before the nuggets: the scorch marks are drawn newest first, so the crater lies on the soot.
// A client scorch mark and a client random number only; the ground's height stays as it is.
void FXList::doCrater(const Coord3D *pos) const
{
	if (pos == nullptr || TheGlobalData == nullptr || !TheGlobalData->m_useCraters || !TheGlobalData->m_useHdEffects)
		return;
	if (!m_lightReady)
		prepareExplosionLight();
	if (m_craterRadius <= 0.0f || TheTerrainLogic == nullptr || TheGameClient == nullptr)
		return;
	if (pos->z - TheTerrainLogic->getGroundHeight(pos->x, pos->y) > 8.0f || TheTerrainLogic->isUnderwater(pos->x, pos->y))
		return;
	TheGameClient->addScorch(pos, m_craterRadius, (Scorches)GameClientRandomValue(6, 8));
}

//-------------------------------------------------------------------------------------------------
Bool FXList::getMuzzleLightColor(RGBColor *color) const
{
	if (!m_lightReady)
		prepareExplosionLight();
	// An own light pulse does not count: the muzzle FX of the guns have one of radius 15, which
	// W3DDisplay::createLightPulse leaves out as too small (under 2 * PATHFIND_CELL_SIZE + 1).
	if (m_autoLight && TheGlobalData->m_useExplosionLights)
		return FALSE;
	if (m_playerColored && FXPlayerColour::get())
	{
		*color = *FXPlayerColour::get();
		return TRUE;
	}
	color->red = m_autoLightRed;
	color->green = m_autoLightGreen;
	color->blue = m_autoLightBlue;
	return TRUE;
}

//-------------------------------------------------------------------------------------------------
void FXList::doExplosionLight(const Coord3D *pos) const
{
	if (pos == nullptr || TheGlobalData == nullptr || !TheGlobalData->m_useExplosionLights || TheDisplay == nullptr)
		return;
	if (!m_lightReady)
		prepareExplosionLight();
	if (!m_autoLight)
		return;
	RGBColor color;
	color.red = m_autoLightRed;
	color.green = m_autoLightGreen;
	color.blue = m_autoLightBlue;
	// above the blast, so that the ground is lit from above and not only grazed (N.L)
	Coord3D lightPos = *pos;
	lightPos.z += 0.25f * m_autoLightRadius;
	TheDisplay->createLightPulse(&lightPos, &color, 1, m_autoLightRadius, 0, m_autoLightFrames);
}

//-------------------------------------------------------------------------------------------------
FXList::~FXList()
{
	clear();
}

//-------------------------------------------------------------------------------------------------
void FXList::clear()
{
	for (FXNuggetList::iterator it = m_nuggets.begin(); it != m_nuggets.end(); ++it)
	{
		deleteInstance(*it);
	}
	m_nuggets.clear();
	m_lightReady = FALSE;
}

//-------------------------------------------------------------------------------------------------
void FXList::doFXPos(const Coord3D *primary, const Matrix3D* primaryMtx, const Real primarySpeed, const Coord3D *secondary, const Real overrideRadius ) const
{
	const Int playerIndex = rts::getObservedOrLocalPlayer()->getPlayerIndex();

	if (ThePartitionManager->getShroudStatusForPlayer(playerIndex, primary) != CELLSHROUD_CLEAR)
		return;

	doCrater(primary);
	for (FXNuggetList::const_iterator it = m_nuggets.begin(); it != m_nuggets.end(); ++it)
	{
		(*it)->doFXPos(primary, primaryMtx, primarySpeed, secondary, overrideRadius);
	}
	doExplosionLight(primary);
	doExplosionSparks(primary);
}

//-------------------------------------------------------------------------------------------------
void FXList::doFXObj(const Object* primary, const Object* secondary) const
{
	const Int playerIndex = rts::getObservedOrLocalPlayer()->getPlayerIndex();

	if (primary && primary->getShroudedStatus(playerIndex) > OBJECTSHROUD_PARTIAL_CLEAR)
		return;	//the primary object is fogged or shrouded so don't bother with the effect.

	// Without a shooter the energy effects take the colour of the object itself, for example when it dies.
	const FXPlayerColour playerColour( FXPlayerColour::get() ? nullptr : primary );

	if (primary)
		doCrater(primary->getPosition());
	for (FXNuggetList::const_iterator it = m_nuggets.begin(); it != m_nuggets.end(); ++it)
	{

		// HERE THE PRIMARY IS THE GUY RECEIVING THE FX, AND SECONDARY MIGHT BE THE GUY DEALING IT
		(*it)->doFXObj(primary, secondary);
	}
	if (primary)
	{
		doExplosionLight(primary->getPosition());
		doExplosionSparks(primary->getPosition());
	}
}



//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------
//-------------------------------------------------------------------------------------------------

//-------------------------------------------------------------------------------------------------
FXListStore::FXListStore()
{
}

//-------------------------------------------------------------------------------------------------
FXListStore::~FXListStore()
{
	m_fxmap.clear();
}

//-------------------------------------------------------------------------------------------------
const FXList *FXListStore::findFXList(const char* name) const
{
	if (stricmp(name, "None") == 0)
		return nullptr;

  FXListMap::const_iterator it = m_fxmap.find(NAMEKEY(name));
  if (it != m_fxmap.end())
	{
		return &(*it).second;
	}
	return nullptr;
}

//-------------------------------------------------------------------------------------------------
/*static */ void FXListStore::parseFXListDefinition(INI *ini)
{
	// read the FXList name
	const char *c = ini->getNextToken();
	NameKeyType key = TheNameKeyGenerator->nameToKey(c);
	FXList& fxl = TheFXListStore->m_fxmap[key];
	fxl.clear();
	// Explosion lights (Grafik B6): the name counts when the list neither shakes nor scorches.
	AsciiString name(c);
	name.toLower();
	fxl.setExplosionName(strstr(name.str(), "detonation") || strstr(name.str(), "explosion")
		|| strstr(name.str(), "death") || strstr(name.str(), "impact"));
	fxl.setNoCraterName((strstr(name.str(), "napalm") && !strstr(name.str(), "nuke")) || strstr(name.str(), "molotov")
		|| strstr(name.str(), "disarming"));
	ini->initFromINI(&fxl, TheFXListFieldParse);
}

//-------------------------------------------------------------------------------------------------
/*static*/ void INI::parseFXListDefinition(INI *ini)
{
	FXListStore::parseFXListDefinition(ini);
}
