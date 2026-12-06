import { initializeTestEnvironment, assertFails, assertSucceeds } from "@firebase/rules-unit-testing";
import { ref, get, set, update, push, serverTimestamp } from "firebase/database";
import fs from "fs";

const env = await initializeTestEnvironment({
  projectId: "demo-cefarm",
  database: { host: "127.0.0.1", port: 9000, rules: fs.readFileSync(new URL("../database.rules.json", import.meta.url), "utf8") }
});
await env.withSecurityRulesDisabled(async ctx => {
  await set(ref(ctx.database(), "/"), {
    usuarios: {
      adm:  { perfil: "master", ativo: true, email: "adm@exemplo.gov.br" },
      bas:  { perfil: "basica", ativo: true, email: "bas@exemplo.gov.br" },
      caps: { perfil: "caps", ativo: true, email: "caps@exemplo.gov.br" },
      ina:  { perfil: "basica", ativo: false, email: "ina@exemplo.gov.br" }
    },
    estoques: {
      basica: { i1: { id: "i1", nome: "Dipirona", quantidade: 10, minimo: 5 } },
      caps:   { c1: { id: "c1", nome: "Sertralina", quantidade: 20, minimo: 5 } }
    },
    movimentos: {
      basica: { m1: { tipo: "saida", medicamento: "Dipirona", quantidade: 1, destinatario: "Ana", porUid: "bas", ts: 1 } },
      caps:   { m2: { tipo: "saida", medicamento: "Sertralina", quantidade: 1, destinatario: "Ana", porUid: "caps", ts: 1 } }
    },
    pessoas_global: { ana: { documento: "123", nomeNormalizado: "Ana" } },
    auditoria: { a1: { uid: "adm", acao: "login", ts: 1 } },
    sistema: { backup: { dia: "2026-12-01" } }
  });
});
const db = (uid, email) => uid ? env.authenticatedContext(uid, { email }).database() : env.unauthenticatedContext().database();
const anon = db(null), novo = db("novo", "novo@exemplo.gov.br"), ina = db("ina", "ina@exemplo.gov.br");
const bas = db("bas", "bas@exemplo.gov.br"), caps = db("caps", "caps@exemplo.gov.br"), adm = db("adm", "adm@exemplo.gov.br");

