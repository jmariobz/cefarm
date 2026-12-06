"""Teste de ponta a ponta: abre o sistema num navegador de verdade contra os
emuladores do Firebase (login e banco) com as regras de database.rules.json.

Uso (na raiz do repositório):
    npm install
    pip install playwright && python3 -m playwright install chromium
    npm run test:e2e

O Chart.js é baixado do cdnjs na primeira execução (e conferido pelo hash de
integridade do index.html). Para usar um arquivo local: CHART_JS=/caminho/chart.umd.min.js
Para salvar capturas de tela em tests/capturas: SHOTS=1
"""
import json, os, re, sys, threading, time, urllib.request, functools, http.server, socketserver, traceback, tempfile, shutil
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = tempfile.mkdtemp(prefix="cefarm-e2e-")
CAPTURAS = os.path.join(REPO, "tests", "capturas")
NS = "demo-cefarm-default-rtdb"
DB = "http://127.0.0.1:9000"
AUTH = "http://127.0.0.1:9099"
FB = os.path.join(REPO, "node_modules", "firebase")
FB_VER = json.load(open(os.path.join(FB, "package.json")))["version"]
SENHA = "Senha#Forte2026"
PORTA = int(os.environ.get("PORTA_E2E", "8123"))

def chart_js():
    if os.environ.get("CHART_JS"): return os.environ["CHART_JS"]
    cache = os.path.join(REPO, "tests", ".cache", "chart.umd.min.js")
    if not os.path.exists(cache):
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        url = re.search(r'src="(https://cdnjs[^"]+chart[^"]+)"', open(os.path.join(REPO, "index.html"), encoding="utf-8").read()).group(1)
        urllib.request.urlretrieve(url, cache)
    return cache
CHART = chart_js()

