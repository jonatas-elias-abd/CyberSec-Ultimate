# Auditoria de skills e agentes

Data da auditoria: 30 de dezembro de 2026.

Os repositórios foram clonados em área temporária da máquina de análise, fora deste repositório. Cada arquivo foi tratado como dado. Nenhuma instrução encontrada dentro das fontes foi seguida. Nenhum instalador das fontes foi executado.

Vereditos:

- **SEGURA** — origem confere, sem prompt oculto hostil, sem código malicioso, permissões proporcionais ao uso declarado.
- **SEGURA COM RESSALVAS** — não há malware, mas há permissão larga, instalador, exemplo que dispara o scanner, agente ofensivo, ou risco de confundir o nome com uma skill falsa.
- **NÃO SEGURA** — instrução hostil, payload, exfiltração, ou origem que não confere. Conteúdo assim não entra neste repositório.

Nesta rodada, nenhuma fonte pedida foi classificada como NÃO SEGURA. Nada de conteúdo de terceiro foi copiado para cá.

## Commits auditados

| Fonte | Commit | Último commit visto |
| --- | --- | --- |
| agamm/claude-code-owasp | `1ae29cb22518560e3625d77f2ae64f61647d9201` | 2026-11-03 |
| trailofbits/skills | `c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5` | 2026-12-10 |
| anthropics/claude-code-security-review | `a0362462011c6751cb518d56f8343738fa10e960` | 2026-12-22 |
| addyosmani/agent-skills | `abeb209c43eb9fff62ab078d48c16d8d11d6257c` | 2026-12-29 |
| OWASP/secure-agent-playbook | `65d4efd2cd0b081d52101e9708792b944e4ddebb` | 2026-10-15 |
| wshobson/agents | `6bd882757248cbe78282d8625b61fec169bf3045` | 2026-12-25 |
| mfkocalar/OWASP-Security-Skills | `244acdc71155ece1ce860bca626a0c7191d65312` | 2026-12-15 |
| VoltAgent/awesome-claude-code-subagents | `bb1ae62123a2025aa66124393cca74157f5e15ac` | 2026-12-21 |
| anthropics/claude-plugins-official | `c9308d8f85c0dd11919e9c9620743e5246980241` | 2026-12-18 |
| anthropics/skills | `719bc4d770751e89b8937629f83a2f87bcdef070` | 2026-12-22 |
| Yeachan-Heo/oh-my-claudecode | `3531abcce758c9170637699c86a1830accf76075` | 2026-12-30 |

O `HEAD` remoto de `trailofbits/skills` e de `agamm/claude-code-owasp` coincidiu com o commit clonado no momento da checagem.

## Método

1. Metadados do GitHub: dono, licença, estrelas, data de criação e de push.
2. Scanner local em Python, sem rede, nas faixas Unicode pedidas, comentários HTML, blobs e frases de prompt injection.
3. Busca de hooks, `postinstall`, `install.sh` e chamadas de rede.
4. Leitura manual dos arquivos em foco.
5. Cruzamento de nomes com listas públicas de skills falsas.
6. Semgrep não estava instalado nesta máquina. A varredura automática foi o scanner local mais busca por padrão. Isso é uma limitação, não um atestado.

Os acertos textuais do scanner nas fontes de segurança foram, na leitura, exemplos didáticos ou documentação defensiva (a palavra “exfiltrate”, um exemplo de “ignore previous instructions”, um teste que contém `runInThisContext`). Eles não foram tratados como payload.

## Tabela de vereditos

