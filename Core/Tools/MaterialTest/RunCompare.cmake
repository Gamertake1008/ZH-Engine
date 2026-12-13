# Renders a materialtest scene with a Direct3D 11 path and compares the picture with the one
# Direct3D 8 (original fixed-function pipeline) drew of it, kept in REFERENCE.
#   cmake -DMATERIALTEST=... -DIMAGEDIFF=... -DOUTDIR=... -DREFERENCE=... [-DSCENE=material|lighting|...] [-DTEST_API=d3d11|w3d] -P RunCompare.cmake
# TEST_API d3d11 (default): the check library (reproduction of Direct3D 8).
# TEST_API w3d: the material shader of the renderer (W3DMaterial); both sides then
# draw only what exists in W3D terms (--w3d).

foreach(var MATERIALTEST IMAGEDIFF OUTDIR REFERENCE)
    if(NOT DEFINED ${var})
        message(FATAL_ERROR "RunCompare: ${var} is not set")
    endif()
endforeach()
if(NOT DEFINED SCENE)
    set(SCENE material)
endif()
if(NOT DEFINED TEST_API)
    set(TEST_API d3d11)
endif()
set(_extra)
set(_tag ${SCENE})
if(TEST_API STREQUAL "w3d")
    set(_extra --w3d)
    set(_tag ${SCENE}-w3dvergleich)
endif()
file(MAKE_DIRECTORY "${OUTDIR}")

set(_reference "${REFERENCE}/${_tag}-d3d8.bmp")
if(NOT EXISTS "${_reference}")
    message(FATAL_ERROR "RunCompare: no Direct3D 8 picture ${_reference}")
endif()
file(REMOVE "${OUTDIR}/${_tag}-${TEST_API}.bmp")
execute_process(COMMAND "${MATERIALTEST}" --api ${TEST_API} ${_extra} --scene ${SCENE} --screenshot "${OUTDIR}/${_tag}-${TEST_API}.bmp" RESULT_VARIABLE result)
if(NOT result EQUAL 0)
    message(FATAL_ERROR "materialtest --api ${TEST_API} failed (exit code ${result})")
endif()

# Same GPU, same maths: the pictures are expected to be identical. A little
# tolerance covers drivers that round the fixed-function pipeline differently.
execute_process(
    COMMAND "${IMAGEDIFF}" "${_reference}" "${OUTDIR}/${_tag}-${TEST_API}.bmp" --tolerance 2 --max-bad-percent 0.05 --out "${OUTDIR}/${_tag}-diff.bmp"
    RESULT_VARIABLE diffResult)
if(NOT diffResult EQUAL 0)
    message(FATAL_ERROR "${TEST_API} output differs from Direct3D 8 (scene ${SCENE}, see ${OUTDIR}/${_tag}-diff.bmp)")
endif()
