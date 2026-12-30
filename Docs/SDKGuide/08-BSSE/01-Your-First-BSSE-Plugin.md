# Your First BSSE Plugin

[SDK Guide](../README.md) / [BSSE](README.md)

A native plugin is a Windows library (DLL) that the BioShock Script
Extender (BSSE) loads into the game. If you only need to reload settings
or register a Flash panel, [check the options that work without a DLL](README.md#when-to-use-bsse).

In this tutorial you will build **Logger**, package it as a mod and
check the log for messages when the plugin starts and stops. This tests
the whole setup before you add gameplay code. Keep the same command
prompt for the [other examples](README.md#reading-order).

Check `System\Build.ini` in your edition's workspace. Use its headers
and examples with the shared tools in the same SDK installation.
For rollback, see [Setup](../01-Getting-Started/02-Setup.md#return-to-a-previous-version).
Before testing, [protect your saves](07-Packaging-and-Launching.md#keep-ordinary-play-separate).

## Set up Visual Studio 2026

We recommend **Visual Studio 2026** with the **Desktop development with C++**
workload for BSSE plugins. Both editions of the game load **32-bit x86**
DLLs, even on 64-bit Windows.

1. Install [Visual Studio 2026](https://visualstudio.microsoft.com/vs/community/)
   or open **Visual Studio Installer** and choose **Modify** for your
   existing installation.
2. Select **Desktop development with C++**. Under **Installation details**,
   include the MSVC x64/x86 build tools and a Windows SDK. Apply the changes.
3. In the Windows Start menu, search for **x64_x86 Cross Tools Command Prompt**
   and open the one for Visual Studio 2026. Check the target in that prompt.

```bat
echo %VSCMD_ARG_TGT_ARCH%
where cl
```

The first command should print `x86`. The first compiler path should end
in `\Hostx64\x86\cl.exe`. The `Hostx64` part describes the compiler itself.
The final `x86` folder indicates that it builds 32-bit DLLs. If you see
an x64 target or `cl` is missing, [check your setup](08-Debugging-a-Plugin.md#diagnose-a-rejection).

The examples use the static C runtime (`/MT`). The BioShock SDK supplies
the headers, host and packaging tools. You can build all examples from
this prompt without creating a Visual Studio project or installing Detours.

## Prepare a writable copy

On Windows x64, [finish setup](../01-Getting-Started/02-Setup.md#choose-the-game) in SDK
Manager for the matching edition. Use a clean, writable test installation of
your game. Reuse it after restoring originals between examples. Keep
Steam signed in for Legacy. Close the game.

Run the commands one at a time in the same prompt. Stop on any error.
Adjust the paths below. `SDK` names the folder containing
`System\SDKManager.exe`. Use a fresh short working folder outside the
SDK and game for each edition. Keep a separate, private Mod Manager
data folder for each test installation.

```bat
set "SDK=C:\BioShockSDK"
```

For **GOG 2007 build 127339** use

```bat
set "WS=%SDK%"
set "GAME=C:\Games\GOGTest"
set "ED=2007"
set "BUILD=127339"
set "WORK=C:\Mods\GOG"
```

For **Steam Legacy build 29852** use

```bat
set "WS=%SDK%\Legacy"
set "GAME=C:\Games\LegacyTest"
set "ED=legacy"
set "BUILD=29852"
set "WORK=C:\Mods\Legacy"
```

Copy the editable examples and set the shared tool paths.

```bat
set "TARGET=bioshock-%ED%"
set "TOOLS=%SDK%\System"
set "DATA=%WORK%\Data"
set "PLAYER=%TOOLS%\BioShockModManager.exe"
xcopy "%WS%\BSSE\examples" "%WORK%\Examples\" /E /I
```

## Build Logger

Open `Logger.c` and the matching `2007.bsproject` or `legacy.bsproject`
in your copy. The project is the editable manifest. Its `nativePlugin`
entry names the DLL relative to the project. The following commands
compile, link, inspect the DLL without loading it and build the archive.

```bat
cd /d "%WORK%\Examples\Logger"
cl /nologo /O2 /MT /LD /W4 /WX /DBSSE_BUILD_PLUGIN /DGAME_BUILD=%BUILD% /I"%WS%\BSSE\include" Logger.c /FeLogger.dll
"%TOOLS%\BioMod.exe" check-plugin Logger.dll %TARGET% 70230 1
"%TOOLS%\SDKManager.exe" --build-project "%CD%\%ED%.bsproject" "%WS%" "%GAME%"
certutil -hashfile Logger.dll SHA256
set "MOD=sample.logger"
```

Look for `BIOMOD check-plugin ok` and a successful project build.
SDK Manager writes `Build\<target>\sample.logger-1.0.0.bsmod` containing
`mod.json` and `plugins/Logger.dll`. Keep the compiler's .obj, .exp and
.lib files out of the mod. Keep the SHA-256 for the next step.

## Install and play

**Only install DLLs you trust.** Play starts the plugin without a
confirmation window by default. Native code runs with your Windows
permissions and can damage files or saves. To compare the DLL hash and
services before each launch, [enable approval](07-Packaging-and-Launching.md#require-approval-on-every-launch)
before running the commands below.

For Logger, stay in the Logger folder. For another example, stay in
that example's folder with its `MOD` variable set. Use one enabled
mod in the fresh Default profile. The commands below
wait for the manager. Play returns when the plugin activates. Script methods
bind later as the game loads. Check the session log for readiness.
Wait for the game itself to exit before making changes.

```bat
start "" /wait "%PLAYER%" --target %TARGET% --retail "%GAME%" --data "%DATA%" --install "%CD%\Build\%TARGET%\%MOD%-1.0.0.bsmod"
start "" /wait "%PLAYER%" --target %TARGET% --retail "%GAME%" --data "%DATA%" --apply
```

After Apply, [find the private profile](07-Packaging-and-Launching.md#find-the-private-profile).
Renaming a profile keeps that directory. Duplicating
a profile copies its mod choices and starts with separate settings and saves.
Apply the selected profile before switching campaigns, even if both use the
same plugin. Keep the full path within 125 characters. Apply prepares
`R\BSSEGame.ini` and `R\BSSEUser.ini`. Saves go in `D\SaveGames`.
For a repeatable Logger test, put the following line in `launch.txt`
in the private directory beside `R` after Apply and before Play.
When switching examples, replace or remove this line as directed in
the new chapter.

```text
0-Lighthouse -nointro -windowed -nosound -language=int
```

The optional first word in `launch.txt` must be an original game map
basename, without a path, extension or `_int` suffix. A custom map gives
`Expected an original map name`. Remove that word or use
[Play map](07-Packaging-and-Launching.md#play-your-map-with-monitor) for a custom level.

Start the game with the same manager data folder.

```bat
start "" /wait "%PLAYER%" --target %TARGET% --retail "%GAME%" --data "%DATA%" --play
```

In the newest `session-*.log` in the private folder, look for
`logger ready`. Use the game's **Quit** command.
A normal return logs `logger stopped` and `shutdown pending=0`.
Check activation, gameplay and process exit separately. A known game
exception on shutdown can also occur on a stock installation.

## Disable and restore

Apply Vanilla to disable the example. To remove it completely, restore
originals and uninstall the mod from Default. Keep your private data
and originals while the game has applied changes.

```bat
start "" /wait "%PLAYER%" --target %TARGET% --retail "%GAME%" --data "%DATA%" --profile Vanilla --apply
start "" /wait "%PLAYER%" --target %TARGET% --retail "%GAME%" --data "%DATA%" --restore
start "" /wait "%PLAYER%" --target %TARGET% --retail "%GAME%" --data "%DATA%" --profile Default --uninstall %MOD%
```

When you switch examples, use the build commands in the new chapter
to change `MOD` and your current folder. Repeat [Install and play](#install-and-play)
in that folder. For a failure at any step, see [Debugging a Plugin](08-Debugging-a-Plugin.md).

---

[Previous · Project Format Reference](../07-Mod-Development/11-Project-Format-Reference.md) | [BSSE](README.md) | [SDK Guide](../README.md) | [Next · Plugin Lifecycle](02-Plugin-Lifecycle.md)
