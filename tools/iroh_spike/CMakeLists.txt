# Builds spike_main.cpp against the smash4_iroh static library.
#
# The Rust library is built first with cargo, e.g.
#   cargo build --release                                   (Linux)
#   cargo build --release --target x86_64-pc-windows-msvc   (Windows / MSVC)
# then:
#   cmake -S . -B build -DSMASH4_IROH_LIB=<path to libsmash4_iroh.a or smash4_iroh.lib>
#   cmake --build build --config Release
cmake_minimum_required(VERSION 3.16)
project(smash4_iroh_spike CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

if(NOT SMASH4_IROH_LIB)
  if(WIN32)
    set(SMASH4_IROH_LIB ${CMAKE_CURRENT_SOURCE_DIR}/target/x86_64-pc-windows-msvc/release/smash4_iroh.lib)
  else()
    set(SMASH4_IROH_LIB ${CMAKE_CURRENT_SOURCE_DIR}/target/release/libsmash4_iroh.a)
  endif()
endif()

add_executable(smash4_iroh_spike spike_main.cpp)
target_include_directories(smash4_iroh_spike PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/include)
target_link_libraries(smash4_iroh_spike PRIVATE ${SMASH4_IROH_LIB})

if(MSVC)
  # Rust's x86_64-pc-windows-msvc std links against the release C runtime (/MD).
  set_property(TARGET smash4_iroh_spike PROPERTY MSVC_RUNTIME_LIBRARY "MultiThreadedDLL")
  # System libraries the Rust code needs (rustc --print native-static-libs for this crate).
  target_link_libraries(smash4_iroh_spike PRIVATE
    ws2_32 bcrypt ntdll userenv iphlpapi advapi32 kernel32 ole32 oleaut32 secur32 crypt32 ncrypt
    shell32 user32 dbghelp synchronization propsys runtimeobject)
else()
  find_package(Threads REQUIRED)
  target_link_libraries(smash4_iroh_spike PRIVATE Threads::Threads ${CMAKE_DL_LIBS} m rt util gcc_s)
endif()
