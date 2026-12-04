# Runs rhitest with the given options, then compares its screenshot against a
# reference image with imagediff. Used by CTest (see CMakeLists.txt), but can
# also be started by hand:
#   cmake -DRHITEST=... -DIMAGEDIFF=... -DREFERENCE=... -DOUTPUT=... "-DARGS=--msaa;4" -P RunImageTest.cmake

foreach(var RHITEST IMAGEDIFF REFERENCE OUTPUT)
    if(NOT DEFINED ${var})
        message(FATAL_ERROR "RunImageTest: ${var} is not set")
    endif()
endforeach()
if(NOT DEFINED TOLERANCE)
    set(TOLERANCE 8)
endif()
if(NOT DEFINED MAX_BAD_PERCENT)
    set(MAX_BAD_PERCENT 0.5)
endif()

get_filename_component(outDir "${OUTPUT}" DIRECTORY)
file(MAKE_DIRECTORY "${outDir}")
file(REMOVE "${OUTPUT}")

execute_process(
    COMMAND "${RHITEST}" --frames 120 ${ARGS} --screenshot "${OUTPUT}"
    RESULT_VARIABLE renderResult)
if(NOT renderResult EQUAL 0)
    message(FATAL_ERROR "rhitest failed (exit code ${renderResult})")
endif()

execute_process(
    COMMAND "${IMAGEDIFF}" "${REFERENCE}" "${OUTPUT}"
        --tolerance ${TOLERANCE} --max-bad-percent ${MAX_BAD_PERCENT}
        --out "${OUTPUT}.diff.bmp"
    RESULT_VARIABLE diffResult)
if(NOT diffResult EQUAL 0)
    message(FATAL_ERROR "image differs from ${REFERENCE} (see ${OUTPUT}.diff.bmp)")
endif()
