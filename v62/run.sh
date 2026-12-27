#!/usr/bin/env bash
set -euo pipefail
python3 compile.py
java --add-exports java.base/jdk.internal.org.objectweb.asm=ALL-UNNAMED --add-exports java.base/jdk.internal.org.objectweb.asm.tree=ALL-UNNAMED --add-exports java.base/jdk.internal.org.objectweb.asm.tree.analysis=ALL-UNNAMED Patch62.java "$1" work/classes
python3 build.py "$1" "$2"
python3 test.py "$1" "$2"
mkdir -p work/test
java -m jdk.compiler/com.sun.tools.javac.Main -source 17 -target 17 -cp work/bin -d work/test tests/*.java
java -cp work/test:work/bin com.daldon.cozywoodstoves.v60.UVTest
java -cp work/test:work/bin com.daldon.cozywoodstoves.v60.TestBehavior
