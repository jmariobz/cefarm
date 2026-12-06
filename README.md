# CEFarM

**Controle de Estoque de Farmácias Municipais**

Sistema web para controlar o estoque e a dispensação de medicamentos nas farmácias da rede pública de saúde. Funciona no navegador do computador, do tablet e do celular, sem instalar nada, e roda no plano gratuito do Firebase e do Cloudflare Pages.

É **white label**: nome, logotipos, cor e unidades (farmácias, UBS, CAPS, UPA...) ficam em um arquivo de configuração. O mesmo código serve para qualquer município.

![Painel geral](docs/img/painel.png)

## O que o sistema faz

- **Estoque por unidade** com mínimo, validade, lote e localização, e alerta de itens críticos.
- **Entradas e saídas** com vários itens por lançamento e baixa feita por transação (dois tablets ao mesmo tempo não se atropelam).
- **Pessoas atendidas**: histórico de cada paciente ou funcionário, com correção de nome que atualiza todos os lançamentos de uma vez.
- **Aviso de dispensação repetida** em intervalo curto.
- **Painel** com gráficos, estoque crítico e ranking dos mais dispensados.
- **Relatórios** por período, planilha CSV e relação de medicamentos disponíveis para impressão (transparência ativa, Lei 12.527/2011).
- **Backup cifrado** e restauração.
- **Tema claro e escuro** e **modo leve** para aparelhos simples.

| Ficha da pessoa com documento mascarado | Usuários e acessos | Celular |
|---|---|---|
| ![Ficha da pessoa](docs/img/pessoa.png) | ![Usuários e acessos](docs/img/usuarios.png) | ![Celular](docs/img/celular.png) |

## Segurança e LGPD

| Medida | Como funciona |
|---|---|
| Login individual | E-mail e senha de cada pessoa (Firebase Authentication). Nada de senha compartilhada. |
| Menor privilégio | Cada unidade lê e grava só as próprias movimentações. O Administrador vê tudo. Quem garante isso são as regras do banco, não a tela. |
| Liberação de acesso | Novo login fica "aguardando liberação" até o Administrador escolher a unidade. Desativar corta o acesso na hora. |
| Registro de ações (art. 37) | Login, visualização de documento, correções, exportações, impressões, backups e mudanças de acesso. Só aceita inclusão. |
| Documento mascarado | CPF aparece como `***.456.789-**`. Revelar o número fica registrado. |
| Minimização | Planilha sai sem CPF/CNS, a não ser que se marque a opção. |
| Backup cifrado | AES-256-GCM com senha (PBKDF2-SHA256, 310 mil iterações), feito no próprio navegador. |
| Nada no aparelho | Não usa `localStorage`. Preferências ficam no banco. A sessão termina ao fechar a aba ou após 15 min sem uso. |
| Aviso de privacidade | Controlador, encarregado, finalidade, base legal e direitos do titular, a partir da configuração. |
| Sem credenciais no código | A conexão vem de `config.json` ou de variáveis de ambiente. Política de segurança de conteúdo (CSP) e verificação de integridade nos scripts externos. |

Detalhes em [docs/LGPD.md](docs/LGPD.md).

## Começo rápido

1. Crie um projeto no [Firebase](https://console.firebase.google.com) com **Realtime Database** e **Authentication › E-mail/senha**.
2. Publique as regras de `database.rules.json` no banco.
3. Copie `config.exemplo.json` para `config.json` e preencha a conexão, a marca e as unidades.
4. Publique a pasta em qualquer hospedagem estática (Cloudflare Pages, GitHub Pages, Netlify, servidor da prefeitura).
5. Crie seu login no Firebase e cadastre-se como Administrador em `usuarios/<seu UID>`.

O passo a passo completo está em [docs/IMPLANTACAO.md](docs/IMPLANTACAO.md). Todas as opções estão em [docs/CONFIGURACAO.md](docs/CONFIGURACAO.md).

## Configuração em um exemplo

```json
{
  "marca": {
    "nome": "Farmácia Municipal",
    "orgao": "Secretaria Municipal de Saúde de Exemplo (UF)",
    "logos": ["logos/prefeitura.png"],
    "corPrimaria": "#0a7d28"
  },
  "unidades": [
    { "id": "central", "nome": "Farmácia Central", "curto": "Central", "icone": "pill",  "cor": "green" },
    { "id": "caps",    "nome": "Farmácia do CAPS", "curto": "CAPS",    "icone": "brain", "cor": "purple" }
  ]
}
```

Incluir uma unidade é só acrescentar uma linha. As regras do banco não precisam mudar.

## Estrutura

```
index.html                  o sistema inteiro (HTML, CSS e JavaScript, sem etapa de build)
config.exemplo.json         modelo da configuração
database.rules.json         regras de segurança do Realtime Database
functions/api/config.js     função opcional do Cloudflare Pages (conexão via variáveis de ambiente)
_headers                    cabeçalhos de segurança (Cloudflare Pages e Netlify)
exemplos/                   lista inicial de medicamentos (opcional)
tests/                      testes das regras e de ponta a ponta nos emuladores do Firebase
docs/                       implantação, configuração e LGPD
```

## Testes

Precisam de Node 18+, Java 11+ e Python 3.

```bash
npm install
pip install playwright && python3 -m playwright install chromium
npm run test:regras   # regras do banco, perfil por perfil
npm run test:e2e      # o sistema inteiro num navegador de verdade
```

Os testes rodam nos emuladores oficiais do Firebase, sem tocar em nenhum projeto real.

## Contribuir

Veja [CONTRIBUTING.md](CONTRIBUTING.md). Falhas de segurança devem ser relatadas como descrito em [SECURITY.md](SECURITY.md), nunca em issue pública.

## Origem

O CEFarM foi criado por José Mário Bezerra de Menezes Neto para as farmácias da Secretaria Municipal de Saúde de Passagem Franca (MA) e aberto para que outros municípios possam usar e melhorar.

## Licença

[MIT](LICENSE). Use, adapte e redistribua livremente, mantendo o aviso de copyright.

O uso do sistema não transfere a responsabilidade pelo tratamento de dados: cada órgão que o implanta é o controlador dos dados que registra e responde pelo cumprimento da LGPD.
