
const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export type Usuario = {
  id: number;
  nome: string;
  email: string;
};

type TokenResponse = {
  access_token: string;
  token_type: string;
};

function obterToken(): string | null {
  return localStorage.getItem("combatforge_token");
}

async function requisicao<T>(
  endpoint: string,
  metodo: string,
  dados?: unknown,
  token?: string,
): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const resposta = await fetch(`${API_URL}${endpoint}`, {
    method: metodo,
    headers,
    body: dados ? JSON.stringify(dados) : undefined,
  });

  const resultado = await resposta.json().catch(() => null);

  if (!resposta.ok) {
    const detalhe = resultado?.detail;

    let mensagem = "Não foi possível concluir a solicitação.";

    if (typeof detalhe === "string") {
      mensagem = detalhe;
    } else if (Array.isArray(detalhe)) {
      mensagem = detalhe
        .map((erro: { msg?: string }) => erro.msg || "Dados inválidos.")
        .join(" ");
    }

    throw new Error(mensagem);
  }

  return resultado as T;
}

export async function entrar(
  email: string,
  senha: string,
): Promise<Usuario> {
  const resposta = await requisicao<TokenResponse>(
    "/auth/login",
    "POST",
    { email, senha },
  );

  localStorage.setItem("combatforge_token", resposta.access_token);

  try {
    return await obterUsuarioAtual();
  } catch (erro) {
    localStorage.removeItem("combatforge_token");
    throw erro;
  }
}

export async function cadastrar(
  nome: string,
  email: string,
  senha: string,
): Promise<Usuario> {
  await requisicao<Usuario>("/usuarios/", "POST", {
    nome,
    email,
    senha,
  });

  // Depois do cadastro, já realiza o login.
  return entrar(email, senha);
}

export async function obterUsuarioAtual(): Promise<Usuario> {
  const token = obterToken();

  if (!token) {
    throw new Error("Nenhuma sessão encontrada.");
  }

  return requisicao<Usuario>(
    "/usuarios/me",
    "GET",
    undefined,
    token,
  );
}

export function sair(): void {
  localStorage.removeItem("combatforge_token");
}
