# Referência OWASP

Nomes públicos. Em avaliação formal, confira o texto em https://owasp.org. IDs do ASVS 4.0 não servem para o ASVS 5.0. IDs de LLM de 2025 e de 2026 não são intercambiáveis: cite o ano e o nome do risco.

## OWASP Top 10:2025

| ID | Categoria | O que procurar no código |
| --- | --- | --- |
| A01 | Broken Access Control | Falta de checagem de dono, IDOR, SSRF, path traversal, CORS aberto com credencial |
| A02 | Security Misconfiguration | Default inseguro, header ausente com impacto, debug em produção, bucket público |
| A03 | Software Supply Chain Failures | Dependência sem lock, script de instalação, skill ou action de terceiro sem pin |
| A04 | Cryptographic Failures | Senha em texto, hash fraco, TLS frouxo, segredo no cliente |
| A05 | Injection | SQL, comando, template, XSS, LDAP montados com string |
| A06 | Insecure Design | Fluxo sem limite, sem modelo de ameaça, confiança só no cliente |
| A07 | Authentication Failures | Sessão previsível, sem rotação no login, reset de senha fraco |
| A08 | Software or Data Integrity Failures | Update sem verificação, desserialização insegura, CDN sem integridade |
| A09 | Security Logging and Alerting Failures | Login falho e negação de acesso sem registro, ou log com segredo |
| A10 | Mishandling of Exceptional Conditions | Erro que abre acesso, stack trace para o usuário, falha aberta |

## ASVS 5.0, barra mínima útil

Use como lembrete, não como certificação:

- Consulta parametrizada ou ORM para acesso a dado.
- Validação de entrada no servidor, de preferência por allowlist.
- Autorização no servidor, por função e por dado.
- Senha com hash lento; sem regra de composição que impeça gerenciador de senha.
- Token de sessão imprevisível; sessão inválida depois do logout.
- TLS nas comunicações externas.
- Segredo fora de URL e de log.

Nível 2 acrescenta MFA quando o risco pede, checagem de senha vazada e registro de eventos de segurança. Logging de segurança no ASVS 5.0 começa no nível 2.

## OWASP API Security Top 10 (2023)

| ID | Risco | Sinal no código |
| --- | --- | --- |
| API1 | BOLA | Handler usa id da URL sem conferir o dono |
| API2 | Broken Authentication | Token sem validar assinatura, expiração ou audiência |
| API3 | Broken Object Property Level Authorization | Mass assignment; resposta devolve campo interno |
| API4 | Unrestricted Resource Consumption | Sem limite de página, tamanho ou taxa |
| API5 | BFLA | Rota admin só escondida na UI |
| API6 | Unrestricted Access to Sensitive Business Flows | Fluxo automatizável sem controle de abuso |
| API7 | SSRF | Servidor busca URL fornecida pelo cliente |
| API8 | Security Misconfiguration | CORS, erro verboso, método HTTP demais |
| API9 | Improper Inventory Management | Versão antiga da API ainda publicada |
| API10 | Unsafe Consumption of APIs | Confia em resposta de terceiro sem validar |

## LLM Top 10 (2026), o que mais aparece em app

- **LLM01 Prompt Injection.** Conteúdo externo pode mudar o comportamento do modelo. Não há correção completa. Separe dado de instrução e não dê ao modelo privilégio que o usuário não tem.
- **LLM02 Sensitive Information Disclosure.** O contexto não pode carregar dado de outro usuário.
- **LLM03 Excessive Agency.** Ferramenta com permissão demais, ação destrutiva sem confirmação.
- **LLM08 Hidden Context Exposure.** Não coloque segredo nem regra de autorização só no prompt de sistema.
- **LLM10 Improper Output Handling.** Saída do modelo é entrada não confiável antes de SQL, shell, HTML ou outra ferramenta.

## Agentes (2026), lembrete curto

Goal hijack, abuso de ferramenta, cadeia de suprimentos de plugin/MCP, execução de código e envenenamento de memória. Skill de terceiro é dependência: revise, fixe o commit e rode o scanner local antes de instalar.
