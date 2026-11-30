
const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export type Campanha = {
  id: number;
  nome: string;
  nome_mestre: string;
  descricao: string | null;
  data_criacao: string;
  codigo_convite: string;
  papel_usuario: string | null;
};

export async function listarCampanhas(): Promise<Campanha[]> {
  const token = localStorage.getItem("combatforge_token");

  if (!token) {
    throw new Error("Sua sessão expirou. Entre novamente.");
  }

  const resposta = await fetch(`${API_URL}/campanhas/`, {
    method: "GET",
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  const resultado = await resposta.json().catch(() => null);

  if (!resposta.ok) {
    const mensagem =
      typeof resultado?.detail === "string"
        ? resultado.detail
        : "Não foi possível carregar suas campanhas.";

    throw new Error(mensagem);
  }

  return resultado as Campanha[];
}


export async function excluirCampanha(campanhaId: number): Promise<void> {
  const token = localStorage.getItem("combatforge_token");

  if (!token) {
    throw new Error("Sua sessão expirou. Entre novamente.");
  }

  const resposta = await fetch(`${API_URL}/campanhas/${campanhaId}`, {
    method: "DELETE",
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  if (!resposta.ok) {
    const resultado = await resposta.json().catch(() => null);

    throw new Error(
      resultado?.detail || "Não foi possível excluir a campanha.",
    );
  }
}


export async function criarCampanha(
  nome: string,
  descricao: string | null,
): Promise<Campanha> {
  const token = localStorage.getItem("combatforge_token");

  if (!token) {
    throw new Error("Sua sessão expirou. Entre novamente.");
  }

  const resposta = await fetch(`${API_URL}/campanhas/`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      nome,
      descricao,
    }),
  });

  const resultado = await resposta.json().catch(() => null);

  if (!resposta.ok) {
    const mensagem =
      typeof resultado?.detail === "string"
        ? resultado.detail
        : "Não foi possível criar a campanha.";

    throw new Error(mensagem);
  }

  return resultado as Campanha;
}