"""Build a local debug APK using the installed Android SDK tools."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sdk", type=Path, default=Path.home() / "AppData/Local/Android/Sdk")
    parser.add_argument("--platform", default="android-37.0")
    parser.add_argument("--build-tools", default="36.0.0")
    parser.add_argument("--jdk", type=Path, default=Path("D:/Android/Android Studio/jbr"))
    args = parser.parse_args()
    # Android's Windows resource tools may not accept non-ASCII project paths.
    temporary = tempfile.TemporaryDirectory(prefix="daily-speaking-")
    work = Path(temporary.name)
    out = ROOT / "android/artifacts"
    src = work / "src"
    shutil.copytree(ROOT / "android/app/src/main", src)
    tools = args.sdk / "build-tools" / args.build_tools
    jar = args.sdk / "platforms" / args.platform / "android.jar"
    env = os.environ.copy()
    env["JAVA_HOME"] = str(args.jdk)
    env["PATH"] = str(args.jdk / "bin") + os.pathsep + env.get("PATH", "")
    def run(*command):
        subprocess.run([str(x) for x in command], check=True, env=env)
    for directory in (work, out, work / "gen", work / "classes", work / "dex"):
        directory.mkdir(parents=True, exist_ok=True)
    manifest = src / "AndroidManifest.xml"
    manifest.write_text(manifest.read_text(encoding="utf-8").replace(
        "<manifest ", '<manifest package="com.dailyspeaking" ', 1), encoding="utf-8")
    run(tools / "aapt2.exe", "compile", "--dir", src / "res", "-o", work / "resources.zip")
    run(tools / "aapt2.exe", "link", "-I", jar, "--manifest", src / "AndroidManifest.xml",
        "--java", work / "gen", "--min-sdk-version", "26", "--target-sdk-version", "35",
        "--version-code", "1", "--version-name", "1.0", "--debug-mode",
        "-A", src / "assets", "-o", work / "base.apk", work / "resources.zip")
    sources = list((src / "java").rglob("*.java")) + list((work / "gen").rglob("*.java"))
    run(args.jdk / "bin/javac.exe", "--release", "17", "-classpath", jar,
        "-d", work / "classes", *sources)
    run(args.jdk / "bin/jar.exe", "--create", "--file", work / "classes.jar", "-C", work / "classes", ".")
    run(tools / "d8.bat", "--lib", jar, "--min-api", "26", "--output", work / "dex", work / "classes.jar")
    run(sys.executable, ROOT / "tools/package_dex.py", work / "base.apk",
        work / "dex/classes.dex", work / "unsigned.apk")
    run(tools / "zipalign.exe", "-f", "4", work / "unsigned.apk", work / "aligned.apk")
    key = work / "debug.keystore"
    saved_key = ROOT / "android/.local-build/debug.keystore"
    if saved_key.exists():
        shutil.copy2(saved_key, key)
    else:
        run(args.jdk / "bin/keytool.exe", "-genkeypair", "-keystore", key,
            "-storepass", "android", "-keypass", "android", "-alias", "androiddebugkey",
            "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000", "-dname", "CN=Android Debug,O=Android,C=US")
        saved_key.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(key, saved_key)
    apk = out / "daily-speaking-debug.apk"
    run(tools / "apksigner.bat", "sign", "--ks", key, "--ks-pass", "pass:android",
        "--key-pass", "pass:android", "--out", apk, work / "aligned.apk")
    run(tools / "apksigner.bat", "verify", "--verbose", apk)
    print("APK:", apk)
    temporary.cleanup()

if __name__ == "__main__":
    main()