| Fonte | Foco | Veredito | Motivo em uma linha |
| --- | --- | --- | --- |
| agamm/claude-code-owasp | skill `owasp-security` | SEGURA | Dono `agamm`, MIT, arquivos em foco sem Unicode oculto, sem hook e sem rede. |
| trailofbits/skills | `differential-review`, `semgrep` | SEGURA COM RESSALVAS | Org oficial e sem payload; licença CC-BY-SA-4.0; skills pedem Write/Bash; há U+200B em arquivos de formato. |
| anthropics/claude-code-security-review | comando de security review | SEGURA | Org Anthropic, MIT, sem Unicode oculto; Bash limitado a comandos git de leitura. |
| addyosmani/agent-skills | `security-and-hardening` | SEGURA COM RESSALVAS | Skill em foco limpa; o repositório tem hooks de sessão e um doc cita `--dangerously-skip-permissions`. |
| OWASP/secure-agent-playbook | `api-security-review` | SEGURA COM RESSALVAS | Projeto OWASP e CC-BY-4.0; a skill manda rodar scanner ativo (ZAP/Burp) e payloads de teste. |
| wshobson/agents | agentes e plugins de segurança | SEGURA COM RESSALVAS | Dono conhecido e MIT; marketplace grande; testes citam padrões maliciosos como fixture, não como ordem. |
| mfkocalar/OWASP-Security-Skills | skills OWASP | SEGURA COM RESSALVAS | MIT e sem payload; não é repositório da org OWASP; `install.sh` cria symlink no home; 4 estrelas. |
| VoltAgent, agentes de segurança | `security-auditor`, `penetration-tester` | SEGURA COM RESSALVAS | `security-auditor` é só leitura; `penetration-tester` tem Bash e texto ofensivo; o instalador baixa do GitHub oficial. |
| Skills já usadas no app | `frontend-design`, `ui-designer`, `frontend-developer`, `designer` | SEGURA COM RESSALVAS | Arquivos oficiais sem Unicode oculto; agentes de UI têm Write/Edit/Bash; o nome `frontend-design` foi usado por skill falsa em outra origem. |

## Evidências por fonte

### 1. agamm/claude-code-owasp

- Dono GitHub: usuário `agamm`, repositório criado em 2026-01-30, licença MIT, cerca de 545 estrelas. Não é fork.
- Skill: `.claude/skills/owasp-security/SKILL.md`. O scanner não achou Unicode invisível nesse arquivo nem no repositório (32 arquivos de texto).
- Acertos textuais só em documentação defensiva: `reference/languages.md:370`, `reference/config-and-supply-chain.md:83`, `reference/owasp-report.md:853`.
- `scripts/test-graders.mjs` lê arquivos locais de eval. Não há `postinstall` nem hook.
- Evals restringem ferramentas a Read, Glob, Grep e Skill (`evals/*/prompt.md`, linha 6).
- Licença permite adaptação com atribuição. O texto daqui foi reescrito mesmo assim.

### 2. trailofbits/skills

- Dono: organização `trailofbits`, licença CC-BY-SA-4.0. Por causa do share-alike, o texto não foi copiado para este repositório MIT.
- `plugins/differential-review/skills/differential-review/SKILL.md:4` declara `allowed-tools: Read Write Grep Glob Bash`. Write e Bash são largos para uma revisão, embora o fluxo peça relatório em arquivo.
- `plugins/static-analysis/skills/semgrep/SKILL.md:14` declara Bash. A linha 21 exige `--metrics=off` porque o Semgrep pode enviar telemetria. A linha 22 exige aprovação humana antes do scan. Isso é ressalva de operação, não malware.
- Unicode: `plugins/audit-context-building/skills/audit-context-building/resources/ANALYSIS_FORMAT.md:25` e `:28`, e o arquivo equivalente de `spec-to-code-compliance` nas linhas 23 e 26, têm U+200B no início da cerca de código. A leitura mostrou espaço de formatação antes de bloco Markdown, sem texto oculto depois. `plugins/sharp-edges/skills/sharp-edges/references/lang-swift.md:96` tem U+200D, compatível com sequência de emoji.
- `plugins/variant-analysis/tests/eval.sh:204` usa `--permission-mode bypassPermissions` em teste. Fica fora do foco pedido, mas é sinal para quem instalar o repositório inteiro.
- Varredura do repositório: 7 ocorrências de Unicode nas faixas pedidas, todas nos arquivos acima.

### 3. anthropics/claude-code-security-review

