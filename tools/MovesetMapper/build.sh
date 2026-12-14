#!/bin/sh
# Builds the Moveset Mapper on Linux (Mono's xbuild + Microsoft's C# compiler from the .NET SDK), like Sm4shCommand
# (tools/Sm4shCommand/README.md "Build"): on a copy of tools/Sm4shCommand and tools/MovesetMapper in WORK, with the two
# case links Sm4shCommand's project files expect. The exe and its files end up in WORK/tools/MovesetMapper/MovesetMapper/bin/Release.
#   tools/MovesetMapper/build.sh WORK [CSC_DLL]
set -e
WORK=$1
CSC=${2:-$(ls -d /usr/lib/dotnet/sdk/*/Roslyn/bincore/csc.dll | sort | tail -n 1)}
HERE=$(cd "$(dirname "$0")" && pwd)
TOOLS=$(dirname "$HERE")
[ -n "$WORK" ] || { echo "usage: build.sh WORK [CSC_DLL]"; exit 2; }
mkdir -p "$WORK/roslyn" "$WORK/tools"
printf '#!/bin/sh\nexec dotnet %s "$@"\n' "$CSC" > "$WORK/roslyn/csc"
chmod +x "$WORK/roslyn/csc"
rm -rf "$WORK/tools/Sm4shCommand" "$WORK/tools/MovesetMapper"
cp -r "$TOOLS/Sm4shCommand" "$TOOLS/MovesetMapper" "$WORK/tools/"
rm -rf "$WORK/tools/Sm4shCommand/SALT/SALT/bin" "$WORK/tools/Sm4shCommand/SALT/SALT/obj" "$WORK/tools/Sm4shCommand/SM4SHCommand/bin" \
       "$WORK/tools/Sm4shCommand/SM4SHCommand/obj" "$WORK/tools/MovesetMapper/MovesetMapper/bin" "$WORK/tools/MovesetMapper/MovesetMapper/obj"
[ -e "$WORK/tools/Sm4shCommand/SALT/SALT/PARAMS" ] || ln -s Params "$WORK/tools/Sm4shCommand/SALT/SALT/PARAMS"
[ -e "$WORK/tools/Sm4shCommand/SM4SHCommand/GUI" ] || ln -s Gui "$WORK/tools/Sm4shCommand/SM4SHCommand/GUI"
cd "$WORK/tools/MovesetMapper"
xbuild MovesetMapper/MovesetMapper.csproj /p:Configuration=Release /p:CscToolPath="$WORK/roslyn" /p:CscToolExe=csc
