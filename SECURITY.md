# Segurança

O CEFarM guarda dados de saúde. Se encontrar uma falha de segurança, **não abra uma issue pública**.

Use o botão **Report a vulnerability** na aba **Security** deste repositório (relato privado do GitHub). Descreva o problema, como reproduzir e o impacto que você enxerga. A resposta inicial vem em até 7 dias.

## Escopo

- Regras do banco (`database.rules.json`) que permitam ler ou gravar além do perfil.
- Formas de contornar o login, a máscara de documento ou o registro de ações.
- Injeção de código (XSS) a partir de dados cadastrados.
- Problemas na cifra do backup.

## Fora do escopo

- A configuração web do Firebase aparecer no navegador. Ela é pública por design. A proteção está no login, nas regras e na restrição da chave por domínio.
- Falhas em uma implantação específica causadas por configuração do próprio órgão (regras não publicadas, chave sem restrição etc.). Nesses casos, avise o órgão responsável.

## Para quem implanta

Siga a seção de segurança de [docs/IMPLANTACAO.md](docs/IMPLANTACAO.md) e a lista de verificação de [docs/LGPD.md](docs/LGPD.md).
