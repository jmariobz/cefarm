# Implantação do CEFarM

Guia para colocar o CEFarM no ar em um município. Leva cerca de uma hora e não exige programação.

## 1. Criar o projeto no Firebase

1. Acesse o [console do Firebase](https://console.firebase.google.com) com a conta Google do órgão (evite conta pessoal) e crie um projeto.
2. **Realtime Database › Criar banco de dados**. Escolha o local e comece em **modo bloqueado**.
3. **Authentication › Método de login › E-mail/senha › Ativar**.
4. Em **Authentication › Configurações › Política de senha**, exija no mínimo 10 caracteres.
5. Em **Configurações do projeto › Geral › Seus apps**, adicione um app **Web** e copie o bloco `firebaseConfig`. Ele vai para o `config.json`.

> A localização do banco importa para a LGPD: dados guardados fora do Brasil são transferência internacional (art. 33). Registre a escolha no aviso de privacidade.

## 2. Publicar as regras do banco

Em **Realtime Database › Regras**, apague o conteúdo, cole o de `database.rules.json` e clique em **Publicar**.

Ou, pela linha de comando, na pasta do projeto: `npx firebase-tools deploy --only database --project SEU-PROJETO`.

As regras garantem que:

- sem login, nada é lido nem gravado;
- cada unidade só lê e grava as próprias movimentações e o próprio estoque;
- o estoque de todas as unidades pode ser consultado por qualquer usuário ativo (não tem dado pessoal);
- só o Administrador muda perfis, restaura backup e apaga cadastros;
- o registro de ações só aceita inclusão.

## 3. Configurar

Copie `config.exemplo.json` para `config.json` e preencha. Veja cada campo em [CONFIGURACAO.md](CONFIGURACAO.md).

O `config.json` está no `.gitignore` para não ir ao repositório público por engano.

## 4. Publicar o site

O sistema é um único `index.html` sem etapa de build. Qualquer hospedagem estática com HTTPS serve.

### Cloudflare Pages arrastando a pasta

Em **Workers e Pages › Criar › Pages › Enviar arquivos**, envie `index.html`, `config.json`, `_headers` e, se usar logos, a pasta com as imagens.

O envio pelo painel não executa a pasta `functions`, por isso a conexão fica no `config.json`.

### Cloudflare Pages com Git ou Wrangler

Assim a conexão com o Firebase fica nas variáveis de ambiente e não em arquivo:

1. Em **Configurações › Variáveis**, crie `FIREBASE_API_KEY`, `FIREBASE_AUTH_DOMAIN`, `FIREBASE_DATABASE_URL`, `FIREBASE_PROJECT_ID` e `FIREBASE_APP_ID`.
2. Tire o bloco `firebase` do `config.json` (o resto continua nele).
3. Publique a pasta com `functions/`: `npx wrangler pages deploy . --project-name SEU-PROJETO`.

O sistema lê os dois: `config.json` e `/api/config`. O que vier da função tem prioridade.

### GitHub Pages, Netlify ou servidor próprio

Funciona com o `config.json`. No GitHub Pages, o arquivo `_headers` é ignorado (os cabeçalhos de segurança não se aplicam) e o `config.json` precisa ser publicado, então use um repositório ou branch próprio da implantação.

## 5. Restringir a chave da API

A configuração web do Firebase chega a qualquer navegador que abre o site. Isso é normal e não dá acesso aos dados, mas restrinja a chave ao seu domínio:

1. No [Google Cloud Console](https://console.cloud.google.com), mesmo projeto, abra **APIs e serviços › Credenciais**.
2. Abra a chave **Browser key**.
3. Em **Restrições de aplicativo**, escolha **Sites** e adicione o endereço do sistema, por exemplo `https://farmacia.exemplo.gov.br/*`.

Opcional: ative o **App Check** no Firebase para barrar acessos que não vêm do seu site.

## 6. Criar o primeiro Administrador

1. Em **Authentication › Usuários › Adicionar usuário**, crie o seu login.
2. Copie o **UID** que aparece na lista.
3. Em **Realtime Database › Dados**, crie `usuarios/<UID>` com:
   - `perfil`: `master`
   - `ativo`: `true` (booleano)
   - `email`: o seu e-mail

Entre no sistema. A partir daí, os outros usuários são liberados pela tela **Menu › Usuários e acessos**.

## 7. Cadastrar a equipe

1. Crie um login para cada pessoa em **Authentication › Usuários**. Um login por pessoa: login compartilhado anula o registro de ações.
2. Peça para cada uma entrar uma vez. Ela verá "aguardando liberação".
3. Em **Usuários e acessos**, escolha a unidade de cada pedido e clique em **Liberar**.

## 8. Estoque inicial (opcional)

Para começar com uma lista de itens já cadastrada:

1. Copie `exemplos/estoque-inicial.exemplo.json`, troque as chaves pelos `id` das suas unidades e ajuste os itens.
2. Publique o arquivo junto com o site e aponte para ele em `config.json › estoqueInicial`.

Quando o Administrador entra, cada unidade **vazia** recebe a lista com quantidade zero. Unidades que já têm itens não são alteradas. Depois da carga, pode apagar o campo da configuração.

## 9. Antes de usar com dados reais

Veja a lista de verificação em [LGPD.md](LGPD.md).

## Atualizar para uma nova versão

1. Gere um backup cifrado pelo Painel.
2. Troque o `index.html` (e as regras, se tiverem mudado).
3. Mantenha o seu `config.json`.
