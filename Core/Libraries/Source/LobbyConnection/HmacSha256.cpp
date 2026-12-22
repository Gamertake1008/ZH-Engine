/*
**	Command & Conquer Generals Zero Hour(tm)
**	Copyright 2026 TheSuperHackers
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

#include "LobbyConnection/HmacSha256.h"

#include <windows.h>
#include <bcrypt.h>

bool HmacSha256(const unsigned char key[32], const char *message, size_t length, unsigned char mac[32])
{
	BCRYPT_ALG_HANDLE algorithm = nullptr;
	BCRYPT_HASH_HANDLE hash = nullptr;
	const bool hashed = BCryptOpenAlgorithmProvider(&algorithm, BCRYPT_SHA256_ALGORITHM, nullptr, BCRYPT_ALG_HANDLE_HMAC_FLAG) == 0
		&& BCryptCreateHash(algorithm, &hash, nullptr, 0, const_cast<PUCHAR>(key), 32, 0) == 0
		&& BCryptHashData(hash, reinterpret_cast<PUCHAR>(const_cast<char *>(message)), static_cast<ULONG>(length), 0) == 0
		&& BCryptFinishHash(hash, mac, 32, 0) == 0;
	if (hash != nullptr)
		BCryptDestroyHash(hash);
	if (algorithm != nullptr)
		BCryptCloseAlgorithmProvider(algorithm, 0);
	return hashed;
}
