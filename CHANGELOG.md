# Histórico de versões

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e as versões seguem [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [1.0.0] - 2026-12-06

Primeira versão pública.

### Funcionalidades
- Estoque por unidade com mínimo, validade, lote e localização.
- Entradas e saídas com vários itens por lançamento e baixa por transação.
- Histórico por pessoa atendida, com correção de nome em todos os lançamentos.
- Aviso de dispensação repetida em intervalo curto.
- Painel com gráficos, estoque crítico e ranking dos mais dispensados.
- Relatórios por período, planilha CSV e relação de medicamentos para impressão.
- Backup cifrado (AES-256-GCM) e restauração.
- Tema claro e escuro e modo leve para aparelhos simples.

### White label
- Marca, logos, cor e unidades definidos em `config.json`.
- Lista inicial de medicamentos opcional (`exemplos/`).

### Segurança e LGPD
- Login individual com Firebase Authentication e liberação de acesso pelo Administrador.
- Regras do banco com menor privilégio por unidade.
- Registro de ações somente de inclusão.
- Documento mascarado, planilha sem CPF/CNS por padrão e aviso de privacidade.
- Nenhum dado gravado no navegador e sessão com tempo de inatividade.
- Política de segurança de conteúdo e verificação de integridade de scripts externos.
