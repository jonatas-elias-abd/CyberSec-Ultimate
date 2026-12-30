# Autorização, IDOR e validação com Zod

## Autenticação não é autorização

Estar logado só diz quem é a pessoa. Cada leitura, update e delete precisa conferir se essa pessoa pode agir sobre aquele registro.

## IDOR / BOLA

Sinal clássico: o handler recebe `id` e busca `where id = input.id` sem `and ownerId = session.userId` (ou a regra de tenant equivalente).

Confira também:

- Troca de id em Server Action, não só na URL.
- Endpoint em lote que aceita lista de ids.
- Campo `role` ou `userId` aceito no body (mass assignment).
- Resposta que inclui registro de outro tenant porque o filtro ficou só no cliente.
- URL assinada ou id sequencial não são controle de acesso.

A correção é negar por padrão e filtrar no servidor com o id da sessão. Teste mental: usuário A pede o id do usuário B. Se o código devolve ou altera o dado, é IDOR.

## Zod na borda

- Todo input externo passa por schema antes de chegar ao banco ou ao `fetch`.
- Use o resultado do parse. Não valide e depois leia de novo o objeto cru.
- Allowlist: `z.enum`, `z.uuid()`, tamanho máximo, e objeto `strict` quando campo extra for perigoso.
- `z.string()` sozinho não é validação de segurança se o valor segue para SQL, path ou URL.
- Mensagem de erro de validação não deve ecoar segredo.
- Validação no cliente melhora a UX e não conta como fronteira.

## Arquivos e caminhos

Nome de arquivo do usuário não vira path. Resolva o caminho, exija que ele fique dentro da raiz permitida e recuse `..` e symlink que escape. Extensão e `Content-Type` enviados pelo cliente não provam o tipo; o limite de tamanho é obrigatório.

## Sessão

- Cookie de sessão não fica em `localStorage`.
- Logout invalida a sessão no servidor.
- Troca de senha ou de privilégio deve invalidar sessões antigas quando o risco justificar.
- Reset de senha usa token imprevisível, de uso único e com prazo.
