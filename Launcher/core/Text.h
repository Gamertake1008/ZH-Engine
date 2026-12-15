// SPDX-License-Identifier: GPL-3.0-or-later
// ZH-Engine launcher: UTF-8 <-> UTF-16 for paths and the user interface.

#pragma once

#include <string>
#include <string_view>

namespace zhl
{

std::string toUtf8(std::wstring_view wide);
std::wstring fromUtf8(std::string_view utf8);

} // namespace zhl