let ok = 0, falhas = [];
async function t(nome, esperado, fn) {
  try { await (esperado ? assertSucceeds(fn()) : assertFails(fn())); ok++; }
  catch (e) { falhas.push(`${esperado ? "DEVIA PERMITIR" : "DEVIA NEGAR"}: ${nome} (${e.message.split("\n")[0].slice(0,120)})`); }
}
const P = true, N = false;
// Sem login
await t("anônimo lê estoque", N, () => get(ref(anon, "estoques")));
await t("anônimo lê movimentos", N, () => get(ref(anon, "movimentos/basica")));
await t("anônimo lê fichas", N, () => get(ref(anon, "pessoas_global")));
await t("anônimo grava", N, () => set(ref(anon, "estoques/basica/x"), { nome: "x", quantidade: 1, minimo: 1 }));
// Conta nova, sem liberação
await t("novo lê estoque", N, () => get(ref(novo, "estoques")));
await t("novo lê o próprio cadastro (vazio)", P, () => get(ref(novo, "usuarios/novo")));
await t("novo pede acesso", P, () => set(ref(novo, "solicitacoes/novo"), { email: "novo@exemplo.gov.br", ts: serverTimestamp() }));
await t("novo pede acesso de novo", N, () => set(ref(novo, "solicitacoes/novo"), { email: "novo@exemplo.gov.br", ts: serverTimestamp() }));
await t("novo pede acesso em nome de outro", N, () => set(ref(novo, "solicitacoes/xyz"), { email: "novo@exemplo.gov.br", ts: serverTimestamp() }));
await t("novo se dá perfil", N, () => set(ref(novo, "usuarios/novo"), { perfil: "master", ativo: true }));
await t("novo lê pedidos", N, () => get(ref(novo, "solicitacoes")));
// Desativado
await t("desativado lê estoque", N, () => get(ref(ina, "estoques")));
await t("desativado lê movimentos", N, () => get(ref(ina, "movimentos/basica")));
await t("desativado muda preferências", N, () => set(ref(ina, "usuarios/ina/preferencias/tema"), "escuro"));
// Farmácia Básica
await t("básica lê estoques de todas", P, () => get(ref(bas, "estoques")));
await t("básica grava item da básica", P, () => set(ref(bas, "estoques/basica/i2"), { id: "i2", nome: "Losartana", quantidade: 5, minimo: 1 }));
await t("básica grava item do CAPS", N, () => set(ref(bas, "estoques/caps/c9"), { nome: "X", quantidade: 5, minimo: 1 }));
await t("básica grava quantidade negativa", N, () => set(ref(bas, "estoques/basica/i1/quantidade"), -3));
await t("básica grava item sem nome", N, () => set(ref(bas, "estoques/basica/i3"), { quantidade: 5, minimo: 1 }));
await t("básica cria farmácia inventada", N, () => set(ref(bas, "estoques/xpto/i1"), { nome: "X", quantidade: 1, minimo: 1 }));
await t("básica sobrescreve todos os estoques", N, () => set(ref(bas, "estoques"), {}));
await t("básica lê movimentos da básica", P, () => get(ref(bas, "movimentos/basica")));
await t("básica lê movimentos do CAPS", N, () => get(ref(bas, "movimentos/caps")));
await t("básica lê todos os movimentos", N, () => get(ref(bas, "movimentos")));
await t("básica registra dispensação", P, () => push(ref(bas, "movimentos/basica"), { tipo: "saida", medicamento: "Dipirona", quantidade: 2, destinatario: "Bia", porUid: "bas", ts: 2 }));
await t("básica registra em nome de outro", N, () => push(ref(bas, "movimentos/basica"), { tipo: "saida", medicamento: "Dipirona", quantidade: 2, porUid: "adm", ts: 2 }));
await t("básica registra tipo inválido", N, () => push(ref(bas, "movimentos/basica"), { tipo: "roubo", medicamento: "Dipirona", quantidade: 2, porUid: "bas" }));
await t("básica edita quantidade de lançamento", P, () => update(ref(bas), { "movimentos/basica/m1/quantidade": 3 }));
await t("básica troca autor de lançamento", N, () => update(ref(bas), { "movimentos/basica/m1/porUid": "caps" }));
await t("básica registra no CAPS", N, () => push(ref(bas, "movimentos/caps"), { tipo: "saida", medicamento: "X", quantidade: 1, porUid: "bas" }));
await t("básica se promove a master", N, () => set(ref(bas, "usuarios/bas/perfil"), "master"));
await t("básica reativa outro usuário", N, () => set(ref(bas, "usuarios/ina/ativo"), true));
await t("básica muda o próprio tema", P, () => set(ref(bas, "usuarios/bas/preferencias/tema"), "escuro"));
await t("básica muda modo leve", P, () => set(ref(bas, "usuarios/bas/preferencias/leve"), true));
await t("básica grava campo estranho nas preferências", N, () => set(ref(bas, "usuarios/bas/preferencias/x"), "y"));
await t("básica lê lista de usuários", N, () => get(ref(bas, "usuarios")));
await t("básica lê o próprio cadastro", P, () => get(ref(bas, "usuarios/bas")));
await t("básica lê cadastro de outro", N, () => get(ref(bas, "usuarios/caps")));
await t("básica lê fichas", P, () => get(ref(bas, "pessoas_global")));
await t("básica completa documento", P, () => set(ref(bas, "pessoas_global/bia"), { documento: "456", nomeNormalizado: "Bia" }));
await t("básica apaga ficha", N, () => set(ref(bas, "pessoas_global/ana"), null));
await t("básica registra ação na auditoria", P, () => push(ref(bas, "auditoria"), { uid: "bas", email: "bas@exemplo.gov.br", perfil: "basica", acao: "login", ts: serverTimestamp() }));
await t("básica registra ação com data inventada", N, () => push(ref(bas, "auditoria"), { uid: "bas", acao: "login", ts: 123 }));
await t("básica registra ação em nome de outro", N, () => push(ref(bas, "auditoria"), { uid: "adm", acao: "login", ts: serverTimestamp() }));
await t("básica apaga registro de auditoria", N, () => set(ref(bas, "auditoria/a1"), null));
await t("básica lê auditoria", N, () => get(ref(bas, "auditoria")));
await t("básica lê sistema", P, () => get(ref(bas, "sistema")));
await t("básica grava sistema", N, () => set(ref(bas, "sistema/backup/dia"), "2026-12-03"));
await t("básica grava fora das áreas previstas", N, () => set(ref(bas, "qualquer"), 1));
// CAPS
await t("CAPS lê movimentos da básica", N, () => get(ref(caps, "movimentos/basica")));
await t("CAPS lê movimentos do CAPS", P, () => get(ref(caps, "movimentos/caps")));
// Administrador
await t("admin lê todos os movimentos", P, () => get(ref(adm, "movimentos")));
await t("admin lê usuários", P, () => get(ref(adm, "usuarios")));
await t("admin lê pedidos de acesso", P, () => get(ref(adm, "solicitacoes")));
await t("admin libera usuário", P, () => set(ref(adm, "usuarios/novo"), { perfil: "hospitalar", ativo: true, email: "novo@exemplo.gov.br" }));
await t("admin apaga pedido atendido", P, () => set(ref(adm, "solicitacoes/novo"), null));
await t("admin dá perfil inválido", N, () => set(ref(adm, "usuarios/novo/perfil"), "Dono Geral!"));
// Unidades configuráveis: qualquer id no formato aceito funciona, sem mudar as regras
await t("admin cria perfil de unidade nova", P, () => set(ref(adm, "usuarios/upa"), { perfil: "upa_centro", ativo: true, email: "upa@exemplo.gov.br" }));
const upa = db("upa", "upa@exemplo.gov.br");
await t("unidade nova grava o próprio estoque", P, () => set(ref(upa, "estoques/upa_centro/u1"), { id: "u1", nome: "Soro", quantidade: 3, minimo: 1 }));
await t("unidade nova registra dispensação", P, () => push(ref(upa, "movimentos/upa_centro"), { tipo: "saida", medicamento: "Soro", quantidade: 1, porUid: "upa", ts: 3 }));
await t("unidade nova lê movimentos da básica", N, () => get(ref(upa, "movimentos/basica")));
await t("unidade nova grava estoque de outra", N, () => set(ref(upa, "estoques/basica/z1"), { nome: "Z", quantidade: 1, minimo: 1 }));
await t("id de unidade fora do formato", N, () => set(ref(adm, "estoques/Upa Centro/x"), { nome: "X", quantidade: 1, minimo: 1 }));
await t("admin desativa usuário", P, () => set(ref(adm, "usuarios/bas/ativo"), false));
await t("admin restaura estoques inteiros", P, () => set(ref(adm, "estoques"), { basica: { i1: { nome: "Dipirona", quantidade: 1, minimo: 1 } } }));
await t("admin restaura movimentos inteiros", P, () => update(ref(adm), { movimentos: { basica: { r1: { tipo: "saida", medicamento: "X", quantidade: 1 } } } }));
await t("admin apaga ficha", P, () => set(ref(adm, "pessoas_global/ana"), null));
await t("admin lê auditoria", P, () => get(ref(adm, "auditoria")));
await t("admin apaga auditoria", N, () => set(ref(adm, "auditoria/a1"), null));
await t("admin grava sistema", P, () => set(ref(adm, "sistema/backup/dia"), "2026-12-03"));
// Usuário desativado pelo admin perde o acesso na hora
await t("básica desativada lê estoque", N, () => get(ref(bas, "estoques")));

console.log(`\n${ok} verificações corretas, ${falhas.length} com problema`);
falhas.forEach(f => console.log("  ✗ " + f));
await env.cleanup();
process.exit(falhas.length ? 1 : 0);
