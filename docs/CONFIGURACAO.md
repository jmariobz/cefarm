# Configuração do CEFarM

Toda a personalização fica em `config.json`, na mesma pasta do `index.html`. Use `config.exemplo.json` como ponto de partida.

## `firebase` (obrigatório)

O bloco `firebaseConfig` do seu app Web no Firebase: `apiKey`, `authDomain`, `databaseURL`, `projectId` e `appId`.

Pode ficar fora do arquivo se você publicar com a função `functions/api/config.js` e as variáveis de ambiente (veja [IMPLANTACAO.md](IMPLANTACAO.md)).

## `marca`

| Campo | Para que serve | Exemplo |
|---|---|---|
| `nome` | Nome no topo, na tela de login e na aba do navegador | `"Farmácia Municipal"` |
| `subtitulo` | Linha abaixo do nome no login e rodapé dos relatórios | `"Sistema de Gestão de Estoque"` |
| `orgao` | Órgão responsável, nos relatórios impressos | `"Secretaria Municipal de Saúde de Exemplo (UF)"` |
| `cnpj` | Aparece nos relatórios, se preenchido | `"00.000.000/0001-00"` |
| `endereco` | Aparece nos relatórios, se preenchido | `"Rua Exemplo, 100, Centro"` |
| `email` | Aparece nos relatórios, se preenchido | `"saude@exemplo.gov.br"` |
| `logos` | Imagens do cabeçalho do relatório de estoque, na ordem | `["logos/prefeitura.png", "logos/saude.png"]` |
| `corPrimaria` | Cor dos botões e destaques, em hexadecimal | `"#0a7d28"` |

As imagens de `logos` precisam estar no mesmo site (a política de segurança bloqueia imagens de outros endereços). PNG ou SVG com fundo branco ou transparente, altura de 100 a 200 px.

## `unidades`

Lista das farmácias ou pontos de dispensação. Cada uma vira um botão na navegação, um card no Painel e um perfil de acesso.

```json
"unidades": [
  { "id": "central", "nome": "Farmácia Central", "curto": "Central", "icone": "pill",  "cor": "green",  "emoji": "💊" },
  { "id": "caps",    "nome": "Farmácia do CAPS", "curto": "CAPS",    "icone": "brain", "cor": "#7b3fe4" }
]
```

| Campo | Regra |
|---|---|
| `id` | Obrigatório. Letras minúsculas, números e `_`, começando com letra (2 a 30 caracteres). É a chave no banco: **não mude depois de começar a usar**, ou os dados ficam sob o id antigo. Não pode ser `master`, `painel`, `pacientes`, `funcionarios`, `consulta`, `relatorio` nem `usuarios`. |
| `nome` | Nome completo, até 60 caracteres. |
| `curto` | Rótulo na navegação, até 18 caracteres. Se faltar, usa o `nome`. |
| `icone` | Um de: `pill`, `hospital`, `brain`, `heart`, `activity`, `box`, `bottle`, `syringe`, `tube`, `drop`, `flask`, `bandage`, `users`, `user`, `briefcase`, `award`, `tag`, `leaf`, `sparkle`. Padrão: `pill`. |
| `cor` | Um de: `green`, `blue`, `purple`, `teal`, `amber`, `pink`, `indigo`, `orange`, `red`, ou hexadecimal (`#1d6fd8`). Os nomes se ajustam ao tema escuro. |
| `emoji` | Usado nos documentos impressos. Padrão: 💊. |

Sem a lista, o sistema usa três unidades de exemplo (Básica, Hospitalar e CAPS).

Com até três unidades, todos os botões cabem na barra sem rolar. Acima disso, a barra passa a rolar na horizontal, no computador e no celular.

**Remover uma unidade** da lista esconde a unidade, mas não apaga os dados dela no banco. Usuários com esse perfil passam a ver "aguardando liberação" até o Administrador escolher outra unidade.

## `lgpd`

Texto do aviso de privacidade. Sem esses campos, o aviso mostra "a definir pelo órgão responsável".

| Campo | Exemplo |
|---|---|
| `controlador` | `"Prefeitura Municipal de Exemplo, por meio da Secretaria Municipal de Saúde"` |
| `encarregado` | Nome do encarregado (DPO) designado |
| `contato` | E-mail ou telefone do encarregado |
| `retencao` | Prazo de guarda dos registros adotado pelo órgão |

## Outros campos

| Campo | Padrão | Para que serve |
|---|---|---|
| `inatividadeMin` | `15` | Minutos sem uso até a sessão ser encerrada. |
| `sessao` | `"aba"` | `"aba"`: o login vale até fechar a aba. `"memoria"`: nada fica no navegador e recarregar a página pede login de novo. |
| `estoqueInicial` | vazio | Caminho de um JSON com a lista inicial de itens (veja `exemplos/`). |

## Variáveis de ambiente (Cloudflare Pages)

Usadas pela função `functions/api/config.js`. Têm prioridade sobre o `config.json`.

| Variável | Corresponde a |
|---|---|
| `FIREBASE_API_KEY`, `FIREBASE_AUTH_DOMAIN`, `FIREBASE_DATABASE_URL`, `FIREBASE_PROJECT_ID`, `FIREBASE_APP_ID` | bloco `firebase` |
| `LGPD_CONTROLADOR`, `LGPD_ENCARREGADO`, `LGPD_CONTATO`, `LGPD_RETENCAO` | bloco `lgpd` |
| `INATIVIDADE_MIN` | `inatividadeMin` |
| `SESSAO` | `sessao` |
