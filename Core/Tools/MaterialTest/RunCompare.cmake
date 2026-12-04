# Renders the material test scene with Direct3D 8 (original fixed-function
# pipeline) and Direct3D 11 (new material system) and compares both pictures.
#   cmake -DMATERIALTEST=... -DIMAGEDIFF=... -DOUTDIR=... [-DSCENE=material|lighting] -P RunCompare.cmake

foreach(var MATERIALTEST IMAGEDIFF OUTDIR)
    if(NOT DEFINED ${var})
        message(FATAL_ERROR "RunCompare: ${var} is not set")
    endif()
endforeach()
if(NOT DEFINED SCENE)
    set(SCENE material)
endif()
file(MAKE_DIRECTORY "${OUTDIR}")

foreach(api d3d8 d3d11)
    file(REMOVE "${OUTDIR}/${SCENE}-${api}.bmp")
    execute_process(COMMAND "${MATERIALTEST}" --api ${api} --scene ${SCENE} --screenshot "${OUTDIR}/${SCENE}-${api}.bmp" RESULT_VARIABLE result)
    if(NOT result EQUAL 0)
        message(FATAL_ERROR "materialtest --api ${api} failed (exit code ${result})")
    endif()
endforeach()

# Same GPU, same maths: the pictures are expected to be identical. A little
# tolerance covers drivers that round the fixed-function emulation differently.
execute_process(
    COMMAND "${IMAGEDIFF}" "${OUTDIR}/${SCENE}-d3d8.bmp" "${OUTDIR}/${SCENE}-d3d11.bmp" --tolerance 2 --max-bad-percent 0.05 --out "${OUTDIR}/${SCENE}-diff.bmp"
    RESULT_VARIABLE diffResult)
if(NOT diffResult EQUAL 0)
    message(FATAL_ERROR "Direct3D 11 material output differs from Direct3D 8 (scene ${SCENE}, see ${OUTDIR}/${SCENE}-diff.bmp)")
endif()