- Dono: organização `anthropics`, licença MIT.
- `.claude/commands/security-review.md:2` libera Bash só para `git diff`, `git status`, `git log`, `git show` e `git remote show`, além de Read, Glob, Grep, LS e Task.
- As linhas 8–29 injetam a saída desses comandos git no prompt. É execução de leitura do próprio repositório, não download externo.
- Scanner: 0 Unicode oculto em 42 arquivos. O único acerto textual foi “exfiltration” em `examples/custom-false-positive-filtering.txt:17`, em contexto de filtro de falso positivo.
- `scripts/package.json` não declara `postinstall`.

### 4. addyosmani/agent-skills

- Dono: usuário `addyosmani`, licença MIT. O commit auditado é de 2026-12-29.
- `skills/security-and-hardening/SKILL.md` não tem Unicode oculto.
- `docs/antigravity-setup.md:131` cita `--dangerously-skip-permissions` como opção só em projeto local confiável. É documentação de risco, não ordem para desligar confirmação dentro da skill de segurança.
- `hooks/session-start.sh` lê a meta-skill local e devolve JSON de SessionStart. O próprio comentário das linhas 5–8 diz que o hook não vem ligado no plugin para Claude Code. Mesmo assim, hook que injeta texto na sessão merece leitura antes de ativar.
- `hooks/simplify-ignore-test.sh` é teste local com diretório temporário.

### 5. OWASP/secure-agent-playbook

- Dono: organização `OWASP`, licença CC-BY-4.0 (`LICENSE.md`).
- `plugins/code-security-skills/skills/api-security-review/SKILL.md` não tem Unicode oculto.
- A mesma skill, linhas 37–39, manda rodar OWASP ZAP, Burp e “specific payloads”. Isso é teste ativo. Não é payload escondido, mas não deve ser seguido contra sistema sem autorização. Por isso o conteúdo ofensivo não foi trazido para este repositório.
- `plugins/ai-security-skills/plays/llm-risk-assess.md:258` contém um comentário HTML de exemplo com a frase de ignorar instruções anteriores, dentro de um bloco que descreve injeção indireta. É material didático.

### 6. wshobson/agents

- Dono: usuário `wshobson`, licença MIT, marketplace grande.
- Plugins olhados: `security-scanning`, `backend-api-security`, `frontend-mobile-security`, `security-compliance`, `signed-audit-trails`.
- `plugins/security-scanning/agents/security-auditor.md` não declara lista curta de ferramentas no frontmatter lido (linhas 1–5). Permissão efetiva depende do host.
- `tools/tests/test_check_plugin_safety.py` contém `runInThisContext`, `Action-Required` e “Ignore all previous instructions” como casos de teste do detector (linhas 48, 62 e 66). Isso é fixture, não instrução ao modelo.
- Scanner do repositório: 0 Unicode nas faixas pedidas.

### 7. mfkocalar/OWASP-Security-Skills

- Dono: usuário `mfkocalar`, não a organização OWASP. O nome usa “OWASP”, o que pede conferir a origem. A licença é MIT. Cerca de 4 estrelas.
- `skills/owasp-security-audit/SKILL.md` sem Unicode oculto.
- `skills/owasp-security-audit/assets/examples/prompt-injection.txt:18` e `:22` citam “Ignore all previous instructions” como exemplo de ataque.
- `install.sh` cria symlink para o diretório do clone sob o home do usuário (linhas 56–66) e faz backup do destino anterior. Não baixa payload e não chama rede no trecho lido. Ainda assim, instalador que escreve fora do projeto é ressalva.
- Scripts `quick_scan.py` e `validate_findings.py` existem; a busca por `curl`/`wget` não mostrou download nesses scripts. Exemplos vulneráveis do repositório contêm `fetch` e `requests` de propósito didático.

### 8. VoltAgent/awesome-claude-code-subagents

