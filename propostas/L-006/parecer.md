# Parecer da Cabeça: L-006 (versão ca6a146029d4)

Em 2026-12-05T04:15:14.838483+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-006`; para rejeitar: `python -m enxame rejeitar L-006 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `cd audit-dashboard && E2E_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell npx playwright test e2e/relatorio-auditoria.spec.ts e2e/filtros-achados.spec.ts --reporter=line`
- passou: `cd audit-dashboard && E2E_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell npx playwright test --reporter=line`
- passou: `cd audit-dashboard && E2E_CHROMIUM=/usr/bin/google-chrome npx playwright test e2e/relatorio-auditoria.spec.ts e2e/filtros-achados.spec.ts --reporter=line`
- passou: `cd audit-dashboard && npx tsc --noEmit --strict --target ES2022 --lib ES2022,DOM --module esnext --moduleResolution bundler --skipLibCheck --noUnusedLocals --noUnusedParameters e2e/*.ts`
- passou: `cd audit-dashboard && npx tsc --noEmit && npm run lint`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Navegador: o Chromium da versão que a CI instala (headless shell 1255, Playwright 1.65.1) não baixa aqui (proxy). Rodei no chrome-headless-shell 1243 de /opt/pw-browsers via E2E_CHROMIUM, que reproduz a falha da CI (page.waitForLoadState estoura com a versão anterior do spec) e passa com a nova; não verificado no runner da CI.
- Servidor frio: as rodadas usaram o vite dev já aquecido (reuseExistingServer); a primeira carga a frio localmente passa de 30 s. Não verificado no runner da CI.
- Lint dos e2e: eslint.config.mjs ignora e2e/ e tsconfig.json só inclui src/; specs checados com tsc avulso (comando acima).
- Métricas: recall, falso positivo, regras sem teste e duplicação não se aplicam (lacuna só de teste e2e do dashboard); nenhum número informado.
- Relatório real: o conteúdo do PDF/HTML da API não é verificado (API simulada por rota); o teste confere que a aba nova pede o endereço certo e a lista de gerados.
