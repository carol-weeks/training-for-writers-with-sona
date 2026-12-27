# Sona Typing Teacher for Sona and other Linux systems, packaged with Nix.
# Uses the ready-built Linux version (SonaTypingTeacher-Linux.tar.gz, made with
# "nvgt -c -plinux typing_teacher.nvgt"), and gives it the libraries it needs.
# Cristy and Marshall talk with Piper, natural voices that run on this computer
# (tools/voice_helper.py, from rhasspy/piper-voices). Cristy: the Kristin voice
# (LibriVox recordings, public domain). Marshall: the Joe voice (CC0). If Piper
# cannot start, eSpeak NG talks instead.
{ lib, stdenv, fetchurl, makeWrapper, bundle ? null
, dbus, libarchive, libx11, libxext, libxcursor, libxi, libxrandr, libxfixes
, libxscrnsaver, libxrender, libxinerama, libxkbcommon, wayland, libGL
, libpulseaudio, alsa-lib, pipewire, speechd-minimal, udev, libdecor, espeak-ng
, piper-tts }:

let
  version = "1.0.0";
  voices = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US";
  cristyModel = fetchurl { url = "${voices}/kristin/medium/en_US-kristin-medium.onnx"; hash = "sha256-WEmVf5Kcv3IMJY+EWGktYQP/8vDj07GcgllHS7BqGNQ="; };
  cristyConfig = fetchurl { url = "${voices}/kristin/medium/en_US-kristin-medium.onnx.json"; hash = "sha256-VoFCbUrq0iGV3nBTHu7t20ZJPPr/xXZLLqPbc0KLZRw="; };
  marshallModel = fetchurl { url = "${voices}/joe/medium/en_US-joe-medium.onnx"; hash = "sha256-q/S5mONARcvQDq8FDeLeYg+B3tbri4WiSwIqHCs/CNI="; };
  marshallConfig = fetchurl { url = "${voices}/joe/medium/en_US-joe-medium.onnx.json"; hash = "sha256-m5GmUgkP+opJ42Vpr6msyOrSs6IqlQ6ObKEZFPPoXVY="; };
  libs = [ dbus.lib libarchive.lib libx11 libxext libxcursor libxi libxrandr
    libxfixes libxscrnsaver libxrender libxinerama libxkbcommon wayland libGL
    libpulseaudio alsa-lib pipewire speechd-minimal udev.out libdecor ];
in stdenv.mkDerivation {
  pname = "sona-typing-teacher";
  inherit version;
  src = if bundle != null then bundle else fetchurl {
    url = "https://github.com/sona-groop/sona-typing-teacher/releases/download/v${version}/SonaTypingTeacher-Linux.tar.gz";
    hash = "sha256-spxXIzqqsq16f0XqZa7swBh4kv6EstuA+zaOXVHguPw=";
  };
  sourceRoot = ".";
  nativeBuildInputs = [ makeWrapper ];
  # The program keeps its script at the end of the program file: leave it whole.
  dontStrip = true;
  dontPatchELF = true;
  installPhase = ''
    runHook preInstall
    mkdir -p $out/share/sona-typing-teacher $out/bin $out/share/applications
    cp -r SonaTypingTeacher sounds fonts README.txt LICENSE $out/share/sona-typing-teacher/
    chmod +x $out/share/sona-typing-teacher/SonaTypingTeacher
    makeWrapper $out/share/sona-typing-teacher/SonaTypingTeacher $out/bin/sona-typing-teacher \
      --chdir $out/share/sona-typing-teacher \
      --prefix LD_LIBRARY_PATH : ${lib.makeLibraryPath libs} \
      --suffix PATH : ${lib.makeBinPath [ espeak-ng ]}
    install -m644 ${./sona-typing-teacher.desktop} $out/share/applications/sona-typing-teacher.desktop
    # Natural voices: the helper runs with Piper's own Python and libraries
    # (the first three lines of Piper's program set them up).
    v=$out/share/sona-typing-teacher/voices
    mkdir -p $out/libexec $v
    head -n 3 ${piper-tts}/bin/.piper-wrapped > $out/libexec/sona-typing-teacher-voices
    grep -q site.addsitedir $out/libexec/sona-typing-teacher-voices || { echo "Piper's program changed: update sona/package.nix"; exit 1; }
    cat ${../tools/voice_helper.py} >> $out/libexec/sona-typing-teacher-voices
    chmod +x $out/libexec/sona-typing-teacher-voices
    ln -s ${cristyModel} $v/cristy.onnx; ln -s ${cristyConfig} $v/cristy.onnx.json
    ln -s ${marshallModel} $v/marshall.onnx; ln -s ${marshallConfig} $v/marshall.onnx.json
    printf 'helper=%s\ncristy=%s\nmarshall=%s\n' $out/libexec/sona-typing-teacher-voices $v/cristy.onnx $v/marshall.onnx > $out/share/sona-typing-teacher/natural_voices.cfg
    runHook postInstall
  '';
  # Both voices really speak.
  doInstallCheck = true;
  installCheckPhase = ''
    $out/libexec/sona-typing-teacher-voices --check $out/share/sona-typing-teacher/voices/cristy.onnx $out/share/sona-typing-teacher/voices/marshall.onnx
  '';
  meta = {
    description = "1100 talking lessons in typing, spelling and writing sentences, read by Cristy and Marshall";
    homepage = "https://github.com/carol-weeks/sona-typing-teacher";
    license = lib.licenses.agpl3Plus;
    platforms = [ "x86_64-linux" ];
    mainProgram = "sona-typing-teacher";
  };
}
