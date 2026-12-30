# CyberSec Ultimate

Agente e skill para o Claude Code revisarem segurança de aplicações, com foco em Next.js, Drizzle, Postgres e Neon. O texto deste repositório está em português do Brasil.

A revisão é estática e somente leitura. Ela aponta caminho de ataque e correção. Ela não substitui teste humano, nem o padrão oficial da OWASP.

## O que tem aqui

- `agents/cybersec-ultimate.md` — subagente. O Claude deve delegar a ele pedidos de revisão de segurança, auditoria de diff, IDOR, injeção, Server Actions, segredos e prompt injection.
- `skills/seguranca/SKILL.md` — comando que conduz o processo inteiro: regras, revisão, correção aprovada e nova revisão.
- `skills/cybersec-ultimate/SKILL.md` — skill com divulgação progressiva. Os checklists longos ficam em `reference/`.
- `skills/cybersec-ultimate/scripts/scan_hidden_unicode.py` — scanner local, sem rede, para Unicode oculto e sinais de prompt injection.
- `AUDITORIA.md` — auditoria das skills e agentes de terceiros feita em 30 de dezembro de 2026.
- `NOTICE` — créditos e licenças das fontes consultadas.

O agente usa `Read`, `Grep` e `Glob`. `Bash` entra só para `git status`, `git diff`, `git log`, `git show`, `git blame` e para o scanner local. Um hook (`scripts/guard_bash.py`) nega os outros comandos e também o git em repositório cuja configuração local possa executar programas.

**O repositório revisado pode substituir o agente instalado na conta.** Um arquivo `.claude/agents/cybersec-ultimate.md` dentro dele tem prioridade sobre o seu, sem o bloqueio. Para revisar código de terceiros, use a instalação por plugin e peça o agente `cybersec-ultimate:cybersec-ultimate`, ou confira antes se o repositório tem a pasta `.claude`.

O mesmo hook limita `Read`, `Grep` e `Glob` à pasta em revisão e à pasta da skill, e nega arquivos que costumam guardar segredo (`.env`, chaves, `.npmrc`, `.git/config`).

Limites do hook: ele precisa de `python3` e de um shell POSIX; não foi testado no Windows. Na instalação por plugin, sem `python3` o revisor fica sem `Bash` e sem leitura; na instalação manual, o mesmo. O bloqueio de segredo é por nome de arquivo: um segredo escrito dentro do código continua legível. Pastas adicionadas com `--add-dir` ficam fora do alcance do revisor.

## Instalação manual

No projeto:

```bash
mkdir -p .claude/agents .claude/skills
cp agents/cybersec-ultimate.md .claude/agents/
cp -R skills/cybersec-ultimate skills/seguranca .claude/skills/
```

Para valer na sua conta, copie para `~/.claude/agents` e `~/.claude/skills`.

**Prefira a instalação na conta ou por plugin.** Na instalação dentro do projeto, o hook que limita o `Bash` só roda depois de você aceitar o diálogo de confiança da pasta. Sem isso, o Claude Code executa o agente **sem o bloqueio** e sem aviso na conversa.

## Instalação como plugin

Este repositório também é um marketplace de um plugin só. No Claude Code:

```text
/plugin marketplace add jonatas-elias-abd/CyberSec-Ultimate
/plugin install cybersec-ultimate@cybersec-ultimate
```

Se a sua versão do Claude Code não aceitar marketplace local, use a cópia manual acima.

## Um comando só

```text
/cybersec-ultimate:seguranca
```

Ele pergunta as regras de acesso, chama o revisor, corrige o que você aprovar e revisa de novo. Pode passar o escopo depois do comando. Na instalação manual, copie também `skills/seguranca` e use `/seguranca`.

As correções são feitas pela conversa principal, que não passa pelo hook. Aprove cada uma depois de ler. O comando não cuida de contas, hospedagem, backup nem teste de invasão.

## Como usar

Peça em linguagem normal:

- “Revise este diff em busca de falha de segurança.”
- “Esta Server Action tem IDOR?”
- “A query com Drizzle aceita input do usuário com segurança?”
- “Antes de eu instalar esta skill, rode o scanner e leia o SKILL.md.”

O agente deve devolver achados neste formato:

```text
[High] Título (CWE-639, OWASP A01:2025)
Local:      app/actions/pedido.ts:42
Caminho:    id do formulário -> busca por id -> update
Impacto:    usuário autenticado altera pedido de outra pessoa
Correção:   filtrar também pelo id da sessão
Confiança:  Confirmado
```

Scanner, a partir da raiz do repositório:

```bash
python3 skills/cybersec-ultimate/scripts/scan_hidden_unicode.py --unicode-only .
```

Saída `0` nesse modo quer dizer que não há Unicode oculto nas faixas verificadas e que nenhum arquivo de texto ficou sem verificar. A saída de erro lista o que foi pulado (`.git`, binários comuns e pastas passadas em `--ignorar`). O modo padrão também avisa frases textuais. Nada disso prova que um arquivo é seguro.

Testes do scanner:

```bash
python3 -B -m unittest discover -s tests
```

## Créditos

As ideias de fluxo, triagem e endurecimento foram inspiradas em fontes públicas auditadas e citadas em `NOTICE` e `AUDITORIA.md`. O texto daqui foi reescrito. Nada de fonte com licença incompatível foi copiado. A licença deste repositório é MIT.

## Aviso

Nenhuma ferramenta garante 100% de segurança. Prompt injection não tem defesa completa: conteúdo externo lido por um modelo pode tentar mudar o comportamento dele. Uma skill limpa no dia da revisão pode mudar no commit seguinte. Fixe o commit, leia o arquivo e rode o scanner de novo antes de atualizar.

Este projeto não autoriza teste de invasão contra sistema que você não controla.
