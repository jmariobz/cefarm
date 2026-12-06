# CEFarM e a LGPD

O CEFarM registra dados pessoais de saúde (quem recebeu qual medicamento), que a Lei 13.709/2018 trata como dados sensíveis. Este documento explica o que o software faz para proteger esses dados e o que continua sendo responsabilidade do órgão que o implanta.

> Este texto descreve recursos técnicos e não é parecer jurídico. As decisões sobre base legal, prazos e comunicação de incidentes cabem ao controlador e ao seu encarregado.

## Dados tratados

| Titular | Dados | Onde ficam |
|---|---|---|
| Quem recebe medicamento (paciente ou funcionário) | nome, CPF ou CNS, telefone ou observação, medicamentos, quantidades, datas | `movimentos/<unidade>`, `pessoas_global` |
| Quem usa o sistema | e-mail, perfil, preferências de tela, registro de ações | Firebase Authentication, `usuarios`, `auditoria` |

## O que o sistema faz

**Segurança (art. 46)**

- Login individual, com sessão que termina ao fechar a aba e após um tempo sem uso.
- Regras do banco com menor privilégio. Cada unidade só lê as próprias dispensações. Sem login, nada é acessível. Esconder um botão na tela é só conforto: quem protege os dados é o servidor.
- Backup cifrado com AES-256-GCM e senha. Sem a senha, o arquivo é ilegível.
- Política de segurança de conteúdo (CSP) e verificação de integridade do Chart.js.
- Nenhum dado gravado no navegador (`localStorage` não é usado).

**Necessidade e minimização (art. 6º, III)**

- CPF/CNS mascarado nas telas. Ao registrar uma dispensação, o documento já cadastrado não é exibido por inteiro.
- Planilha CSV sem documento, a não ser que se marque a opção.
- Sem fontes ou serviços de terceiros que recebam o endereço IP de quem usa (as fontes são as do próprio aparelho).

**Prestação de contas (arts. 6º, X, e 37)**

Fica registrado quem fez, quando e o quê, para: login e saída, sessão expirada, documento visualizado, correção e unificação de cadastro, edição de movimentação, exclusão de item, planilha exportada, impressão, backup gerado e restaurado, carga do estoque inicial e liberação, mudança, desativação e recusa de acesso.

O registro só aceita inclusão: ninguém edita nem apaga pelo sistema, nem o Administrador. O Administrador consulta as 200 ações mais recentes em **Usuários e acessos**. O histórico completo fica em `auditoria` no banco.

**Transparência (arts. 9º e 23)**

Aviso de privacidade acessível na tela de login e no menu, com controlador, encarregado, finalidade, base legal, compartilhamento, local de armazenamento, prazo e direitos do titular. O conteúdo vem do bloco `lgpd` da configuração.

**Documentos impressos**

Saem com aviso de dados sensíveis, nome de quem emitiu e data.

## O que o órgão precisa fazer

- [ ] Designar o encarregado (art. 41) e preencher o bloco `lgpd` da configuração.
- [ ] Confirmar a base legal. O aviso padrão cita execução de políticas públicas (art. 7º, III, e art. 11, II, "b") e tutela da saúde (art. 11, II, "f").
- [ ] Definir o prazo de guarda. O sistema não apaga registros sozinho.
- [ ] Escolher o local do banco no Firebase e registrar a transferência internacional, se for o caso (art. 33).
- [ ] Elaborar o Relatório de Impacto à Proteção de Dados (art. 38), recomendado para dados de saúde.
- [ ] Colher termo de confidencialidade de quem usa o sistema e orientar a equipe.
- [ ] Criar um login por pessoa e desativar o acesso de quem sai da equipe no mesmo dia.
- [ ] Restringir a chave da API ao domínio do sistema.
- [ ] Gerar backup cifrado com regularidade e guardar a senha em local seguro.
- [ ] Ter um procedimento para incidentes. Se houver incidente com risco ou dano relevante, a comunicação à ANPD e aos titulares é obrigatória (art. 48).

## Atendimento ao titular (art. 18)

| Pedido | Como atender |
|---|---|
| Confirmação e acesso | **Pessoas** mostra o histórico completo da pessoa. Imprima ou exporte pelo período. |
| Correção | **Pessoas › Corrigir nome ou cadastro**. A correção fica registrada. |
| Informação sobre compartilhamento | O sistema não compartilha dados com terceiros além do provedor de infraestrutura (Google Firebase). |
| Eliminação | Os registros de dispensação costumam ter guarda obrigatória. A decisão é do controlador. Se for o caso, o Administrador apaga pelo console do Firebase. |
