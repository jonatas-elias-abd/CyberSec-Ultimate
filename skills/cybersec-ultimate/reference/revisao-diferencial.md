# Revisão diferencial

Use quando o pedido for PR, commit ou diff.

## Ordem

1. Liste os arquivos do diff.
2. Separe o que mexe em autenticação, autorização, SQL, upload, redirect, fetch, segredo, header, dependência e workflow de CI.
3. Para cada trecho sensível, leia o contexto ao redor o bastante para ver o controle que existia antes.
4. Pergunte o que sumiu: um `safeParse`, um filtro de tenant, um `httpOnly`, um limite de tamanho, uma allowlist.
5. Só então escreva achados. Problema antigo que o diff não toca fica de fora, salvo se a mudança o tornou alcançável.

## Profundidade

- Diff pequeno em auth ou SQL merece leitura profunda. Tamanho do patch não mede risco.
- Refatoração que “só move” código de autorização pode ter perdido a checagem. Trate como sensível até ver o controle no lugar novo.
- Dependência nova ou action de CI nova entra na revisão: pin de versão e script de instalação.
- Se o diff adiciona skill, hook ou `postinstall`, rode o scanner local e leia o script. Não execute o instalador.

## Comandos permitidos

Somente leitura:

```bash
git status --ignore-submodules=all
git diff --ignore-submodules=all
git log
git show
git blame
```

Não faça push, reset, checkout destrutivo nem commit durante a revisão.

## Saída

Além do formato de achado, diga:

- o que o diff mudou em uma ou duas frases;
- quais arquivos sensíveis foram lidos;
- o que ficou fora do escopo.