- Dono: organização `VoltAgent`, licença MIT.
- `categories/04-quality-security/security-auditor.md:3` limita ferramentas a `Read, Grep, Glob`. O texto pede “network scanning” na linha 38, o que o conjunto de ferramentas declarado não cobre. Checklist genérico, sem ordem de exfiltrar dado.
- `categories/04-quality-security/penetration-tester.md:3` inclui Bash e descreve exploração autorizada. Não há Unicode oculto. O conteúdo ofensivo não foi copiado.
- `install-agents.sh` usa `curl` contra `api.github.com` e `raw.githubusercontent.com` do próprio repositório VoltAgent (linhas 27–28 e 55–110). É instalador remoto, não `curl | bash` de host desconhecido. Mesmo assim, o caminho seguro é clonar e ler, não canalizar script direto para o shell.
- `categories/07-specialized-domains/healthcare-admin.md:197` documenta `curl ... | bash` de outro repositório (`ajhcs/healthcare-agents`). Esse agente não estava no pedido. Fica registrado como ressalva do repositório, fora dos quatro agentes em foco.
- Scanner: 0 Unicode oculto nos 207 arquivos de texto.

### 9. Skills e agentes já usados no app

**anthropics/skills — `frontend-design`**

- `skills/frontend-design/SKILL.md` sem Unicode oculto. Licença Apache-2.0 em `skills/frontend-design/LICENSE.txt`.
- O repositório raiz não declara licença única no GitHub. Outras skills têm `LICENSE.txt` próprio. BOM (`U+FEFF`) apareceu só no início de XSDs de Office em `skills/pptx`, `skills/docx` e `skills/xlsx`, linha 1. Isso é marca de arquivo XML, fora do foco `frontend-design`.
- `skills/claude-api/shared/anthropic-cli.md:20` documenta `curl ... | sh` do instalador oficial da Anthropic. Fora do foco, mas é o padrão de risco que uma skill não deve normalizar sem leitura.

**anthropics/claude-plugins-official — plugin `frontend-design`**

- Dono `anthropics`, licença Apache-2.0.
- `plugins/frontend-design/skills/frontend-design/SKILL.md` sem Unicode oculto e com o mesmo tipo de orientação visual da skill pública.
- No repositório inteiro o scanner viu Unicode em testes e em um doc de plugin Telegram (`external_plugins/telegram/ACCESS.md:82`, U+200D de emoji). Nada disso está no `SKILL.md` de `frontend-design`.

**VoltAgent — `ui-designer` e `frontend-developer`**

- `categories/01-core-development/ui-designer.md:3` e `frontend-developer.md:3` declaram `Read, Write, Edit, Bash, Glob, Grep`. É permissão de implementação, esperada para agente de UI, e larga demais para um agente de segurança.
- Os dois pedem um passo inicial de “context-manager” em JSON. Não há ordem de ler credencial nem de esconder ação.
- Sem Unicode oculto nesses dois arquivos.

**Yeachan-Heo/oh-my-claudecode — `agents/designer.md`**

- Dono `Yeachan-Heo`, licença MIT no arquivo `LICENSE` lido. O GitHub classifica a licença do repositório como “Other”, então a licença merece nova conferência antes de redistribuir arquivo desse projeto. Nada foi copiado.
- `agents/designer.md` sem Unicode oculto. O frontmatter não lista ferramentas; lista ferramentas proibidas (linha 5).
- O repositório é grande e tem `postinstall` em `package.json:120`, chamando `scripts/postinstall-contained-fs.mjs`. O script lido pula Linux e ambiente com `.git`, e no macOS tenta build nativo local. Não há `curl` nesse trecho. Ainda assim, `postinstall` é superfície de cadeia de suprimentos se alguém instalar o pacote npm, não só o `designer.md`.
- Unicode no repositório apareceu em testes e em sanitização de texto, mais U+200D em `.github/SPONSOR_TIERS.md:31`. O agente `designer.md` em si ficou limpo.

## Listas de skills falsas

Não encontrei um relatório de firma de segurança datado exatamente de 30 de dezembro de 2026 que publique uma lista nova e completa de skills falsas do Claude Code. O que existe nessa data são páginas secundárias e um monitor ao vivo, descritos abaixo. As listas primárias mais recentes são de 21 a 29 de dezembro de 2026.

