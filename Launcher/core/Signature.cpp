// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: ECDSA P-256 signatures over SHA-256 (Windows CNG).

#include "Signature.h"

#include "WinCommon.h"

#include <bcrypt.h>

#include <algorithm>
#include <stdexcept>

namespace zhl
{

namespace
{

constexpr ULONG kCoordinateSize = 32;
constexpr ULONG kPublicBlobSize = sizeof(BCRYPT_ECCKEY_BLOB) + 2 * kCoordinateSize;
constexpr ULONG kPrivateBlobSize = sizeof(BCRYPT_ECCKEY_BLOB) + 3 * kCoordinateSize;

class EcdsaProvider
{
public:
	EcdsaProvider()
	{
		if (!BCRYPT_SUCCESS(BCryptOpenAlgorithmProvider(&m_alg, BCRYPT_ECDSA_P256_ALGORITHM, nullptr, 0)))
			throw std::runtime_error("BCryptOpenAlgorithmProvider(ECDSA_P256) failed");
	}
	~EcdsaProvider() { BCryptCloseAlgorithmProvider(m_alg, 0); }
	EcdsaProvider(const EcdsaProvider &) = delete;
	EcdsaProvider &operator=(const EcdsaProvider &) = delete;

	BCRYPT_ALG_HANDLE handle() const { return m_alg; }

private:
	BCRYPT_ALG_HANDLE m_alg = nullptr;
};

class Key
{
public:
	Key() = default;
	~Key()
	{
		if (m_key)
			BCryptDestroyKey(m_key);
	}
	Key(const Key &) = delete;
	Key &operator=(const Key &) = delete;

	BCRYPT_KEY_HANDLE *out() { return &m_key; }
	BCRYPT_KEY_HANDLE get() const { return m_key; }

private:
	BCRYPT_KEY_HANDLE m_key = nullptr;
};

// Checks the blob header before handing it to CNG, so that a wrong file gives a clear false.
bool hasHeader(const KeyBlob &blob, ULONG magic, ULONG size)
{
	if (blob.size() != size)
		return false;
	const BCRYPT_ECCKEY_BLOB *header = reinterpret_cast<const BCRYPT_ECCKEY_BLOB *>(blob.data());
	return header->dwMagic == magic && header->cbKey == kCoordinateSize;
}

bool importKey(const EcdsaProvider &provider, const KeyBlob &blob, LPCWSTR type, Key &key)
{
	return BCRYPT_SUCCESS(BCryptImportKeyPair(provider.handle(), nullptr, type, key.out(),
		const_cast<PUCHAR>(blob.data()), static_cast<ULONG>(blob.size()), 0));
}

bool exportKey(const Key &key, LPCWSTR type, ULONG expectedSize, KeyBlob &blob)
{
	ULONG size = 0;
	if (!BCRYPT_SUCCESS(BCryptExportKey(key.get(), nullptr, type, nullptr, 0, &size, 0)) || size != expectedSize)
		return false;
	blob.assign(size, 0);
	return BCRYPT_SUCCESS(BCryptExportKey(key.get(), nullptr, type, blob.data(), size, &size, 0)) && size == expectedSize;
}

} // namespace

KeyPair generateKeyPair()
{
	EcdsaProvider provider;
	Key key;
	if (!BCRYPT_SUCCESS(BCryptGenerateKeyPair(provider.handle(), key.out(), 256, 0)))
		throw std::runtime_error("BCryptGenerateKeyPair failed");
	if (!BCRYPT_SUCCESS(BCryptFinalizeKeyPair(key.get(), 0)))
		throw std::runtime_error("BCryptFinalizeKeyPair failed");

	KeyPair pair;
	if (!exportKey(key, BCRYPT_ECCPRIVATE_BLOB, kPrivateBlobSize, pair.privateBlob)
		|| !exportKey(key, BCRYPT_ECCPUBLIC_BLOB, kPublicBlobSize, pair.publicBlob))
		throw std::runtime_error("BCryptExportKey failed");
	return pair;
}

bool publicFromPrivate(const KeyBlob &privateBlob, KeyBlob &publicBlob)
{
	if (!hasHeader(privateBlob, BCRYPT_ECDSA_PRIVATE_P256_MAGIC, kPrivateBlobSize))
		return false;
	EcdsaProvider provider;
	Key key;
	return importKey(provider, privateBlob, BCRYPT_ECCPRIVATE_BLOB, key)
		&& exportKey(key, BCRYPT_ECCPUBLIC_BLOB, kPublicBlobSize, publicBlob);
}

bool signDigest(const KeyBlob &privateBlob, const Sha256Digest &digest, Signature &signature)
{
	if (!hasHeader(privateBlob, BCRYPT_ECDSA_PRIVATE_P256_MAGIC, kPrivateBlobSize))
		return false;
	EcdsaProvider provider;
	Key key;
	if (!importKey(provider, privateBlob, BCRYPT_ECCPRIVATE_BLOB, key))
		return false;
	ULONG size = 0;
	return BCRYPT_SUCCESS(BCryptSignHash(key.get(), nullptr, const_cast<PUCHAR>(digest.data()),
			   static_cast<ULONG>(digest.size()), signature.data(), static_cast<ULONG>(signature.size()), &size, 0))
		&& size == signature.size();
}

bool verifyDigest(const KeyBlob &publicBlob, const Sha256Digest &digest, const Signature &signature)
{
	if (!hasHeader(publicBlob, BCRYPT_ECDSA_PUBLIC_P256_MAGIC, kPublicBlobSize))
		return false;
	EcdsaProvider provider;
	Key key;
	if (!importKey(provider, publicBlob, BCRYPT_ECCPUBLIC_BLOB, key))
		return false;
	// Anything but STATUS_SUCCESS (STATUS_INVALID_SIGNATURE included) is a rejection.
	return BCryptVerifySignature(key.get(), nullptr, const_cast<PUCHAR>(digest.data()),
			   static_cast<ULONG>(digest.size()), const_cast<PUCHAR>(signature.data()),
			   static_cast<ULONG>(signature.size()), 0)
		== 0;
}

std::string signatureToHex(const Signature &signature)
{
	static const char digits[] = "0123456789abcdef";
	std::string hex;
	hex.reserve(signature.size() * 2);
	for (std::uint8_t byte : signature)
	{
		hex.push_back(digits[byte >> 4]);
		hex.push_back(digits[byte & 15]);
	}
	return hex;
}

bool signatureFromHex(std::string_view hex, Signature &signature)
{
	// Reuse the strict 32-byte parser for both halves.
	Sha256Digest r{}, s{};
	if (hex.size() != signature.size() * 2 || !fromHex(hex.substr(0, 64), r) || !fromHex(hex.substr(64), s))
		return false;
	std::copy(r.begin(), r.end(), signature.begin());
	std::copy(s.begin(), s.end(), signature.begin() + 32);
	return true;
}

} // namespace zhl
