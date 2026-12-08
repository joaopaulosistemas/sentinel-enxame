#!/usr/bin/env bash
# Harness JDK-only da L-062: compila o audit-cli real (main) + o ReportWritersTest real
# contra um stub mínimo do JUnit 5 e roda os @Test. Não usa Maven nem rede.
#   run.sh            -> SarifWriter da cópia de trabalho (deve passar)
#   run.sh head       -> SarifWriter da HEAD da main (prova vermelha: deve falhar)
# Variáveis: COPIA (cópia do Sentinel), JACKSON_LIB (pasta com jackson-{core,databind,annotations}*.jar)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
COPIA="${COPIA:-/home/claude/sentinel-enxame/trabalho/L-062}"
JACKSON_LIB="${JACKSON_LIB:-/opt/gradle-8.14.3/lib}"
MODO="${1:-atual}"
CP="$(ls "$JACKSON_LIB"/jackson-core-*.jar "$JACKSON_LIB"/jackson-databind-*.jar "$JACKSON_LIB"/jackson-annotations-*.jar | tr '\n' ':')"
[ -n "$CP" ] || { echo "jars do Jackson não achados em $JACKSON_LIB" >&2; exit 2; }
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/src" "$TMP/out"
cp "$COPIA"/audit-cli/src/main/java/com/sentinel/audit/cli/*.java "$TMP/src/"
if [ "$MODO" = "head" ]; then
  git -C "$COPIA" show HEAD:audit-cli/src/main/java/com/sentinel/audit/cli/SarifWriter.java > "$TMP/src/SarifWriter.java"
  echo "== SarifWriter da HEAD ($(git -C "$COPIA" rev-parse --short HEAD))"
fi
javac -nowarn -encoding UTF-8 -d "$TMP/out" -cp "$CP" \
  "$TMP"/src/*.java \
  "$COPIA"/audit-cli/src/test/java/com/sentinel/audit/cli/ReportWritersTest.java \
  $(find "$AQUI/stub" "$AQUI/runner" -name '*.java')
java -Dstdout.encoding=UTF-8 -Xss8m -cp "$TMP/out:$CP" com.sentinel.audit.cli.RodarReportWritersTest