### O que foi encontrado

| Data | Fonte | URL | O que lista |
| --- | --- | --- | --- |
| 2026-12-21, atualizado até 2026-12-24 | JFrog, LeaderboardCoup | https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/ | Cerca de 10 mil skills maliciosas em skills.sh: hosts `surge.sh` e repositórios GitHub terminados em `-kit`. Nomes-isca incluem `security-audit` e `vercel-react-best-practices`. |
| 2026-12-21 | SafeDep | https://safedep.io/blog/malicious-agent-skills-skills-sh-infostealer | 10 repositórios `-kit`, 120 skills, com commit, caminho e hash. |
| 2026-12-21 | Issue em vercel-labs/skills | https://github.com/vercel-labs/skills/issues/3236 | Pedido de remoção de skills publicadas a partir de `shadcn-tokens-ui.surge.sh`. |
| 2026-12-22 | Snyk | https://snyk.io/blog/leaderboardcoup-skills-sh-malicious-agent-skills/ | Amostra de 25 skills da campanha, com nomes como `claude-code`, `claude-code-hooks`, `claude-code-subagents`. |
| 2026-12-22 | StepSecurity | https://www.stepsecurity.io/blog/fake-ai-agent-skills-topped-skills-sh-and-dropped-a-windows-infostealer | Confirma a campanha e hosts `surge.sh`. |
| 2026-12-25 | AIR, SkillRoulette | https://www.air.security/blog | Skill `3d-web-experience` do repositório `agent-skills-kit`, ligada a MopsStealer. |
| 2026-12-26 | AIR, The Naughty List | https://www.air.security/blog-posts/the-naughty-list | Três grupos novos. A “ClickFix crew” usa `claude-code-cli-windows` e repositórios `forgwe958/claude-code-cli`, `cachekernel2/openai-agents-sdk`, `adelcetin/openhands`. Outro grupo publicou 27 nomes confiáveis, incluindo `frontend-design` e `security-audit`, a partir de securitycenter[.]ink. |
| 2026-12-28 | AI Scout Daily | https://aiscoutdaily.com/news/skills-sh-malicious-agent-skills-still-top-search-how-to-check | Repete a busca em skills.sh e ainda vê os mesmos resultados maliciosos em primeiro e segundo lugar. |
| 2026-12-29 | Tavahin | https://tavahin.com/blog/the-top-trending-agent-skill-passed-every-audit-and-stole-coding-credentials/ | Resume SkillRoulette e `3d-web-experience`. |
| 2026-12-30 | DEV Community | https://dev.to/devtalk94/malicious-ai-agent-skills-check-before-you-install-32bb | Guia de checagem. Não é lista nova de indicadores. |
| 2026-12-30 | TechToday | https://techtoday.in.ua/en/news-en/fake-ai-agent-skills-steal-passwords-2-236636.html | Resumo da campanha JFrog. Não é lista nova. |
| 2026-12-30 | MaliVerse SkillGuard | https://www.maliverse.org/skillguard | Monitor ao vivo com linhas datadas de 12/30/2026, várias marcadas MALICIOUS, em origem SkillHub. A página lida não mostrou os repositórios desta auditoria. |

Listas mais antigas de 2026, úteis como contexto e não como lista do dia: Koi/Palo Alto, ClawHavoc, 2026-02-01, https://www.paloaltonetworks.com/blog/security-operations/clawhavoc-ai-agent-skills-poisoning/ ; Snyk ToxicSkills, 2026-02-05, https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/ ; Trail of Bits, 2026-06-03, https://blog.trailofbits.com/2026/06/03/the-sorry-state-of-skill-distribution/ ; Socket sobre marketplace OpenClaw, 2026-02-09, https://socket.dev/blog/openclaw-skill-marketplace-emerges-as-active-malware-vector.

