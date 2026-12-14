cmake_minimum_required( VERSION 3.10 )

# Project name and programming language
project( pipenetwork CXX )

set( CMAKE_CXX_STANDARD 11 )
set( CMAKE_CXX_STANDARD_REQUIRED ON )

# Gather file names and store them in CMake variables
file( GLOB LIBRARY_SOURCE_FILES library/src/*.cpp )
file( GLOB TEST_SOURCE_FILES library/test/*.cpp )
file( GLOB HEADER_FILES library/inc/*.h* )

# Enables exporting all symbols to the dll on windows
set( CMAKE_WINDOWS_EXPORT_ALL_SYMBOLS ON )

# When using gcc add fPIC (position independent code) and warnings.
if( CMAKE_COMPILER_IS_GNUCXX )
    set( CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -fPIC -Wall -Wextra" )
endif( CMAKE_COMPILER_IS_GNUCXX )

# Put the library, driver and test runner in one folder so Windows finds the dll
set( CMAKE_RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin )
set( CMAKE_LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin )

# Add compilation target for our library. Adding header files here will make
# them show up in Visual Studio. We still need to set include folders later.
add_library( pipenetwork SHARED ${LIBRARY_SOURCE_FILES} ${HEADER_FILES} )

# Add compilation target for our executables
add_executable( main drivers/main.cpp )
add_executable( pipenetwork_testrunner ${TEST_SOURCE_FILES} )

# Add include dependencies
target_include_directories( pipenetwork PUBLIC library/inc )
target_include_directories( pipenetwork_testrunner PUBLIC external/catch )

# The driver reads data/pipedata.txt by default
target_compile_definitions( main PRIVATE PIPENETWORK_DATA_DIR="${CMAKE_CURRENT_SOURCE_DIR}/data" )

# Catch v2's POSIX signal handler does not compile with glibc >= 2.34 (SIGSTKSZ is no longer constant)
target_compile_definitions( pipenetwork_testrunner PRIVATE CATCH_CONFIG_NO_POSIX_SIGNALS )

# Add link dependencies
target_link_libraries( pipenetwork_testrunner PUBLIC pipenetwork )
target_link_libraries( main PUBLIC pipenetwork )

# Register the unit tests with CTest
enable_testing( )
add_test( NAME pipenetwork_tests COMMAND pipenetwork_testrunner WORKING_DIRECTORY ${CMAKE_BINARY_DIR} )
