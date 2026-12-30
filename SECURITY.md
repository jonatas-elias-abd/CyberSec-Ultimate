# Política de segurança

## Como reportar

Use o relato privado do GitHub: aba **Security** deste repositório, botão **Report a vulnerability**. Não abra issue pública para falha ainda sem correção.

Inclua o arquivo afetado, o commit, o que acontece e como reproduzir. Não envie segredos nem dados de terceiros.

## O que entra

- Scanner que deixa passar o que promete detectar, ou que lê fora da pasta pedida.
- Comando que passa pelo hook do `Bash` e altera arquivos, executa programa ou acessa a rede.
- Instrução no agente ou na skill que leve a ação perigosa.

## Versões

Só a `main` recebe correção. O projeto não promete prazo de resposta.

## Limites conhecidos

Prompt injection não tem defesa completa. O hook limita só o `Bash`; a leitura de arquivos pelo agente depende de instrução e das permissões do Claude Code. Um agente de mesmo nome no repositório revisado substitui o instalado na conta.
