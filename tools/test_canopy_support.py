#!/usr/bin/env python3
"""Compile/run the exact canopy geometry planner using only Java 21 and Python."""
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
    # A Java-21 source launcher works even if javac is not on PATH, as long
    # as the installed Java has jdk.compiler (a normal full JDK).
    launcher = Path(d) / "CompileCanopyTest.java"
    launcher.write_text("""public class CompileCanopyTest {
        public static void main(String[] args) {
            var compiler = javax.tools.ToolProvider.getSystemJavaCompiler();
            if (compiler == null) throw new IllegalStateException("Use a full JDK 21");
            if (compiler.run(null, System.out, System.err, args) != 0) System.exit(1);
        }
    }""", encoding="utf-8")
    subprocess.run(["java", str(launcher), "-source", "21", "-target", "21", "-d", d,
                    str(ROOT / "src/main/java/com/arduous/fantasy/CanopySupport.java"),
                    str(ROOT / "tools/tests/CanopySupportTest.java")], check=True)
    subprocess.run(["java", "-cp", d, "com.arduous.fantasy.CanopySupportTest"], check=True)