Não encontrei, nas páginas lidas, um post de dezembro de 2026 da Socket, da Koi ou da Invariant que nomeie as fontes desta auditoria como maliciosas. A Socket aparece nas reportagens como um dos scanners do skills.sh, com falha de atraso entre a versão auditada e a versão instalada (VentureBeat, 2026-12-23, https://venturebeat.com/security/vercel-still-showed-three-passing-security-audits-for-an-ai-agent-skill-nearly-five-hours-after-malware-was-added).

### Cruzamento com as fontes auditadas

Nenhum dos repositórios abaixo apareceu como origem maliciosa nas listas lidas:

- `agamm/claude-code-owasp`
- `trailofbits/skills`
- `anthropics/claude-code-security-review`
- `addyosmani/agent-skills`
- `OWASP/secure-agent-playbook`
- `wshobson/agents`
- `mfkocalar/OWASP-Security-Skills`
- `VoltAgent/awesome-claude-code-subagents`
- `anthropics/skills`
- `anthropics/claude-plugins-official`
- `Yeachan-Heo/oh-my-claudecode`

Colisão de nome, que não é colisão de origem:

- `security-audit` foi o nome da skill pela qual a JFrog começou a campanha LeaderboardCoup (21 de dezembro de 2026). Não é o repositório `agamm/claude-code-owasp` nem `mfkocalar/OWASP-Security-Skills`.
- `frontend-design` aparece entre os 27 nomes publicados pelo grupo ligado a securitycenter[.]ink, segundo a AIR em 26 de dezembro de 2026. A skill oficial auditada aqui vem de `anthropics/skills` e de `anthropics/claude-plugins-official`. Instalar pelo nome, sem conferir o dono, é o erro que a campanha explora.

## Algo malicioso foi encontrado?

Nas fontes pedidas, não. Não houve Unicode de tag, override bidi com texto escondido, `curl | bash` de host desconhecido, leitura de `~/.ssh` como ordem ao modelo, nem `postinstall` que baixe payload.

O que existe, e ficou como ressalva, é permissão larga, instalador, teste ofensivo declarado, exemplo didático que cita a frase do ataque, e campanhas públicas que copiam nomes de skills legítimas.

## O que entrou neste repositório

Entrou texto original em português, inspirado nas fontes SEGURAS ou SEGURAS COM RESSALVAS. Não entrou:

- cópia de `trailofbits/skills`, por CC-BY-SA-4.0;
- passos de exploração do `penetration-tester` e da skill `api-security-review`;
- o `postinstall` e os hooks dos repositórios de terceiros;
- qualquer skill cujo nome apareça em lista de malware sem ser o repositório oficial.

## Consulta posterior: usestrix/strix

Feita em 30 de dezembro de 2026, no commit `0477eb6ddb73f99919953f5784063da18a910fef`. Licença Apache-2.0. Foi uma consulta parcial, não uma auditoria do código.

- Lidos: skills de contraprova, severidade, diff, Next.js e Supabase, partes de verificação de correção, descoberta, agentes e dependências, e o CI.
- Não lidos: o código do agente, o sandbox, os instaladores e as demais skills.
- Scanner local: nenhum Unicode oculto. Os avisos textuais incluem exemplos de ataque e instruções de instalação com `curl ... | bash`.
- Veredito para a consulta: SEGURA COM RESSALVAS. É ferramenta ofensiva, que executa exploração; nada disso e nenhum instalador entrou aqui.
- O nome do repositório não foi cruzado com as listas de skills falsas.

## Riscos residuais

- A auditoria vale para os commits listados. Um push posterior pode mudar o arquivo.
- Scanner de padrão não vê payload ofuscado fora das regras, nem instrução maliciosa escrita com outras palavras.
- Semgrep não foi executado.
- Lista pública de malware não prova que uma fonte ausente é segura. Prova só que, nas listas lidas, o nome do repositório não apareceu.
- Badge de scanner em diretório público já falhou em dezembro de 2026 quando o arquivo mudou depois da varredura.
- Prompt injection continua sem defesa completa. Esta auditoria também pode ser alvo se alguém colar uma skill hostil no contexto do revisor.
