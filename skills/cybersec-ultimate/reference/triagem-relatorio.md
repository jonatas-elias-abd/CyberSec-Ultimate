# Triagem e formato do relatório

## Antes de reportar

Confirme:

1. Entrada controlada pelo atacante, com ponto de entrada real.
2. Sink alcançável, sem controle que já corte o caminho.
3. Impacto e fronteira cruzada.
4. Todos os passos possíveis a partir da posição do atacante.

Se um passo não aparece no código, use **Precisa verificar** e diga o que faltou ver.

## Severidade

| Severidade | Quando usar |
| --- | --- |
| Critical | RCE sem auth, bypass de autenticação, exposição em massa |
| High | IDOR entre usuários ou tenants, SQLi, XSS armazenado com sessão, SSRF até metadata |
| Medium | Impacto limitado, ou pré-condição incomum |
| Low | Defesa em profundidade, sem exploit demonstrado |
| Info | Endurecimento; declare que não é vulnerabilidade |

Não infle severidade por causa do nome da categoria OWASP. Não rebaixe um IDOR confirmado para Info.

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
