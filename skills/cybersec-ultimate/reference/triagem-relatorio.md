# Triagem e formato do relatório

## Antes de reportar

Confirme:

1. Entrada controlada pelo atacante, com ponto de entrada real.
2. Sink alcançável, sem controle que já corte o caminho.
3. Impacto e fronteira cruzada.
4. Todos os passos possíveis a partir da posição do atacante.

Se um passo não aparece no código, use **Precisa verificar** e diga o que faltou ver.

## Para descartar uma suspeita

Complete a frase: "isto é seguro porque `<controle>`, em `<arquivo:linha>`, faz `<o quê>` antes de `<sink>`, em todo caminho que o atacante alcança". Se não completar, a suspeita continua aberta.

Não bastam sozinhos:

- confiança genérica na biblioteca, no ORM ou no framework, sem conferir a chamada e os argumentos;
- controle em outro caminho: a rota principal é protegida, mas a rota irmã, o job ou o endpoint em lote não;
- controle na hora errada: checar o dono depois de já ter lido e devolvido o registro;
- controle que falha aberto: `try/catch` que engole o erro, allowlist vazia por padrão;
- um trecho vizinho correto. Ele não diz nada sobre os outros;
- informação que faltou ("não achei quem chama");
- ser rota interna ou autenticada. Isso reduz a severidade, não apaga o achado.

## Severidade

| Severidade | Quando usar |
| --- | --- |
| Critical | RCE sem auth, bypass de autenticação, exposição em massa |
| High | IDOR entre usuários ou tenants, SQLi, XSS armazenado com sessão, SSRF até metadata |
| Medium | Impacto limitado, ou pré-condição incomum |
| Low | Defesa em profundidade, sem exploit demonstrado |
| Info | Endurecimento; declare que não é vulnerabilidade |

Não infle severidade por causa do nome da categoria OWASP. Não rebaixe um IDOR confirmado para Info.

Costumam ser superestimados e raramente passam de Medium sem uma demonstração específica:

- header, atributo de cookie ou detalhe de TLS ausente;
- redirect aberto sem vazamento de token ou credencial;
- self-XSS e clickjacking em ação sem efeito sensível;
- falta de rate limit ou enumeração sem impacto mostrado;
- ataque que já exige admin, shell ou um segredo da vítima que o achado não explica como obter;
- cadeia que depende de várias suposições.

Achado limitado por um controle real perde severidade e diz o motivo. Não some do relatório. Falta de informação sobre o deploy reduz a confiança, não transforma a rota em "interna".

## Antes de propor a correção

1. Escreva a regra de segurança violada em uma frase. Exemplo: "só o dono lê este pedido".
2. Procure as rotas irmãs: mesma função, mesmo recurso ou mesmo formato. Cada uma precisa da sua linha de controle, ou de um aviso de que ficou sem correção.
3. Veja quem usa o código hoje. A correção não pode quebrar o uso legítimo.
4. Prefira o validador ou helper que o projeto já tem, no lugar mais estreito que garanta a regra.
5. Você não executa nem testa a correção. Diga isso.

## Formato

```
[SEVERIDADE] Título (CWE-###, OWASP A##:2025)
Local:      caminho/arquivo:linha
Caminho:    entrada -> passos -> sink
Impacto:    quem dispara, o que obtém, qual fronteira
Correção:   mudança concreta
Confiança:  Confirmado | Provável | Precisa verificar
```

Ordene por severidade. Se não houver achado explorável, diga isso e pare. Não acrescente uma lista longa de Info.

Feche com o escopo e com o limite: a revisão não garante segurança total.
