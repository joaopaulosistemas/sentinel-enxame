#!/usr/bin/env bash
# Harness só com JDK da L-063: compila o WebhookResource e o WebhookService REAIS da cópia, mais o
# WebhookResourceTest real, contra stubs mínimos (JUnit 5, JAX-RS Response, anotações, Jackson 3 sobre o
# Jackson 2 de /opt/gradle, entidade AuditedSystem reduzida) e roda os @Test. Não usa Maven nem rede.
#   run.sh              -> resource da cópia de trabalho (deve passar)
#   run.sh mutante      -> resource com o 401 trocado por 200 (prova vermelha: deve falhar)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
COPIA="${COPIA:-/home/claude/sentinel-enxame/trabalho/L-063}"
JACKSON_LIB="${JACKSON_LIB:-/opt/gradle-8.14.3/lib}"
MODO="${1:-atual}"
CP="$(ls "$JACKSON_LIB"/jackson-core-*.jar "$JACKSON_LIB"/jackson-databind-*.jar "$JACKSON_LIB"/jackson-annotations-*.jar | tr '\n' ':')"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/src" "$TMP/out"
API="$COPIA/audit-api/src"
cp "$API/main/java/com/sentinel/audit/resource/WebhookResource.java" "$TMP/src/"
if [ "$MODO" = "mutante" ]; then
  sed -i 's/Response.Status.UNAUTHORIZED/Response.Status.OK/' "$TMP/src/WebhookResource.java"
  grep -q 'Response.Status.OK' "$TMP/src/WebhookResource.java" || { echo "mutação não aplicada" >&2; exit 3; }
  echo "== mutante: 401 trocado por 200"
fi
javac -nowarn -encoding UTF-8 -d "$TMP/out" -cp "$CP" \
  "$TMP/src/WebhookResource.java" \
  "$API/main/java/com/sentinel/audit/service/WebhookService.java" \
  "$API/main/java/com/sentinel/audit/config/JsonMappers.java" \
  "$API/test/java/com/sentinel/audit/resource/WebhookResourceTest.java" \
  $(find "$AQUI/stub" "$AQUI/runner" -name '*.java')
java -Dstdout.encoding=UTF-8 -cp "$TMP/out:$CP" harness.Rodar com.sentinel.audit.resource.WebhookResourceTest
