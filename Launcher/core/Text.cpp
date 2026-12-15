// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: UTF-8 <-> UTF-16 for paths and the user interface.

#include "Text.h"

#include "WinCommon.h"

namespace zhl
{

std::string toUtf8(std::wstring_view wide)
{
	if (wide.empty())
		return {};
	const int size = WideCharToMultiByte(CP_UTF8, 0, wide.data(), static_cast<int>(wide.size()), nullptr, 0, nullptr, nullptr);
	std::string utf8(static_cast<std::size_t>(size > 0 ? size : 0), '\0');
	if (size > 0)
		WideCharToMultiByte(CP_UTF8, 0, wide.data(), static_cast<int>(wide.size()), utf8.data(), size, nullptr, nullptr);
	return utf8;
}

std::wstring fromUtf8(std::string_view utf8)
{
	if (utf8.empty())
		return {};
	const int size = MultiByteToWideChar(CP_UTF8, 0, utf8.data(), static_cast<int>(utf8.size()), nullptr, 0);
	std::wstring wide(static_cast<std::size_t>(size > 0 ? size : 0), L'\0');
	if (size > 0)
		MultiByteToWideChar(CP_UTF8, 0, utf8.data(), static_cast<int>(utf8.size()), wide.data(), size);
	return wide;
}

} // namespace zhl
