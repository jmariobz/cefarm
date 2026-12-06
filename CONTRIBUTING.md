# Como contribuir com o CEFarM

Contribuições são bem-vindas, principalmente de quem usa o sistema no dia a dia de uma farmácia pública.

## Antes de começar

- Para mudanças grandes, abra uma issue explicando a ideia. Assim dá para conversar antes de você investir tempo.
- Nunca inclua dados reais (nomes, CPF, backups, planilhas exportadas) em issues, commits ou capturas de tela.

## Princípios do projeto

1. **Um arquivo só e sem build.** O `index.html` precisa continuar abrindo em qualquer hospedagem estática, sem etapa de compilação.
2. **Aparelhos simples primeiro.** Teste em tablet de entrada e celular. Animações respeitam o modo leve e `prefers-reduced-motion`.
3. **Segurança no servidor.** Toda restrição de acesso precisa estar em `database.rules.json`, com teste em `tests/regras.test.mjs`. Esconder um botão não é controle de acesso.
4. **Nada da instituição no código.** Nome, logos, contatos e unidades vêm da configuração.
5. **Sem armazenamento no navegador** para dados ou preferências.
6. **Português do Brasil** nos textos da tela, nos comentários e na documentação.

## Testes

```bash
npm install
pip install playwright && python3 -m playwright install chromium
npm test
```

Mudou as regras? Acrescente verificações em `tests/regras.test.mjs`. Mudou um fluxo da tela? Acrescente em `tests/e2e.py`.

## Pull request

- Descreva o problema que resolve e como testou.
- Mantenha o PR focado em um assunto.
- Ao contribuir, você concorda em licenciar sua contribuição sob a licença MIT do projeto.
