# SQL injection com Drizzle, Postgres e Neon

## Regra

Entrada do usuário entra como parâmetro, nunca como texto SQL. O query builder do Drizzle parametriza valores. O risco volta quando alguém monta SQL com string.

## Padrões inseguros

- `sql.raw(...)` com qualquer valor que veio de request, header, cookie, nome de arquivo ou saída de modelo.
- Template que concatena input em `sql\`... ${input} ...\`` quando `input` não é um valor parametrizado pelo helper, e sim um fragmento SQL.
- Nome de coluna, tabela ou direção de `ORDER BY` vindos do cliente sem allowlist. Identificador não é valor: parâmetro de prepared statement não protege nome de coluna.
- `LIKE` com curinga controlado pelo usuário sem escapar `%` e `_`, quando isso muda o alcance da busca.
- Função SQL ou `db.execute` com string montada.

## Padrões seguros

- Filtro com `eq`, `and`, `inArray` e equivalentes, passando o valor já validado pelo Zod.
- Ordenação: o cliente escolhe uma chave; o servidor mapeia essa chave para uma coluna conhecida. Qualquer outra chave é rejeitada.
- Direção só `asc` ou `desc`.
- Limite de página com teto fixo no servidor.
- Identificador dinâmico só depois de allowlist explícita, nunca por regex frouxa sozinha.

## Neon e Postgres

- A connection string fica em variável de servidor. Não use `NEXT_PUBLIC_` para URL de banco, token ou role.
- Prefira o driver e o pool indicados pelo projeto. Não registre a URL com senha em log.
- RLS no Postgres é defesa útil quando a política usa o usuário da sessão do banco, não um id que o cliente mandou. RLS não substitui a checagem de autorização na aplicação se a conexão usa um role que ignora RLS (owner, `BYPASSRLS`, ou service role).
- Migração e seed não devem interpolar dado externo.
- Em revisão, siga o valor desde o handler até `sql.raw`, `execute` ou concatenação. Se o Drizzle já parametriza e o Zod já fechou o tipo, não reporte SQLi só porque existe um input.

## O que não é achado

Uso de `sql` tagged template só com valores, sem fragmento controlado pelo usuário, é o caminho normal do Drizzle. Reporte quando o fragmento, o identificador ou o `raw` carrega entrada não confiável.
