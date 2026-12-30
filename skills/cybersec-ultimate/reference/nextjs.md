# Next.js: Server Actions, headers, CSRF e segredos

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