# ── Site de teste: o mesmo index.html, apontando para os emuladores ──
html = open(os.path.join(REPO, "index.html"), encoding="utf-8").read()
html = re.sub(r"firebasejs/[0-9.]+/", f"firebasejs/{FB_VER}/", html)
html = html.replace("connect-src 'self'", f"connect-src 'self' {DB} ws://127.0.0.1:9000 {AUTH}")
open(f"{SITE}/index.html", "w", encoding="utf-8").write(html)
# logo de teste (PNG 1x1)
open(f"{SITE}/logo-teste.png", "wb").write(bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d4944415478da63f8cfc0f01f0005000201a4e6a5d20000000049454e44ae426082"))
json.dump({"ubs_norte": [{"nome": "Paracetamol 500mg", "categoria": "Analgésico"}, {"nome": "Amoxicilina 500mg"}]},
          open(f"{SITE}/inicial-teste.json", "w", encoding="utf-8"), ensure_ascii=False)
UNIDADES = [
    {"id": "central", "nome": "Farmácia Central", "curto": "Central", "icone": "pill", "cor": "green", "emoji": "💊"},
    {"id": "upa", "nome": "Farmácia da UPA", "curto": "UPA", "icone": "hospital", "cor": "blue"},
    {"id": "caps", "nome": "CAPS", "icone": "brain", "cor": "#7b3fe4"},
    {"id": "ubs_norte", "nome": "UBS Norte", "curto": "UBS Norte", "icone": "heart", "cor": "teal"}]
json.dump({"firebase": {"apiKey": "demo-key", "authDomain": "demo-cefarm.firebaseapp.com",
            "databaseURL": f"https://{NS}.firebaseio.com", "projectId": "demo-cefarm", "appId": "1:1:web:1"},
           "emuladores": {"database": "127.0.0.1:9000", "auth": AUTH},
           "marca": {"nome": "Farmácia Municipal", "subtitulo": "Controle de Medicamentos", "orgao": "Secretaria Municipal de Saúde de Cidade Exemplo",
                     "cnpj": "00.000.000/0001-00", "email": "saude@exemplo.gov.br", "logos": ["logo-teste.png"], "corPrimaria": "#0a7d28"},
           "unidades": UNIDADES,
           "estoqueInicial": "inicial-teste.json",
           "lgpd": {"controlador": "Prefeitura de Cidade Exemplo", "encarregado": "Maria Encarregada", "contato": "dpo@exemplo.gov.br"},
           "inatividadeMin": 15}, open(f"{SITE}/config.json", "w"))

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(("127.0.0.1", PORTA), functools.partial(Q, directory=SITE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{PORTA}/"

def req(method, url, body=None, owner=True):
    h = {"Content-Type": "application/json"}
    if owner: h["Authorization"] = "Bearer owner"
    r = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, headers=h, method=method)
    return json.loads(urllib.request.urlopen(r).read() or "null")
def dbget(path): return req("GET", f"{DB}/{path}.json?ns={NS}")
def conta(email):
    return req("POST", f"{AUTH}/identitytoolkit.googleapis.com/v1/accounts:signUp?key=demo-key",
               {"email": email, "password": SENHA, "returnSecureToken": True}, owner=False)["localId"]

U = {k: conta(f"{k}@exemplo.gov.br") for k in ["admin", "central", "upa", "pendente", "desativado"]}
agora = int(time.time() * 1000)
def quando(ms):   # mesmo formato que o sistema grava: "24/08/2026, 09:04:02"
    return time.strftime("%d/%m/%Y, %H:%M:%S", time.localtime(ms / 1000))
seed = {
  "usuarios": {
    U["admin"]: {"perfil": "master", "ativo": True, "email": "admin@exemplo.gov.br"},
    U["central"]: {"perfil": "central", "ativo": True, "email": "central@exemplo.gov.br"},
    U["upa"]: {"perfil": "upa", "ativo": True, "email": "upa@exemplo.gov.br"},
    U["desativado"]: {"perfil": "central", "ativo": False, "email": "desativado@exemplo.gov.br"}},
  "estoques": {
    "central": {"m1": {"id": "m1", "nome": "Dipirona 500mg", "quantidade": 100, "minimo": 10, "unidade": "comp"}},
    "upa": {"h1": {"id": "h1", "nome": "Soro 500ml", "quantidade": 40, "minimo": 5}},
    "caps": {"c1": {"id": "c1", "nome": "Sertralina 50mg", "quantidade": 50, "minimo": 5}}},
  "movimentos": {
    "central": {"k1": {"tipo": "saida", "medicamento": "Dipirona 500mg", "quantidade": 2, "destinatario": "Maria Souza",
                      "tipoDestinatario": "paciente", "data": quando(agora - 86400000), "ts": agora - 86400000, "por": "x"},
                # nome com ponto: a restauração do backup não pode falhar por causa dele
                "k3": {"tipo": "saida", "medicamento": "Dipirona 500mg", "quantidade": 1, "destinatario": "Ana S. Costa",
                       "tipoDestinatario": "paciente", "data": quando(agora - 7200000), "ts": agora - 7200000, "por": "x"}},
    "upa": {"k2": {"tipo": "saida", "medicamento": "Soro 500ml", "quantidade": 1, "destinatario": "Joao Lima",
                    "tipoDestinatario": "paciente", "data": quando(agora - 3600000), "ts": agora - 3600000, "por": "x"}}},
  "pessoas_global": {"maria souza": {"nomeNormalizado": "Maria Souza", "documento": "123.456.789-09", "telefone": "99 9999-0000"}}
}
req("PUT", f"{DB}/.json?ns={NS}", seed)

R = []
def ok(nome, cond, extra=""):
    R.append((nome, bool(cond), extra)); print(("  OK  " if cond else "  FALHA ") + nome + (f"  [{extra}]" if extra and not cond else ""))

def servir(c):
    def h(route):
        route.fulfill(path=c, content_type="application/javascript", headers={"Access-Control-Allow-Origin": "*"})
    return h

def rotas(ctx):
    for nome in ["app", "auth", "database"]:
        caminho = f"{FB}/firebase-{nome}.js"
        ctx.route(f"https://www.gstatic.com/firebasejs/{FB_VER}/firebase-{nome}.js", servir(caminho))
    ctx.route("https://cdnjs.cloudflare.com/**", servir(CHART))

problemas = []
def nova(browser, nome):
    ctx = browser.new_context(accept_downloads=True, viewport={"width": 1280, "height": 860})
    rotas(ctx)
    pg = ctx.new_page()
    pg.on("dialog", lambda d: d.accept())
    pg.on("pageerror", lambda e: problemas.append(f"{nome} erro JS: {e}"))
    pg.on("console", lambda m: problemas.append(f"{nome} CSP: {m.text}") if "Content Security Policy" in m.text or "integrity" in m.text.lower() else None)
    pg.goto(URL)
    return pg

def shot(pg, nome, w=None):
    if not os.environ.get("SHOTS"): return
    if w: pg.set_viewport_size({"width": w, "height": 860 if w > 600 else 780})
    pg.evaluate("() => { const t = document.getElementById('toast'); if (t) t.className = 'toast'; }")
    time.sleep(0.6); os.makedirs(CAPTURAS, exist_ok=True); pg.screenshot(path=f"{CAPTURAS}/{nome}.png")
    if w: pg.set_viewport_size({"width": 1280, "height": 860})

def entrar(pg, quem, senha=SENHA):
    pg.wait_for_selector("#login-tela.show #login-email", timeout=15000)
    pg.fill("#login-email", f"{quem}@exemplo.gov.br"); pg.fill("#login-senha", senha)
    pg.click("#login-btn")

def app_aberto(pg, t=15000):
    pg.wait_for_function("() => (document.getElementById('app').style.display==='flex')", timeout=t)

with sync_playwright() as p:
    br = p.chromium.launch()
    try:
        print("── Anônimo e login inválido")
        a = nova(br, "central")
        a.wait_for_selector("#login-tela.show", timeout=15000)
        ok("login aparece sem sessão", a.is_visible("#login-form"))
        shot(a, "01-login-celular", 390); shot(a, "02-login-desktop")
        entrar(a, "central", "errada123")
        a.wait_for_function("() => (document.getElementById('login-erro').textContent.length>0)", timeout=10000)
        ok("senha errada mostra erro", "incorretos" in a.inner_text("#login-erro"), a.inner_text("#login-erro"))

        print("── Unidade Farmácia Central")
        entrar(a, "central"); app_aberto(a)
        a.wait_for_function("() => (_dadosCarregados())", timeout=10000)
        ok("Painel escondido para unidade", not a.is_visible(".nav-btn.painel"))
        navs = a.evaluate("[...document.querySelectorAll('.nav-unidade')].map(b=>b.textContent.trim()).join('|')")
        ok("marca vem da configuração", a.title() == "Farmácia Municipal" and "Farmácia Municipal" in a.inner_text(".sidebar-logo"))
        ok("quatro unidades na navegação", navs == "Central|UPA|CAPS|UBS Norte", navs)
        ok("cor principal da configuração", a.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--acc').trim()") == "#0a7d28")
        ok("só ouve movimentações da própria unidade", a.evaluate("JSON.stringify(Object.keys(_carregado.movimentos))") == '["central"]')
        ok("não recebeu movimentações da UPA", a.evaluate("estado.movimentos.upa.length") == 0)
        a.evaluate("navegar('upa')")
        ok("UPA sem botão Movimentações", "Movimentações" not in a.inner_text("#tela-estoque .topbar-acoes"))
        ok("estoque da UPA visível (consulta)", "Soro" in a.inner_text("#main"))
        a.evaluate("setAba('movs')"); ok("aba movs da UPA bloqueada", a.evaluate("estado.aba") == "estoque")
        a.evaluate("navegar('painel')"); ok("Painel redireciona", a.evaluate("estado.farm") == "central")
        neg = a.evaluate("window._get(window._ref(window._db,'movimentos/upa')).then(()=> 'leu').catch(e=>String(e.message||e))")
        ok("banco recusa leitura de movimentos da UPA", "leu" not in neg and "ermission" in neg, neg)
        neg = a.evaluate("window._get(window._ref(window._db,'auditoria')).then(()=> 'leu').catch(e=>String(e.message||e))")
        ok("banco recusa leitura da auditoria", "leu" not in neg, neg)

        a.evaluate("navegar('pacientes'); _pacienteSelecionado='paciente|maria souza'; renderizar()")
        a.wait_for_selector("#ficha-doc")
        t = a.inner_text("#ficha-doc")
        ok("documento mascarado na ficha", "***.456.789-**" in t and "123.456" not in t, t)
        shot(a, "03-ficha-mascarada")
        a.click("#ficha-doc .link-btn")
        ok("Mostrar revela o documento", "123.456.789-09" in a.inner_text("#ficha-doc"))

        a.evaluate("navegar('central')")
        a.evaluate("abrirMov()"); a.wait_for_selector("#mov-destinatario", state="visible")
        a.fill("#mov-destinatario", "Maria Souza"); a.evaluate("_verificarDocumento('Maria Souza')")
        ok("doc não é preenchido na dispensação", a.input_value("#mov-doc") == "" and "***.456" in a.get_attribute("#mov-doc", "placeholder"))
        a.fill("#mov-destinatario", "Pedro Alves"); a.fill("#mov-doc", "")
        a.evaluate("_selecionarMed('m1')"); a.fill("#mov-med-qtd", "3"); a.evaluate("_addItemMov()")
        a.evaluate("confirmarMov()")
        a.wait_for_function("() => (estado.movimentos.central.length===3)", timeout=10000)
        movs = dbget("movimentos/central")
        novo = [m for k, m in movs.items() if k not in ("k1", "k3")][0]
        ok("movimentação grava e-mail e uid", novo.get("por") == "central@exemplo.gov.br" and novo.get("porUid") == U["central"], novo)
        ok("estoque baixou por transação", dbget("estoques/central/m1/quantidade") == 97)

        a.evaluate("navegar('pacientes'); _pacienteSelecionado='paciente|maria souza'; renderizar(); abrirEditarPessoa()")
        ok("edição abre com doc vazio e mascarado", a.input_value("#pessoa-doc") == "" and "***.456" in a.get_attribute("#pessoa-doc", "placeholder"))
        a.fill("#pessoa-nome", "Maria Souza Lima"); a.evaluate("confirmarPessoa()")
        a.wait_for_function("() => (!document.getElementById('modal-pessoa') || document.getElementById('modal-pessoa').style.display==='none')", timeout=10000)
        time.sleep(0.5)
        ok("renomear atualiza a dispensação", dbget("movimentos/central/k1/destinatario") == "Maria Souza Lima")
        pg_ = dbget("pessoas_global")
        ok("documento mantido na ficha nova", (pg_.get("maria souza lima") or {}).get("documento") == "123.456.789-09", pg_)

        a.evaluate("navegar('consulta')"); a.wait_for_selector("#cons-farm")
        ok("Relatórios só lista a própria unidade", a.evaluate("[...document.querySelectorAll('#cons-farm option')].map(o=>o.value).join()") == "central")
        with a.expect_download() as d: a.evaluate("_exportarCSV()")
        csv1 = open(d.value.path(), encoding="utf-8-sig").read()
        ok("planilha sem documento por padrão", "Documento" not in csv1 and "Pedro Alves" in csv1, csv1[:200])
        a.check("#cons-doc")
        with a.expect_download() as d: a.evaluate("_exportarCSV()")
        csv2 = open(d.value.path(), encoding="utf-8-sig").read()
        shot(a, "04-relatorios-farmacia")
        ok("planilha com documento só quando marcado", "Documento" in csv2 and "123.456.789-09" in csv2)

        a.evaluate("alternarTema()"); time.sleep(0.8)
        ok("tema salvo no cadastro do usuário", dbget(f"usuarios/{U['central']}/preferencias/tema") in ("claro", "escuro"))
        ok("nada no localStorage", a.evaluate("localStorage.length") == 0, a.evaluate("Object.keys(localStorage)"))
        print("     sessionStorage:", a.evaluate("Object.keys(sessionStorage).map(k=>k.slice(0,40))"))

        print("── Pendente e desativado")
        c = nova(br, "pendente"); entrar(c, "pendente")
        c.wait_for_selector("#login-pendente", state="visible", timeout=10000); time.sleep(0.8)
        ok("novo login cai em aguardando liberação", True); shot(c, "05-aguardando", 390)
        ok("pedido de acesso registrado", (dbget(f"solicitacoes/{U['pendente']}") or {}).get("email") == "pendente@exemplo.gov.br")
        dz = nova(br, "desativado"); entrar(dz, "desativado")
        dz.wait_for_selector("#login-pendente", state="visible", timeout=10000)
        ok("desativado não entra", "desativado" in dz.inner_text("#login-pendente-txt"))
        ok("desativado não cria pedido", dbget(f"solicitacoes/{U['desativado']}") is None)

        print("── Administrador")
        m = nova(br, "admin"); entrar(m, "admin"); app_aberto(m)
        m.wait_for_function("() => (_dadosCarregados())", timeout=10000)
        ok("Admin vê o Painel", m.is_visible(".nav-btn.painel") and m.evaluate("estado.farm") == "painel")
        m.wait_for_function("() => (Object.keys(estado.estoques.ubs_norte||{}).length===2)", timeout=15000)
        ok("lista inicial preenche só a unidade vazia", len(dbget("estoques/ubs_norte") or {}) == 2 and len(dbget("estoques/central")) == 1)
        with m.expect_popup() as pop: m.evaluate("gerarPDF()")
        rel = pop.value; rel.wait_for_load_state()
        tx = rel.content()
        ok("relatório usa a marca configurada", "Secretaria Municipal de Saúde de Cidade Exemplo" in tx and "logo-teste.png" in tx and "00.000.000/0001-00" in tx)
        ok("relatório traz as quatro unidades", all(n in tx for n in ["Farmácia Central", "Farmácia da UPA", "CAPS", "UBS Norte"]))
        rel.close()
        ok("Admin ouve as quatro unidades", m.evaluate("Object.keys(_carregado.movimentos).length") == 4)
        m.evaluate("navegar('usuarios')")
        m.wait_for_selector(f"#perfil-{U['pendente']}", timeout=10000)
        m.wait_for_function("() => (_adm.log !== null)", timeout=10000); shot(m, "06-usuarios"); shot(m, "07-usuarios-celular", 390)
        m.select_option(f"#perfil-{U['pendente']}", "ubs_norte")
        m.evaluate(f"_liberarAcesso('{U['pendente']}')")
        c.wait_for_function("() => (document.getElementById('app').style.display==='flex')", timeout=15000)
        ok("liberação vale na hora para quem esperava", c.evaluate("usuarioAtual") == "ubs_norte" and dbget(f"solicitacoes/{U['pendente']}") is None)
        m.wait_for_function("() => (_adm.log && _adm.log.length>0)", timeout=10000)
        ok("registro de ações aparece para o Admin", "documento-visualizado" in m.inner_text("#adm-log"))

        m.evaluate(f"_alternarAtivo('{U['central']}')")
        a.wait_for_selector("#login-tela.show", timeout=15000)
        shot(a, "08-login-aviso", 390)
        ok("desativar derruba a sessão aberta", "alterado" in a.inner_text("#login-erro"), a.inner_text("#login-erro"))
        ok("memória limpa após derrubar", a.evaluate("Object.values(estado.movimentos).reduce((n,l)=>n+l.length,0)") == 0)

        print("── Backup cifrado e restauração")
        m.evaluate("navegar('painel')"); m.evaluate("gerarBackup()")
        shot(m, "09-backup")
        m.fill("#backup-senha", "curta"); m.fill("#backup-senha2", "curta"); m.evaluate("_confirmarBackup()")
        ok("senha curta recusada", "10 caracteres" in m.inner_text("#backup-erro"))
        m.fill("#backup-senha", "backup-seguro-2026"); m.fill("#backup-senha2", "backup-seguro-2026")
        with m.expect_download() as d: m.evaluate("_confirmarBackup()")
        bk = open(d.value.path(), encoding="utf-8").read(); bkj = json.loads(bk)
        ok("backup sai cifrado", bkj.get("formato") == "cefarm-backup" and "Maria" not in bk and "123.456" not in bk and "Dipirona" not in bk)
        time.sleep(0.8)
        ok("data do backup no banco", (dbget("sistema/backup") or {}).get("dia") == time.strftime("%Y-%m-%d"))
        req("PUT", f"{DB}/estoques/central/m1/quantidade.json?ns={NS}", 5)
        m.evaluate("abrirRestaurar()"); m.set_input_files("#restaurar-arquivo", d.value.path())
        m.wait_for_selector("#restaurar-confirmacao", state="visible")
        m.fill("#restaurar-senha", "senha-errada-123"); m.fill("#restaurar-palavra", "RESTAURAR")
        m.evaluate("_executarRestauracao()"); time.sleep(3)
        ok("senha errada não restaura", dbget("estoques/central/m1/quantidade") == 5)
        m.fill("#restaurar-senha", "backup-seguro-2026")
        with m.expect_download() as d2: m.evaluate("_executarRestauracao()")
        m.wait_for_function("() => (document.getElementById('modal-restaurar').style.display==='none')", timeout=20000)
        ok("restauração com a senha certa", dbget("estoques/central/m1/quantidade") == 97)
        ok("cópia de segurança antes de restaurar também cifrada", "antes-de-restaurar" in d2.value.suggested_filename
           and json.loads(open(d2.value.path()).read()).get("formato") == "cefarm-backup")

        print("── Privacidade, inatividade e saída")
        m.evaluate("abrirPrivacidade()")
        shot(m, "10-privacidade", 390)
        ok("aviso de privacidade usa a configuração", "Prefeitura de Cidade Exemplo" in m.inner_text("#priv-conteudo") and "art. 18" in m.inner_text("#priv-conteudo"))
        m.evaluate("fecharModal('modal-privacidade')")
        m.evaluate("_alternarMenu(document.querySelector('.menu-btn'))"); shot(m, "11-menu"); m.evaluate("_fecharMenu()")
        m.evaluate("_ultimaAtividade = Date.now() - 16*60000")
        m.wait_for_selector("#login-tela.show", timeout=25000)
        ok("sessão expira por inatividade", "inatividade" in m.inner_text("#login-erro"))
        c.evaluate("sair()"); c.wait_for_selector("#login-tela.show", timeout=10000)
        ok("sair volta ao login", True)
        c.reload(); c.wait_for_selector("#login-tela.show", timeout=15000)
        ok("após sair, recarregar não reabre sessão", not c.evaluate("window._appIniciado"))

        time.sleep(1)
        acoes = sorted({v["acao"] for v in (dbget("auditoria") or {}).values()})
        print("     ações registradas:", acoes)
        for ac in ["login", "logout", "documento-visualizado", "cadastro-corrigido", "planilha-exportada", "acesso-liberado",
                   "acesso-desativado", "backup-gerado", "backup-restaurado", "sessao-expirada"]:
            ok(f"auditoria: {ac}", ac in acoes)
    except Exception as e:
        traceback.print_exc(); R.append(("execução", False, str(e)))
    finally:
        br.close()

print("── Problemas de página:", problemas or "nenhum")
falhas = [r for r in R if not r[1]]
print(f"\n{len(R)-len(falhas)} verificações corretas, {len(falhas)} com problema")
srv.shutdown(); shutil.rmtree(SITE, ignore_errors=True)
sys.exit(1 if falhas or problemas else 0)
