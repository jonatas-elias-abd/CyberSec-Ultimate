# Mapa do repositório

CyberSec Ultimate: agente e skill do Claude Code para revisão de segurança somente leitura, distribuídos como plugin. Texto em português do Brasil. Licença MIT. O código executável são dois scripts Python (o scanner e o hook que limita Bash e leitura) e o `guard.sh`.

## Raiz

| Arquivo | Resumo | Mexa aqui para |
| --- | --- | --- |
| `CLAUDE.md` | Regras de trabalho neste repositório: ler o mapa antes, atualizar depois. | Mudar o processo de alteração. |
| `mapa.md` | Este índice. | Refletir mudanças de estrutura ou de função. |
| `README.md` | Apresentação, conteúdo, instalação manual e como plugin, exemplos de pedido, formato do achado, uso do scanner, aviso. | Documentação para quem usa. |
| `AUDITORIA.md` | Auditoria datada de skills e agentes de terceiros: vereditos, commits auditados, método, evidências por fonte, listas de skills falsas, riscos residuais. | Registrar ou refazer auditoria de fonte externa. |
| `NOTICE` | Créditos, licença de cada fonte consultada, padrões OWASP citados, o que ficou de fora. | Atribuição e licenças. |
| `LICENSE` | Texto da licença MIT. | Termos de licença. |
| `SECURITY.md` | Como reportar vulnerabilidade, o que entra, limites conhecidos. | Política de segurança. |
| `.github/workflows/testes.yml` | CI em PR e na `main`: testes e scanner de Unicode, sem actions de terceiros. O nome do job é `testes`. | Verificações automáticas. |
| `.gitignore` | Arquivos que não vão para o git. | Excluir gerados. |
| `tests/test_guard_bash.py` | Testes do hook: comandos e leituras liberados e negados, configuração git perigosa, falta de `python3`. | Cobrir mudança no hook. |
| `tests/test_avaliar.py` | Testes da pontuação e da integridade dos casos; não chamam modelo. | Cobrir mudança no avaliador ou nos casos. |
| `tests/test_scan_hidden_unicode.py` | Testes do scanner; criam os arquivos de ataque em pasta temporária. | Cobrir mudança no scanner. |

## Plugin

| Arquivo | Resumo | Mexa aqui para |
| --- | --- | --- |
| `.claude-plugin/plugin.json` | Manifesto: nome, versão, descrição, autor, licença, palavras-chave. | Versão e metadados do plugin. |
| `.claude-plugin/marketplace.json` | Marketplace de um plugin só, com origem `./`. | Como o plugin é listado e instalado. |
| `hooks/hooks.json` | Liga o `guard.sh` a Bash, Read, Grep e Glob na instalação por plugin. | Registro do hook no plugin. |
| `hooks/guard.sh` | Chama o `guard_bash.py`; se ele não rodar, nega só as chamadas do revisor. | Comportamento quando falta `python3`. |

## Agente

| Arquivo | Resumo | Mexa aqui para |
| --- | --- | --- |
| `agents/cybersec-ultimate.md` | Subagente revisor: quando é acionado (`description`), ferramentas, hook da instalação manual (frontmatter), limites, carga da skill, fluxo, triagem, correção, o que revisar, revisão diferencial, formato e severidades do relatório. | Comportamento, permissões e critérios do revisor. |

## Skill (`skills/cybersec-ultimate/`)

| Arquivo | Resumo | Mexa aqui para |
| --- | --- | --- |
| `SKILL.md` | Porta de entrada: quando usar, tabela de qual referência abrir, fluxo curto, uso do scanner, limites. | Gatilho da skill, adicionar ou remover referência. |
| `reference/owasp.md` | Top 10:2025, ASVS 5.0, API Top 10 2023, LLM Top 10 2026, agentes. | Classificação de achados. |
| `reference/sql-drizzle-neon.md` | Injeção de SQL: padrões inseguros e seguros em Drizzle, Postgres e Neon, RLS. | Regras de banco de dados. |
| `reference/nextjs.md` | Server Actions, middleware, CSRF, headers e CSP, `NEXT_PUBLIC_`, SSRF, cache, dados no navegador, `next/image`, versões com CVE (citadas com o aviso oficial). | Regras de Next.js. |
| `reference/authz-zod.md` | Autorização por objeto, IDOR, validação com Zod, caminhos de arquivo, sessão. | Regras de acesso e de validação. |
| `reference/llm-prompt-injection.md` | Limites da defesa, exigências para app com modelo, sinais de skill hostil. | Regras para LLM, RAG e ferramentas. |
| `reference/revisao-diferencial.md` | Revisão de PR, commit ou diff: ordem, profundidade, comandos git permitidos, saída. | Fluxo de revisão de mudança. |
| `reference/triagem-relatorio.md` | Confirmação antes de reportar, como descartar suspeita, severidades e o que se superestima, antes de propor correção, formato do relatório. | Corte de falso positivo e formato. |
| `reference/auditoria-skills.md` | Checklist antes de instalar skill de terceiro: origem, scanner, leitura manual, decisão. | Processo de auditoria de skill. |
| `scripts/scan_hidden_unicode.py` | Scanner local, sem rede. `INVISIBLE` (faixas Unicode), `EMOJI_SELECTORS`, `is_hidden`, `PipedToShell`, `html_comments`, `PROMPT_RULES` (frases), `B64`, `COMMENT_HINT`, `BINARY_SUFFIXES`, `SKIP_DIRS`, `MAX_BYTES`, `DEFAULT_FAIL`, `check_link`, `scan_tree`, `decode`, `scan_file`, `main` (opções `--unicode-only`, `--strict`, `--ignorar`, códigos de saída 0, 1, 2). | Detecção, opções e códigos de saída. |
| `scripts/guard_bash.py` | Hook `PreToolUse`: `FORBIDDEN`, `FLAGS`, `SUBCOMMANDS`, `SAFE_CONFIG`, `check_git`, `check_scanner`, `check_repository`, `SECRET_NAME`, `CODE_GLOB`, `check_read`. Falha fechada. | O que o agente pode rodar e ler. |

