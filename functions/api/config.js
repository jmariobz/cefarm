// CEFarM · Cloudflare Pages Function: GET /api/config
//
// Entrega ao navegador a conexão com o Firebase a partir das variáveis de
// ambiente do projeto (Configurações › Variáveis), para que nada disso fique
// no código. O restante (marca, unidades) continua em config.json; o que vier
// daqui tem prioridade sobre o arquivo.
//
// A configuração web do Firebase não é segredo: o navegador precisa dela para
// se conectar. O que protege os dados é o login individual, as regras do banco
// (database.rules.json) e a restrição da chave por domínio.

export async function onRequestGet({ env }) {
  const cfg = {};

  if (env.FIREBASE_API_KEY) {
    const obrig = ["FIREBASE_AUTH_DOMAIN", "FIREBASE_DATABASE_URL", "FIREBASE_PROJECT_ID"];
    const faltando = obrig.filter(k => !env[k]);
    if (faltando.length) return json({ erro: "Configuração incompleta no servidor", faltando }, 500);
    cfg.firebase = {
      apiKey: env.FIREBASE_API_KEY,
      authDomain: env.FIREBASE_AUTH_DOMAIN,
      databaseURL: env.FIREBASE_DATABASE_URL,
      projectId: env.FIREBASE_PROJECT_ID,
      ...(env.FIREBASE_APP_ID ? { appId: env.FIREBASE_APP_ID } : {})
    };
  }

  // Só envia o que foi definido, para não apagar o que está em config.json
  const lgpd = soDefinidos({
    controlador: env.LGPD_CONTROLADOR, encarregado: env.LGPD_ENCARREGADO,
    contato: env.LGPD_CONTATO, retencao: env.LGPD_RETENCAO
  });
  if (Object.keys(lgpd).length) cfg.lgpd = lgpd;
  if (Number(env.INATIVIDADE_MIN) > 0) cfg.inatividadeMin = Number(env.INATIVIDADE_MIN);
  if (env.SESSAO === "memoria" || env.SESSAO === "aba") cfg.sessao = env.SESSAO;

  return json(cfg, 200);
}

function soDefinidos(o) {
  return Object.fromEntries(Object.entries(o).filter(([, v]) => typeof v === "string" && v.trim()));
}

function json(obj, status) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
      "x-content-type-options": "nosniff"
    }
  });
}
