// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: SHA-256 over memory and files (Windows CNG).

#include "Hash.h"

#include "WinCommon.h"

#include <bcrypt.h>

#include <memory>
#include <stdexcept>
#include <vector>

namespace zhl
{

namespace
{

class Sha256Context
{
public:
	Sha256Context()
	{
		if (!BCRYPT_SUCCESS(BCryptOpenAlgorithmProvider(&m_alg, BCRYPT_SHA256_ALGORITHM, nullptr, 0)))
			throw std::runtime_error("BCryptOpenAlgorithmProvider(SHA256) failed");
		if (!BCRYPT_SUCCESS(BCryptCreateHash(m_alg, &m_hash, nullptr, 0, nullptr, 0, 0)))
		{
			BCryptCloseAlgorithmProvider(m_alg, 0);
			throw std::runtime_error("BCryptCreateHash failed");
		}
	}

	~Sha256Context()
	{
		BCryptDestroyHash(m_hash);
		BCryptCloseAlgorithmProvider(m_alg, 0);
	}

	Sha256Context(const Sha256Context &) = delete;
	Sha256Context &operator=(const Sha256Context &) = delete;

	void update(const void *data, std::size_t size)
	{
		const std::uint8_t *bytes = static_cast<const std::uint8_t *>(data);
		while (size > 0)
		{
			// BCryptHashData takes a ULONG length.
			const ULONG chunk = size > 0x40000000u ? 0x40000000u : static_cast<ULONG>(size);
			if (!BCRYPT_SUCCESS(BCryptHashData(m_hash, const_cast<PUCHAR>(bytes), chunk, 0)))
				throw std::runtime_error("BCryptHashData failed");
			bytes += chunk;
			size -= chunk;
		}
	}

	Sha256Digest finish()
	{
		Sha256Digest digest{};
		if (!BCRYPT_SUCCESS(BCryptFinishHash(m_hash, digest.data(), static_cast<ULONG>(digest.size()), 0)))
			throw std::runtime_error("BCryptFinishHash failed");
		return digest;
	}

private:
	BCRYPT_ALG_HANDLE m_alg = nullptr;
	BCRYPT_HASH_HANDLE m_hash = nullptr;
};

} // namespace

Sha256Digest sha256(const void *data, std::size_t size)
{
	Sha256Context context;
	context.update(data, size);
	return context.finish();
}

Sha256Digest sha256(std::string_view text)
{
	return sha256(text.data(), text.size());
}

bool sha256File(const std::filesystem::path &file, Sha256Digest &digest, std::uint64_t &size)
{
	HANDLE handle = CreateFileW(file.c_str(), GENERIC_READ, FILE_SHARE_READ, nullptr, OPEN_EXISTING,
		FILE_ATTRIBUTE_NORMAL | FILE_FLAG_SEQUENTIAL_SCAN, nullptr);
	if (handle == INVALID_HANDLE_VALUE)
		return false;

	Sha256Context context;
	std::vector<std::uint8_t> buffer(1 << 20);
	std::uint64_t total = 0;
	bool ok = true;
	for (;;)
	{
		DWORD read = 0;
		if (!ReadFile(handle, buffer.data(), static_cast<DWORD>(buffer.size()), &read, nullptr))
		{
			ok = false;
			break;
		}
		if (read == 0)
			break;
		context.update(buffer.data(), read);
		total += read;
	}
	CloseHandle(handle);
	if (!ok)
		return false;

	digest = context.finish();
	size = total;
	return true;
}

std::string toHex(const Sha256Digest &digest)
{
	static const char digits[] = "0123456789abcdef";
	std::string hex;
	hex.reserve(digest.size() * 2);
	for (std::uint8_t byte : digest)
	{
		hex.push_back(digits[byte >> 4]);
		hex.push_back(digits[byte & 15]);
	}
	return hex;
}

bool fromHex(std::string_view hex, Sha256Digest &digest)
{
	if (hex.size() != digest.size() * 2)
		return false;
	for (std::size_t i = 0; i < digest.size(); ++i)
	{
		int value = 0;
		for (int half = 0; half < 2; ++half)
		{
			const char c = hex[i * 2 + half];
			int nibble;
			if (c >= '0' && c <= '9')
				nibble = c - '0';
			else if (c >= 'a' && c <= 'f')
				nibble = c - 'a' + 10;
			else
				return false;
			value = value * 16 + nibble;
		}
		digest[i] = static_cast<std::uint8_t>(value);
	}
	return true;
}

} // namespace zhl