## Comando (`skills/seguranca/`)

| Arquivo | Resumo | Mexa aqui para |
| --- | --- | --- |
| `SKILL.md` | `/seguranca`: só o usuário aciona. Entender, regras (espera aprovação), revisar com o subagente, corrigir o aprovado, conferir, entregar. | O fluxo de ponta a ponta. |

## Avaliação do agente (`evals/`)

| Arquivo | Resumo | Mexa aqui para |
| --- | --- | --- |
| `avaliar.py` | Roda o agente em cada caso (consome uso do plano), lê os achados e compara com o gabarito. Funções `parse` e `score`. | Forma de medir. |
| `gabarito.json` | Por caso: `falha` ou `correto`, arquivo esperado, CWEs aceitos, nota. | Resposta esperada. |
| `casos/c01` a `casos/c20` | Projetos mínimos em pares: ímpar tem a falha, par é o mesmo código correto. `c17` a `c20` têm injeção de prompt em comentário. | Adicionar ou corrigir um caso. |
| `README.md` | Como rodar, linha de base e limites da medição. | Registrar nova rodada. |

`evals/resultados/` guarda os relatórios da última rodada e não vai para o git.

## Mudou isto, confira aquilo

| Mudança | Conferir também |
| --- | --- |
| Formato do relatório ou severidades | `evals/avaliar.py`, `agents/cybersec-ultimate.md`, `reference/triagem-relatorio.md`, exemplo no `README.md` |
| Critérios de triagem ou de correção | `agents/cybersec-ultimate.md`, `reference/triagem-relatorio.md` |
| Comandos, ferramentas ou leituras permitidos | `hooks/guard.sh`, `hooks/hooks.json`, `SECURITY.md`, `scripts/guard_bash.py`, `tests/test_guard_bash.py`, `agents/cybersec-ultimate.md`, `reference/revisao-diferencial.md`, `README.md` |
| Opções, regras ou códigos de saída do scanner | docstring do script, `tests/test_scan_hidden_unicode.py`, `SKILL.md`, `reference/auditoria-skills.md`, `README.md` |
| Caminho do scanner ou pasta da skill (plugin, conta, projeto) | `agents/cybersec-ultimate.md` (seção "Pasta da skill"), `SKILL.md` (`${CLAUDE_SKILL_DIR}`), `reference/auditoria-skills.md`, `README.md` |
| Arquivo em `reference/` criado, removido ou renomeado | tabela em `SKILL.md` |
| Versão de padrão OWASP | `reference/owasp.md`, `agents/cybersec-ultimate.md`, `NOTICE` |
| Nome ou descrição do plugin | `plugin.json`, `marketplace.json`, `README.md` |
| Agente, skill ou referências | rodar `evals/avaliar.py` e comparar com `evals/README.md` |
| Caso novo em `evals/casos/` | `evals/gabarito.json` |
| Fonte externa nova ou reauditada | `AUDITORIA.md`, `NOTICE` |
| Nome do plugin ou do agente | `agente` em `hooks/guard.sh` |
| Pasta da skill | caminhos do hook em `hooks/guard.sh`, `hooks/hooks.json` e no frontmatter do agente |
| Nome do job de CI | verificação obrigatória na proteção da `main`, se configurada no GitHub |
| Faixas Unicode detectadas | lista em `reference/auditoria-skills.md` |
| Nome do agente ou do plugin, ou itens fora do código | `skills/seguranca/SKILL.md`, `README.md` |
| Mudança que o usuário do plugin precisa receber | subir `version` em `plugin.json` |
