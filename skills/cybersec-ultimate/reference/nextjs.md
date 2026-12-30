# Next.js: Server Actions, headers, CSRF, segredos, cache e versões

## Server Actions

- A action é um endpoint. Esconder o botão não é autorização.
- No início da action: sessão válida, depois autorização sobre o recurso, depois `schema.safeParse` do input.
- Não confie em id de usuário enviado pelo cliente. Tire o id da sessão.
- Revalide ownership em update e delete, não só em read.
- Não devolva objeto interno inteiro. Selecione os campos da resposta.
- Erro para o cliente é genérico. Detalhe fica no log do servidor, sem token e sem senha.

## Middleware e rotas

- Middleware pode barrar sessão ausente. Ele não substitui a checagem de dono dentro da action ou do route handler.
- Route handler (`route.ts`) segue a mesma regra: autenticar, autorizar, validar.
- Redirect com URL vinda do usuário precisa de allowlist de destino. Open redirect vira phishing.

## CSRF

- Cookie de sessão: `httpOnly`, `secure`, `sameSite` adequado (`lax` ou `strict` no caso comum).
- Server Actions do Next.js têm proteção própria de origem, mas um route handler mutável autenticado por cookie ainda precisa de defesa CSRF se aceitar POST de outro site.
- Não desligue a checagem de origem para “fazer o formulário funcionar”.

## Headers e CSP

- CSP começa restrita e só afrouxa com motivo. `unsafe-inline` e `unsafe-eval` pedem justificativa.
- `frame-ancestors` (ou o header equivalente do projeto) contra clickjacking quando a página autentica.
- HSTS só faz sentido em HTTPS de produção.
- Não reporte ausência de header como High sem um caminho de abuso. Muitas vezes é Medium, Low ou Info.

## Segredos e `NEXT_PUBLIC_`

- Tudo com prefixo `NEXT_PUBLIC_` vai para o bundle do navegador. Lá só pode haver valor público.
- Chave de API, secret de sessão, URL de banco com senha, token de Neon e chave privada ficam em variável de servidor.
- Não leia `.env` durante a revisão para “confirmar” um segredo. Aponte o uso no código e peça para o usuário rotacionar se o valor já foi commitado.
- Log de request não deve imprimir cookie, `Authorization` nem body com senha.

## SSRF e fetch no servidor

Se o servidor busca uma URL que o usuário escolheu: allowlist de esquema e host, bloqueio de IP privado e de metadata de nuvem, e sem seguir redirect às cegas. Isso é A01:2025 (SSRF) e API7.

## Cache entre usuários

- Dado de usuário ou tenant em cache compartilhado (`fetch` em cache, ISR, `use cache`, CDN) precisa da identidade na chave. Sem isso, um usuário recebe o dado de outro.
- O padrão de cache muda entre versões do Next.js. Confira a versão instalada e a configuração antes de afirmar.
- Endpoint de revalidação precisa de autenticação ou segredo forte.

## Dados enviados ao navegador

- Tudo que um Server Component passa como prop para um Client Component chega ao navegador, mesmo que a tela não mostre. O mesmo vale para `__NEXT_DATA__` no Pages Router.
- Procure objeto inteiro do ORM passado adiante: hash de senha, papel, campos internos. A correção é selecionar os campos.

## `next/image`

- `remotePatterns` amplo permite que o otimizador busque URLs que você não pretendia. Campo omitido (`protocol`, `port`, `pathname`, `search`) vale como curinga.
- O redirect de um host permitido é seguido sem nova checagem.
- `domains` está obsoleto. Prefira `remotePatterns` específico.

## Versões com falha conhecida

Leia a versão no lockfile, não só no `package.json`. Esta lista não é completa e envelhece: confira os avisos atuais antes de dizer que uma versão é segura.

**As versões citadas abaixo não são seguras hoje.** Cada uma corrige só a falha indicada. Depois delas saíram dezenas de avisos, incluindo execução remota crítica no otimizador de imagem (corrigida em 15.5.28 e 16.4.1) e um lote de 15 de dezembro de 2026 (corrigido em 15.5.31 e 16.5.2). Nunca conclua que uma versão é segura só por este arquivo: diga que os avisos atuais precisam ser conferidos em https://github.com/vercel/next.js/security/advisories

**CVE-2025-55182, execução remota em React Server Components (Critical).**

- `react-server-dom-webpack`, `-turbopack` e `-parcel`: 19.0.0, 19.1.0, 19.1.1 e 19.2.0. Corrigido em 19.0.1, 19.1.2 e 19.2.1.
- `next` 15.x e 16.x abaixo de 15.0.5, 15.1.9, 15.2.6, 15.3.6, 15.4.8, 15.5.7 e 16.0.7, na respectiva linha. As canary a partir de 14.3.0-canary.77 também são afetadas.
- https://github.com/vercel/next.js/security/advisories/GHSA-9qr9-h5gf-34mp

**CVE-2025-29927, bypass de autorização feita em middleware (Critical).**

- `next` abaixo de 12.3.5, 13.5.9, 14.2.25 e 15.2.3, na respectiva linha. A linha 11.x não recebeu correção.
- Sem atualizar, o aviso recomenda barrar requisições externas com o header `x-middleware-subrequest`. Segundo ele, deploys na Vercel já são protegidos.
- https://github.com/advisories/GHSA-f82v-jwr5-mffw

Versão vulnerável no lockfile é achado. Diga se o app usa o recurso afetado; se não der para saber, use **Precisa verificar**.
