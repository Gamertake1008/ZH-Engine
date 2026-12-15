// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: ECDSA P-256 signatures over SHA-256 (Windows CNG).
//
// Keys are stored as raw CNG blobs: the public key as BCRYPT_ECCPUBLIC_BLOB (72 bytes),
// the private key as BCRYPT_ECCPRIVATE_BLOB (104 bytes). A signature is r || s (64 bytes).

#pragma once

#include "Hash.h"

#include <array>
#include <cstdint>
#include <vector>

namespace zhl
{

using Signature = std::array<std::uint8_t, 64>;
using KeyBlob = std::vector<std::uint8_t>;

struct KeyPair
{
	KeyBlob privateBlob;
	KeyBlob publicBlob;
};

// Creates a new P-256 key pair. Throws std::runtime_error if CNG fails.
KeyPair generateKeyPair();

// Derives the public blob from a private blob. Returns false if the blob is not a P-256 private key.
bool publicFromPrivate(const KeyBlob &privateBlob, KeyBlob &publicBlob);

// Signs a SHA-256 digest. Returns false if the private blob is not a P-256 private key.
bool signDigest(const KeyBlob &privateBlob, const Sha256Digest &digest, Signature &signature);

// True only if the signature is valid for the digest under the public key.
bool verifyDigest(const KeyBlob &publicBlob, const Sha256Digest &digest, const Signature &signature);

// 128 lowercase hex digits, and the strict reverse.
std::string signatureToHex(const Signature &signature);
bool signatureFromHex(std::string_view hex, Signature &signature);

} // namespace zhl
