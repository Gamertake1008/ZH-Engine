// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: SHA-256 over memory and files (Windows CNG).

#pragma once

#include <array>
#include <cstdint>
#include <filesystem>
#include <string>
#include <string_view>

namespace zhl
{

using Sha256Digest = std::array<std::uint8_t, 32>;

// Hash of a block of memory. Throws std::runtime_error if CNG fails.
Sha256Digest sha256(const void *data, std::size_t size);
Sha256Digest sha256(std::string_view text);

// Hash and size of a whole file. Returns false if the file cannot be opened or read.
bool sha256File(const std::filesystem::path &file, Sha256Digest &digest, std::uint64_t &size);

// 64 lowercase hex digits.
std::string toHex(const Sha256Digest &digest);

// Accepts exactly 64 lowercase hex digits.
bool fromHex(std::string_view hex, Sha256Digest &digest);

} // namespace zhl
